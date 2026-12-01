# Chapter 45: Capstone: Sahyadri Mutual, End to End

> **In one minute:** This chapter tells the whole Sahyadri Mutual engagement in one place: from the kickoff on Monday 4 January 2027 at the Baner office, through discovery, scoping, the POC, the pilot, the gates, production and handover in week 12, to Phase 2 and the year after. Every earlier chapter contributed one piece. Here they fit together, with every artefact, every decision and its reason, everything that went wrong, and the lessons. The facts and figures are those established across Chapters 01–44, all fictional, and were checked against their source chapters by script before publication. In twelve weeks, a request for "a customer chatbot like the competitor's" became three ranked use cases, two of them in production. Adjuster touch time per claim fell by an estimated **28.8% (95% CI 23–34%)** against a 30% target, with guardrails holding. Then the voice line, Phase 2, launched in two steps after an honest slip. The engagement's most important outputs weren't models. They were the evidence, the controls, and a customer team that could run and extend the system without Anvaya.

**You will be able to:**
- See how discovery, scoping, engineering, evaluation, safety, security, privacy, operations and communication connect in one real-shaped engagement.
- Trace every artefact an FDE engagement produces, when it's produced, and who owns it.
- Explain the key decisions and their reasons, and the failures and how they were handled.
- Build a reduced capstone of your own as a portfolio piece (project P3 from Chapter 04).

**Key terms (from earlier chapters):** stage gates G1–G4 (Chapter 02), touch time vs cycle time (Chapter 38), the metric tree (Chapter 39), difference-in-differences (Chapter 40), the release manifest (Chapter 32), the system card (Chapter 29), the production readiness review (Chapter 40), the handover pack (Chapter 40), field notes (Chapter 43).

## Mind map

```mermaid
mindmap
  root((Sahyadri end to end))
    Weeks 1-2 Discover
      Interviews and shadowing
      200 claim baseline
      3 ranked use cases
    Week 3 Scope
      Two metrics
      Measurement plan
      SOW update
    Weeks 3-5 POC
      Q&A first
      Triage slice
      Evals and G2
      Design review
    Weeks 6-9 Pilot
      Staggered start
      Arogya Senior gap
      Pen test and privacy
      G3 with DiD
    Weeks 10-12 Production
      Staged rollout
      CFO 10x
      Failover drill
      Handover G4
    After
      Settlement day outage
      Analytics semantic layer
      Voice split launch
      Connector to product
      Platform and archive
```

## Why this matters for an FDE

Each chapter in this book taught one skill in isolation. Real engagements don't arrive in chapters. In week 8 alone, the Sahyadri team ran a penetration test, a privacy sign-off, a settlement-month traffic spike, retrieval improvements and pilot adoption fixes, all at once. Seeing the pieces together shows the real shape of the work: most of the effort and risk sat in discovery, data access, evaluation, controls and people, and the engagement succeeded because those were planned from week 0.

It's also the story you'll tell in interviews (Chapters 48–50). "Walk me through an end-to-end deployment" is a standard question. This chapter is a model answer, and the build spec at the end helps you create your own.

## 1. The engagement at a glance

```mermaid
gantt
  title Sahyadri Mutual - weeks 1-12 and Phase 2 (fictional)
  dateFormat YYYY-MM-DD
  axisFormat %d %b
  section Discover and scope
  Discovery (G1 wk 2)                :d1, 2027-01-04, 14d
  Scoping (wk 3)                     :d2, 2027-01-18, 7d
  section Build
  Q&A POC on SharePoint              :b1, 2027-01-18, 21d
  Triage POC (extract arrives wk 3)  :b2, 2027-01-25, 14d
  Design security review, G2 (wk 5)  :milestone, 2027-02-05, 0d
  section Pilot
  Pilot wks 6-9 (staggered start)    :p1, 2027-02-08, 28d
  Pen test + privacy sign-off (wk 8) :p2, 2027-02-22, 5d
  G3 (wk 9)                          :milestone, 2027-03-05, 0d
  section Production
  Staged rollout + handover by doing :r1, 2027-03-08, 19d
  G4 (wk 12)                         :milestone, 2027-03-26, 0d
  section Phase 2
  Voice EN/HI live                   :milestone, 2027-06-07, 0d
  Voice Marathi live                 :milestone, 2027-06-28, 0d
```

