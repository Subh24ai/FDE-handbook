# Appendix D: Templates

> The working templates from the book in one place. D1–D12 are extracted verbatim from the chapters by `build/make_appendices.py` (so they stay in sync; some are filled with fictional Sahyadri examples, so replace the content and keep the structure). D13–D21 are compact templates for documents the chapters describe in prose. Copy them into your own repo or wiki and adapt.

## D1. Discovery interview question bank (Chapter 38)

| Theme | Questions |
|---|---|
| Goals | What are you measured on? What would make this quarter a success? |
| Recent work | Walk me through the last [claim / call / case]. What did you open first? Where did you get stuck? |
| Time | How long did each part take? What took longest? What did you wait for? |
| Errors | When did something last go wrong? What did it cost? How was it caught? |
| Workarounds | What do you do that isn't in the official process? Any personal spreadsheets or notes? |
| Data | Where does the information you need live? Who owns it? Can you show me? |
| Change | What has been tried before? Why didn't it stick? |
| Risk | What would worry you about automating part of this? What must never go wrong? |
| Value | If this took half the time, what would you do with the time? What would it be worth? |

## D2. Use-case inventory and scoring (example) (Chapter 38)

| Use case | Value | Feasibility | Data | Risk |
|---|---|---|---|---|
| A. Agent-assist policy Q&A | 4 | 5 | 4 | 2 |
| B. Claims intake and triage | 5 | 3 | 3 | 3 |
| C. Voice claim-status line | 4 | 2 | 3 | 4 |
| D. Public customer chatbot | 3 | 3 | 4 | 5 |
| E. Fraud pattern detection | 5 | 2 | 2 | 4 |
| F. Underwriting summaries | 3 | 3 | 2 | 3 |
| G. Service email auto-reply | 3 | 4 | 3 | 4 |
| H. Renewal reminders | 2 | 4 | 4 | 2 |

## D3. One-page scope document (Chapter 39)

```text
SCOPE: <use case>   Version / date / sponsor / problem owner
1 Problem statement (users, situation, cause, baseline cost with source, outcome)
2 Users & job; thin slice: IN / OUT
3 Metric tree: business (primary + guardrails) | product (adoption, task success, retention) | model
  Table: metric | definition | source | baseline | target | owner
4 Measurement plan: unit of analysis | design (before/after + control, staggered) | duration | power | pass rule
5 Value case: inputs with ranges | P10/P50/P90 | top sensitivities | costs incl. people/platform/change
6 Deliverables & acceptance criteria (G2/G3) | kill / re-scope criteria
7 Assumptions & dependencies (data access dates, expert time, approvals)
8 Risks (top 5) | change process | sign-off
```

## D4. Metric definition table (example) (Chapter 39)

| Metric | Definition | Source | Baseline | Target | Owner |
|---|---|---|---|---|---|
| Adjuster touch time | Median minutes from `review_start` to `review_end` per claim, pilot cohort | Claims event log | 34 min (Dec 2026, n = 200) | ≥ 30% lower | Rajesh |
| Cycle time | Median hours from `received` to `decision` | Claims event log | 40.6 h | ≥ 20% lower (missing-document checklist + form change) | Rajesh |
| Decision accuracy (guardrail) | Share of sampled decisions upheld on audit review | Monthly audit sample | Measure in week 3 | Not worse than baseline | Rajesh, Farah |
| Adoption | Share of cohort claims where the assistant was opened before the decision | Telemetry (Chapter 28) | 0 | ≥ 70% by week 4 | Anita/Sunil (champions) |
| Field accuracy | Share of extracted fields correct on the labelled set | Eval set (Chapter 27) | n/a | ≥ 90% (G2) | FDE team |

## D5. Risk register (example) (Chapter 39)

| Risk | L | I | Owner | Mitigation | Trigger |
|---|---|---|---|---|---|
| Claims-data access delayed | M | H | Farah | Request in week 1; Q&A-only fallback (G1 rule) | No access by week 3 |
| Scan quality defeats extraction | M | H | FDE | Week-2 OCR spike on 50 real scans; HITL design | Field accuracy < 75% |
| Low adoption by adjusters | M | H | Rajesh, Sunil | Champions, workflow fit, training (Chapter 40) | < 40% use in week 2 |
| Provider model change alters behaviour | L | M | FDE | Pinned versions, CI eval gate (Chapter 32) | Eval regression |
| Pilot too small to detect effect | M | M | FDE | Before/after with a staggered start; analysis plan in scope | Power < 0.8 in planning |

## D6. AI system design one-pager (Chapter 34)

