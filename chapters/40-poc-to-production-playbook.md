# Chapter 40: From POC to Production: The End-to-End Delivery Playbook

> **In one minute:** Most AI work dies between a promising proof of concept and real daily use. This "valley of death" is where Gartner's predicted abandonment of GenAI projects after proof of concept happens (Chapter 02). This chapter is the playbook for crossing it, end to end: the different goals of a **POC, a pilot and production**; **thin-slice delivery**; a **sprint rhythm** with the customer; **demo craft**; **pilot design and analysis** in practice; the **production readiness review**; **change management, training and adoption metrics**; and **handover and runbooks**. The analysis we ran shows why pilot design decides the outcome. In a simulated version of Sahyadri's pilot (true effect: 30% less adjuster touch time, with a settlement-month slowdown hitting everyone in weeks 8–9), a simple **before/after comparison read 19%**, a "miss". **Difference-in-differences against the control adjusters read 28.8% (95% CI 23–34%)**. Across 2,000 simulated pilots, the before/after estimate fell below the 30% target **every time**, while the controlled estimate was unbiased. But even it landed below 30% in **52%** of pilots, because the true effect sat exactly at the target. Two lessons for G3: keep a control group, and write a pass rule that accounts for uncertainty.

**You will be able to:**
- Distinguish POC, pilot and production by goal, audience, exit criteria and what "done" means.
- Deliver in thin vertical slices, run a weekly rhythm with the customer, and give demos that build trust (including when they fail).
- Run and analyse a pilot with a control, and decide the gate with a pass rule that handles uncertainty.
- Run a production readiness review covering reliability, security, compliance, operations and support.
- Drive adoption with change management and training, measure it, and hand over with runbooks.

**Key terms:**
- **POC (proof of concept):** a small build that answers "can this work on *their* data and systems?"
- **Pilot:** real users, real work, limited scope and time, answering "does it create value, safely, in their workflow?"
- **Production:** the supported, scaled, operated service that the customer depends on.
- **Valley of death:** the gap where POCs stall before production, usually for non-model reasons.
- **Thin (vertical) slice:** a narrow feature built end to end (data → model → UI → integration → evaluation), not one layer at a time.
- **Difference-in-differences (DiD):** comparing the change in the treated group with the change in a control group over the same period, to remove shared time effects.
- **Production readiness review (PRR):** a structured check that a service "meets accepted standards of production setup and operational readiness" (Google SRE).
- **Change management:** helping people move from the old way of working to the new one. ADKAR names five elements: awareness, desire, knowledge, ability, reinforcement.
- **Adoption funnel:** trained → tried → regular use → retained → relies on it.
- **Handover pack:** everything the customer's team needs to run, support and evolve the system without you.

## Mind map

```mermaid
mindmap
  root((POC to production))
    Stages
      POC can it work
      Pilot does it create value
      Production run it reliably
    Delivery
      Thin slices
      Weekly rhythm
      Demos
      Status updates
    Pilot
      Cohort and control
      Staggered start
      DiD analysis
      Pass rule with uncertainty
    Readiness
      PRR
      Security and compliance
      Runbooks and on call
      Support model
    Adoption
      Champions
      Training
      ADKAR
      Funnel metrics
      Workflow fit
    Handover
      Runbooks
      Ownership
      Knowledge transfer
      Next phase
    Valley of death
      No value proof
      No owner
      No ops plan
      No adoption
```

## Why this matters for an FDE

Building the POC is the easy part. It's what everyone expects an engineer to do. The FDE's distinctive value is getting from POC to production: proving value convincingly, passing the reviews, getting people to change how they work, and leaving behind a system someone else can run. Chapter 02 listed Gartner's reasons projects get abandoned after proof of concept: "poor data quality, inadequate risk controls, escalating costs or unclear business value". None is about model quality. Each one maps to a section of this playbook.

> **Common misconception:** "If the POC demo impresses the sponsor, production will follow." → A demo proves possibility, not value. Production needs evidence of value in real work (a pilot with a control), operational readiness (a PRR), compliance sign-off, and people who actually change how they work. Most stalled projects had a great demo.

## 1. POC, pilot and production are different projects

