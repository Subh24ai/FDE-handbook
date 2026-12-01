# Chapter 41: Working Inside the Customer

> **In one minute:** An FDE does their best work inside someone else's organisation: their network, their laptops, their security queues, their politics and their pace. This chapter covers how to be effective there: getting data and system access, working through IT and security queues, coping with locked-down laptops, VPNs and virtual desktops, on-site conduct, earning the trust of the customer's engineers, working alongside system integrators, handling politics, balancing travel with remote work, and keeping confidences. Access is usually the critical path, so we modelled it. With nine typical access items and their dependencies (fictional lead times), **discovering each blocker as you hit it** gave a median of **48 working days** before a POC could start. **Filing every request on day one** cut that to **27**, and **starting five requests during pre-sales** cut it to **17**. Even then, the claims-data extract arrived by the end of week 3 only **32%** of the time. That's why Sahyadri's plan put a data-access rule in G1 and started with the use case whose data was ready on day one.

**You will be able to:**
- Build an access-request plan in pre-sales and week one, with owners, dependencies and fallbacks.
- Work productively while access is pending, and inside locked-down environments (VDI, jump hosts, no local data).
- Earn the trust of the customer's engineers and IT teams, and work well with system integrators.
- Navigate politics and conflicting priorities without back-channels or burned bridges.
- Manage travel, remote work and confidentiality professionally.

**Key terms:**
- **Access-request plan:** every system, dataset and permission you need, with the owner, the form or ticket, the lead time, dependencies and a fallback.
- **Guest account (B2B):** an identity in the customer's directory for an outside user who signs in "with their own work, school, or social identities" (Microsoft Entra).
- **Access package:** "a bundle of all the resources with the access an identity needs," often time-limited (Microsoft Entra entitlement management).
- **VDI (virtual desktop infrastructure):** a desktop hosted in the customer's environment that you reach remotely. Data stays on their side.
- **Jump host / bastion:** a controlled machine you connect through to reach internal systems (Chapter 08).
- **Vendor risk assessment:** the customer's security questionnaire about *your* company, often a prerequisite for data access.
- **System integrator (SI):** a firm the customer hires to build or run systems, often your collaborator, sometimes your competitor.
- **Escalation path:** an agreed, polite sequence for unblocking issues: owner → manager → sponsor.
- **Critical path:** the chain of dependent tasks that determines the earliest finish date.

## Mind map

```mermaid
mindmap
  root((Working inside the customer))
    Access
      Plan in pre sales
      File on day one
      Owners and dependencies
      Fallbacks
      Least privilege
    While waiting
      Discovery and shadowing
      Synthetic data
      Eval sets with experts
      Mocks and contracts
    Environments
      VDI and jump hosts
      No data on laptops
      Their tools and rules
    People
      Customer engineers
      IT and security queues
      System integrators
      Champions
    Politics
      Sponsor vs IT
      Competing priorities
      No back channels
      Escalation path
    Professional
      On site etiquette
      Travel and remote
      Confidentiality
      Representing your company
```

## Why this matters for an FDE

The hardest week of most engagements is the first one, and the obstacle isn't technical. You arrive excited to build, and you can't log in. Your laptop isn't allowed on their network, the VPN request needs a manager's approval, the data needs a compliance sign-off, which needs a vendor security assessment, which nobody has started. FDEs who treat this as someone else's problem lose weeks. FDEs who plan it, chase it politely and use the waiting time well arrive at week 3 with access *and* a head start.

The people side matters as much. The customer's engineers will maintain what you build, and they may see you as a threat or a shortcut. IT and security teams are overloaded and have seen vendors cut corners. System integrators may hold the contract for the systems you need. How you behave in your first weeks decides whether these people help you or quietly don't.

> **Common misconception:** "Access delays are the customer's problem. We'll start when they're ready." → In our model, waiting for blockers to appear before acting nearly doubled the time to start (48 vs 27 working days). Access is part of the FDE's job: map it, request it, chase it, and design the plan around it.

