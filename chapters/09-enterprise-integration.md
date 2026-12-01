# Chapter 09: Enterprise Integration

> **In one minute:** An AI system creates value only when it connects to where work actually happens: the identity system that says who someone is, the permissions that say what they may see, the systems of record that hold the truth, and the tools people already have open all day. This chapter covers enterprise identity (single sign-on, OpenID Connect, SAML, Microsoft Entra ID), validating tokens and handling the "group overage" problem, authorization models, and above all **permission-aware retrieval**, so the assistant never shows a user a document they couldn't open themselves. It then covers integration patterns for enterprise systems (including legacy systems without APIs), user surfaces such as Teams and WhatsApp with their current platform rules, and working within change-control windows. The token-validation and retrieval-filtering code was run in this session.

**You will be able to:**
- Explain SSO, OIDC and SAML well enough to integrate with a customer's identity provider.
- Validate tokens correctly, and handle users whose group memberships don't fit in the token.
- Design permission-aware retrieval that filters *during* search, not after, and keeps permissions in sync.
- Choose an integration pattern for any enterprise system, including ones with no API.
- Pick a user surface (web, Teams, Slack, WhatsApp, CRM widget), knowing each platform's current rules.

**Key terms:**
- **Single sign-on (SSO):** one corporate login gives access to many applications.
- **Identity provider (IdP):** the system that authenticates users and issues tokens (for example Microsoft Entra ID, Okta).
- **OpenID Connect (OIDC):** an identity layer on top of OAuth 2.0; it issues *ID tokens* about who the user is.
- **SAML:** an older XML-based standard for SSO, still common in enterprises.
- **Claims:** statements inside a token (user ID, groups, roles, expiry).
- **Group overage:** when a user belongs to too many groups to list in the token, so the token carries a marker instead of the groups.
- **RBAC / ABAC / ReBAC:** role-based, attribute-based and relationship-based access control.
- **Permission-aware retrieval (security trimming):** retrieval that returns only documents the requesting user is allowed to access.
- **Confused deputy:** a privileged component (such as an AI agent) tricked into using its own permissions on behalf of a less-privileged user.
- **System of record:** the authoritative system for a business process (CRM, ERP, core insurance system).
- **Change advisory board (CAB):** the group that approves production changes in many enterprises.

## Mind map

```mermaid
mindmap
  root((Enterprise integration))
    Identity
      SSO
      OIDC and SAML
      Entra ID tokens
      Validate iss aud exp sig
      Group overage
      App roles
    Authorization
      RBAC ABAC ReBAC
      Deny by default
    Permission-aware retrieval
      ACLs captured at ingestion
      Filter during search
      Permission sync
      Cache isolation
      Delegated vs service identity
    Systems
      SharePoint via Graph
      CRM and ITSM
      ERP and core systems
    Patterns
      API
      Replica or extract
      File drop
      Event bus
      RPA and screens
    Surfaces
      Web
      Teams and Agents SDK
      Slack
      WhatsApp Business
      CRM widgets
    Process
      Change windows
      Integration contracts
```

## Why this matters for an FDE

Two failure stories recur in enterprise AI:

1. **The assistant nobody opens.** It lives in a separate web app with a separate login, so people forget it exists after the first week. The fix is integration: put the assistant inside the tools and identity people already use.
2. **The assistant that knows too much.** It indexes a SharePoint site and answers anyone's question with any document it finds, including the leadership memo about restructuring. One screenshot later, the project is over.

The first story is an adoption failure; the second is a security failure. Both are integration problems, and both are the FDE's responsibility. The second is also an instance of the #1 risk in the OWASP API Security Top 10 (2023), Broken Object Level Authorization (Chapter 06), applied to documents instead of records.

> **Common misconception:** "The documents are already permissioned in SharePoint, so the AI inherits those permissions." → It inherits nothing automatically. Your ingestion copies content into an index. Unless you also copy the permissions, *and* enforce them on every query, *and* keep them in sync, the index is a new, unpermissioned copy of the data.

## 1. Identity: who is this user?

**Core idea:** never build your own login. Integrate with the customer's identity provider, and validate every token you receive.

**Intuition.** A company ID badge is issued by security once, and every door checks it. Your application is one more door: it checks the badge, and doesn't hand out its own.