| | POC | Pilot | Production |
|---|---|---|---|
| **Question** | Can this work on their data and systems? | Does it create value, safely, in their real workflow? | Can it run reliably, at scale, owned by them? |
| **Users** | The FDE team, a few experts | A cohort of real users (25 agents, 10 adjusters at Sahyadri) | Everyone in scope |
| **Data** | Real, but a sample | Real, live | Real, live, all segments |
| **Quality bar** | Eval-set thresholds (G2) | Business metrics vs baseline, guardrails (G3) | SLOs, incident process, sustained adoption (G4) |
| **Engineering** | Thin slice; shortcuts allowed and *listed* | Hardened enough for daily use; telemetry; support | Full reliability, security, operations (Chapters 28–33) |
| **Typical length** | 2–3 weeks | 4–6 weeks | Ongoing (rollout over weeks) |
| **Exit** | G2: go to pilot, re-scope, or stop | G3: go to production, re-scope, or stop | G4: handover |

**Shortcuts list.** Every POC takes shortcuts (hard-coded config, no auth, a manual data load). Write them down as you take them. The list becomes the pilot-hardening backlog, and it prevents the classic surprise: "the demo worked, so why does production need three more months?"

## 2. Thin slices, rhythm and demos

**Thin vertical slices.** Build one narrow path end to end before widening: for triage, one claim type, from the uploaded bill to the adjuster's approved decision, with evaluation. An end-to-end slice surfaces integration, identity and data problems in week 3 rather than week 9 (Chapter 02's thin-slice principle). Then add claim types, languages and features one slice at a time, each with its own eval cases.

