# Chapter 39: Scoping, Success Metrics and the Business Case

> **In one minute:** Discovery (Chapter 38) tells you *which* problem to solve. Scoping says exactly what you'll build, how everyone will know it worked, and why it's worth the money, *before* you build. This chapter covers the pieces. The **problem statement**. A **metric tree** linking business, product and model metrics, with precise definitions and baselines. **Product thinking**: the user, the job, the thinnest valuable slice, adoption and retention. The **business case**, expressed as ranges rather than single numbers. **Estimating effort** under uncertainty. **Acceptance and kill criteria**. **SOW and MSA basics**. The **risk register**, and how to manage scope creep. Two analyses show why precision matters. First, a simulated pilot: if 10 adjusters are split into two groups and each claim is treated as an independent data point, the analysis declares a "significant" improvement **69% of the time when the assistant does nothing**. Analysed correctly, per adjuster, the same pilot has only **28% power** to detect a real 30% improvement. Comparing the same adjusters before and after detects it reliably, but needs a control for seasonality and learning. Second, a business case with uncertainty: hours freed per year ranged from **3,400 (P10) to 7,600 (P90)**, and **minutes saved per claim** drove most of that uncertainty (rank correlation 0.78), ahead of adoption (0.55). So the pilot's first job is to measure minutes saved per claim precisely.

**You will be able to:**
- Write a problem statement and a one-page scope document that a sponsor signs.
- Build a metric tree (business → product → model), with precise definitions, baselines and guardrails.
- Apply product thinking: users, jobs, the thinnest valuable slice, and adoption and retention metrics.
- Design a pilot measurement that can actually detect the effect you promised, and avoid the clustering trap.
- Build a business case with ranges and sensitivity, estimate effort honestly, and handle SOWs, risks and scope creep.

**Key terms:**
- **Problem statement:** who has the problem, in what situation, what it costs today (with evidence), and what success would change.
- **Metric tree:** a hierarchy linking a business outcome to the product behaviours and model qualities that drive it.
- **North-star / primary metric:** the one outcome the work is judged on, with **guardrail metrics** that must not get worse.
- **Baseline:** the measured value of a metric before the change, with how it was measured.
- **Statistical power:** the probability that a study detects an effect of a given size if it's real.
- **Clustering:** observations grouped by a unit (an adjuster, a branch) that makes them correlated; ignoring it overstates certainty.
- **Value case / business case:** the expected benefits and costs, with ranges, assumptions and sensitivity.
- **SOW (statement of work):** "a narrative description of a project's work requirement," defining "project-specific activities, deliverables and timelines."
- **MSA (master service agreement):** a contract in which "the parties agree to most of the terms that will govern future transactions."
- **Acceptance / kill criteria:** conditions to proceed, and conditions to stop or re-scope.
- **Scope creep:** unagreed growth in what's being built.

## Mind map

```mermaid
mindmap
  root((Scoping and the business case))
    Problem
      User and situation
      Cost today with evidence
      What success changes
    Metrics
      Business
      Product
      Model
      Guardrails
      Precise definitions
      Baselines
    Product thinking
      Jobs and users
      Thin valuable slice
      Adoption and retention
      Roadmap
    Measurement
      Pilot design
      Power
      Clustering trap
      Controls
    Value case
      Ranges not points
      Sensitivity
      Costs incl. people
    Commercial
      SOW and MSA
      Pricing drivers
      Acceptance and kill criteria
    Control
      Risk register
      Change requests
      Scope creep
```

## Why this matters for an FDE

Scoping is where an engagement's success is decided, and it's decided by things that look like paperwork. A vague metric ("faster triage") lets every stakeholder declare victory or failure as they please. A target without a baseline can't be checked. A pilot too small to detect the promised effect produces an argument instead of a result. A business case with one number invites one question, "what if you're wrong?", that it can't answer. An unbounded scope means the team is always behind.

The FDE often writes the scope, because they understand both the system and the customer's problem. Do it well and every later conversation (G2, G3, the CFO's question in Chapter 31, the renewal) refers back to a page everyone already agreed.