**Precision.**
- **OIDC** is the modern standard. The specification defines it as "a simple identity layer on top of the OAuth 2.0 protocol." An **ID token** is a JSON Web Token (JWT) "that contains Claims about the Authentication event" ([OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html)). OAuth 2.0 *access tokens* authorise calls to APIs. ID tokens tell the client who signed in.
- **SAML** is the older XML-based SSO standard, still widely used for enterprise web apps. Many customers support both. Prefer OIDC for new applications unless the customer mandates SAML.
- **Microsoft Entra ID** (formerly Azure AD) is the IdP in most Microsoft-centric Indian enterprises, including our fictional Sahyadri. Okta, Ping and Google are other common IdPs.

**Validate every token.** A token is only as trustworthy as your checks. The minimum is the **signature** (against the IdP's published keys), the **issuer** (`iss`, the expected tenant), the **audience** (`aud`, *your* application), **expiry** (`exp`), and an explicit allow-list of signing algorithms. We tested this with PyJWT 2.15.1:

```python
claims = jwt.decode(token, public_key, algorithms=["RS256"], audience=AUD, issuer=ISS,
                    options={"require": ["exp", "iss", "aud", "sub"]})
```

| Test token | Result |
|---|---|
| Correctly signed, right issuer and audience | Accepted |
| Token issued for a different application (`aud` mismatch) | `InvalidAudienceError` |
| Expired | `ExpiredSignatureError` |
| Unsigned (`alg: none`) | `InvalidAlgorithmError` |

The audience check matters more than people think. Without it, a token the user obtained for *some other* application in the same tenant would be accepted by yours.

**Group overage.** Authorization often depends on group memberships carried in the token. Microsoft documents limits: "200 groups for JSON web tokens (JWT)," 150 for SAML tokens, and six with the implicit flow. Beyond that, "there are no groups in the token." Instead, an overage indicator (a `hasgroups` claim, or `groups` in `_claim_names`) tells the app to call Microsoft Graph for the memberships. Microsoft advises that "applications should not rely on the value of the overage claim, only its presence," and suggests app roles as "another way to avoid the group overage problem" ([Microsoft Learn](https://learn.microsoft.com/en-us/security/zero-trust/develop/configure-tokens-group-claims-app-roles)).

```python
def user_groups(claims, graph_lookup):
    if "groups" in claims:
        return set(claims["groups"])
    if "hasgroups" in claims or "groups" in claims.get("_claim_names", {}):
        return set(graph_lookup(claims["sub"]))   # overage: fetch memberships from Graph
    return set()                                  # no groups: least privilege
```

**Who gets hit by overage?** Usually senior and long-tenured staff: the people who belong to hundreds of groups, and whose access matters most. If your code silently treats "no groups claim" as "no groups," those users see nothing. If it treats it as "all groups," it's a breach. Test both paths.

**App roles.** For *application* permissions (Agent, Adjuster, Admin), define app roles in the IdP and assign them to groups. The token then carries a compact `roles` claim, and the IT team manages access in the tool they already use. Microsoft also advises defining "a baseline user role with no elevated authorization roles."

**So what.** Ask in week one: "Which IdP? Which groups or roles define who can see what? Who manages them?" The answers drive both your authentication code and the permission design in §3.

## 2. Authorization models

**Core idea:** decide how access decisions are made (by role, by attributes, or by relationships) and default to denying access.

| Model | How decisions are made | Example | Fits |
|---|---|---|---|
| **RBAC** | By the user's role | "Adjusters can view claims" | Application features; coarse permissions |
| **ABAC** | By attributes of the user, the resource and the context | "A user can view a claim if user.region == claim.region and the claim's amount < their approval limit" | Branch- or region-scoped data; approval limits |
| **ReBAC** | By relationships between entities | "A user can view a document if they're a member of a group that has access to the folder it's in" | Document systems (SharePoint-style inheritance) |

Real systems combine them: roles for features, attributes for data scope, and relationships (ACLs) for documents.

**Two rules:**
- **Deny by default.** If you can't determine access (missing groups, an unknown document ACL, a failed Graph call), deny, and log why.
- **Authorize at the data layer, not just the UI.** Hiding a button isn't authorization. Every API call and every retrieval query must be checked (Chapter 06, §7).

## 3. Permission-aware retrieval

**Core idea:** a RAG system must return only what *this* user may see. That means capturing permissions at ingestion, filtering *inside* the search, keeping permissions in sync, and never letting caches or agents bypass the filter.

**Intuition.** A librarian who fetches books from a restricted archive must check your library card *before* bringing the books to the desk, not after reading them to you.

**Precision.**

**(a) Capture ACLs at ingestion.** For every chunk, store the principals (groups or users) allowed to read the source document, alongside the metadata from Chapter 07 §3. For SharePoint, that means reading item permissions through the API, including inherited ones.

**(b) Filter during search, not after.** Here's the most important result in this chapter. We simulated six documents, where the top results for a query belonged to other branches and to leadership, and a Pune-branch user requested the top 3:

| Approach | Top-3 returned to the user |
|---|---|
| **Post-filter** (retrieve top 3, then drop what the user can't see) | **`[]`, nothing** |
| **Pre-filter** (apply the permission filter inside the search) | `SOP-Pune-1`, `Policy-Gen-1`, `SOP-Pune-2` |

Post-filtering fails in two ways. It **starves** users of relevant results, because the top-k was spent on documents they can't see. And it's **fragile**: one bug in the post-filter step and the restricted documents go straight into the prompt. Filtering inside the search engine avoids both.

**(c) How search engines support it.** Azure AI Search documents a security-filter pattern: add a filterable `Collection(Edm.String)` field of group IDs, and apply a filter such as `group_ids/any(g:search.in(g, 'group_id1, group_id2,...'))` on every query. The documentation stresses that "the principal is just a string," and that the application "must authenticate users, obtain trusted principal and grant values, apply filters to every query, and prevent bypasses" ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search)). Newer built-in support also exists: "SharePoint ACL ingestion and query-time permission filtering, ADLS Gen2 ACL/RBAC, and standard Blob container RBAC are generally available with the 2026-10-01 data plane REST API," while Purview sensitivity-label enforcement "remains in preview" ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview), as of Nov 2026). Other engines (OpenSearch, Elasticsearch, pgvector with SQL `WHERE` clauses, managed vector databases) support metadata filters you can use the same way. Check that the filter is applied *before* the top-k cut, not after.