**The weekly rhythm with the customer** (Sahyadri's, from Chapter 02):
- **Monday 10:00 sync** with the problem owner and champions: last week's results, this week's slice, blockers.
- **Thursday working session** with IT: access, environments, integration.
- **Steering committee every other Friday:** gate progress, risks, decisions needed.
- **A one-page status update every Friday at 17:00:** done, next, metrics, risks, asks (Chapter 42 covers writing it).

**Demo craft:**
- **Show the user's real task with real data**, not a feature tour. "Here's claim SM-HC-0042 from last Tuesday" beats "here's our extraction engine."
- **Show the evidence, not just the output:** citations, the eval numbers, what it refuses and why (Chapters 16, 27 and 29).
- **Show a failure on purpose:** a scanned bill it can't read, routed to a human. Demonstrated failure handling builds more trust than a flawless run.
- **When a live demo fails** (it will): say what happened, show the trace or the fallback (Chapters 28 and 32), and move on. "That's the low-confidence path we designed: it goes to the adjuster" turns a failure into evidence.
- **End with the decision you need:** "We'd like approval to start the pilot with 10 adjusters on Monday."

## 3. Running the pilot, and reading the result honestly

**Core idea:** a pilot is a measurement, not a celebration. Chapter 39 designed it: 10 adjusters, two weeks of baseline, a staggered start (five in week 6, five in week 7), five non-pilot adjusters as a time control, and the adjuster as the unit of analysis. This section analyses it.

**Why a control matters.** Difference-in-differences compares the pilot group's change with the control group's change over the same weeks. Shared shocks (seasonality, a new claim mix, a system outage) cancel out. Its key assumption is that, without the assistant, both groups would have followed parallel trends. *The Mixtape*'s treatment of the method stresses that the estimate is valid only "when that assumption holds" ([Cunningham, *Causal Inference: The Mixtape*, ch. 9](https://mixtape.scunning.com/09-difference_in_differences)). The assumption can't be proven directly. Check the pre-pilot weeks for similar trends, and choose control adjusters who are similar to the pilot group.

**The simulation.** We simulated Sahyadri's pilot with a **true 30% steady-state reduction** in touch time, learning that ramps up (40% of the effect in week 1, 80% in week 2), adjusters who differ in speed, and a **settlement-month slowdown** that affects *everyone* in weeks 8 and 9 (+11% and +13% touch time). We analysed steady-state weeks only.

| Analysis | Estimated reduction | 95% CI |
|---|---|---|
| Before vs after, pilot adjusters only | **19.2%** | 12.7–25.2% |
| **Difference-in-differences vs control adjusters** | **28.8%** | 23.0–34.2% |

Across **2,000 simulated pilots**, the before/after estimate averaged 21%, and was below the 30% target **100% of the time**: the seasonal slowdown hid part of the real effect. The DiD estimate averaged **29.7%** (unbiased), with a 90% range of 21.8–37.1%, and fell below 30% in **52%** of pilots, because the true effect was exactly 30%.

**What this means for the gate:**
- **Without the control group, Sahyadri would have concluded "missed target, re-scope"** about a system that met its target. Controls aren't academic. They decide go or no-go.
- **A pass rule of "point estimate ≥ target" is a coin flip** when the true effect is near the target. Write the pass rule with uncertainty, *before* the pilot. For example: "go if the DiD estimate's 95% CI includes the target and its lower bound exceeds the kill threshold", or set the business target somewhat below the effect you expect to deliver.
- **Exclude ramp-up weeks** from the primary estimate (people take a week or two to learn a new tool), and report them separately as the learning curve.
- **Check the guardrails with equal care:** decision accuracy on the audit sample, guardrail misses, complaints (Chapters 27 and 29).

> **Pause and think (1):** The pilot's DiD estimate is 28.8% (CI 23–34%) against a 30% target, and Chapter 02's kill rule is "impact below half the target". What should the steering committee decide, and what would you change about how the next pilot's pass rule is written?

## 4. The production readiness review

**Core idea:** before production, check systematically that the service can be operated, not just that it works. Google SRE describes the PRR as "a process that identifies the reliability needs of a service based on its specific details," with the objectives to "Verify that a service meets accepted standards of production setup and operational readiness" and to "Improve the reliability of the service in production, and minimize the number and severity of incidents." It examines architecture and dependencies, instrumentation and monitoring, emergency response, capacity planning, change management and performance ([Google SRE book](https://sre.google/sre-book/evolving-sre-engagement-model/)).

**An AI-system PRR checklist** (each item points to the chapter with the detail):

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

**At Sahyadri, the reviews come in two stages:** a design-level security and compliance review in week 5 for G2 (no critical findings), then the pre-production penetration test and compliance sign-offs in week 8 (Chapters 30 and 33), feeding G3 in week 9. The PRR combines them with the pilot result, and becomes the G3 pack.

## 5. Change management, training and adoption

**Core idea:** a tool that people don't use creates no value. Adoption is designed and measured, not hoped for.

**ADKAR** (Prosci) breaks individual change into "five observable elements: Awareness, Desire, Knowledge, Ability and Reinforcement": understand why the change is needed, choose to support it, know how, put it into practice, and "Sustain the new way and prevent backsliding." Prosci notes it's "a model for individual change, not a complete change management methodology" ([Prosci](https://www.prosci.com/methodology/adkar)). It's a useful checklist for each user group:

| Element | Sahyadri actions |
|---|---|
| Awareness | Rajesh explains *why* (backlog, regulator questions) at the claims all-hands, not the vendor |
| Desire | Sunil, the respected sceptic, shows how it removes the PDF-digging he hated; it's positioned as removing drudgery, not judging adjusters |
| Knowledge | 45-minute hands-on training on their own claims; a one-page guide in English and Marathi |
| Ability | Floor-walking in the first two weeks; a Teams channel for questions; quick fixes to friction points |
| Reinforcement | Weekly usage and time-saved shared with the team; adjusters' feedback visibly shipped; usage built into the standard process |

**Workflow fit beats features.** Put the assistant where the work happens (the claims screen or Teams, Chapter 09), reduce clicks, and make the first answer fast (Chapter 31). Users abandon tools that add steps, however clever.

**The adoption funnel and its metrics:**

```mermaid
flowchart LR
    T["Trained<br/>(35/35 cohort)"] --> TR["Tried<br/>used at least once"]
    TR --> RG["Regular<br/>used on ≥50% of cases this week"]
    RG --> RT["Retained<br/>regular in week 4"]
    RT --> REL["Relies on it<br/>would object if removed"]
```

Track each step weekly, per user group and site (Chapter 28's segmentation). A drop between "tried" and "regular" usually means friction or trust problems: talk to those users within days. Pair usage with **task success** (drafts accepted, time saved) and **guardrails** (decision accuracy). High usage with falling accuracy is a warning, not a win.

## 6. Handover, runbooks and the next phase

**Core idea:** design for handover from the first week. The engagement succeeds only if the customer's team can run and evolve the system without you (Chapter 02's G4).

**The handover pack:**
- **Architecture and decisions:** diagrams, the design doc (Chapter 34 template), the decisions log with reasons.
- **Runbooks** for every alert and common task: model errors, quality drops, cache regressions, guardrail spikes, spend alerts, re-indexing, adding documents, rotating keys (Chapters 28–32).
- **Evaluation assets:** golden sets, graders, calibration records, the CI gate, and how to add cases from production (Chapters 27 and 28).
- **Operations:** dashboards, SLOs, on-call ownership, escalation to your company's support, and vendor and provider contacts.
- **Compliance artefacts:** the system card, data-flow diagram, retention schedule, deletion test reports (Chapters 29 and 33).
- **Knowledge transfer:** paired sessions where *their* engineers run a release, handle a simulated incident, and add an eval case while you watch. Hand over by doing, not by documents alone.
- **The impact report:** pilot and rollout results with baselines and uncertainty, adoption, costs, and lessons. This is the basis for expansion (Chapter 43).

## 7. The valley of death: why POCs stall, and the playbook's answers

| Stall reason | Symptom | Playbook answer |
|---|---|---|
| Unclear value | "Users liked it", but there are no numbers | Baselines and a metric tree (Chapter 39); a pilot with a control (§3) |
| Poor data | Works on the demo set, fails on real documents | Discovery data checks (Chapter 38); a thin slice on real data in the POC |
| Inadequate risk controls | Compliance or security blocks go-live late | Early reviews (week 5 design, week 8 pre-production); guardrails measured (Chapters 29, 30, 33) |
| Escalating costs | The CFO balks at the 10× projection | Unit costs from telemetry, levers (Chapter 31) |
| No owner | Sponsor moves on; nobody runs it | A named problem owner and an operations owner from scoping; handover by doing (§6) |
| No adoption | Launched, then usage decays | Change management, workflow fit, funnel metrics (§5) |
| Shortcut debt | "Production needs three more months" | A shortcuts list from day one; a hardening backlog |

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Build order | **Thin vertical slices** | Layer by layer | Almost always | A purely technical platform piece | Integration problems discovered in week 9 |
| Pilot comparison | **DiD with concurrent controls, staggered start** | Before/after only | Any pilot spanning changing conditions | Truly stable conditions, verified | A 19% "miss" for a 30% effect |
| Pass rule | **Written with uncertainty (CI vs target and kill threshold)** | Point estimate ≥ target | Always | Never | Coin-flip gate decisions |
| Readiness | **A PRR checklist across eval, ops, security, privacy, cost, adoption** | "It works" | Before production | Never skip | Incidents, failed audits, stalled rollout |
| Adoption | **Designed (champions, training, workflow fit, funnel metrics)** | "Build it and they'll come" | Always | Never | A production system nobody uses |
| Handover | **By doing, from week 1** | Documents at the end | Always | Never | Dependency on the FDE; decay after you leave |

## Sahyadri Mutual: the pilot, G3 and rollout

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

**Weeks 6–9, the pilot.** Twenty-five agents use policy Q&A; ten adjusters use triage, five starting in week 6 and five in week 7, with five non-pilot adjusters as the control. Pilot week 2 brings the Arogya Senior gap (Chapter 28), fixed in four days. Sunil's team adopts first. One branch lags at "tried, not regular" until a floor-walk shows the assistant opening in a separate window. Deepak moves it into the claims screen, and usage doubles the following week.

**Week 8:** Vikram's pre-production pen test and Farah's privacy sign-off (Chapters 30 and 33). It's also the settlement month: everyone's touch times rise.

**Week 9, the G3 pack (the PRR plus the pilot result):**
- **Touch time:** DiD estimate **−28.8% (95% CI −23% to −34%)** against the 30% target. The before/after view alone would have shown −19%, and you show both, explaining the settlement-month effect using the control group.
- **Guardrails:** decision accuracy on the audit sample no worse than baseline; zero outcome promises in sampled review; Farah's guardrail rates (Chapter 29).
- **Adoption:** 8 of 10 adjusters and 21 of 25 agents using it regularly by week 9.
- **Readiness:** the PRR checklist complete, with two accepted risks.

The steering committee discusses the CI. The target lies inside it, and the kill threshold (half the target) is far below its lower bound. Meera and Rajesh approve the production rollout. Rajesh adds one action for the next phase: write the pass rule with its uncertainty from the start. You agree, and add it to the scope template (Chapter 39).

**Weeks 10–12:** a staged rollout by branch, with canaries (Chapter 32); the cycle-time work (the missing-document checklist plus the new form) goes live; and handover by doing. Sahyadri's engineers run the week-11 release themselves and handle a simulated provider outage. In week 12, G4 passes, and the impact report starts the Phase 2 conversation about the voice line.

## Build spec: A production readiness checklist and a pilot measurement plan

- **Goal:** create the two artefacts that get a system across the valley of death, and test the analysis on simulated data.
- **Deliverables:**
  1. A PRR checklist (the table in §4) as a template with owners, evidence links and status.
  2. A pilot measurement plan: cohort, control, staggered start, unit of analysis, primary metric and guardrails, ramp-up exclusion, the pass rule with uncertainty, and a kill threshold.
  3. A pilot analysis script: DiD with bootstrap CIs by unit, a pre-trend check, and both before/after and DiD estimates side by side.
  4. An adoption funnel dashboard spec (from telemetry, Chapter 28).
  5. A handover pack outline, plus a knowledge-transfer plan done by doing.
- **Acceptance criteria:**
  - [ ] The analysis recovers a known simulated effect within its CI, and shows the before/after bias under a simulated seasonal shock
  - [ ] The pass rule is written before the data, and handles uncertainty
  - [ ] Every PRR row has an owner and an evidence link
  - [ ] Funnel metrics are defined per user group

**Hand this to your coding agent:**
```text
Create pilotkit/ (Python 3.12, numpy, pandas). simulate.py: units (users) in groups with staggered start weeks and a
control group; per-unit random speed; per-item noise; a true effect with a ramp; a shared seasonal shock; outputs weekly
per-unit means. analyse.py: per-unit pre/post means (excluding ramp weeks), before/after and difference-in-differences
estimates, bootstrap 95% CIs by unit, a pre-trend check (pilot vs control slopes in baseline weeks), and the pass/fail
result from passrule.yaml {target, kill_threshold, rule}. funnel.py: from telemetry events compute trained/tried/regular/
retained per group per week. templates/: prr_checklist.md (areas, criteria, owner, evidence, status), handover_pack.md.
```

## Mental game

The pilot weeks test your composure. Results arrive noisy, a branch lags, the settlement month muddies the numbers, and stakeholders ask for verdicts early. Stay with the plan you wrote in scoping. Share the funnel honestly, fix friction fast, and explain uncertainty without hiding behind it. At handover, measure yourself by how little they need you. That's uncomfortable for people who like being needed, and it's exactly what earns the next engagement.

## Interview corner

1. **"Why do most AI POCs never reach production, and how do you prevent it?"**
   *Outline:* the causes are rarely the model: unclear value, poor data, late risk reviews, costs, no owner, no adoption, shortcut debt. Prevent with discovery and baselines, a thin slice on real data, early security and compliance, a pilot with a control and a pre-written pass rule, a PRR, designed adoption, unit costs, and handover by doing.

2. **"How would you run a pilot for an AI assistant?"**
   *Outline:* a defined cohort and a comparable control; a baseline period; a staggered start; the user as the unit; the primary metric plus guardrails; ramp weeks excluded; DiD with CIs; adoption funnel metrics; a weekly rhythm with the problem owner; a pass rule agreed in advance.

3. **"Your pilot shows 19% improvement against a 30% target. What do you do?"**
   *Outline:* check what else changed (seasonality, mix) using a control (DiD); check the ramp-up; check segment results and adoption; compare with the pre-agreed pass and kill rules; present the uncertainty honestly; decide go, re-scope or stop with the sponsor.

4. **"What's in a production readiness review for an AI system?"**
   *Outline:* evals and CI gates, observability, guardrails, security and the pen test, privacy and deletion, cost and capacity, reliability and degraded modes, release and rollback, runbooks and on-call, support, adoption readiness.

5. **"How do you drive adoption of an AI tool?"**
   *Outline:* a why from the business owner; champions (including a sceptic); hands-on training on their own cases; workflow fit; floor-walking; fixing friction fast; the funnel measured per group; reinforcement through shared results and process changes.

6. **"How do you give a demo that might fail?"**
   *Outline:* the user's real task with real data; show the evidence and a designed failure path; if it fails live, explain and show the trace or fallback; end with the decision you need.

## Checklist

- [ ] I treat POC, pilot and production as different projects with different exit criteria.
- [ ] I keep a shortcuts list from the first day of the POC.
- [ ] I deliver in thin vertical slices and keep a weekly rhythm with the customer.
- [ ] My pilots have a control group, a staggered start, ramp-up exclusion and a pre-written pass rule with uncertainty.
- [ ] I run a PRR across eval, ops, security, privacy, cost, reliability, support and adoption.
- [ ] I design adoption (ADKAR, champions, workflow fit) and measure the funnel.
- [ ] I hand over by doing, from week 1, with runbooks and an impact report.

## Key takeaways

- **POC, pilot and production answer different questions:** can it work, does it create value, can it run.
- **Thin slices, a weekly rhythm and honest demos** surface problems early and build trust.
- **Controls decide pilots:** before/after read 19% for a true 30% effect hidden by seasonality, and DiD read 28.8% (CI 23–34%).
- **Write pass rules with uncertainty:** with the true effect at the target, a point-estimate rule fails 52% of the time.
- **A PRR makes "works" into "operable":** evals, ops, security, privacy, cost, reliability, support, adoption.
- **Adoption is designed:** ADKAR, champions, workflow fit, funnel metrics.
- **Hand over by doing.** The valley of death is crossed by the work around the model.

## Answers to "Pause and think"

**(1) G3 with 28.8% (CI 23–34%) against a 30% target.** The target lies inside the confidence interval, and the lower bound (23%) is far above the kill threshold (15%, half the target). The guardrails held and adoption is strong. The evidence is consistent with meeting the target, and clearly inconsistent with failure, so "go to production" is reasonable, with the uncertainty stated plainly in the decision record. For next time, write the pass rule with uncertainty before the pilot (for example, "go if the 95% CI includes the target and its lower bound exceeds the kill threshold"), so the committee applies a rule rather than debating a point estimate.

## What's next

Chapter 41 covers working inside the customer: how FDEs operate on-site and embedded with customer teams. That means building trust, navigating politics and access, working with the customer's engineers, handling conflicting priorities, and keeping your own company's perspective while living in the customer's world.

## Sources

- [Google SRE book, "The Evolving SRE Engagement Model"](https://sre.google/sre-book/evolving-sre-engagement-model/): the production readiness review, its objectives, and the aspects examined. Read this session.
- [Prosci, "The Prosci ADKAR Model"](https://www.prosci.com/methodology/adkar): the five elements and their definitions; ADKAR as a model for individual change. Read this session.
- [Scott Cunningham, *Causal Inference: The Mixtape*, ch. 9 "Difference-in-Differences"](https://mixtape.scunning.com/09-difference_in_differences): DiD and the dependence of its validity on the parallel-trends assumption. Read this session (partly; the parallel-trends section was only summarised).
- Gartner's prediction on GenAI projects abandoned after proof of concept: cited in Chapter 02 via THE Journal (Aug 2024). The Gartner press release returned 403 this session.
- Chapter 02 (stages, gates, rhythm, Gantt plan), Chapter 39 (the measurement plan), Chapters 27–33 (readiness areas).
- **Analysis (this session):** a pilot simulation with 3 groups × 5 adjusters (starts in week 6, week 7, and a never-treated control), 15 claims per adjuster per week, log-normal touch time (median 34 min; adjuster σ 0.35, claim σ 0.45), a true 30% steady-state effect with a ramp (40%, 80%, 100%), seasonal shocks of +0.10 and +0.12 on the log scale in weeks 8–9; steady-state weeks only; before/after and DiD estimates per adjuster; bootstrap CIs (5,000) by adjuster; 2,000 repeated pilots for bias and the pass-rule probability. All inputs fictional.
