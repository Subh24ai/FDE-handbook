# Chapter 35: Design Case Studies I: Knowledge Assistants and Search

> **In one minute:** Knowledge assistants are the most common AI system an FDE builds, and the most common design interview question. This chapter works through four of them with Chapter 34's framework: an **enterprise knowledge assistant** across several permission-controlled sources; a **customer-facing support bot**; **multi-tenant RAG** inside a SaaS product; and a **research and report-generation assistant**. Each case covers requirements, an architecture diagram, key decisions, evaluation, failure modes, scaling, and the follow-ups interviewers ask. One measurement anchors the multi-tenant and permission cases, because it's the mistake that sinks these designs most often. On a corpus where one large tenant held 55% of the documents, retrieving the global top 10 and *then* filtering to the user's tenant left **91% of small-tenant queries with no results at all**, and recall@5 at **0.09**. Filtering *during* retrieval gave **1.00 recall with zero cross-tenant leakage**. pgvector's documentation warns of exactly this: "With approximate indexes, filtering is applied _after_ the index is scanned." Permissions and tenancy must shape retrieval itself, not be applied afterwards.

**You will be able to:**
- Design a permission-aware enterprise knowledge assistant over several sources, including how permissions flow into the index.
- Design a customer-facing support bot with the stricter safety, escalation and privacy that public users need.
- Design multi-tenant RAG for a SaaS product: isolation options, noisy neighbours, per-tenant evaluation and cost.
- Design a research and report-generation assistant that produces long, cited outputs people can verify.
- Answer the standard interviewer follow-ups for each, with numbers.

**Key terms:**
- **Connector:** a component that syncs content and permissions from a source (SharePoint, Confluence, a ticketing system) into your index.
- **ACL (access control list):** who may see a document. In retrieval it becomes allowed group IDs per chunk (Chapter 09).
- **Pre-filter vs post-filter:** applying a tenant or permission condition during the vector search, or after taking the top-k results.
- **Tenant isolation:** keeping one customer's data invisible to others. Options include a shared index with a tenant field, partitions or shards per tenant, and separate collections or tables.
- **Noisy neighbour:** one tenant's size or load degrading another tenant's quality or speed.
- **Deflection / containment:** the share of customer queries resolved without a human.
- **Handoff:** passing a conversation to a human agent with context.
- **Grounded report:** a long output in which every claim is linked to a source passage that a reader can check.

## Mind map

```mermaid
mindmap
  root((Knowledge and search cases))
    Enterprise assistant
      Many sources
      Connectors and sync
      Permissions in the index
      Freshness and versions
    Support bot
      Public users
      Strict scope
      Handoff to humans
      Deflection metrics
    Multi tenant RAG
      Isolation choices
      Pre filter not post filter
      Noisy neighbours
      Per tenant eval and cost
    Research assistant
      Plan search read write
      Citations per claim
      Long outputs
      Verification
    Common to all
      Hybrid retrieval and rerank
      Golden sets per segment
      Guardrails
      Telemetry
```

## Why this matters for an FDE

Almost every AI engagement includes a knowledge assistant somewhere: "help our people find answers in our documents." The basic pattern is well known (Chapters 15–17), so customers and interviewers judge you on the parts that are hard in practice. Those are the permissions, freshness across many sources, safe behaviour with the public, tenant isolation, and outputs people can trust. The four cases below are chosen to surface exactly those parts. Each one is written so you can present it in an interview in about 40 minutes, or adapt it into a design document.

> **Common misconception:** "Permissions are easy: retrieve the top results, then remove what the user can't see." → That's post-filtering, and it fails quietly. In our measurement, post-filtering a global top 10 returned **nothing at all for 91% of small-tenant queries**. Needing a global top 200 to recover recall would mean heavy, unpredictable retrieval costs. Filter inside the search (Chapter 15's iterative scans, or partitions), and test it.

## The measurement behind cases 1 and 3: filtering before vs after retrieval