```text
DESIGN: <name>                      Author / date / version
1 Problem (one sentence) | Scope in / out | Decision owner
2 Users & moments of use | Success metrics: business / quality (per segment) / operational
3 Constraints: residency, compliance, integration, scale, latency, budget, timeline, team
4 Data: sources, formats, languages, freshness, access rules, PII, labels available?
5 Architecture: diagram (≤12 boxes) | rung chosen and why not the rung below | trade-offs
6 Deep dive: riskiest component | design | failure modes | expected numbers
7 Evaluation: golden set (size, labellers, segments) | graders | thresholds | online signals
8 Safety / security / privacy: rules→guardrails | threat model | data flow & retention
9 Estimates: avg/peak rps | concurrency | tokens/min | cost/task & /month | latency budget
10 Rollout: gates | pilot cohort | CI gate | canary | rollback | training
11 Iteration: feedback loop | refresh cadence | first 2 weeks & riskiest assumptions
```

## D7. Weekly status update (Chapter 42)

```text
SAHYADRI AI — WEEKLY STATUS — Week 7 (Fri 19 Feb 2027)          Overall: 🟢 On track / 🟡 At risk / 🔴 Off track
HEADLINE: one sentence — the most important thing this week (good or bad).
DECISIONS / ASKS: who, what, by when.        (first, because it's what readers must act on)
PROGRESS vs plan: 3-5 bullets, each tied to a gate or metric.
METRICS: table — metric | baseline | this week | target (with n and CI where relevant).
RISKS: top 3 — risk | change since last week | mitigation | owner.
NEXT WEEK: 3 bullets.
```

## D8. Production readiness review checklist (Chapter 40)

| Area | Ready when… |
|---|---|
| Evaluation | Golden sets per segment pass thresholds; a CI eval gate is active; judge calibration recorded (Chapters 27 and 32) |
| Observability | Traces, dashboards, alerts on symptoms, feedback capture, drift checks (Chapter 28) |
| Safety | Guardrails with measured catch and false-positive rates per language; compliance sign-off (Chapter 29) |
| Security | Threat model, red-team suite, pen-test findings closed or accepted (Chapter 30) |
| Privacy | Data-flow diagram, retention, tested deletion, provider terms (Chapter 33) |
| Cost and capacity | Unit costs, a 10× projection, quotas sized for peak, budgets (Chapter 31) |
| Reliability | Timeouts, retries, fallback, breaker, degraded modes tested, SLOs (Chapter 32) |
| Change | Release manifest, canary and rollback rehearsed (Chapter 32) |
| Operations | Runbooks per alert, on-call ownership, an escalation path to your company (§6) |
| Support | User support channel, FAQ, known issues, a triage process for feedback (Chapter 28) |
| Adoption | Training done, champions in place, adoption metrics live (§5) |

## D9. Field note (Chapter 43)

| Field | Example (customer A = Sahyadri) |
|---|---|
| Date, customer (anonymised ID), segment | 2027-02-03, A, insurer (mid-size) |
| Problem, in the user's words | "Adjusters must only see policy docs their SharePoint groups allow." |
| What we did (workaround) | Hand-built ACL sync into chunk metadata; pre-filtering in retrieval |
| Cost of the workaround | ~6 engineer-days; one incident (group overage, Chapter 09) |
| Frequency and impact | Every query; a leak risk if wrong |
| Product area | Retrieval / connectors |
| Evidence links | Design doc, incident note, eval results (internal) |

## D10. Case-study README (Chapter 47)

```text
# <project>: <one-line value for a specific user>
Result (measured): <metric> from X to Y (95% CI …, n = …) on <eval set, who wrote it>.
Known limits: <segment> scored LOWER (… vs …, n = …). <what wasn't measured>.
Key decision: <choice> because <evidence>.
Context (not a result): <the problem, with its source>.
---
Demo: <90-second video link>   Design doc: <link>   Eval report: <link>
## How it works (diagram)   ## Run it (3 commands)   ## Evaluate it   ## What I'd do next
```

## D11. STAR+ story structure (Chapter 50)

| Part | What to say | Time | Common mistake |
|---|---|---|---|
| **Situation** | Context in two sentences: who, where, stakes | ~15 s | Long background |
| **Task** | Your responsibility, or the problem you owned | ~10 s | Describing the team's task, not yours |
| **Action** | What *you* did, step by step, with your reasoning | ~60 s | "We" throughout; no decisions shown |
| **Result** | What changed, with numbers and honesty (including partial success) | ~20 s | No result; inflated result |
| **Lesson** | What you learned, and what you do differently now | ~15 s | Generic ("communication is important") |

## D12. Offer comparison factors (Chapter 51)

| Factor | Questions to answer | Where the answer comes from |
|---|---|---|
| **Base and bonus** | How much? How is the bonus decided? How often has it paid out? | Offer letter; ask the recruiter |
| **Equity** | RSUs or options? How many? Vesting schedule and cliff? Strike price? Last valuation? Liquidity history? | Offer letter and grant documents; ask directly (§2) |
| **Level and title** | Which level? What does the next level require? Who calibrated it? | Ask for the level framework |
| **Customer load** | How many customers at once? How long are engagements? | Ask the hiring manager (Chapter 50 §5) |
| **Travel and location** | Percentage? Where? Hybrid rules? Visa or relocation support? | Posting plus a direct question (Chapter 46) |
| **Ownership** | Production systems, or POCs? On-call? | Ask, and check with a current FDE |
| **Learning** | Who would you learn from? Is there an FDE community, field-to-product loops, a training budget? | Conversations with the team |
| **Manager** | How do they support FDEs when engagements go badly? | Ask; and ask current team members |
| **Benefits** | Health, leave, parental leave, remote allowances, travel policies | HR documents |