**(d) Keep permissions in sync.** Permissions change: people move branches, folders are re-shared, someone leaves the company. Your index must follow:
- Re-sync ACLs on a schedule, and on change notifications where the source supports them.
- Measure **permission lag** (the time from a permission change at the source to its effect in your index), and agree an acceptable value with security.
- Remove a leaver's access through the IdP. Your app resolves groups at query time, so a disabled account loses access immediately, *provided* you don't cache the groups for long.

**(e) Close the side doors.**
- **Caches.** A semantic cache (Chapter 31) that returns one user's answer to another user's similar question bypasses permissions entirely. Scope caches by permission set, or don't cache permissioned answers.
- **Conversation memory and logs.** Retrieved passages stored in chat history or traces (Chapter 28) are copies too. Apply the same access rules to them.
- **Agents and the confused deputy.** If an agent calls tools using a powerful *service* identity, a user can ask it to fetch something they couldn't access themselves. Prefer **delegated** access (the tool acts with the user's own permissions, for example through an on-behalf-of token flow) for user-scoped data, and restrict service identities to the narrowest scope (Chapters 25 and 30).
- **Summaries and derived data.** A summary of a restricted document is restricted. Derived artifacts inherit the strictest ACL of their sources.

```mermaid
sequenceDiagram
  participant U as User (Teams)
  participant A as Assistant API
  participant I as IdP
  participant S as Search index
  participant L as LLM
  U->>A: Question + token
  A->>I: Validate token (keys), resolve groups (Graph on overage)
  A->>S: Query + filter group_ids in user's groups
  S-->>A: Top-k permitted chunks only
  A->>L: Prompt with permitted chunks
  L-->>A: Answer with citations
  A-->>U: Answer (citations link to source, which enforces access again)
```

**So what.** Write a **leakage test suite** before the pilot: for each test user, a list of queries and the documents that must *never* appear in their results or citations. Run it in CI and after every ACL sync. This is the evidence security reviewers want (Chapter 30).

> **Pause and think (1):** A user moves from the Pune branch to the Goa branch. List every place in your system where their old access could persist, and how long it would last.

## 4. The enterprise systems you'll meet

**Core idea:** learn the integration surface of the common enterprise systems: their official APIs, their limits and their owners.

| System type | Examples | Typical integration surface | Watch out for |
|---|---|---|---|
| Documents and collaboration | SharePoint, OneDrive, Teams files, Google Drive, Confluence | Microsoft Graph or vendor APIs; change notifications | Throttling; inherited permissions; versions |
| CRM | Salesforce, Microsoft Dynamics 365, Zoho | REST APIs, events, embedded UI components | API quotas; field-level security |
| IT service management | ServiceNow, Jira Service Management | REST APIs, webhooks | Workflows owned by other teams |
| ERP | SAP, Oracle | Vendor APIs, integration middleware, extracts | Heavy change control; specialist owners |
| Core industry systems | Core banking, insurance policy admin and claims | Often extracts, replicas, file drops, or nothing | Decades-old technology; very cautious owners |
| Data platforms | Warehouses, lakehouses | SQL, connectors | Data contracts (Chapter 07) |