> **Common misconception:** "We'll know it worked when users say they like it." → Liking isn't impact (Chapter 02's "pilot without a baseline" anti-pattern). And even measured impact can mislead: in our simulation, a pilot analysed claim-by-claim declared success 69% of the time with **no real effect**, because adjusters differ in speed and that wasn't accounted for. Define the metric, the baseline and the analysis *before* the pilot.

## 1. The problem statement

**Template:** *[Users] in [situation] struggle to [job] because [cause]. Today this costs [measured baseline, with source]. If solved, [business outcome] would improve, measured by [metric].*

**Sahyadri, use case B (from Chapter 38's discovery):**
> Health-claim adjusters reviewing claims struggle to apply the right policy clauses quickly, because wordings are spread across three versions and many claims arrive incomplete. Today a review takes a median 34 minutes of adjuster time, 11 of them on policy lookup, and 109 of 200 claims wait a median 37 hours for missing documents (event log of 200 recent claims, Dec 2026; fictional). If solved, the claims backlog and turnaround would fall, measured by adjuster touch time per claim and cycle time to decision.

Note what it isn't: it doesn't say "use RAG" or "build an agent". Solutions belong in the scope, not the problem.

## 2. The metric tree: business, product and model

**Core idea:** each level answers a different question, and each needs a precise definition, a baseline, a target, and an owner.

```mermaid
flowchart TD
    B["BUSINESS: backlog and turnaround<br/>cycle time to decision (median, P90)<br/>adjuster touch time per claim"] --> P1["PRODUCT: adoption<br/>% of claims reviewed with the assistant"]
    B --> P2["PRODUCT: task success<br/>triage drafts accepted without major edit"]
    B --> P3["PRODUCT: retention<br/>weekly active adjusters, week 4 vs week 1"]
    P2 --> M1["MODEL: extraction field accuracy<br/>(Chapter 14, 18)"]
    P2 --> M2["MODEL: triage agreement with adjusters<br/>kappa per claim type (Chapter 27)"]
    P1 --> M3["MODEL/SYSTEM: p95 time to first token<br/>(Chapter 31)"]
    B -.-> G["GUARDRAILS: decision accuracy not worse;<br/>zero outcome promises; complaint rate not worse"]
```

**Precise definitions matter.** Chapter 38 showed that "triage time" could mean 34 minutes (touch) or 40 hours (cycle). Write each metric as a definition table:

| Metric | Definition | Source | Baseline | Target | Owner |
|---|---|---|---|---|---|
| Adjuster touch time | Median minutes from `review_start` to `review_end` per claim, pilot cohort | Claims event log | 34 min (Dec 2026, n = 200) | ≥ 30% lower | Rajesh |
| Cycle time | Median hours from `received` to `decision` | Claims event log | 40.6 h | ≥ 20% lower (missing-document checklist + form change) | Rajesh |
| Decision accuracy (guardrail) | Share of sampled decisions upheld on audit review | Monthly audit sample | Measure in week 3 | Not worse than baseline | Rajesh, Farah |
| Adoption | Share of cohort claims where the assistant was opened before the decision | Telemetry (Chapter 28) | 0 | ≥ 70% by week 4 | Anita/Sunil (champions) |
| Field accuracy | Share of extracted fields correct on the labelled set | Eval set (Chapter 27) | n/a | ≥ 90% (G2) | FDE team |

(All targets fictional, consistent with Chapter 02's gates.)

**Guardrail metrics** protect against "winning" the primary metric in harmful ways, such as faster reviews with more wrong decisions. Every primary metric gets at least one.

## 3. Product thinking: what an FDE scopes as a product

**Core idea:** even inside a services engagement, scope what you build as a *product*: a defined user, a job, a thin valuable slice, and adoption you can measure. That's what turns a delivered project into something people keep using, and what feeds your own company's product (Chapter 43).

**The product questions for each use case:**
- **Who exactly is the user, and what's their job in that moment?** "An adjuster mid-review, needing the applicable clause and the claim's gaps, without leaving the claims screen."
- **What's the thinnest slice that delivers value end to end?** For triage: one claim type (hospitalisation reimbursement), one region, extraction + policy checks + missing-document list + draft note, with approval. Not all claim types at once (Chapter 02's thin-slice principle).
- **Where does it live in the workflow?** Inside Teams or the claims screen (Chapter 09). A separate app adds friction, and adoption suffers.
- **What will make users come back?** Accuracy they trust, speed, and fewer clicks. Measure retention (weekly active users in week 4 vs week 1), not just first use.
- **What's explicitly *not* in this release?** A product scope is defined as much by its "out" list as its "in" list.

**Product metrics.** Google's HEART framework is a common structure for user-centred product metrics, along with "a process for mapping product goals to metrics" ([Rodden, Hutchinson and Fu, CHI 2010](https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/)). Its dimensions are usually listed as happiness, engagement, adoption, retention and task success ⚠ Verify against the paper's full text. For an AI assistant inside a workflow:

| Dimension | Example metric for Sahyadri triage |
|---|---|
| Adoption | Share of cohort claims where the assistant was used |
| Engagement | Assistant actions per claim (citations opened, drafts used) |
| Retention | Weekly active adjusters in week 4 / week 1 |
| Task success | Drafts accepted without major edits; time saved per claim |
| Happiness | Short in-tool survey; Sunil's verdict |

**A one-page product brief** (this is the scope doc's top half; full template in the build spec): problem statement, users and jobs, the thin slice (in and out), the metric tree with baselines and targets, key assumptions, risks and dependencies, and milestones and gates.

## 4. Designing the pilot measurement

**Core idea:** decide in advance how the pilot will be analysed, and check that it can detect the effect you promised. Otherwise the pilot can't settle the G3 decision.

**The simulation.** We modelled adjuster touch time as log-normal (median 34 minutes, as in Chapter 38's constructed log), with real differences in speed *between* adjusters (spread 0.35 on the log scale) and variation between claims for the same adjuster (0.45). We then simulated pilots 2,000 times each under three analysis designs. *(Assumptions are stated; the variance figures are illustrative. Use the customer's own baseline data to set them.)*

**Power to detect a true 30% reduction in touch time (α = 0.05):**

| Pilot | Two groups of adjusters, analysed per adjuster | Same adjusters, before vs after |
|---|---|---|
| 10 adjusters × 20 claims each | **0.28** | 1.00 |
| 10 adjusters × 60 claims each | 0.29 | 1.00 |
| 20 adjusters × 20 claims each | 0.56 | 1.00 |
| 6 adjusters × 40 claims each | 0.16 | 1.00 |

For a true **15%** reduction, the two-group design's power fell to 0.07–0.16, while before-vs-after stayed at 0.88–1.00.

**The trap:** with **no real effect** (10 adjusters × 60 claims, split into two groups), treating all 600 claims as independent observations declared a "significant" difference **69% of the time**. The correct per-adjuster analysis did so 5% of the time, as it should.

**What this means for pilot design:**
- **The unit is the adjuster, not the claim.** Adjusters differ in speed. Claims from the same adjuster aren't independent. Analyse at the adjuster level (or with a mixed model), or you'll "prove" effects that don't exist.
- **More claims per adjuster barely helps** (0.28 → 0.29). **More adjusters** helps (0.56 with 20). Ten adjusters split into two groups can't reliably detect even a 30% effect.
- **Comparing the same adjusters before and after** removes between-adjuster differences, so it has much more power. But it's exposed to **time effects**: seasonality, new claim mixes, learning, and the novelty of being observed. Protect it with a concurrent comparison: a **staggered rollout** (adjusters start on different weeks), or a small control group measured over the same period (difference-in-differences).
- **Write the analysis plan into the scope:** the unit, the primary metric, the comparison, the duration, and what result passes G3. Then nobody can redefine success after seeing the data.

Sahyadri's plan follows from this: 10 adjusters measured for two weeks before and four weeks after, with a staggered start (five begin in week 6 and five in week 7), plus five non-pilot adjusters' touch times as a time control. (Chapter 02's pilot has 25 agents for Q&A and 10 adjusters for triage.)

> **Pause and think (1):** Rajesh suggests a simpler pilot: "Give it to Sunil's team of five and compare them with Kavita's team of five." What's wrong with that design, and what would you propose instead?

## 5. The business case: ranges, not points

**Core idea:** present benefits and costs as ranges from stated assumptions, show which assumptions matter most, and let the customer's finance team supply their own cost figures.

**Sahyadri's value case for triage** (fictional inputs; a Monte Carlo with 100,000 draws):
- **Volume:** 3,500–4,500 health claims a month at full rollout (uniform).
- **Touch minutes saved per claim:** 4 / 10 / 15 (triangular: low / most likely / high), based on Chapter 38's finding that policy lookup is 11 of 34 minutes, plus extraction and drafting.
- **Adoption:** 50–90% of claims actually use the assistant (uniform).
- **Model API cost:** about $0.067 per triaged claim, plus policy Q&A at the 10× volume ($874 a month), using Chapter 31's prices as of Nov 2026.

| Output | P10 | P50 | P90 |
|---|---|---|---|
| Adjuster hours freed per year | 3,400 | 5,300 | 7,600 |
| Equivalent capacity (at an assumed 1,800 productive hours per person-year) | 1.9 | 2.9 | 4.2 |
| Model API cost per adjuster-hour freed | n/a | $2.40 | $3.67 (P90) |

**What matters most** (rank correlation with hours freed): **minutes saved per claim 0.78**, adoption 0.55, volume 0.23.

**Reading it honestly:**
- **Model costs are small next to the value of an adjuster-hour.** The case is decided by people, platform and change costs, and by how much time is really saved. So the business case must include build and run effort (people), the platform, training and change management, alongside model costs.
- **The pilot's first job is to measure minutes saved precisely,** because that assumption drives the most uncertainty. **Adoption** comes next, and it's a change-management problem (Chapter 40), not a model problem.
- **Don't convert hours to rupees for the customer.** Give hours and ranges. Sahyadri's finance team applies its own loaded cost per hour, and decides whether freed capacity means lower backlog, avoided hiring, or better service. That keeps the case credible and avoids inventing their numbers.
- **Name the non-AI value too:** Chapter 38's missing-document checklist and form change target the cycle time customers feel.

## 6. Estimating effort under uncertainty

**Core idea:** early estimates are uncertain. Say so with ranges, reduce the uncertainty with short spikes, and re-estimate at each gate.

**Practices:**
- **Estimate in ranges** (best / likely / worst) per work item, and say what would push an item to the worst case ("if claims-data access slips past week 3").
- **Spike the unknowns first:** a two-day test of OCR on real scans (Chapter 18) is worth more than a week of debate.
- **Separate the AI uncertainty from the engineering:** integration, identity and data access (Chapter 09) are often the long poles, not the model.
- **Re-estimate at gates (G1–G4)** with what you've learned, and share the change openly.
- **Include the non-build work:** evaluation sets with experts (Chapter 27), security and compliance reviews (Chapters 30 and 33), training and adoption (Chapter 40), handover (Chapter 40).

## 7. Acceptance criteria, kill criteria and the SOW

**Acceptance criteria** turn metrics into gate decisions. Chapter 02's gates are the Sahyadri example: G2 requires "correct clause cited in ≥ 85% of a 100-question eval set" and "field extraction ≥ 90% on 150 labelled documents", and G3 requires a touch-time reduction against the baseline, adoption, and compliance sign-off. **Kill or re-scope criteria** are agreed at the same time ("extraction below 75% after a one-week iteration → human-in-the-loop extraction design only"). Agreeing in advance what failure looks like is what makes stopping possible without blame.

**SOW and MSA basics** (know them; your company's commercial and legal teams own them):
- An **MSA** sets the general terms (liability, confidentiality, IP, data protection, payment terms) under which the parties "agree to most of the terms that will govern future transactions" ([Wikipedia, Master service agreement](https://en.wikipedia.org/wiki/Master_service_agreement)).
- A **SOW** under it describes a specific piece of work: "project-specific activities, deliverables and timelines," often covering purpose, scope, location, period of performance, deliverables schedule, applicable standards, **acceptance criteria**, special requirements, and contract type or payment schedule ([Wikipedia, Statement of work](https://en.wikipedia.org/wiki/Statement_of_work)). "In many cases the statement of work is a binding contract."
- **What the FDE contributes:** precise deliverables, measurable acceptance criteria, assumptions and dependencies (data access dates, customer staff time for labelling), and what's out of scope. Vague SOW language ("an AI assistant that improves productivity") is how disputes start.
- **AI-specific SOW points:** acceptance on an *eval set agreed in advance* (not on "accuracy" in general); customer responsibilities for experts' labelling time; data access dates; model and provider terms (Chapter 33); and how changes in model behaviour after a provider update are handled (Chapter 32).

**Pricing awareness (no figures).** You won't set prices, but you should know what drives deal size, so your scope doesn't quietly break the commercial model: the scope and duration of the work, team size and seniority, on-site requirements, usage-based platform or model costs (Chapter 31), support levels and SLAs, and the expansion potential after the first use case (Chapter 43). Flag scope changes that alter these drivers to your account executive (Priya, in Sahyadri's case) early.

## 8. The risk register and scope creep

**A risk register** (Appendix D template): risk, likelihood, impact, owner, mitigation, trigger, status. Sahyadri examples (fictional):

| Risk | L | I | Owner | Mitigation | Trigger |
|---|---|---|---|---|---|
| Claims-data access delayed | M | H | Farah | Request in week 1; Q&A-only fallback (G1 rule) | No access by week 3 |
| Scan quality defeats extraction | M | H | FDE | Week-2 OCR spike on 50 real scans; HITL design | Field accuracy < 75% |
| Low adoption by adjusters | M | H | Rajesh, Sunil | Champions, workflow fit, training (Chapter 40) | < 40% use in week 2 |
| Provider model change alters behaviour | L | M | FDE | Pinned versions, CI eval gate (Chapter 32) | Eval regression |
| Pilot too small to detect effect | M | M | FDE | Before/after with a staggered start; analysis plan in scope | Power < 0.8 in planning |

**Managing scope creep.** New requests are normal and often good. Handle them through a lightweight change process, not by quietly absorbing them:

```mermaid
flowchart LR
    REQ["New request<br/>(e.g. 'add motor claims')"] --> LOG["Log it: who, why, value"]
    LOG --> IMP["Impact: effort, risk, timeline,<br/>metrics, commercial drivers"]
    IMP --> DEC{"Decision by the sponsor"}
    DEC -- "swap" --> SW["Swap for something of equal size"]
    DEC -- "add" --> CR["Change request: new dates/cost (SOW)"]
    DEC -- "later" --> BL["Backlog for the next phase"]
```

The phrase that keeps relationships intact: "Yes, and here's what it would move." Make the trade-off visible, and let the sponsor choose.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Metric | **Precise definition (touch vs cycle) with source and baseline** | "Triage time" | Always | Never | Unwinnable or meaningless targets |
| Pilot analysis | **Adjuster as the unit, plan written in advance** | Per-claim statistics | Clustered work (people, branches) | Truly independent units | 69% false "success" with no effect |
| Pilot design | **Before/after with a staggered start or concurrent control** | Two small groups | Few users available | Many users (randomise groups) | 0.28 power for a real 30% effect |
| Business case | **Ranges + sensitivity, in hours; finance applies its own costs** | One ROI number in rupees | Always | Never | Lost credibility at the first "what if?" |
| Scope | **A thin slice with an explicit "out" list** | Everything at once | Almost always | A trivially small problem | Missed gates; diluted value |
| New requests | **Logged change process with trade-offs** | Quietly absorb | Always | Tiny clarifications | Slipped dates, eroded trust, commercial disputes |

## Sahyadri Mutual: agreeing the target with Rajesh

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 3, scoping. Rajesh opens with: "Promise me 50% faster triage." You put Chapter 38's event-log chart on the screen. Touch time is 34 minutes, and cycle time is 40 hours, mostly waiting for documents.

**What you agree, and why:**
- **Two metrics, not one.** *Touch time* (adjuster minutes per claim) with a target of **≥ 30% lower** for the pilot cohort, which is what the assistant controls. *Cycle time* with a target of **≥ 20% lower**, which needs the missing-document checklist *and* Rajesh's form change. Rajesh likes that the second one gives him a customer-facing number for the regulator.
- **A guardrail:** decision accuracy on the monthly audit sample must be **at least as good as the baseline** (Chapter 02's "at equal or better accuracy"). Farah adds zero outcome promises (Chapter 29).
- **The measurement plan:** 10 pilot adjusters, two weeks of baseline, a staggered start, five non-pilot adjusters as a time control, with the adjuster as the unit of analysis. You show the power table. Rajesh's alternative, "Sunil's team versus Kavita's team", had less than 30% power and would mostly measure team differences.
- **The value case** in hours, P10–P90, handed to Sahyadri's finance team to apply their own loaded costs. Rajesh asks for the sensitivity chart to be in his board pack, because it explains why the pilot focuses on measuring minutes saved.
- **Out of scope for this phase:** motor claims, cashless pre-authorisation, the voice line (Phase 2). Priya updates the SOW's acceptance criteria to reference the agreed eval sets and the G3 analysis plan.

Rajesh signs the one-page scope. Two weeks later, when the head of motor claims asks to "just add motor", the change log shows the trade-off, and Meera puts it in Phase 2.

## Build spec: A one-page scope document, with a measurement plan and value case

- **Goal:** produce a scope document for one use case that a sponsor could sign, backed by a pilot power analysis and a value case with ranges.
- **Deliverables:**
  1. The one-page scope (template below).
  2. A metric definition table with baselines (use your Chapter 38 event-log analysis, or a public process log).
  3. A pilot power simulation: your unit of analysis, between- and within-unit variance from baseline data, the designs compared, and the chosen plan.
  4. A Monte Carlo value case in natural units (hours, cases), with P10/P50/P90 and sensitivity.
  5. A risk register and a change-request log template.
- **Acceptance criteria:**
  - [ ] Every metric has a definition, source, baseline, target and owner
  - [ ] The pilot plan states the unit of analysis and has power ≥ 0.8 for the promised effect (or explains the gap)
  - [ ] The value case shows ranges and its top two sensitivities
  - [ ] An explicit "out of scope" list and kill criteria

**The one-page scope template:**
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

**Hand this to your coding agent:**
```text
Create scopekit/ (Python 3.12, numpy, scipy). power.py: given baseline per-unit data (CSV: unit_id, value), estimate
between-unit and within-unit variance on the log scale; simulate designs (two-group per-unit analysis, naive per-item
analysis, within-unit before/after, staggered rollout with a control) for target effects; print power and the false-positive
rate under no effect. valuecase.py: read inputs.yaml (name, distribution, params), run 100k Monte Carlo draws, print
P10/P50/P90 for outputs and rank-correlation sensitivity per input. templates/: scope_onepager.md, metric_definitions.csv,
risk_register.csv, change_log.csv.
```

## Mental game

Scoping conversations test your nerve. Sponsors want big promises, and agreeing feels good in the room. Hold the line on precision. "I'll commit to 30% less adjuster time, measured this way, and here's why I won't promise 50% on the total turnaround" is uncomfortable for five minutes, and makes you the most credible person in the room for the next five months. When the pilot result arrives, nobody can argue about what it means, and that's the point.

## Interview corner

1. **"How would you measure the success of this AI project?"**
   *Outline:* a metric tree (business outcome with a guardrail; product adoption, task success and retention; model quality); precise definitions with sources and baselines; targets agreed with the problem owner; a pilot measurement plan with the right unit of analysis and enough power; acceptance and kill criteria in the scope; reporting with ranges.

2. **"The sponsor wants a single ROI number. What do you give them?"**
   *Outline:* ranges (P10/P50/P90) from stated assumptions, in natural units (hours, cases), with sensitivity showing which assumptions matter; costs including people, platform and change; finance applies its own unit costs; the pilot is designed to measure the most sensitive assumption.

3. **"Your pilot showed a significant improvement. Do you believe it?"**
   *Outline:* check the unit of analysis (clustering by user or branch; our simulation's naive analysis showed 69% false positives with no effect); time effects (seasonality, novelty); whether the metric definition matched the scope; guardrails; and confidence intervals, not just p-values.

4. **"How do you handle scope creep?"**
   *Outline:* welcome requests, log them, assess the impact (effort, risk, timeline, metrics, commercial), and let the sponsor decide: swap, add via a change request, or defer; keep an explicit out-of-scope list.

5. **"What goes in an SOW for an AI project that wouldn't be in a normal one?"**
   *Outline:* acceptance on a pre-agreed eval set; customer responsibilities for expert labelling time and data access dates; model and provider terms and data handling; how provider model changes are handled; evaluation and monitoring deliverables; kill or re-scope criteria.

6. **"How do you estimate an AI project when so much is uncertain?"**
   *Outline:* ranges per item; spikes on the riskiest unknowns (scans, access, latency); separate integration from model uncertainty; include evals, reviews and adoption work; re-estimate at each gate and share the changes.

## Checklist

- [ ] My problem statement names users, situation, cause, a measured baseline and the outcome, without naming a solution.
- [ ] Every metric has a definition, source, baseline, target, owner, and at least one guardrail.
- [ ] I've scoped a thin valuable slice with an explicit "out" list, and product metrics for adoption and retention.
- [ ] My pilot plan names the unit of analysis, and has the power to detect the promised effect.
- [ ] My business case uses ranges, sensitivity and natural units, and the customer applies its own costs.
- [ ] I estimate in ranges, spike the unknowns, and re-estimate at gates.
- [ ] Acceptance criteria, kill criteria, a risk register and a change process are in the scope and SOW.

## Key takeaways

- **Scope before you build:** problem, metrics, baselines, measurement plan, value case, acceptance criteria.
- **Metric trees connect business, product and model,** with precise definitions (touch vs cycle time) and guardrails.
- **Think like a product owner:** users, jobs, a thin slice, adoption and retention, an "out" list.
- **Analyse pilots at the right unit:** per-claim analysis "found" effects 69% of the time with none present, and 10 adjusters in two groups had 0.28 power for a real 30% effect. Before/after with staggered starts and a control works far better.
- **Value cases are ranges with sensitivity:** 3,400–7,600 hours freed (P10–P90), driven mostly by minutes saved per claim.
- **Know the SOW and MSA basics,** what drives deal size, and how to turn scope creep into explicit trade-offs.

## Answers to "Pause and think"

**(1) "Sunil's team vs Kavita's team".** Two teams of five differ in experience, claim mix and habits, and that difference would be mixed up with the assistant's effect. Our simulation shows that two groups of adjusters, even ten in total, have under 30% power to detect a real 30% improvement when analysed correctly, and analysing claim-by-claim would produce false "wins" most of the time. Propose instead: measure the same adjusters before and after, start them in staggered weeks, keep a small group of non-pilot adjusters as a time control, and analyse per adjuster.

## What's next

Chapter 40 is the delivery playbook from POC to production: POC vs pilot vs production goals, thin-slice delivery, sprint rhythm with a customer, demo craft, pilot design in practice, production readiness reviews, change management and training, adoption metrics, and handover.

## Sources

- [Rodden, Hutchinson and Fu, "Measuring the User Experience on a Large Scale: User-Centered Metrics for Web Applications" (CHI 2010)](https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/): the HEART framework and a goals-to-metrics process. Read this session (abstract only; dimension names ⚠ Verify against the full text).
- [Kohavi, Tang and Xu, *Trustworthy Online Controlled Experiments* (Cambridge University Press, 2020)](https://experimentguide.com/): experimentation practice, including the overall evaluation criterion. Read this session (book site only).
- [Wikipedia, "Statement of work"](https://en.wikipedia.org/wiki/Statement_of_work): definition and typical contents. Read this session.
- [Wikipedia, "Master service agreement"](https://en.wikipedia.org/wiki/Master_service_agreement): definition, and the MSA–SOW relationship. Read this session (the page is flagged as needing citations).
- Chapter 02 (gates G1–G4, pilot cohort, kill criteria), Chapter 31 (unit costs as of Nov 2026), Chapter 38 (event-log baseline, constructed).
- **Analyses (this session):** (1) pilot power simulation: log-normal touch time (median 34 min; between-adjuster σ = 0.35, within-adjuster σ = 0.45 on the log scale, both assumed), 2,000 simulated pilots per cell, t-tests at the adjuster level (two-group and before/after) and the naive per-claim test under no effect (3,000 simulations); (2) a Monte Carlo value case: 100,000 draws over volume U(3,500, 4,500)/month, minutes saved Tri(4, 10, 15), adoption U(0.5, 0.9), model costs from Chapter 31, and an assumed 1,800 productive hours per person-year; Spearman-style rank correlations for sensitivity. All inputs fictional.