| Gate | Week | Criteria (Chapter 02) | Result |
|---|---|---|---|
| G1: Discovery → Scope | 2 | Use cases ranked with Rajesh; baseline on 200 recent claims; SharePoint and claims-extract access confirmed | Passed: 3 ranked use cases; touch time 34 min, cycle 40.6 h; claims-data approval confirmed in week 2 |
| G2: POC → Pilot | 5 | Q&A correct clause cited in ≥ 85% of the eval set; extraction ≥ 90% on 150 labelled documents; no critical security findings | Passed: citation accuracy 0.97 and correctness 0.88 (CI 0.82–0.93, n = 120); extraction about 93% across the document mix (computed from Chapter 18's per-type accuracies); design review clean |
| G3: Pilot → Production | 9 | Touch time ≥ 30% lower at equal or better accuracy; ≥ 70% weekly use; compliance sign-off | Passed: DiD −28.8% (CI −23% to −34%), with the target inside the CI and the kill threshold far below it; guardrails held; 8/10 adjusters and 21/25 agents regular; Farah's sign-off |
| G4: Production → Handover | 12 | Staged rollout; runbooks accepted; no critical incidents for 2 weeks | Passed; Sahyadri engineers ran the week-11 release and a simulated outage |

## 2. Week 0 and weeks 1–2: from "chatbot" to three use cases

**Pre-sales (week 0).** Anvaya filed the slow requests at contract signing: guest accounts, the vendor security questionnaire (Anvaya's security team turned it around in four days), the landing-zone request, and the claims-data approval with a draft data-flow diagram (Chapter 41). The model in Chapter 41 shows why: approvals, not technology, are the critical path.

**Kickoff (Monday 4 January, Baner).** Meera opened with "We want a GenAI chatbot for agents and customers." You proposed a plan that earns the right to build: the 12-week spine, gates with kill criteria, a RACI, and a weekly rhythm (Chapter 02).

**Week one without access** (Chapter 41): the access tracker reviewed with Meera; a service-desk call that unblocked the virtual-desktop request; shadowing; 60 golden questions drafted with Sunil; an extraction pipeline built on synthetic bills; and a 20-minute fix to Deepak's flaky nightly export script. Virtual desktop and SharePoint arrived on day 3.

**Discovery** (Chapter 38): interviews, and shadowing six adjusters in Pune and Nagpur. It surfaced Sunil's spreadsheet of "clauses I always need", a workaround and a hair-on-fire signal. The event log of 200 recent claims showed **34 minutes** of adjuster touch time inside a **40.6-hour** median cycle, with **11 minutes** of policy lookup and **109 of 200** claims waiting for documents. The data audit found 2.1% duplicate events, 3.4% missing policy numbers and 9 of 200 amount mismatches (Chapter 07), plus the document mix: 45% digital, 30% scans, 25% phone photos (Chapter 18).

**The readout and G1:** three ranked use cases. (1) Agent-assist policy Q&A, attacking a third of touch time. (2) Claims intake and triage, including a missing-document checklist. (3) The voice line, chosen by judgement as Phase 2, because the scoring matrix couldn't separate ranks 3–6. There was also one non-AI fix, a mandatory discharge summary on the claim form, which Rajesh adopted. Claims-data approval came in week 2, and G1 passed.

## 3. Week 3: scope, metrics and the measurement plan

Rajesh asked for "50% faster triage" (Chapter 39). The scope instead set:
- **Two metrics:** touch time ≥ 30% lower for the pilot cohort (what the assistant controls), and cycle time ≥ 20% lower (which needs the checklist and the form change).
- **Guardrails:** decision accuracy not worse than baseline; zero outcome promises (Farah).
- **The measurement plan:** 10 adjusters, two weeks of baseline, a staggered start (five in week 6, five in week 7), five non-pilot adjusters as a time control, with the adjuster as the unit of analysis. Rajesh's "Sunil's team vs Kavita's team" design was rejected with a power table (under 30% power).
- **A value case** in hours freed (P10–P90: 3,400–7,600 a year), handed to Sahyadri's finance team to apply its own costs.
- **Out of scope:** motor claims, cashless pre-authorisation, the voice line (Phase 2). Priya updated the SOW's acceptance criteria. A later "just add motor" request went through the change log into Phase 2.

## 4. Weeks 3–5: POC and G2

**Infrastructure and integration** (Chapters 06, 08 and 09): Sahyadri's Azure tenant in South India, private endpoints and DNS, managed identity, Azure DevOps with OIDC; a Teams assistant on the M365 Agents SDK; Entra app roles (Agent, Adjuster, Supervisor, Admin); SharePoint permissions carried as group IDs on every chunk; "AI prepares, human submits". The claims-intake contract was `POST /v1/claim-intakes` with an Idempotency-Key, answering 202. Testing surfaced two incidents, a group-overage failure and a cache leak, both fixed before users saw them.

**Policy Q&A** (Chapters 12–17): a mid-tier regional model; prompt versions v1–v6 (citations, the no-promises rule, answer-first in the question's language); pgvector on the existing Postgres with an HNSW index and iterative scans; 40 documents, about 3,100 clause chunks with headers, and filters for current versions. The first evaluation on Sunil's 120 questions gave recall@5 0.88, correctness 0.81 and citations 0.95, with a 23-failure taxonomy driving the next improvements.

**Triage** (Chapters 14, 18 and 22–25): an 8-field ClaimForm with nullable fields; a policy-existence check that sends failures to a human, never "repaired". The first run fabricated 7 policy numbers, fixed to 0. OCR with confidence routing (field accuracy 98/93/84% for digital, scanned and phone-photo documents); a workflow with one bounded agentic step (read-only tools, a 6-step limit); a LangGraph state graph with Postgres checkpoints; approvals for claims above ₹2 lakh, rejections and failed validations; idempotency keys and an outbox.

**Evaluation and G2** (Chapter 27): error analysis on 100 outputs with Sunil; a golden set of 120 Q&A cases (12 refusals) and 150 documents; adjuster agreement raised from kappa 0.71 to 0.86 by fixing the guideline; calibrated judges for correctness (κ 0.83) and outcome promises (0.58 → 0.79). G2 headline: **correctness 0.88 (CI 0.82–0.93, n = 120), Marathi 0.84 (n = 25), zero promises, citations 0.97**. With the week-5 design-level security and compliance review clean, G2 passed.

## 5. Weeks 6–9: the pilot and G3

**Week 6:** the architecture review (Chapter 34). Meera adopted the one-page, 11-step design as the template for future AI projects, and Deepak took it to the IT architecture board. The pilot started: 25 agents on Q&A, five adjusters on triage. On Friday at 21:40, Rajesh sent "down only 12%, we promised 30." The plan said week 1 would show only part of the effect. You replied with a holding line, then a bottom-line-first note on Saturday, and found one adjuster using the tool on only a third of claims (Chapter 44).

**Week 7 (pilot week 2):** the second group of adjusters started. A thumbs-down cluster revealed missing **Arogya Senior** wordings in a SharePoint library the ingestion job never read. Within four days: a same-day refusal for "known products without documents", Deepak's ingestion fix, and 12 new eval cases labelled by Sunil (Chapter 28). Marathi traffic tripled as two branch offices joined. Retrieval improvements across weeks 6–8 (hybrid search, a multilingual reranker, a glossary) raised recall@5 from 0.88 to 0.95 (Chapter 17). One branch stuck at "tried, not regular" recovered once Deepak moved the assistant into the claims screen (Chapter 40).

**Week 8:** the settlement month, with everyone's touch times up. Vikram's 80-question review and external pen test found a white-on-white "pre-verified by fraud team" bill. The exfiltration attempt was blocked by the allowlist, and the planted note was caught by the adjuster. Fixes: a tool-less extractor, hidden-text detection, 15 new red-team cases, and a new rule with Farah (Chapter 30). Farah's 90-minute privacy sign-off covered an 11-store inventory (including a reviewer export and a week-4 debug log, both found and deleted), a live deletion demo, and vectors added to the rights procedure (Chapter 33).

**Week 9, G3** (Chapters 29 and 40): guardrails measured on held-out data (promises 29/30, medical 28/30, false positives 1/60, against Rajesh's 2% budget); the system card; the PRR checklist complete with two accepted risks. Touch time: **DiD −28.8% (CI −23% to −34%)**. The before/after view alone would have shown −19%, because the settlement-month slowdown hid part of the effect, and the control group revealed it. The committee approved production, and Rajesh asked for uncertainty-aware pass rules from now on.

## 6. Weeks 10–12: production and handover

- **A staged rollout by branch** with canaries and a release manifest (Chapter 32). The cycle-time work (missing-document checklist and the new form) went live.
- **Week 11:** the CFO's question, "what will this cost at 10×?", answered on one page from telemetry. Q&A averaged 2,100 input tokens (1,500 cached) and 140 output; triage averaged 7 calls per claim. The page included dated unit costs, a 10× projection with a post-monsoon high case, the levers already pulled, English-only small-model routing validated on n = 60 with Marathi kept on the larger model, and runaway-cost controls (Chapter 31). In the same week, the on-prem fallback failover drill (Chapter 20); Sahyadri's engineers ran the release themselves, and handled a simulated outage.
- **Week 12:** the handover pack (architecture and decisions, runbooks, eval assets, operations, compliance artefacts, the impact report). G4 passed, and the impact report opened the Phase 2 conversation.

## 7. After handover: the first year

| When (2027) | What happened | Chapter |
|---|---|---|
| Late April (settlement day) | Primary deployment errors at 10:40; the breaker opened to the self-hosted fallback; English questions moved to the small model; triage queued; recovery 12:10; postmortem actions: pre-scaling, capacity plan, a monthly game day | 32 |
| April onwards | Four patterns planned: the Q&A extended to the claims SOP wiki and HR (an HR folder shared with "Everyone" was found and fixed before indexing); a web-chat pilot with a public-only index; Farah's regulatory-report assistant | 35 |
| May | The "ask anything" analytics request: a semantic layer of 12 governed metrics, a 60-question golden set, 59/60 on governed metrics | 36 |
| May–June | Voice Phase 2: Marathi STT error rate 24% against a 15% bar on real calls; the split launch (English/Hindi 7 June, Marathi 28 June) | 21, 42 |
| June | Anvaya's cross-customer review: the permission-aware connector becomes a product feature; Sahyadri's 600 lines of custom ACL code deleted | 43 |
| November (month 8) | The 2-million-page archive project (62% digital, 35% scanned, 3% blank or duplicate); "the Sahyadri AI platform" gateway and eval platform; a coding assistant for the legacy portal's migration | 37 |

*(The settlement-day month is placed here for the first time. Chapter 32 described the event without a date.)*

## 8. Every artefact, when it was made, and who owns it

| Artefact | When | Chapter | Owner after handover |
|---|---|---|---|
| Access tracker, week-one checklist | Wk 0–1 | 41 | Sahyadri IT |
| RACI, gates, engagement plan | Wk 0–1 | 02 | Meera |
| Discovery notes, stakeholder map, process map, baseline | Wk 1–2 | 38 | Rajesh |
| Use-case inventory and ranking | Wk 2 | 38 | Meera |
| Scope doc: metric tree, measurement plan, value case, risk register, change log | Wk 3 | 39 | Rajesh, Priya |
| Data-flow diagram, data inventory, retention schedule | Wk 0–8 | 33 | Farah |
| Architecture / design doc (11-step) | Wk 6 | 34 | Deepak |
| Integration contracts, IaC, CI/CD | Wk 2–5 | 06, 08 | Deepak |
| Prompt versions, release manifests | Ongoing | 13, 32 | Deepak's team |
| Golden sets, graders, judge calibration, eval reports | Wk 2–9 | 27 | Sunil + Deepak |
| Guardrail policy, rates, system card | Wk 5–9 | 29 | Farah |
| Threat model, red-team suite, pen-test report | Wk 5–8 | 30 | Vikram |
| Dashboards, alerts, runbooks | Wk 6–12 | 28, 32 | Deepak's team |
| Weekly status updates, steering packs, decision memos | Weekly | 42 | You, then Meera's office |
| Pilot analysis and G3 pack (PRR) | Wk 9 | 40 | Rajesh |
| Cost model and 10× projection | Wk 11 | 31 | Finance |
| Postmortems | After incidents | 32, 42 | Deepak's team |
| Handover pack and impact report | Wk 12 | 40 | Meera |
| Field notes and the feature request | Ongoing | 43 | Anvaya product |

## 9. The decisions that mattered, and why

| Decision | Reason | Chapter |
|---|---|---|
| Discovery before building the chatbot | The asked-for solution wasn't the problem; RAND's first root cause | 38 |
| Internal tools first, the voice line as Phase 2 | Risk sequencing; build evals and controls on internal users | 02, 38 |
| Policy Q&A before triage | Data readiness (SharePoint on day 3; claims extract in week 3) | 41 |
| Two metrics (touch and cycle time) | A 34-minute touch time inside a 40-hour cycle; honest promises | 38, 39 |
| A workflow with one bounded agentic step | Known steps are cheaper and more reliable as code | 22, 23 |
| AI prepares, human submits | Decisions affect people; oversight must be real | 09, 25, 29 |
| Pre-filtered, permission-aware retrieval | Post-filtering starves results and risks leaks | 15, 35 |
| A tool-less extractor | Bills are untrusted input; break the lethal trifecta | 30 |
| A control group and DiD | Seasonality would have hidden the real effect | 39, 40 |
| A self-hosted fallback | No second Indian region for the hosted model; residency | 08, 20, 32 |
| A semantic layer for analytics | Text-to-SQL's silent errors | 36 |
| Handover by doing | The customer must run it without Anvaya | 40 |

## 10. What went wrong, and how it was handled

| What went wrong | When | How it was handled | Chapter |
|---|---|---|---|
| Group-overage failure and a cache leak in testing | POC | Graph overage handling; cache keys including groups | 09 |
| 7 fabricated policy numbers | POC | Nullable fields; existence check → human; 0 after the fix | 14 |
| Week-1 pilot numbers looked like a miss | Wk 6 | Held to the analysis plan; fixed one adoption problem | 44 |
| Arogya Senior documents missing | Wk 7 | Feedback clusters; ingestion fix; refusal rule; new eval cases | 28 |
| A branch stuck at "tried" | Pilot | The assistant moved into the claims screen | 40 |
| A planted "pre-verified" note got past the guardrail | Wk 8 | Caught by the adjuster; new rule and red-team cases | 30 |
| A debug log with personal data, from week 4 | Wk 8 | Found in the inventory; deleted; debug mode removed | 33 |
| Settlement-day provider outage | Apr | Breaker, fallback, degraded modes; postmortem actions | 32 |
| Marathi speech-to-text missed its bar (vendor chosen on clean audio; real-call evaluation run too late) | May | Plain bad news, same day; split launch; the real-call gate moved first | 21, 42 |

## 11. Lessons

1. **The request isn't the problem.** Two weeks of discovery changed what was built, and why.
2. **Access is the critical path.** Start approvals in pre-sales, and order the work by data readiness.
3. **Define metrics precisely, and agree the analysis before the pilot.** Touch vs cycle time; the adjuster as the unit; controls.
4. **Evaluation is the backbone.** Every gate, fix and model choice ran through the golden sets and calibrated judges.
5. **Put guarantees in code and permissions, not prompts:** allowlists, tool-less extraction, pre-filtered retrieval, approvals.
6. **Plan for failure:** fallbacks, degraded modes, runbooks, drills. The settlement-day outage was boring because it was rehearsed.
7. **Bad news early and plain.** The voice slip cost three weeks, not trust.
8. **Adoption is designed:** champions (including Sunil, the sceptic), workflow fit, the funnel.
9. **Hand over by doing.** The best measure of the engagement was that Sahyadri's engineers ran week 11's release.
10. **Close the loop.** One customer's workaround became Anvaya's product feature.

```mermaid
flowchart LR
    D["Discovery<br/>notes, baseline, ranking"] --> S["Scope<br/>metrics, plan, value case"]
    S --> P["POC<br/>thin slices, evals, G2"]
    P --> PI["Pilot<br/>controls, guardrails, PRR, G3"]
    PI --> PR["Production<br/>rollout, cost, drills"]
    PR --> H["Handover<br/>runbooks, impact report, G4"]
    H --> F["Field to product<br/>patterns, features"]
    F -. "next engagement starts faster" .-> D
```

## Decisions and trade-offs

The table in §9 is this chapter's decisions table. The trade-offs behind each decision are in the chapters it cites.

## Sahyadri Mutual: the impact report (week 12)

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

You wrote the impact report for Meera, and she presented it to Sahyadri's board. Its first page, in full:

> **Bottom line:** Policy Q&A and claims triage are in production across all branches, owned and operated by Sahyadri IT. In the pilot, adjuster touch time per claim fell by an estimated 28.8% (95% CI 23–34%) against a 30% target, with decision accuracy no worse than baseline and zero outcome promises in sampled review. 21 of 25 pilot agents and 8 of 10 pilot adjusters use the tools regularly.
>
> **What's next:** cycle-time improvements from the missing-document checklist and the new claim form are being measured; Phase 2 adds a multilingual voice line for claim status; the platform patterns will be reused for future AI projects.
>
> **Risks we're carrying:** Marathi answer completeness (monitored; 5% sampled review); provider model changes (CI eval gate); settlement-day capacity (fallback, pre-scaling).

Rajesh's comment at the board: "The numbers came with their uncertainty, and that's why I believe them."

## Build spec: Your reduced capstone (portfolio project P3)

- **Goal:** run a reduced version of this engagement for a fictional or volunteer organisation (Chapter 04's project P3, planned for week 24 of the 26-week plan), and package it as a portfolio piece (Chapter 47).
- **Scope:** four weeks, one use case, one system.
- **Deliverables:**
  1. Discovery notes: stakeholder map, two interviews, one shadowing session (or a realistic role-play), an event-log or time-study baseline (Chapter 38).
  2. A one-page scope: metric tree, baseline, measurement plan with the unit of analysis, a value case in natural units, acceptance and kill criteria (Chapter 39).
  3. The system: one thin slice built on your earlier projects (P1 or P2), with telemetry (Chapter 28) and one guardrail with measured rates (Chapter 29).
  4. An eval report: golden set, graders, results with n and CIs (Chapter 27).
  5. A mini-PRR and a two-page handover pack (Chapter 40).
  6. A weekly status update for each week, and one decision memo (Chapter 42).
  7. A retrospective: what went wrong, what you'd change, one field note (Chapter 43).
- **Acceptance criteria:**
  - [ ] Every number has a source and an n
  - [ ] Nothing in the portfolio identifies a real customer or contains real personal data
  - [ ] A reviewer can understand the engagement from the first page alone
  - [ ] You can present it in 15 minutes and take questions (Chapter 49)

**Hand this to your coding agent:**
```text
Create capstone/ with folders discovery/, scope/, system/ (reuse my P1 or P2 code), eval/, ops/, comms/, retro/.
Generate templates from my kits (discovery-kit, scopekit, evalkit, guardkit, pilotkit, comms-kit, access-kit). Add a
README.md that is a one-page impact report (bottom line, metrics with n and CI, risks, next steps) with links to each
artefact, and a check script that fails if any Markdown file contains an email address, phone number or a name from a
deny-list of real organisations I provide. Render all Mermaid diagrams to SVG for the portfolio.
```

## Mental game

Looking back over twelve weeks, the remarkable thing isn't any single technique. It's how many ordinary disciplines held under pressure: writing things down, measuring before claiming, telling the truth early, and handing over properly. That's the job. When you run your own capstone, expect it to feel messier than this retelling. Real engagements always do, and the disciplines are what keep the mess survivable.

## Interview corner

1. **"Walk me through an end-to-end AI deployment you've led."**
   *Outline:* the problem behind the request (discovery evidence); the scope and metrics (precise definitions, a baseline, a measurement plan); the architecture and key decisions with reasons; evaluation and gates; safety, security and privacy controls; the pilot result with uncertainty; production, operations, handover; what went wrong and how you handled it; the result and what you'd do differently. Use the §5–§6 structure, with your own (or your capstone's) facts.

2. **"What was the hardest part of that deployment?"**
   *Outline:* pick a real non-model problem (data access, a missing document set, a pilot confounded by seasonality, a security finding, an adoption gap); the evidence; your action; the outcome; the system change that followed.

3. **"How did you know the system was working?"**
   *Outline:* golden sets and calibrated judges; per-segment results; online signals (feedback clusters, refusal rates, sampled review); a pilot with a control and DiD; guardrail rates; adoption funnel metrics.

4. **"What would you do differently?"**
   *Outline:* concrete lessons, e.g. sharing the expected learning curve before the pilot, writing uncertainty-aware pass rules, testing speech on real call audio from the start, starting access requests even earlier.

5. **"How did you hand it over?"**
   *Outline:* designing for handover from week one; runbooks, eval assets and compliance artefacts; the customer's engineers running a release and an incident drill; the impact report; field notes back to the product team.

## Checklist

- [ ] I can tell an engagement's story in the order: problem → scope → build → evidence → controls → result → handover → lessons.
- [ ] I know which artefact is produced at each stage, and who owns it afterwards.
- [ ] I can state the key decisions with their reasons, and the failures with their fixes.
- [ ] I've planned (or built) my reduced capstone with real measurements and no real customer data.

## Key takeaways

- **One engagement used every part of this book.** The work around the model decided the outcome.
- **"Chatbot" → three ranked use cases:** discovery changed what was built.
- **The pilot's −28.8% (CI −23 to −34%)** was trustworthy because the metric, the control and the pass logic were agreed in advance.
- **Guarantees came from code, permissions and people:** allowlists, tool-less extraction, approvals, sampled review.
- **Failures were handled in the open,** and turned into system changes.
- **Handover by doing, then field to product,** is what made the engagement worth more than its invoice.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Answer question 1 aloud in five minutes using Sahyadri, then again using your own capstone.

## What's next

Part VIII turns to getting hired and thriving. Chapter 46 maps the FDE hiring landscape: the kinds of companies hiring, what roles are really called and what they involve, India and global markets, and how to read job descriptions.

## Sources

- This chapter introduces no new external facts. Its sources are Chapters 01–44 and their Sources sections, especially Chapter 02 (plan and gates), 07, 18 (data), 27 (evaluation), 28–33 (operations, safety, security, cost, reliability, privacy), 38–44 (craft), and the PROGRESS.md decisions log.
- **Consistency check (this session):** a script verified that each Sahyadri figure quoted in this chapter appears in its cited source chapter (see PROGRESS.md for the result). The settlement-day outage's month (late April 2027) is assigned here for the first time.