**Microsoft Graph throttling, as an example of respecting limits.** When Graph throttles, it "returns HTTP status code 429 Too Many Requests," with a suggested wait in the `Retry-After` header. The guidance is to wait that long and retry, to "avoid immediate retries, because all requests accrue against your usage limits," and to fall back to exponential backoff when no `Retry-After` is given. In batch requests, individual throttled requests fail with 429 while the batch itself returns 200 ([Microsoft Learn](https://learn.microsoft.com/en-us/graph/throttling)). That last detail breaks naive code that only checks the batch status. Chapter 05's error-classification adapter is the right place to handle it.

**So what.** For every system, write down four things: the official API, its rate limits, who owns the system, and that owner's change process. That's your integration register.

## 5. Integration patterns

**Core idea:** choose the least invasive pattern that meets the use case's freshness and write-back needs.

| Pattern | How | Pick when | Costs |
|---|---|---|---|
| **Official API** | Call the system's REST or GraphQL API | It exists and the owner approves | Quotas, auth setup, versioning |
| **Replica or extract** | Read from a replica or scheduled export (Chapter 07) | Read-only analytics or AI over legacy databases | Freshness lag; extract maintenance |
| **File drop** | Exchange files on shared storage or SFTP | Legacy systems that export files; batch workflows | Fragile formats; no real-time |
| **Event bus / messaging** | Subscribe to business events (Kafka, Service Bus, etc.) | Near-real-time reactions; decoupled systems | Event-schema contracts; operational ownership |
| **Integration platform** | The customer's middleware (iPaaS/ESB) | The enterprise mandates it for all integrations | Their team's backlog and lead times |
| **UI automation (RPA, browser agents)** | Drive the existing screens | There is no API or extract and the value justifies it (Chapter 26) | Brittle; slow; needs strong controls |
| **Embedded UI** | Put your UI inside their app (widget, iframe, side panel) | Users live in that app | Their UI framework and release cycle |

**Write-back deserves extra care.** Reading from a system of record is low-risk. Writing to it (updating a claim status, creating a CRM case) is a one-way door (Chapter 03): it needs idempotency (Chapter 06), validation, audit trails, and usually human approval for consequential changes (Chapter 25).

## 6. Legacy systems without APIs

**Core idea:** work down a ladder of options from least to most invasive, and stop at the first rung that meets the need.

```mermaid
flowchart TD
  A["Need data or actions from a legacy system"] --> B{"Is there any API,<br/>even an internal one?"}
  B -- Yes --> B1["Use it, via an adapter"]
  B -- No --> C{"Read-only need?"}
  C -- Yes --> D{"DB replica or extract possible?"}
  D -- Yes --> D1["Replica or nightly extract<br/>Ch 07"]
  D -- No --> E{"Does it export reports or files?"}
  E -- Yes --> E1["File drop ingestion"]
  E -- No --> R["UI automation<br/>Ch 26, read-only first"]
  C -- No, need write-back --> W{"Can a human do the final step?"}
  W -- Yes --> W1["AI prepares, human submits<br/>in the legacy screen"]
  W -- No --> W2["UI automation with approvals,<br/>audit, and a rollback plan"]
```

The "AI prepares, human submits" rung is undervalued. In a pilot, it delivers most of the value (the AI does the reading, extracting and drafting) without touching the legacy system's write path at all, which removes the biggest risk from the security review.

## 7. User surfaces: meet people where they work

**Core idea:** put the AI where users already spend their day, and follow each platform's current rules, which change.

| Surface | Strengths | Current platform notes (as of Nov 2026) |
|---|---|---|
| **Web app** | Full control over UX; easiest to build | Needs its own adoption push; use SSO |
| **Microsoft Teams** | Where many Indian enterprise staff already work; SSO built in | The **Bot Framework SDK is retired**: its GitHub repository was archived on 5 Jan 2026, its README says long-term support ended in December 2025, and it recommends the **Microsoft 365 Agents SDK**, which "is GA and has support for C#, JavaScript or Python" ([Bot Framework SDK repo](https://github.com/microsoft/botframework-sdk)). The Agents SDK is "a development framework for building conversational agents," with Teams one of several channels ([Microsoft Learn](https://learn.microsoft.com/en-us/microsoft-365/agents-sdk/agents-sdk-overview)). Its Python support was listed as 3.9–3.11 on the page read; check before choosing a runtime ⚠ Verify |
| **Slack** | Common in tech companies and startups | Workspace admins control app installation; use its official SDKs |
| **WhatsApp Business Platform** | Where many Indian *customers* are | See below: AI rules, the 24-hour window and per-message pricing |
| **CRM / ITSM widgets** | In-context for agents and service staff | Each platform's component framework and review process |
| **Email** | Universal; good for asynchronous workflows | Parsing, threading and attachments; treat inbound mail as untrusted (Chapter 30) |

**WhatsApp Business: read the current rules before you design.** Three points from Meta's current pages (read this session; the policy pages loaded in Hindi, so the wording below is a translation, and the English text controls ⚠ Verify against the English versions):
1. **AI providers.** Section 4.7 of the Meta Terms for WhatsApp Business Platform (last updated 23 Sep 2026) strictly prohibits AI providers and developers (large language models, generative AI platforms, general-purpose AI assistants and similar technology) from using the platform to offer that technology *where it is the primary functionality*, with exceptions for certain countries described on a separate Meta page ([Meta terms](https://www.facebook.com/legal/Meta-Terms-for-WhatsApp-Business-Platform)). A business using AI to serve *its own customers* is a different case from an AI company offering a general chatbot, but the terms don't spell this out. Have the customer's legal team confirm the use case.
2. **Automation and escalation.** Meta's messaging policy allows automation when responding during the 24-hour customer-service window, but requires "prompt, clear, and direct escalation paths," such as transfer to a human agent, a phone number or email ([WhatsApp Business messaging policy](https://business.whatsapp.com/policy)). Outside that window, only approved templates may be sent.
3. **Pricing model.** Meta's pricing page says it charges "on a per-message basis" (since 1 July 2025), only for business-to-user messages. The categories are marketing, utility and authentication (templates) and service (non-template) messages. As of 1 October 2026 it resumed charging for service messages beyond a free tier of 1,000 per business phone number per month ([Meta pricing docs](https://developers.facebook.com/docs/whatsapp/pricing)) ⚠ Verify: pricing changes frequently, and part of the page was summarised. Pricing affects the business case (Chapter 39).

**So what.** Platform rules are part of the design, not an afterthought. A customer-facing WhatsApp assistant without a human escalation path doesn't just make for a poor experience; it may breach the platform policy.

## 8. Working within change control

**Core idea:** in enterprises, *when* you can change something is as constrained as *what* you can change. Plan integrations around the customer's release calendar.

- **Know the change process:** CAB meetings, lead times, required documents (risk assessment, rollback plan, test evidence), and who can approve emergency changes.
- **Know the freeze periods.** Many organisations freeze changes around peak or closing periods. Ask for the calendar rather than assuming ⚠ Verify each customer's specific freezes.
- **Integrate behind flags and versions,** so your side can deploy independently and the switch-on is a small, approvable change.
- **Contract tests with the other team.** For each integration, agree example requests and responses (Chapter 06) and test both sides against them. Most integration breakages are unannounced contract changes.
- **Communicate early.** A CAB submission that arrives with a clear diagram, a rollback plan and test evidence (Chapter 08's runbooks) tends to move through faster than one that arrives without them.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| SSO protocol | **OIDC** | SAML | New applications; APIs and SPAs | The customer mandates SAML for web apps | Integration delays; or poor API fit |
| Authorization data | **App roles** | Raw group claims | Application permissions; avoiding overage | Fine-grained document ACLs (resolve groups server-side) | Overage bugs; or role explosion |
| Retrieval security | **Filter inside the search** | Post-filter results | Always | Never as the only control (at most as defence in depth) | Leaks and starved results |
| Tool identity for agents | **Delegated (user's own access)** | Service identity | User-scoped data | System-wide tasks with tightly scoped permissions | Confused-deputy data exposure |
| Legacy write-back | **AI prepares, human submits** | Automated write-back | Pilots; high-impact records | Proven accuracy, approved controls, high volume | Wrong writes to the system of record |
| Internal surface | **Teams / existing tool** | Standalone web app | Users live in Teams | Complex UX the chat surface can't support | An unused app; or a cramped UX |
| Customer surface | **WhatsApp (if policy fits)** | Web or app chat | Customers are on WhatsApp and the use case fits the policy | The policy or cost model doesn't fit | Platform suspension; cost surprises |

## Sahyadri Mutual: branch-level permissions

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 5, preparing the pilot. The policy Q&A assistant will live in **Microsoft Teams**, where agents and adjusters already work, built on the **Microsoft 365 Agents SDK**, since the older Bot Framework SDK has been retired. Sign-in is Sahyadri's Entra ID.

**The permission design**, agreed with Vikram (CISO) and Farah (compliance):
- **Application access** by app roles: `Agent`, `Adjuster`, `Supervisor`, `Admin`, assigned to Entra groups by Sahyadri IT.
- **Document access** follows SharePoint. Most policy wordings are readable by all staff, but **branch SOPs** are restricted to that branch's group, and **leadership circulars** to leadership. The ingestion job (Chapter 07) captures item ACLs as `group_ids` on every chunk.
- **Claims data scope** by attribute: adjusters see claims for their region, and only up to their approval limit.
- **Filtering inside the search** on every query, with a leakage test suite of 60 queries across 8 test users (fictional), run in CI and after every nightly ACL sync. You also evaluate the search service's newly GA built-in SharePoint ACL support as an alternative to managing `group_ids` yourself, and you record the comparison as a decision record.

**What testing found:**
- **Group overage on day one.** Rajesh and two regional heads belong to more than 200 groups, so their tokens carry no `groups` claim. The first build treated that as "no groups," and Rajesh saw nothing. The fix: a Graph lookup on the overage marker, with a short cache (5 minutes, fictional).
- **A side door.** The prototype cached answers by question text. A Goa agent asking "what's the room-rent limit?" got the cached answer generated for a Pune supervisor, with a citation to a Pune-only SOP. The leakage suite caught it before the pilot. The cache is now keyed by permission set.
- **Permission lag.** SharePoint permission changes took effect in the index within 24 hours, at the nightly sync. Vikram accepted 24 hours for SOPs, but asked for leavers to lose access immediately. That's satisfied, because groups are resolved from Entra at query time.

**The legacy claims system:** read access comes through the replica and extract (Chapter 07). For actions, the pilot uses "AI prepares, human submits": the triage summary appears in Teams and in the claims portal via Deepak's API (Chapter 06), and the adjuster records the decision in the green-screen system as before. No automated write-back during the pilot. That one choice removed the hardest questions from the security review.

**Phase 2 preview:** for the customer-facing claim-status line, Anita (call-centre manager) asks about WhatsApp. You note that Meta's terms restrict general-purpose AI providers, and that its messaging policy requires clear escalation paths to humans. You ask Farah to have legal confirm the use case, a business answering *its own* customers' claim-status queries, before any design work starts.

## Build spec: Permission-aware assistant in a chat surface

- **Goal:** build an assistant front end that signs users in with an IdP and never retrieves documents they aren't allowed to see.
- **Stack:** an IdP you can configure (a free developer tenant of Microsoft Entra ID, Okta or Auth0, or Keycloak locally); a chat surface (Teams via the Microsoft 365 Agents SDK if you have a developer tenant, otherwise a simple web chat with OIDC login); a search engine with filter support (Azure AI Search, OpenSearch, or Postgres + pgvector with SQL filters); your Chapter 06 API.
- **Inputs:** 30 synthetic documents across 4 "branches" plus a "leadership" set, each with an ACL; 6 test users in different groups; one user in more groups than the token limit (or a simulated overage marker).
- **Requirements:**
  1. OIDC login; server-side token validation (signature via the IdP's keys, issuer, audience, expiry, algorithm allow-list).
  2. Group resolution with overage handling (Graph or the IdP API, or a simulated lookup), cached briefly.
  3. ACLs stored per chunk at ingestion; permission filter applied **inside** the search query.
  4. App roles for features (for example only `Supervisor` can see the analytics view).
  5. A response cache keyed by permission set (or disabled for permissioned content).
  6. An ACL re-sync job, with permission lag measured.
- **Acceptance criteria:**
  - [ ] **A leakage test suite:** at least 40 (user, query, forbidden document) cases, 0 leaks, run in CI
  - [ ] Starvation test: a user with access to relevant documents always gets k permitted results when they exist (pre- vs post-filter comparison documented)
  - [ ] Token tests: wrong audience, expired, wrong issuer and `alg: none` are all rejected
  - [ ] An overage test: the user with the overage marker gets their correct groups, and a failed lookup → deny
  - [ ] Permission change → the result reflects it within your stated lag (measured and recorded)
  - [ ] A cache test: user B never receives user A's permissioned answer
- **Stretch:** implement delegated access for one tool (on-behalf-of flow, or token exchange in your IdP) and show that the agent can't fetch a document the user can't open.

**Hand this to your coding agent:**
```text
Extend `qa-api` with enterprise auth and permission-aware retrieval.
1) auth.py: validate bearer tokens with PyJWT using the IdP's JWKS (cache keys), algorithms=["RS256"], required
   claims exp/iss/aud/sub, expected issuer and audience from settings. Resolve groups: use the "groups" claim; on
   overage ("hasgroups" or "_claim_names" contains "groups") call an injected GroupResolver (real IdP API or fake),
   cache results 5 min; on any failure return an empty set (deny). Map "roles" claim to app roles.
2) ingestion: store group_ids (list[str]) per chunk from document ACLs.
3) retrieval: build the permission filter from the user's groups and apply it INSIDE the search query before
   top-k (pgvector: WHERE group_ids && :user_groups ORDER BY embedding <=> :q LIMIT k; or the engine's filter syntax).
4) cache: key = hash(question + sorted(user_groups)); never share entries across permission sets.
5) tests/test_leakage.py: data-driven cases (user, query, forbidden_doc_ids) asserting forbidden docs never appear
   in retrieved chunks or citations; token tests (wrong aud, expired, wrong iss, alg none); overage tests;
   cache isolation test; a pre-filter vs post-filter starvation test.
```

## Mental game

Integration work puts you between many owners: identity, SharePoint, the legacy system, the network, the CAB. Each has good reasons for their rules, and none of them reports to you. The FDE skill here is translation: turning "the AI needs data" into precise, small, low-risk requests each owner can say yes to. Hold one line without compromise, though: if the assistant could show someone a document they shouldn't see, the answer is "not yet," however close the deadline.

## Interview corner

1. **"How do you make sure the assistant never shows a user a document they can't access?"**
   *Testing:* permission-aware retrieval depth.
   *Outline:* capture ACLs per chunk at ingestion; resolve the user's groups from a validated token (handling overage); filter inside the search, before top-k; keep ACLs in sync and measure lag; scope caches, memory and logs by permissions; delegated identity for agent tools; a leakage test suite in CI; citations link to sources that re-check access.

2. **"Explain SSO, OIDC and SAML to a non-specialist, then tell me which you'd use."**
   *Testing:* clarity and judgement.
   *Outline:* SSO is one corporate login for many apps; OIDC is a modern identity layer on OAuth 2.0 that issues ID tokens (JWTs); SAML is the older XML-based standard. Use OIDC for new apps and APIs, and SAML if the customer mandates it. Always validate signature, issuer, audience and expiry.

3. **"What is group overage, and why should an AI engineer care?"**
   *Testing:* real-world identity experience.
   *Outline:* when a user is in more groups than the token limit (200 for JWTs in Entra ID), the token carries an overage marker instead of the groups, and the app must call the directory API. It usually hits senior users. Mishandled, it either locks them out or grants too much. Mitigate with app roles and a server-side group lookup; deny on failure.

4. **"The system you need has no API. What are your options?"**
   *Testing:* pragmatic integration.
   *Outline:* the ladder: internal API → replica or extract → file exports → UI automation. For write-back, prefer "AI prepares, human submits" in a pilot. Weigh brittleness, change control and audit needs.

5. **"What's a confused deputy attack in an AI agent, and how do you prevent it?"**
   *Testing:* security reasoning.
   *Outline:* an agent with broad service permissions is asked by a less-privileged user (or by injected instructions) to fetch or act on something the user can't access. Prevent it with delegated, user-scoped tokens for user data, least-privilege service identities, authorization checks inside the tools, and approvals for high-impact actions (Chapters 25 and 30).

6. **"Should we build our customer assistant on WhatsApp?"**
   *Testing:* awareness of platform constraints.
   *Outline:* yes, *if* the use case fits the current Meta terms (which restrict general-purpose AI providers) and the messaging policy (human escalation paths; the 24-hour window and templates), and the per-message pricing fits the business case. Get legal confirmation. Design escalation and opt-in from the start.

## Checklist

- [ ] I validate tokens for signature, issuer, audience, expiry and algorithm, and I've tested the failure cases.
- [ ] I handle group overage, and deny on lookup failure.
- [ ] I can explain RBAC, ABAC and ReBAC, and combine them for a use case.
- [ ] My retrieval filters by permissions inside the search, and I've shown why post-filtering fails.
- [ ] I measure permission lag, and I've closed the cache, memory and agent side doors.
- [ ] I keep an integration register (API, limits, owner, change process) for each system.
- [ ] I can choose an integration pattern from the legacy ladder and justify it.
- [ ] I know the current rules for Teams bots and WhatsApp Business that affect design.

## Key takeaways

- Integration decides both **adoption** (meet users where they work) and **security** (never show what they can't see).
- **Never build your own login.** Integrate with the IdP, and **validate every token** (signature, issuer, audience, expiry, algorithm).
- **Group overage** hits senior users first. Handle it explicitly, with app roles and server-side lookups, and deny on failure.
- **Filter permissions inside the search**, before top-k. Post-filtering leaks and starves results, as our test showed.
- **Close the side doors:** caches, memory, logs, derived summaries and over-privileged agents.
- **Climb the legacy ladder** from the least to the most invasive option. "AI prepares, human submits" is often the best pilot design.
- **Platform rules change:** the Bot Framework SDK is retired in favour of the Microsoft 365 Agents SDK, and WhatsApp's terms restrict general-purpose AI providers. Check current terms before designing.

## Answers to "Pause and think"

**(1) A user moves from Pune to Goa.** Their old access could persist in: (a) **the IdP**, until IT updates their group memberships (outside your control, but ask about the process); (b) **your group cache**, for its TTL (for example 5 minutes); (c) **active sessions and tokens**, until they expire or are refreshed, because a token's group claims reflect the moment it was issued; (d) **the response cache**, if it isn't keyed by permission set; (e) **conversation history**, which may still hold Pune-only passages they saw before; (f) **exports or downloads** they made earlier (unrecoverable, which is why citations should link to sources rather than copying full documents). The ACL sync doesn't matter here, because the *documents'* permissions didn't change. The *user's* did.

## What's next

Chapter 10 closes Part I with the tool that changes how fast you can do all of the above: engineering with AI coding agents. It covers writing build specs, reviewing agent output, and shipping faster without shipping worse.

## Sources

- [OpenID Connect Core 1.0 (incorporating errata set 2, Dec 2023)](https://openid.net/specs/openid-connect-core-1_0.html): OIDC as an identity layer on OAuth 2.0; the ID token definition; required claims. Read this session.
- [Microsoft Learn, "Configure group claims and app roles in tokens"](https://learn.microsoft.com/en-us/security/zero-trust/develop/configure-tokens-group-claims-app-roles): group limits (200 JWT, 150 SAML, 6 implicit), the overage behaviour and indicators, app roles as a mitigation, the baseline role advice. Read this session (updated Feb 2026).
- [Microsoft Learn, "Microsoft Graph throttling guidance"](https://learn.microsoft.com/en-us/graph/throttling): 429 with Retry-After, retry guidance, per-request failures inside batches. Read this session (updated Aug 2025).
- [Microsoft Learn, "Security filter pattern" (Azure AI Search)](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search): the group-ID filter pattern; the application's responsibilities. Read this session (Nov 2026).
- [Microsoft Learn, "Document-level access control" (Azure AI Search)](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview): GA SharePoint ACL ingestion and query-time filtering with the 2026-10-01 API; Purview label enforcement in preview. Read this session (updated Nov 2026).
- [Bot Framework SDK repository (archived)](https://github.com/microsoft/botframework-sdk): archived 5 Jan 2026; retirement notice; the recommendation to use the Microsoft 365 Agents SDK. Read this session.
- [Microsoft Learn, "Microsoft 365 Agents SDK overview"](https://learn.microsoft.com/en-us/microsoft-365/agents-sdk/agents-sdk-overview): definition, supported languages and versions. Read this session (updated Oct 2026).
- [Meta Terms for WhatsApp Business Platform](https://www.facebook.com/legal/Meta-Terms-for-WhatsApp-Business-Platform): Section 4.7 on AI providers (last updated 23 Sep 2026). Read this session in a Hindi rendering ⚠ Verify the English wording.
- [WhatsApp Business messaging policy](https://business.whatsapp.com/policy): automation in the 24-hour window with required escalation paths; templates outside the window. Read this session in a Hindi rendering (the quoted bullet appeared in English) ⚠ Verify.
- [Meta for Developers, WhatsApp pricing](https://developers.facebook.com/docs/whatsapp/pricing): per-message pricing since 1 Jul 2025; categories; service-message charging from 1 Oct 2026 with a 1,000-per-month free tier. Read this session (part of the page summarised) ⚠ Verify current pricing.
- **Code verification (this session):** token validation with PyJWT 2.15.1 (valid token accepted; wrong audience, expired and `alg: none` rejected with the errors shown); group-overage resolution; and a pre- vs post-filter retrieval simulation (post-filter top-3 returned no permitted documents; pre-filter returned three), all on Python 3.14.6.