## 1. Access: plan it before you arrive

**Core idea:** list every access item in pre-sales, map the dependencies, file what can be filed before kickoff, and file the rest on day one.

**The typical access chain** (Sahyadri's; lead times are fictional ranges, in working days):

```mermaid
flowchart LR
    VR["Vendor risk assessment<br/>(5-15)"] --> DA["Claims-data approval<br/>Farah + data owner (5-20)"]
    EG["Entra guest account<br/>(2-8)"] --> SP["SharePoint read<br/>(3-10)"]
    EG --> LZ["Azure landing zone<br/>(5-15)"]
    EG --> VPN["VPN + MFA<br/>(3-10)"]
    VDI["VDI / laptop<br/>(2-7)"] --> VPN
    LZ --> ME["Model endpoint<br/>(3-12)"]
    DA --> CE["Claims extract<br/>delivered (3-10)"]
    LZ --> CE
```

**What we measured** (a Monte Carlo over these ranges, 20,000 runs; triangular lead times; the outcome is the day all four POC prerequisites are ready: claims extract, model endpoint, SharePoint and VPN):

| Strategy | Median working days to POC-ready | P90 |
|---|---|---|
| Discover each blocker when you hit it (plus 2 days to find the owner and form) | **48** | 53 |
| File every request as soon as its prerequisites are met, starting on day one | **27** | 32 |
| Same, plus the vendor security questionnaire completed during pre-sales | 22 | 25 |
| **Five requests started 10 days before kickoff** (vendor risk, guest account, landing zone, data approval, VDI) | **17** | 22 |

With the head start, the SharePoint documents for policy Q&A were ready at kickoff (P90: day 3), but the claims extract arrived by the end of week 3 (day 15) in only **32%** of runs. The claims extract was the last item in 90% of runs.

**What this teaches:**
- **The critical path runs through approvals, not technology:** vendor risk → data approval → extract. Start those in pre-sales, when the contract is signed.
- **Parallel filing halves the wait.** Discovering blockers one at a time is the most expensive habit in forward-deployed work.
- **Order the work by data readiness.** Sahyadri's plan started with policy Q&A (data ready on day one), and made a rule for the riskiest dependency: G1's "No claims-data access by week 3 → do policy Q&A only" (Chapter 02). The model says that rule was likely to be needed. Plan B wasn't pessimism.

**Access-request craft:**
- **One tracker, shared with the sponsor:** item, purpose, owner, ticket ID, date filed, expected date, status, blocker, fallback.
- **Ask for least privilege, time-limited:** read-only, the specific datasets, an expiry date. Entra access packages bundle "all the resources with the access an identity needs," and "the access is time-limited to expire if not renewed" ([Microsoft Learn](https://learn.microsoft.com/en-us/entra/id-governance/entitlement-management-overview)). Asking for less, and for expiry, makes approvals faster and builds trust.
- **Write requests that are easy to approve:** what, why (the business purpose and the use case), the data categories, where it will be processed (Chapter 33's data-flow diagram), who approves, and when it expires.
- **Find the human behind the queue.** A five-minute call with the person who processes tickets often saves a week. Ask what makes a request easy for them.
- **Use the customer's identity system.** Guest accounts let external users "sign in to your apps and services with their own work, school, or social identities" ([Microsoft Entra B2B](https://learn.microsoft.com/en-us/entra/external-id/what-is-b2b)), with the customer's MFA and conditional-access policies applied.

## 2. Being productive while you wait

**Core idea:** access delays are the best time to do the work that doesn't need access, and most discovery and evaluation work doesn't.

**A week-one plan that doesn't depend on access:**
- **Discovery** (Chapter 38): interviews, shadowing (you watch *their* screens; no access needed), process mapping.
- **Domain learning** (Chapter 03): the glossary, policy wordings from public brochures, how claims flow.
- **Evaluation design with experts** (Chapter 27): draft golden questions and labelling guidelines with Sunil, from his memory and printed examples.
- **Synthetic data and mocks:** build the pipeline against realistic fake data shaped like the real schema (from documentation or a data dictionary), and against mock APIs that follow the integration contract (Chapter 06). When real access arrives, you swap the source, not the design.
- **Architecture and security artefacts:** the data-flow diagram and threat model (Chapters 30 and 33) that the approvals need anyway. Producing them yourself speeds up your own approvals.
- **Environment preparation:** infrastructure-as-code ready to apply in their landing zone (Chapter 08); dependency lists for their package mirror.

**What not to do while waiting:** copy customer data to your laptop "temporarily", use personal accounts or tools the customer hasn't approved (including AI coding tools with their code, Chapter 10), or quietly route around security. Each one risks the engagement and your company's reputation.

## 3. Working in locked-down environments

**Core idea:** expect to work inside the customer's environment, on their terms: virtual desktops, jump hosts, restricted internet, approved tools only. Make your workflow fit it.

- **Virtual desktops:** "a desktop and app virtualization service" ([Azure Virtual Desktop](https://learn.microsoft.com/en-us/azure/virtual-desktop/overview)) is a common way customers let vendors work without data leaving their environment. Expect latency, limited copy-paste, and restricted installs.
- **Jump hosts and command-line fluency:** debug through SSH and logs, not graphical tools (Chapter 08).
- **No data on your laptop:** analysis happens in their environment (Chapter 07's landing zone). Your laptop holds code and synthetic data only.
- **Package mirrors and proxies:** pre-agree the dependency list. Pinned, minimal dependencies (Chapter 05) make approvals easier and supply-chain reviews faster (Chapter 30).
- **Their source control and CI** where possible, so the system lives where it will be maintained (Chapter 40's handover by doing).
- **AI coding tools:** use them only if the customer's policy allows it, with approved data terms (Chapters 10 and 33). Ask in week one, in writing.

## 4. People: customer engineers, IT, security and system integrators

**Customer engineers.** They'll own the system after you leave (Chapter 40). They may worry you're there to replace them, or that you'll leave them unmaintainable code. Earn their trust by:
- **Learning their codebase and standards first,** and following them.
- **Pairing,** and letting them drive.
- **Giving credit publicly:** "Deepak's adapter made this possible" in the steering committee.
- **Never bypassing their review or change process,** even when it's slow.
- **Solving one of *their* annoyances early** (a flaky deploy script, a missing test). Small favours compound.

**IT and security teams** see many vendors, and remember the ones who cut corners. Arrive with your data-flow diagram, threat model and least-privilege requests. Accept their constraints as design inputs, and treat findings as free bug reports (Chapter 30). Vikram's team becomes an ally when you make their job easier.

**System integrators.** Many enterprises use SIs to build or run systems, including the ones you need to integrate with. Clarify the roles in the RACI (Chapter 02): who owns the integration code, the environments, the support. Share interface contracts early. Agree how changes to systems they run are requested. Treat them as collaborators in front of the customer, even when commercial interests compete. Disagreements go to the sponsor through the agreed path, not to the customer's staff in hallway conversations.

## 5. Politics and conflicting priorities

**Core idea:** organisations are coalitions with different goals. Your job is to understand them, stay neutral and transparent, and route conflicts to the people who own them.

**Common situations:**
- **The sponsor wants speed, and IT wants control.** Translate between them: show IT the controls (Chapters 29–33), and show the sponsor the critical path and what would speed it up.
- **Two departments both want the FDE's time.** Point back to the agreed scope (Chapter 39), and use the change process to let the sponsor choose.
- **A stakeholder resists quietly** (missed meetings, slow approvals). Ask privately what worries them. Often it's a real concern (job impact, risk ownership) that the design can address.
- **Someone asks you to take sides** or to share what another department said. Don't. Confidentiality inside the customer matters as much as outside it.

**An escalation path that preserves relationships:**

```mermaid
flowchart TD
    B["Blocked"] --> O["1. Owner directly: clarify, offer help<br/>(1-2 days)"]
    O -- "still blocked" --> M["2. Owner's manager, with the owner informed<br/>(state impact and what's needed)"]
    M -- "still blocked" --> S["3. Sponsor at the weekly sync/steering committee<br/>(in the status update's 'asks')"]
    S -- "decision" --> R["Resolved, or plan adjusted<br/>(fallback, re-scope)"]
```

The rules: escalate *issues*, not people. Tell the person before you escalate. Bring the impact and a specific ask. Use the status update's "asks" section (Chapter 42) so escalation is routine, not dramatic.

## 6. On-site conduct, travel and confidentiality

**On-site etiquette:** keep the customer's hours and dress norms; respect meeting rooms and quiet areas; ask before photographing whiteboards; never leave your screen unlocked; don't talk about other customers by name; and show up for the informal moments (lunch, tea breaks), where much of the real discovery happens.

**Travel and remote balance.** FDE roles often require significant travel. Chapter 01 cites OpenAI postings stating "Travel up to 50% is required" (as of Nov 2026), and practitioners describing "a couple of days" a week at the customer. Use on-site time for what needs presence: discovery, shadowing, workshops, pilot floor-walking (Chapter 40), relationship building. Use remote time for focused building. Agree the pattern with the sponsor, and keep it predictable.

**Confidentiality:**
- **Customer data and information** stay in the customer's environment and contracts (Chapter 33). Nothing on personal devices or unapproved tools.
- **No customer names, screenshots or details** in public talks, posts, portfolios or interviews without written permission. Use fictional examples, as this book does with Sahyadri (Chapter 47 covers building a portfolio safely).
- **Between customers:** what you learn at one customer isn't shared with another. Share *patterns*, not data (Chapter 43).
- **Inside the customer:** keep departments' confidences (§5).

**Representing your company.** On-site, you are your company, and you also become partly part of the customer's team. Hold both: advocate for the customer's success, and bring field learnings back to your product team honestly (Chapter 43), without overpromising features on your company's behalf.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Access timing | **Plan in pre-sales; file in parallel on day one** | Request as needs appear | Always | Never | 48 vs 17–27 working days to start |
| Work order | **Start with the use case whose data is ready** | Start with the most valuable use case regardless | Data access is uncertain | All access is already in place | Idle weeks waiting on the critical path |
| Requests | **Least privilege, time-limited, with a data-flow diagram** | Broad access "to be safe" | Always | Never | Slow approvals; security distrust |
| While waiting | **Discovery, eval design, synthetic data, mocks** | Copy data locally, use unapproved tools | Always | Never | Breaches; lost trust; engagement risk |
| Customer engineers | **Pair, follow their standards, credit them** | Build fast in your own style | Always | Never | An unmaintainable system nobody defends |
| Conflicts | **Transparent escalation path** | Back-channels | Always | Never | Burned relationships; political exposure |

## Sahyadri Mutual: week one with no access

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Monday 4 January 2027, the Baner office. Your Anvaya laptop isn't allowed on Sahyadri's network, the VPN request needs Deepak's manager's approval, and the claims-data request is waiting on Farah, who is waiting on Anvaya's vendor security questionnaire.

**What had already been started in pre-sales** (because Priya and you filed it at contract signing): the guest accounts, the vendor questionnaire (Anvaya's security team turned it around in four days), the landing-zone request, and the claims-data approval request with a draft data-flow diagram attached.

**What you do in week one without access:**
- **Monday:** kickoff, then the access tracker reviewed with Meera. She asks Vikram to prioritise the landing zone. A five-minute call with the service-desk lead reveals the VDI form needs a cost centre; Meera's office supplies it the same day.
- **Tuesday–Wednesday:** shadowing six adjusters (Chapter 38). You watch their screens, which needs no access. You draft 60 golden questions with Sunil from printed wordings.
- **Thursday:** the working session with Deepak: you learn the claims portal's data dictionary, and build the extraction pipeline against synthetic bills shaped like real ones. You also fix his flaky nightly export script, which takes 20 minutes and earns more goodwill than any slide.
- **Friday:** the status update: access tracker (3 of 9 items done), discovery progress, and one ask: "Farah's sign-off on the claims extract by next Friday, or we invoke the G1 fallback and start with policy Q&A."

**Outcome:** VDI and SharePoint by day 3, the landing zone in week 2, the claims-data approval confirmed in week 2 (G1's condition), and the extract delivered in week 3, just in time. The policy Q&A POC starts on SharePoint documents first, as planned. Deepak tells Rajesh, unprompted, that "the Anvaya people follow our process." It's the most useful sentence anyone says about you that month.

## Build spec: An access-request plan and a week-one checklist

- **Goal:** produce the plan and checklist you'll use at the start of every engagement, and model your own critical path.
- **Deliverables:**
  1. An access tracker template (item, purpose, owner, form/ticket, prerequisites, filed date, expected date, status, fallback, expiry).
  2. A dependency map (Mermaid) for a real or realistic engagement.
  3. A critical-path simulation: lead-time ranges per item, comparing "discover as you go", "day-one parallel" and "pre-sales head start"; report P50/P90 and the most frequent last item.
  4. A week-one checklist: access tasks, discovery tasks, evaluation design, synthetic data and mocks, relationship tasks (who to meet), the confidentiality and tool-policy confirmation.
  5. An escalation-path agreement to confirm with the sponsor in week one.
- **Acceptance criteria:**
  - [ ] Every access item has an owner, prerequisites and a fallback
  - [ ] The simulation identifies the critical path and what pre-sales should start
  - [ ] The week-one plan keeps the team productive with zero access
  - [ ] Tool and data policies are confirmed in writing

**Hand this to your coding agent:**
```text
Create access-kit/ (Python 3.12, numpy). items.yaml: {name, owner, lead_days: [low, mode, high], prereqs: [...],
can_start_presales: bool, fallback}. simulate.py: Monte Carlo (20k runs, triangular lead times) for strategies discover
(sequential, +2 days per item to find owner/form), day1 (parallel as soon as prereqs are met), presales (eligible items
start N days before kickoff); report P50/P90 days until GOAL items are ready, criticality (share of runs each GOAL item
is last), and P(each item by day D). dag.py: emit a Mermaid flowchart of the dependencies with lead-time ranges.
templates/: access_tracker.csv, week_one_checklist.md, escalation_path.md.
```

## Mental game

Week one inside a customer tests your patience and your ego. You'll feel unproductive, and you'll be tempted to blame the customer or to cut a corner. Do neither. The waiting is part of the job, and how you behave during it is how they decide whether to trust you. Be the vendor who arrives prepared, asks for less than they could, follows the process, fixes a small thing for someone, and keeps the sponsor informed without drama. That reputation travels faster than any demo.

## Interview corner

1. **"The customer is blocking data access. What do you do?"**
   *Outline:* understand why (risk, process, ownership, missing paperwork); make the request easy to approve (purpose, least privilege, time limit, data-flow diagram, processing location); find the human owner; offer alternatives (masked extract, in-tenant processing, synthetic data for development); keep productive (discovery, eval design, mocks); escalate transparently via the agreed path with impact and a specific ask; invoke the pre-agreed fallback (re-scope to the use case whose data is available).

2. **"Your first week on-site: what do you do?"**
   *Outline:* the access tracker reviewed with the sponsor; the escalation path agreed; stakeholder meetings; shadowing; domain learning; eval design with experts; synthetic-data pipeline and mocks; confirm the tool and data policies in writing; a small useful fix for the customer's team; a Friday status with asks.

3. **"How do you build trust with the customer's engineers?"**
   *Outline:* learn and follow their standards; pair and let them drive; credit them publicly; never bypass their processes; fix something that annoys them; design for their ownership from week one (Chapter 40).

4. **"You need a system that a system integrator controls, and they're slow to help. What do you do?"**
   *Outline:* clarify roles in the RACI; share interface contracts; ask what they need; agree a change-request route; escalate via the sponsor if blocked; stay collaborative in front of the customer.

5. **"Two department heads both want your time. How do you handle it?"**
   *Outline:* refer to the agreed scope and the problem owner; make the trade-off visible via the change process; let the sponsor decide; stay neutral; don't negotiate priorities privately.

6. **"What wouldn't you do, even to save time?"**
   *Outline:* copy customer data to my laptop; use unapproved tools (including AI coding tools) with their code or data; bypass security or change processes; share one department's or one customer's information with another.

## Checklist

- [ ] I build the access plan in pre-sales and file everything possible on day one, in parallel.
- [ ] My requests are least-privilege, time-limited, and come with a data-flow diagram.
- [ ] I order work by data readiness, and keep a fallback for the riskiest dependency.
- [ ] My week one is productive with zero access: discovery, eval design, synthetic data, mocks.
- [ ] I follow the customer's tools, standards and processes, and confirm the tool policies in writing.
- [ ] I earn trust with customer engineers, IT, security and SIs, and escalate transparently.
- [ ] I protect confidentiality inside the customer, between customers, and in public.

## Key takeaways

- **Access is usually the critical path,** and it runs through approvals: vendor risk → data approval → extract.
- **Plan in pre-sales and file in parallel:** 48 → 27 → 17 working days in our model.
- **Even with a head start,** the riskiest data arrived by week 3 only 32% of the time. Order the work by data readiness, and keep a fallback.
- **Use waiting time well:** discovery, eval design, synthetic data, mocks, and security artefacts.
- **Work inside their environment and rules:** VDI, jump hosts, no local data, approved tools only.
- **Trust comes from following their process,** pairing, crediting, and small helpful fixes.
- **Handle politics with transparency** and an agreed escalation path. Keep every confidence.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Try question 1 aloud with Sahyadri's dependency map from §1 before reading the outline.

## What's next

Chapter 42 covers communication and stakeholder management: writing the weekly status update, presenting to steering committees, managing expectations and bad news, tailoring messages to executives, engineers and compliance officers, and keeping alignment as the engagement evolves.

## Sources

- [Microsoft Learn, "Microsoft Entra B2B collaboration overview"](https://learn.microsoft.com/en-us/entra/external-id/what-is-b2b): guest users signing in with their own identities. Read this session.
- [Microsoft Learn, "What is entitlement management?"](https://learn.microsoft.com/en-us/entra/id-governance/entitlement-management-overview): access packages, and time-limited access that expires if not renewed. Read this session.
- [Microsoft Learn, "What is Azure Virtual Desktop?"](https://learn.microsoft.com/en-us/azure/virtual-desktop/overview): desktop and app virtualization on Azure; reverse connections without inbound ports. Read this session.
- Chapter 01 for travel requirements in FDE postings (OpenAI, as of Nov 2026; Bloomberry) and practitioners' descriptions of on-site time (*The Pragmatic Engineer*); Chapter 02 for the G1 gate and fallback rule; Chapters 07, 08, 10, 30 and 33 for environments, tools and data rules.
- **Analysis (this session):** a Monte Carlo access model with 9 items, dependencies and triangular lead-time ranges (fictional, listed in §1), 20,000 runs per strategy: discover-as-you-go (sequential, +2 days to find each owner), day-one parallel, the vendor questionnaire pre-completed, and a 10-day pre-sales head start for 5 items; reporting P50/P90 days until four POC prerequisites are ready, the last-item frequency, and the probability that the claims extract is ready by day 15.