**Setup.** We built a synthetic corpus for a SaaS product with 20 fictional tenants, each with documents on 12 topics (refund window, support hours, uptime SLA, data retention, password policy and so on), worded alike but with tenant-specific values. One large tenant had 480 documents (55% of the corpus: 40 edition-specific variants per topic), two mid-size tenants had 96 each, and 17 small tenants had 12 each. That's 876 documents in total, embedded with multilingual-e5-large. Users asked natural questions ("How many days do I have to ask for a refund?"). Their tenant came from their login, not from the question. We measured exact vector search, so the effects come from the filtering strategy, not from index approximation.

| Strategy (small-tenant users, n = 204 queries) | Recall@5 (their own correct document) | Queries with zero results | Results containing other tenants' documents |
|---|---|---|---|
| No tenant filter | 0.05 | 0 | **1.00** |
| Post-filter: global top 10, then keep own tenant | **0.09** | **0.91** | 0 |
| Post-filter: global top 50 | 0.48 | 0.52 | 0 |
| Post-filter: global top 200 | 1.00 | 0 | 0 |
| **Pre-filter: search only the tenant's documents** | **1.00** | **0** | **0** |

**What it shows:**
- **Without a filter, every result list contained other tenants' data.** That's a data breach, not a quality issue.
- **Post-filtering starves small tenants.** The large tenant owned 64% of every global top 10 (more than its 55% corpus share), so after filtering, small tenants usually had nothing left. Their users would see "I couldn't find anything" for questions their documents answer.
- **Recovering by asking for a much larger global top-k** (200 here) works only for this corpus size, and grows with the corpus. With approximate indexes, it also runs into the index's search limits. pgvector's README explains: "If a condition matches 10% of rows, with HNSW and the default `hnsw.ef_search` of 40, only 4 rows will match on average," and "sharing an approximate index between tenants means vectors from one tenant can affect recall (and speed) for other tenants" ([pgvector](https://github.com/pgvector/pgvector)). Chapter 15 measured the same 4-of-10 effect.
- **Pre-filtering gave perfect recall and zero leakage.** The same logic applies to permissions within one company (case 1): the user's groups are the filter.

## Case 1: Enterprise knowledge assistant (multi-source, permission-aware)

**The brief.** "Our 8,000 staff can't find answers across SharePoint, Confluence, the policy repository and old email announcements. Build an assistant." (This generalises Sahyadri's agent-assist Q&A, which started with SharePoint policies only.)

**Requirements (after clarifying):**
- **Users:** employees in many roles. Questions range from "what's the travel policy?" to "what did the March SOP change say?". Answers inside Teams (Chapter 09).
- **Success metrics:** correct, cited answers on a golden set per department and language; time-to-answer versus searching; weekly active users; zero answers drawn from documents the user can't open.
- **Constraints:** source permissions must be respected exactly; data stays in the tenant's region (Chapter 08); some sources change daily.

**Architecture:**

```mermaid
flowchart LR
    subgraph Sources
      SP["SharePoint"]
      CF["Confluence"]
      PR["Policy repository"]
    end
    subgraph Ingest["Connectors (scheduled + change events)"]
      C1["Fetch content + ACLs + metadata"]
      P["Parse, structure-aware chunking<br/>(Chapters 16, 18)"]
      EMB["Embed + BM25 index<br/>chunks carry group_ids, source, version"]
    end
    U["Employee in Teams<br/>(Entra token)"] --> GW["Gateway: resolve user's groups"]
    GW --> RET["Hybrid retrieval PRE-FILTERED by group_ids<br/>+ multilingual rerank (Chapter 17)"]
    RET --> GEN["Answer with citations + links"]
    GEN --> GR["Guardrails + groundedness (Chapter 29)"]
    GR --> U
    SP --> C1
    CF --> C1
    PR --> C1
    C1 --> P --> EMB --> RET
```

**Key decisions:**
1. **Permissions in the index, applied during retrieval.** Each chunk stores the source document's allowed group IDs. Each query filters by the user's groups (resolved from their Entra token, Chapter 09). Handle large group memberships (Chapter 09's group-overage incident) and nested groups.
2. **Permission sync is a first-class job.** When a document's permissions change, its chunks must update quickly. Define a maximum staleness (for example, 15 minutes for revocations) and monitor it. A revoked permission that lingers for a day is an incident.
3. **Hybrid retrieval plus a multilingual reranker** (Chapter 17: recall@1 from 0.54 to 0.88 on the harder corpus, with the reranker fixing Hindi and Marathi queries that keyword search broke).
4. **Freshness and versions:** connectors listen for change events where the source supports them, and otherwise poll. Superseded versions are filtered out (Chapter 16 stopped outdated answers in 4 of 25 queries).
5. **Source-aware answers:** show which system each citation comes from, and link to the original so users can open it with their own access.

**Evaluation:** a golden set per department, language and source (Chapter 27); **permission tests** (users with different groups ask the same questions; any citation from a document they can't open fails the build, Chapter 30); freshness tests (edit a document and measure the time until answers change); retrieval recall@k per source.

**Failure modes and mitigations:**
- **Stale permissions** → sync monitoring, a revocation SLA, and periodic reconciliation against the source.
- **Contradictory sources** (an old Confluence page vs the current policy) → source priority and version metadata, plus showing both with dates when they conflict.
- **Missing content** → Chapter 28's feedback clusters and coverage reports per source.
- **Over-sharing in the source itself** ("Everyone" permissions on sensitive pages) → the assistant makes old over-sharing easy to find. Run a permissions review with the customer before indexing.

**Scaling:** the index grows with documents. Query load grows with users (Chapter 34's estimates). Re-embedding everything on a model change is a batch job (Chapter 31). Large group counts per user affect filter performance, so test with realistic memberships.

**Interviewer follow-ups:**
- *"How do you handle permissions?"* In the index, pre-filtered, synced with an SLA, and tested.
- *"What if a user's access is revoked?"* Revocation events propagate to chunk ACLs within a defined time. Caches are keyed by groups (Chapter 09) and invalidated on change.
- *"Two sources disagree."* Priority and version rules, show dates, and log it as feedback to the content owners.
- *"How would you know it works?"* Golden sets per department and language, permission tests in CI, and online feedback.

## Case 2: Customer-facing support bot

**The brief.** "Let policyholders ask questions on our website and WhatsApp, around the clock, in English, Hindi and Marathi." (Sahyadri's Phase 2. Chapter 09 noted that WhatsApp needs legal confirmation first.)

**How it differs from an internal assistant:**
- **Unauthenticated or lightly authenticated users:** anyone can type anything, including attacks (Chapter 30).
- **Higher stakes per answer:** a wrong answer reaches a customer directly, with no adjuster in between, and no claim promises are allowed (Chapter 29).
- **Personal questions** ("where is my claim?") need identity verification before any account data is shown.
- **Success is resolution,** with a smooth handoff when the bot can't help.

**Architecture:**

```mermaid
flowchart TD
    C["Customer: web chat / WhatsApp"] --> IN["Input guards: injection screening,<br/>PII minimisation, topic scope"]
    IN --> RT{"Route by intent"}
    RT -- "general policy question" --> RAG["RAG over PUBLIC documents only<br/>(brochures, published wordings, FAQs)"]
    RT -- "my claim / my policy" --> VER["Verify identity (OTP + policy no.)"]
    VER --> TOOL["Read-only status tool<br/>(scoped to this customer)"]
    RT -- "complaint / complex / upset" --> H["Handoff to human agent<br/>with summary"]
    RAG --> OUT["Output guards: no outcome promises,<br/>no medical advice, groundedness"]
    TOOL --> OUT
    OUT --> C
    OUT -- "blocked or low confidence" --> H
```

**Key decisions:**
1. **A separate, public-only index.** The customer bot never retrieves internal SOPs or other customers' data. This removes a whole class of leaks by construction (Chapter 30's "remove the capability").
2. **Identity before personal data:** an OTP to the registered mobile number plus the policy number, then a read-only tool scoped to that policy. The model never sees other customers' records.
3. **Strict scope with a generous handoff:** in-scope topics are answered with citations to public documents. Everything else goes to a human with a summary, so customers don't repeat themselves. Complaints always go to humans. Check the customer's regulator-mandated grievance process ⚠ Verify the IRDAI grievance requirements with compliance.
4. **Guardrails tuned for the public** (Chapter 29): no outcome promises, no medical advice, a coverage guard for unindexed products, all measured per language, with a lower false-positive budget for harmless questions, because blocked customers just call the helpdesk.
5. **Channel constraints:** WhatsApp message formats and templates, and response-time expectations ⚠ Verify the current WhatsApp Business Platform rules. Voice is separate (Chapter 21).

**Evaluation:** a golden set from real customer questions (the call-centre logs from Anita's team, masked, Chapter 33), per language and channel; a red-team suite (Chapter 30) including multilingual jailbreaks; handoff precision (did the right conversations go to humans?); resolution rate measured by "no repeat contact within N days", not by the bot's own judgement; customer satisfaction surveys.

**Failure modes:** prompt injection and jailbreaks → input guards, public-only data, no tools beyond scoped read-only status. Hallucinated policy terms → groundedness checks and citations to public documents. Identity spoofing → OTP plus a policy-number check, rate limits, and no data before verification. Unhappy customers looping with the bot → detect frustration or repeats and hand off.

**Scaling:** traffic spikes after catastrophes (floods) and around renewals. Size for peak (Chapter 34), cache public FAQ retrieval results (exact keys, not a semantic answer cache, Chapter 31), and protect the handoff queue's capacity, because the human team is the real bottleneck.

**Interviewer follow-ups:**
- *"How do you stop it from leaking other customers' data?"* A public-only index; verified identity; scoped read-only tools; no internal documents.
- *"What's your deflection target?"* Agree it with the business from today's call reasons, measure it with repeat-contact checks, and never trade safety for deflection.
- *"How does handoff work?"* Triggers (scope, confidence, sentiment, request), a summary to the agent, and measured handoff precision.

## Case 3: Multi-tenant RAG inside a SaaS product

**The brief.** "Anvaya's platform will offer a policy-Q&A assistant to many insurers. Each insurer's documents must stay invisible to the others." (This is your own company's product, built from what the Sahyadri engagement taught. Chapter 43 covers the field-to-product loop.)

**Requirements:** tenants range from one large insurer to dozens of small brokers; strict isolation; per-tenant configuration (prompts, guardrails, languages); per-tenant evaluation and cost reporting; a self-serve onboarding path.

**Isolation options:**

| Option | How | Strengths | Weaknesses | When |
|---|---|---|---|---|
| **Shared index + tenant field, pre-filtered** | One collection; every chunk has `tenant_id`; every query filters on it | Efficient for many small tenants | Isolation depends on the filter always being applied; noisy neighbours in approximate indexes | Many small, similar tenants |
| **Partition or shard per tenant** | List partitions (pgvector) or tenant shards | Better isolation and performance; easy per-tenant deletion | More operational overhead | A moderate number of tenants, or large ones |
| **Separate table, collection or database per tenant** | Physically separate | The strongest isolation; per-tenant keys and regions | The highest overhead; harder to operate at large numbers | A few large or regulated tenants |
| **Tiered** | Small tenants shared, large tenants separate | Balances cost and isolation | Two code paths | Mixed tenant sizes (common) |

Vendor guidance supports these choices. Qdrant: "Creating a separate collection for each tenant is rarely the most efficient approach," and "Only create multiple collections when you have a limited number of tenants that need strict isolation." Its payload partitioning "is efficient for a large number of small, similarly-sized tenants" ([Qdrant multitenancy](https://qdrant.tech/documentation/guides/multiple-partitions/)). Weaviate: "Each tenant is stored on a separate shard," and "Data stored in one tenant is not visible to another tenant" ([Weaviate multi-tenancy](https://docs.weaviate.io/weaviate/manage-data/multi-tenancy)). pgvector: "For tenant isolation, use list partitioning or separate tables."

**Architecture:**

```mermaid
flowchart LR
    T["Tenant user<br/>(tenant_id from auth, never from the prompt)"] --> GW["Gateway: tenant context,<br/>per-tenant limits and budgets (Chapter 31)"]
    GW --> CFG["Tenant config<br/>prompt, guardrails, languages, model"]
    GW --> RET["Retrieval with MANDATORY tenant filter<br/>(enforced in the data layer)"]
    RET --> S1["Shared partitioned index<br/>(small tenants)"]
    RET --> S2["Dedicated index<br/>(large / regulated tenants)"]
    RET --> GEN["Generation + guardrails"]
    GEN --> OBS["Telemetry per tenant:<br/>quality, cost, latency"]
```

**Key decisions:**
1. **The tenant ID comes from authentication, never from user input or the model.** It's enforced in the data-access layer, where a query without a tenant filter can't execute, not left to application code to remember.
2. **Pre-filter or partition, never post-filter** (the measurement above).
3. **A tiered layout:** small tenants in a shared, partitioned index; large or regulated tenants in dedicated indexes, possibly in their own region (Chapter 08).
4. **Per-tenant budgets and rate limits** (Chapter 31), so one tenant's spike can't starve the others, and per-tenant cost attribution for billing.
5. **Per-tenant configuration with shared defaults,** and per-tenant release control (canary by tenant, Chapter 32).
6. **Caches keyed by tenant** (and by user groups where relevant). A shared cache key is a cross-tenant leak waiting to happen (Chapter 09's cache-leak incident).

**Evaluation:** a shared core golden set plus each tenant's own set, built at onboarding with their experts (Chapter 27); **isolation tests in CI** (tenant A's users query for tenant B's known content, and expect zero results, Chapter 30); per-tenant quality dashboards; noisy-neighbour tests (add a large tenant and re-measure small tenants' recall and latency).

**Failure modes:** a missing filter in one code path → enforce it in the data layer, plus CI isolation tests. Noisy neighbours → partitions, iterative scans, or dedicated indexes for large tenants. Per-tenant prompt drift → configuration versioning in the release manifest (Chapter 32). Deletion at contract end → per-tenant partitions make deletion one operation, and you verify it (Chapter 33).

**Scaling:** tenant count, documents per tenant and queries per tenant grow independently. Plan per-tier capacity. Onboarding a large tenant is a migration (moving it to a dedicated tier), so practise it.

**Interviewer follow-ups:**
- *"How do you guarantee isolation?"* Tenant from auth, enforced in the data layer, pre-filtered or partitioned, tenant-keyed caches, CI isolation tests, per-tenant deletion.
- *"Why not one index per tenant?"* Overhead at many tenants. Use tiered isolation.
- *"How do you price it?"* Per-tenant token and storage metering from telemetry, with margins checked against unit cost (Chapter 31).

## Case 4: Research and report-generation assistant

**The brief.** "Farah's compliance team spends days each month summarising new regulatory circulars and their impact on our products. Can AI draft the report?" (A research assistant over a defined corpus, plus the web where allowed.)

**How it differs:** the output is long (pages, not a paragraph); it combines many sources; readers must verify claims quickly; and the work tolerates minutes of latency, not seconds.

**Architecture:**

```mermaid
flowchart TD
    Q["Research brief from analyst"] --> PL["Plan: sub-questions + outline<br/>(analyst can edit)"]
    PL --> SR["Search per sub-question<br/>(internal corpus; approved external sources)"]
    SR --> RD["Read and extract evidence<br/>(quotes with source IDs)"]
    RD --> WR["Write sections from evidence only"]
    WR --> VF["Verify: every claim maps to a quote;<br/>quotes exist in sources; dates checked"]
    VF -- "unsupported claims" --> WR
    VF --> DR["Draft report with citations<br/>+ list of gaps"]
    DR --> AN["Analyst review and sign-off"]
```

**Key decisions:**
1. **A workflow, not an open-ended agent, for the main path** (Chapter 34's ladder): plan → search → read → write → verify are known steps. Agentic search *within* a step is fine (Chapter 17's agentic retrieval), with step and cost limits (Chapter 22).
2. **Evidence first, prose second.** Extract quotes with source IDs before writing, and write only from extracted evidence. This makes verification mechanical.
3. **Automated verification:** each sentence's citation must point to a quote that exists verbatim in the source, and dates and numbers must match (Chapter 29's groundedness checks at report scale). Unsupported sentences go back for rewriting, or are flagged.
4. **Source policy:** an allow-list of external sources (official regulator sites) and the internal corpus. Web content is untrusted input (Chapter 30): extract it in a tool-less step.
5. **A "gaps" section:** what the assistant couldn't find or verify, in plain sight. This is the honesty this book has practised in every chapter's Sources section, applied to the product.
6. **The human signs.** The analyst edits and approves. The system speeds up drafting; it doesn't publish.

**Evaluation:** expert-graded past reports (Chapter 27) on coverage (did it find the circulars that mattered?), citation precision (does each citation support its claim?), factual accuracy (numbers, dates), and time saved; automated checks for citation validity on every run; calibrated judges for coverage and accuracy, with experts on samples.

**Failure modes:** plausible but unsupported synthesis → evidence-first writing plus verification. Outdated sources → date metadata and version filters. Missed documents → a coverage checklist per run (all circulars in the period, from the official listing). Injection from web pages → tool-less extraction and allow-listed sources. Cost blow-ups from deep agentic search → budgets and step limits (Chapter 31).

**Scaling:** this is a low-volume, high-value workload. Optimise for quality and verifiability, not throughput. Batch-friendly (overnight runs, Chapter 31), with caching of the extracted evidence per source document.

**Interviewer follow-ups:**
- *"How do you stop hallucinated citations?"* Write only from extracted quotes; verify that each quote exists verbatim; reject unsupported sentences; show the gaps.
- *"Agent or workflow?"* A workflow for the spine, with bounded agentic search inside steps.
- *"How do you evaluate a long report?"* Decompose it: coverage, citation precision, factual accuracy and time saved, graded by experts on past periods, with judges calibrated against them.

## Cross-case lessons

| Concern | Enterprise assistant | Support bot | Multi-tenant SaaS | Research assistant |
|---|---|---|---|---|
| Biggest risk | Permission leaks, stale permissions | Unsafe answers to the public; identity | Cross-tenant leakage; noisy neighbours | Unsupported claims |
| Key control | Pre-filtered ACLs with a sync SLA | Public-only index, verification, handoff | Tenant from auth, data-layer filter, partitions | Evidence-first writing + verification |
| Latency target | Seconds (TTFT) | Seconds | Seconds, per tenant | Minutes |
| Eval focus | Per department, source, language; permission tests | Per language and channel; red team; handoff precision | Per tenant; isolation tests | Coverage, citation precision, accuracy |
| Architecture rung | RAG | RAG + scoped tools + routing | RAG (platform) | Workflow with bounded agentic search |

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Permission and tenant filtering | **Pre-filter / partition inside retrieval** | Post-filter the top-k | Always | Never | 91% of small-tenant queries with zero results; a leak if the filter is forgotten |
| Public bot data | **A separate public-only index** | A shared index with filters | Customer-facing bots | Never for public users | One filter bug exposes internal SOPs |
| Tenant isolation | **Tiered (shared partitions + dedicated for large)** | One model for all | Mixed tenant sizes | All tenants similar (shared) or few and regulated (dedicated) | Overhead or weak isolation |
| Long reports | **Evidence-first workflow with verification** | Free-form agent writing | Reports people act on | Brainstorming drafts | Confident, unsupported claims |
| Freshness | **Event-driven sync with a staleness SLA** | Nightly full re-index only | Sources with changing permissions | Static archives | Revoked users still seeing content |

## Sahyadri Mutual: from one assistant to four patterns

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

After the production rollout (week 12), Meera's team uses the framework (Chapter 34) and these four patterns to plan the next year:
- **Case 1, extended:** the agent-assist Q&A adds the claims SOP wiki and HR policies, with permissions synced from both systems. The first permission test finds an HR folder shared with "Everyone". HR fixes it before indexing.
- **Case 2:** the customer bot, Phase 2, waits on the legal confirmation for WhatsApp (Chapter 09). Meanwhile, a web-chat pilot runs with a public-only index and OTP verification for claim status.
- **Case 3:** Anvaya (your company) builds a multi-tenant version of the policy assistant for other insurers, with Sahyadri's permission to use the *patterns*, not its data. Sahyadri, as a large tenant, gets a dedicated index in its own region.
- **Case 4:** Farah's team pilots the regulatory-circular report assistant. In the first month's run, the gaps section lists one circular the system couldn't parse (a scanned PDF). The analyst finds it, and OCR is added (Chapter 18).

## Build spec: Two case studies, presented and measured

- **Goal:** write and present two of the four designs using Chapter 34's template, and measure one critical property for each.
- **Requirements:**
  1. Two completed one-page designs (template from Chapter 34), each with a Mermaid diagram and estimates.
  2. For a permission-aware or multi-tenant case: reproduce the pre-filter vs post-filter measurement on your own synthetic corpus (skewed tenant sizes), and add an isolation test to CI.
  3. For the support bot or research assistant: measure one safety property (for example, a red-team pass rate, or citation validity on 10 generated reports).
  4. A 40-minute recorded presentation of one design, including the interviewer follow-ups.
- **Acceptance criteria:**
  - [ ] Pre- vs post-filter recall and zero-result rates reported for small tenants
  - [ ] A CI test proving no cross-tenant (or cross-group) results
  - [ ] One safety or verifiability metric measured
  - [ ] Both designs cover evaluation, safety, privacy, estimates and rollout
- **Stretch:** a noisy-neighbour test: add a large tenant and measure small-tenant recall and latency with an approximate index (pgvector HNSW with and without iterative scans, Chapter 15).

**Hand this to your coding agent:**
```text
Create cases/ (Python 3.12, fastembed, numpy; optional pgvector). gen_corpus.py: N tenants with skewed sizes (one tenant
>50% of docs), M topics with tenant-specific values, edition variants for large tenants. tenant_eval.py: for small-tenant
users, compare strategies none | post-filter(global top K for K in 10,50,200) | pre-filter; report recall@5, zero-result
rate and cross-tenant leakage. If pgvector is available: repeat with an HNSW index, with and without
hnsw.iterative_scan=relaxed_order, and with list partitions by tenant. tests/test_isolation.py: for every tenant pair,
query tenant B's unique phrases as tenant A and assert zero results. A report.md with the tables.
```

## Mental game

Case studies reward pattern recognition plus attention to the one thing that's different. When you hear a design question, ask yourself which of the four patterns it is, then what's different here: public users, tenants, long outputs, or changing permissions. Lead with the difference. Interviewers and customers both remember the candidate who said "the hard part here is permissions, and here's how I'd make retrieval respect them," more than the one who recited the RAG pipeline.

## Interview corner

1. **"Design an enterprise knowledge assistant over SharePoint and Confluence."**
   *Outline:* clarify users, sources and permission models; connectors syncing content and ACLs with a staleness SLA; chunks carrying group IDs; hybrid retrieval pre-filtered by the user's groups, plus a multilingual reranker; cited answers with source links; permission and freshness tests; golden sets per department; telemetry.

2. **"Design a customer support bot for an insurer."**
   *Outline:* a public-only index; intent routing; identity verification before personal data; scoped read-only tools; strict guardrails (no promises, no medical advice) measured per language; generous handoff with summaries; resolution measured by repeat contact; peak sizing for catastrophe events.

3. **"How would you build multi-tenant RAG?"**
   *Outline:* tenant from auth, enforced in the data layer; pre-filter or partitions (post-filter starved 91% of small-tenant queries in our test); tiered isolation; tenant-keyed caches; per-tenant budgets, evaluation, release control and deletion; CI isolation tests.

4. **"Design an assistant that writes research reports with citations."**
   *Outline:* a workflow (plan, search, read, write, verify); evidence-first writing; verbatim-quote verification; source allow-lists, with web content treated as untrusted; a gaps section; human sign-off; evaluation by coverage, citation precision and accuracy.

5. **"A user's permission was revoked an hour ago, and they still get answers from that document. What went wrong, and how do you fix it?"**
   *Outline:* the permission sync lagged, or a cache served old results; fix with event-driven ACL updates and a revocation SLA, group-keyed caches with invalidation, monitoring on sync lag, and a reconciliation job; add a regression test.

6. **"Your largest tenant's growth made small tenants' answers worse. Why?"**
   *Outline:* noisy neighbours in a shared approximate index (filtering after the index scan returns fewer matching results; pgvector: one tenant's vectors "can affect recall (and speed) for other tenants"); fix with partitions, iterative scans, or a dedicated index for the large tenant; measure per-tenant recall.

## Checklist

- [ ] I can identify which of the four patterns a question belongs to, and name its hardest part.
- [ ] My designs filter permissions and tenants inside retrieval, never after.
- [ ] Permission changes propagate within a defined SLA, and caches are keyed by tenant and groups.
- [ ] Customer-facing designs use public-only data, identity verification and handoff.
- [ ] Multi-tenant designs enforce the tenant in the data layer, with CI isolation tests.
- [ ] Report generators write from extracted evidence, verify citations and show gaps.

## Key takeaways

- **Four patterns cover most knowledge-assistant work:** enterprise, customer-facing, multi-tenant and research.
- **Permissions and tenancy must shape retrieval:** post-filtering a global top 10 left 91% of small-tenant queries empty, while pre-filtering gave 1.00 recall and zero leakage.
- **Enterprise assistants live or die on permission sync and freshness.**
- **Customer-facing bots need a public-only index, identity verification, strict guardrails and a good handoff.**
- **Multi-tenant RAG:** tenant from auth, enforced in the data layer, tiered isolation, per-tenant budgets, evals and deletion.
- **Research assistants:** a workflow spine, evidence-first writing, verified citations, a visible gaps list and human sign-off.

## Answers to "Pause and think"

This chapter's checks are the interviewer follow-ups in each case and the Interview corner. Pick one case and present it aloud in 40 minutes before reading the outlines.

## What's next

Chapter 36 applies the framework to agents and automation: claims triage, document processing pipelines, IT and operations agents, and computer-use automation for systems without APIs. These are the cases where autonomy, approvals and durable execution dominate the design.

## Sources

- [pgvector README](https://github.com/pgvector/pgvector): filtering applied after the index scan; the 10%-filter example with `hnsw.ef_search` 40; iterative index scans from 0.8.0; shared indexes affecting other tenants' recall; list partitioning or separate tables for isolation. Read this session.
- [Qdrant, "Configure Multitenancy"](https://qdrant.tech/documentation/guides/multiple-partitions/): a single collection with a tenant payload field; when to use multiple collections; the `is_tenant` index option. Read this session.
- [Weaviate, multi-tenancy operations](https://docs.weaviate.io/weaviate/manage-data/multi-tenancy): per-tenant shards and isolation. Read this session.
- [Anthropic, "Contextual Retrieval" (19 Sep 2024)](https://www.anthropic.com/news/contextual-retrieval): reported reductions in retrieval failures (49%, and 67% with reranking), relevant to case 1's retrieval choices. Read this session.
- Earlier chapters' measurements cited here: Chapter 15 (filtered HNSW, 4 of 10 rows), Chapter 16 (structure-aware chunking, version filtering), Chapter 17 (hybrid + reranking, recall@1 0.54 → 0.88; the Hindi/Marathi fusion regression).
- **Measurement (this session, Apple M4):** a synthetic corpus of 876 documents, 20 fictional tenants (one at 55% of documents), 12 topics, multilingual-e5-large embeddings, exact cosine search; 204 small-tenant queries; recall@5, zero-result rate and leakage for no filter, post-filtering at global top 10/50/200/1,000, and pre-filtering.