## D13. Decision memo (Chapter 42)

```text
DECISION NEEDED: <one sentence>        Owner: <who decides>   By: <date>
CONTEXT: 3-5 sentences: what's happening, why now, what's at stake.
OPTIONS:
  1. <option> -> consequences (cost, risk, time, who is affected)
  2. <option> -> consequences
  3. <option> -> consequences
RECOMMENDATION: <option> because <evidence>. What would change my mind: <signal>.
NEXT STEPS if approved: <who does what by when>
```

## D14. Blameless postmortem (Chapters 32, 42)

```text
INCIDENT: <title>   Date/time (with time zone)   Severity   Author   Status
SUMMARY: what happened and the user impact, in 3 sentences.
TIMELINE: detection -> mitigation -> resolution (timestamps).
IMPACT: users/requests affected, duration, data or decision impact.
CONTRIBUTING CAUSES: technical, process, communication (no individual blamed).
WHAT WENT WELL: detection, fallbacks, communication.
ACTIONS: action | owner | due date | how we'll know it's done
NEW EVAL / RED-TEAM CASES ADDED: <ids>
```

## D15. Handover pack contents (Chapter 40)

```text
1 Architecture and decisions: diagrams, design doc, decision log with reasons
2 Runbooks: one per alert and routine task (model errors, quality drop, cache regression, guardrail spike, spend alert,
  re-index, add documents, rotate keys)
3 Evaluation assets: golden sets, graders, judge calibration, CI gate, how to add production cases
4 Operations: dashboards, SLOs, on-call, escalation to vendor support, provider contacts
5 Compliance: system card, data-flow diagram, retention schedule, deletion test reports
6 Knowledge transfer log: release run by customer engineers, incident drill, eval case added
7 Impact report: results with baselines and uncertainty, adoption, costs, lessons, next phase
```

## D16. Demo script (Chapter 40)

```text
0:00 The user's task, with a real (or realistic) case        "Here's claim X from last Tuesday"
0:30 The happy path, showing evidence (citations, numbers)
1:30 A designed failure (low confidence -> human; refusal)  "This is the path we designed"
2:15 One metric with n and CI, and the main limit
2:45 The decision you need                                   "Approval to start the pilot on Monday"
If it breaks live: say what happened, show the trace or fallback, move on.
```

## D17. Evaluation plan (Chapter 27)

```text
CRITERIA: what "good" means, per criterion (from error analysis with the expert)
GOLDEN SET: size, sources, segments (language/product/type), refusal cases, labellers, guideline version,
            agreement (kappa), dev/test split, version
GRADERS: programmatic checks | LLM judges (criterion, calibration: agreement, kappa, confusion matrix, bias tests)
REPORTING: per segment with n and 95% CI; paired comparisons for changes
GATES: thresholds per segment; human review for close calls; CI integration
ONLINE: sampled judging, feedback, refresh cadence (failure-to-eval loop)
```

## D18. Access tracker columns (Chapter 41)

```text
item | purpose | owner | form/ticket id | prerequisites | can start in pre-sales? | filed | expected | status |
blocker | fallback | expiry date
```

## D19. Feature request with evidence (Chapter 43)

```text
PROBLEM (user's view) | EVIDENCE: customers (anonymised), notes, workaround cost (engineer-days), incidents |
IMPACT IF SOLVED | CURRENT WORKAROUNDS | PROPOSED CAPABILITY (not implementation) + extension points |
SUCCESS MEASURE | NOT NEEDED (scope limits) | CUSTOMER PERMISSION / no customer data
```

## D20. Weekly review (Chapter 44)

```text
WINS (with evidence) | MISSES (with lessons) | ENERGY CHECK: exhaustion? cynicism? reduced efficacy? (WHO dimensions as prompts)
LEARNING LOG entries this week | TOP 3 PRIORITIES next week | BOUNDARY CHECK | ONE IMPROVEMENT
```

## D21. 30-60-90 plan (Chapter 51)

```text
DAYS 1-30 LEARN: product deep-dive, team playbook, shadow an engagement, meet people, set up personal OS, one early win
DAYS 31-60 CONTRIBUTE: own a defined piece (eval set / integration / discovery), first status updates + design doc, first field note
DAYS 61-90 OWN: a workstream end to end, a measured customer-recognised result, a playbook contribution, 90-day review
Success measures agreed with manager in week 1: <list>
```
