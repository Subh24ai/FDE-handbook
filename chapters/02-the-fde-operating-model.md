# Chapter 02: The FDE Operating Model: How an Engagement Really Runs

> **In one minute:** An FDE engagement is a sequence of stages, each with its own goal, its own artifacts and its own exit test: pre-sales, discovery, scoping, proof of concept, pilot, production, adoption, then expansion and handover. Most AI projects that die do so between stages, usually between proof of concept and production, and usually for reasons that were visible early: no clear value, no data, no risk controls, or nobody who owns the outcome. This chapter gives you the whole lifecycle as a map: what happens at each stage, who you work with, what you produce, and how you decide to move forward or stop. It ends with the 12-week Sahyadri Mutual plan that the rest of this book follows.

**You will be able to:**
- Name the stages of an FDE engagement and the exit criterion for each one.
- Identify the people on both sides of an engagement, and who decides, who does and who must be consulted.
- Produce the core artifacts of each stage, and explain why each one exists.
- Recognise the common engagement anti-patterns early and prevent them.
- Lay out a 12-week AI engagement plan with stage gates, and defend it in an interview.

**Key terms:**
- **Engagement:** the full body of work an FDE does with one customer, from the first conversation to handover.
- **Stage gate:** a decision point between stages where you check exit criteria and choose to proceed, change direction, or stop.
- **Exit criteria:** measurable conditions that must be true before a stage is considered done.
- **Proof of concept (POC):** a short build that answers one question: *can this work, on this customer's data, well enough to be worth piloting?*
- **Pilot:** a limited production deployment with real users, real data and measurement, designed to answer: *does it deliver the value we predicted?*
- **Thin slice:** a narrow end-to-end version of the solution that touches every layer (data, model, integration, interface, measurement) for one workflow.
- **Executive sponsor / problem owner / champion:** respectively, the person who funds it, the person who owns the business problem, and the person who pushes for adoption day to day.
- **RACI:** a table showing who is Responsible, Accountable, Consulted and Informed for each piece of work.
- **Time to value:** the time from contract signature to the first measurable business benefit.

## Mind map

```mermaid
mindmap
  root((Engagement operating model))
    Stages
      Pre-sales
      Discovery
      Scoping
      POC
      Pilot
      Production
      Adoption
      Expansion and handover
    Stage gates
      Exit criteria
      Kill criteria
      Go no-go decisions
    People
      Vendor side
        Account executive
        FDE and FDE lead
        Product and core engineering
      Customer side
        Sponsor
        Problem owner
        Champion and users
        IT security compliance
    Artifacts
      Discovery notes
      Scope doc
      Architecture
      Eval report
      Readiness review
      Handover pack
    Rhythm
      Daily build
      Weekly sync
      Steering committee
    Failure modes
      Demo-ware
      Endless POC
      Hero FDE
      Scope creep
      Octopus
    Success measures
      Adoption and impact
      Renewal and expansion
      Product leverage
```

## Why this matters for an FDE

The most quoted problem in enterprise AI isn't that models fail. It's that **projects stall before they deliver value.**

- Gartner predicted in July 2024 that "at least 30% of generative AI (GenAI) projects will be abandoned after proof of concept by the end of 2025, due to poor data quality, inadequate risk controls, escalating costs or unclear business value." Its analyst Rita Sallam observed that "executives are impatient to see returns on GenAI investments, yet organizations are struggling to prove and realize value" (as reported by [THE Journal](https://thejournal.com/articles/2024/08/06/gartner-30-of-gen-ai-projects-will-be-abandoned.aspx), Aug 2024).
- In June 2025 Gartner predicted that over 40% of agentic AI projects will be cancelled by the end of 2027, citing "escalating costs, unclear business value, and inadequate risk controls." Its analyst Anushree Verma said: "Most agentic AI projects right now are early stage experiments or proof of concepts that are mostly driven by hype" (as reported by [SD Times](https://sdtimes.com/agentic-ai/gartner-more-than-40-of-agentic-ai-projects-will-be-canceled-in-next-few-years/), Jun 2025).

Look at the reasons Gartner names: data quality, risk controls, cost, unclear value. **None of them is about model quality.** Each one is an engagement failure: something that discovery, scoping, evaluation, security review or adoption work should have caught. That's the FDE's territory.

> **Common misconception:** "Most AI projects fail because the AI isn't good enough yet." → The reasons analysts most often cite are about data, risk, cost and value: how the work is chosen, scoped and run. The model is rarely the binding constraint; the engagement is.

> **⚠ Verify / how to read headline statistics:** in 2025 a widely shared MIT NANDA report ("The GenAI Divide") was summarised as "95% of generative AI pilots fail". Coverage noted it was preliminary and drew partly on publicly disclosed initiatives, and the original was not read for this book. Treat such numbers as *directional*. In an interview, the strong move is to cite the reasons for failure, not the scariest percentage.

## 1. The engagement lifecycle

**Core idea:** an engagement moves through stages that each answer one question. You move to the next stage only when the current question has a clear answer.

**Intuition.** Think of building a house. You don't pour the foundation before the plot survey, or furnish rooms before the inspection. Each stage costs more than the last, so each one must reduce the risk of the next. An AI engagement is the same: a discovery week is cheap, a pilot with 50 users is expensive, and a production rollout across 2,000 users is very expensive. Mistakes found late cost the most.

```mermaid
flowchart LR
  P0["0 Pre-sales<br/>Is there a fit?"] --> P1["1 Discovery<br/>What is the real problem?"]
  P1 --> P2["2 Scoping<br/>What does done and worth it mean?"]
  P2 --> P3["3 POC<br/>Can it work on their data?"]
  P3 --> P4["4 Pilot<br/>Does it deliver value with real users?"]
  P4 --> P5["5 Production<br/>Can it run safely at scale?"]
  P5 --> P6["6 Adoption<br/>Do people actually use it?"]
  P6 --> P7["7 Expansion and handover<br/>What next, and who runs it?"]
  P3 -. "fail fast" .-> X["Stop or re-scope"]
  P4 -. "value not shown" .-> X
  P7 -. "field feedback" .-> PR["Core product"]
```

**Precision.** The table below is the reference you will come back to. For each stage it gives the question, what the FDE does, the artifacts produced, and the exit criterion. Durations are typical *ranges for an enterprise AI engagement*. They're illustrative, not measured, and vary widely by customer.

| # | Stage | The question | FDE activities | Key artifacts | Exit criterion (stage gate) |
|---|---|---|---|---|---|
| 0 | **Pre-sales** | Is there a real fit worth investing in? | Join technical calls, answer feasibility questions, sketch an approach, flag risks early | Technical notes, high-level approach, risk list | The customer agrees to a paid or committed engagement with a named sponsor |
| 1 | **Discovery** | What problem, if solved, creates the most value? | Stakeholder interviews, shadow users, map processes, assess data, inventory use cases | Discovery notes, process maps, use-case inventory, data-readiness assessment | A ranked use case with an owner, a baseline and confirmed data access |
| 2 | **Scoping** | What exactly will we build, and how will we know it worked? | Define success metrics and baselines, acceptance criteria, risks, plan and roles | Scope doc, success metrics, RACI, risk register, plan | Signed-off scope with measurable acceptance criteria |
| 3 | **POC** | Can it work on *their* data, in *their* constraints? | Build a thin slice, create the first eval set, test the riskiest assumption first | Working thin slice, eval report v1, architecture sketch | Eval results meet the POC bar; the blockers to piloting are known and solvable |
| 4 | **Pilot** | Does it deliver the predicted value with real users? | Deploy to a cohort, instrument everything, iterate weekly from traces and feedback, pass the security review | Pilot plan, dashboards, eval report v2, security and compliance sign-off | Pilot metrics meet acceptance criteria; the sponsor approves rollout |
| 5 | **Production** | Can it run reliably, safely and affordably at scale? | Harden, add monitoring and alerting, write runbooks, plan capacity and cost, roll out in stages | Production readiness review, runbooks, SLOs, rollout plan | Readiness review passed; staged rollout complete with no critical incidents |
| 6 | **Adoption** | Are people actually using it, and is the impact real? | Train users, collect feedback, fix friction, measure usage and impact against baseline | Adoption dashboard, training material, impact report | Usage and impact are sustained over an agreed period |
| 7 | **Expansion and handover** | What comes next, and who owns it after you? | Prioritise the next use cases, hand over to customer or support teams, feed learnings to product | Handover pack, impact case study, field-feedback report, next-phase proposal | The customer team runs it; a next-phase decision is made |

**Worked example: the same idea at three stages.** Take a policy Q&A assistant.
- In *discovery* the question is "do agents really lose time searching for policy clauses, and how much?" You answer it by watching them work, not by building anything.
- In the *POC* the question is "can retrieval find the right clause for 50 real questions agents asked last month?" You answer it with a thin slice and an eval set.
- In the *pilot* the question is "do 25 agents answer customer queries faster and more accurately with it, over four weeks?" You answer it with a cohort, a baseline and dashboards.

A POC that "looks great in a demo" answers none of these questions.

**So what.** Before any task, ask which stage you're in and what that stage's question is. If what you're doing doesn't help answer it, you're probably doing the wrong work, however impressive it is.

> **Pause and think (1):** A customer says "skip discovery, we already know what we want: a chatbot." Which of the stage questions above are now unanswered, and what is the risk of each?

## 2. Stage gates: deciding to go, change course or stop

**Core idea:** a stage gate is a deliberate decision, made with evidence, to continue, re-scope or stop, so that a project can't drift forward by default.

**Intuition.** Without gates, projects behave like a car with no brakes on a slope: they keep moving because stopping needs a decision, and nobody wants to make it. That's how POCs become "endless POCs."

**Precision.** A useful gate has four parts:
1. **Exit criteria:** measurable conditions agreed in advance ("retrieval finds the correct clause in at least X% of the 100-question eval set," with X agreed with the problem owner).
2. **Kill criteria:** conditions under which you stop or re-scope ("if we can't get read access to claims data within 3 weeks, we switch to the policy Q&A use case"). Agreeing these early protects both sides from sunk-cost thinking.
3. **Decision owner:** a named person who makes the call (usually the sponsor, advised by the problem owner and you).
4. **Evidence pack:** the artifact that supports the decision (an eval report, pilot dashboard or risk register).

```mermaid
flowchart TD
  E["Evidence pack ready"] --> Q{"Exit criteria met?"}
  Q -- Yes --> G["GO: next stage"]
  Q -- Partly --> R{"Gap fixable within time and budget?"}
  R -- Yes --> I["ITERATE: fixed extra time, then re-check"]
  R -- No --> S["RE-SCOPE: narrower or different use case"]
  Q -- No --> K{"Kill criteria hit?"}
  K -- Yes --> X["STOP: document learnings"]
  K -- No --> S
```

Gartner's agentic-AI guidance points the same way: pursue agentic AI only where it delivers clear value or ROI, and rethink workflows "from the ground up rather than trying to incorporate agentic AI into legacy systems" (SD Times summary, Jun 2025). OpenAI's FDE process builds the gate into the work. *The Pragmatic Engineer* describes a validation phase that asks "Is what we scoped out, the most valuable thing we can do for the customer?", with a bias "for moving fast, proving out any brick walls and then adjusting the scope" ([Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers)).

**So what.** Propose exit and kill criteria *yourself*, in writing, at scoping. Customers rarely ask for them. Their absence is the single most reliable predictor of an endless POC.

> **Common misconception:** "Stopping a project is a failure for the FDE." → Stopping a project that can't deliver value, *early and with evidence*, saves the customer money and builds trust. The failure is spending 6 months to reach the same conclusion.

## 3. Who you work with

**Core idea:** an engagement succeeds when the right people on both sides are named, involved at the right time, and clear about who decides.

**Intuition.** You can build a perfect system and still fail if the compliance officer first hears about it the week before launch. Every stakeholder you leave out becomes a veto you meet later.

### 3.1 The cast

| Side | Role | What they care about | When you need them most |
|---|---|---|---|
| Vendor | **Account executive (AE)** | The commercial relationship: renewal, expansion | Pre-sales, scoping, expansion |
| Vendor | **FDE (you)** | The customer outcome, end to end | All stages |
| Vendor | **FDE lead / manager** | Staffing, quality, escalation, cross-customer learning | Scoping, escalations |
| Vendor | **Product and core engineering** | The general product: which field needs are worth building | POC (gaps), handover (feedback) |
| Vendor | **Support / customer success** | Running the relationship after you leave | Production, handover |
| Customer | **Executive sponsor** | Strategic value, budget, visibility | Gates, escalations |
| Customer | **Problem owner** | Their business metric (backlog, cost, time) | Discovery, scoping, pilot |
| Customer | **Champion / power users** | Daily usefulness; their own credibility | Discovery, pilot, adoption |
| Customer | **End users** | "Does this make my day easier?" | Discovery, pilot, adoption |
| Customer | **IT / platform** | Stability, integration, support load | Access, POC, production |
| Customer | **Security (CISO's team)** | Threats, data protection, vendor risk | Before the pilot; production |
| Customer | **Compliance / legal / risk** | Regulation, liability, audit | Scoping, before the pilot |
| Customer | **Data owners** | Who may see what data | Discovery, access |
| Customer | **Procurement** | Contracts, terms, vendor onboarding | Pre-sales, scoping |

### 3.2 Who decides: a RACI

A RACI makes the decision structure explicit. **R**esponsible does the work, **A**ccountable owns the outcome and signs off (exactly one per row), **C**onsulted gives input before the decision, and **I**nformed is told afterwards.

| Activity | FDE | AE | Sponsor | Problem owner | Champion | IT | Security | Compliance |
|---|---|---|---|---|---|---|---|---|
| Discovery | R | C | I | A | C | C | I | I |
| Success metrics and scope | R | C | A | C | C | I | I | C |
| Data access | C | I | I | C | I | R | C | A |
| POC build and evals | R/A | I | I | C | C | C | I | I |
| Security review | R | I | I | I | I | C | A | C |
| Pilot go/no-go | C | C | A | R | C | C | C | C |
| Production rollout | R | I | A | C | C | R | C | I |
| Handover | R | C | I | C | I | A | I | I |

*(An illustrative template. Every customer's structure differs, so you build the real one in discovery.)*

**So what.** Draft the RACI in week one and get the sponsor to confirm it. It turns "who should I ask?" into a lookup, and it surfaces missing people (often compliance or data owners) while there's still time.

## 4. The rhythm of an engagement

**Core idea:** a predictable communication rhythm keeps trust high and surprises low.

**Intuition.** Customers don't worry when progress is slow. They worry when they *can't see* progress. Rhythm makes progress visible.

| Cadence | Who | Purpose | Your output |
|---|---|---|---|
| Daily | You, your build team, sometimes the champion | Unblock, build, ship small | Commits, short notes in a shared channel |
| Weekly sync (30–45 min) | Problem owner, champion, IT contact, you, AE as needed | Review metrics, decisions, blockers, next week's plan | A one-page weekly status update (Chapter 42) |
| Steering committee (every 2–4 weeks) | Sponsor, problem owner, compliance/security leads, your lead, AE | Gate decisions, escalations, scope changes | A decision memo with an evidence pack |
| Ad hoc | Anyone | Incidents, urgent decisions | An incident note or a decision record |

A good weekly status update always has the same five parts: **metrics vs target, what shipped, decisions needed (with a date), risks and blockers (with owners), and next week's plan**. The bottom line goes first. Chapter 42 gives the template.

**So what.** Set the rhythm in the first week, before there is any bad news to share. Bad news delivered inside an established rhythm sounds like management; bad news delivered outside it sounds like a crisis.

## 5. Why engagements fail: the anti-patterns

**Core idea:** most failed engagements fail in a small number of recognisable ways, and each has early symptoms you can learn to see.

| Anti-pattern | Early symptom | Root cause | Prevention | Chapters |
|---|---|---|---|---|
| **Demo-ware** | Great demo, no measurement plan | Optimising for applause instead of value | Agree success metrics before building; demo on real data | 27, 39 |
| **Endless POC** | "Let's add one more feature before the pilot" | No exit or kill criteria; no decision owner | Written gates with dates and owners | 39, 40 |
| **Solution looking for a problem** | Use case chosen because AI is exciting | Skipped discovery | Discovery with the problem owner; a baseline metric | 38 |
| **No owner** | Sponsor enthusiastic; nobody owns the business metric | Engagement driven by IT or innovation teams alone | Name the problem owner as a condition of starting | 38, 39 |
| **Access-starved** | Week 3 and still no data | Access requested late, or through the wrong channel | Access requests on day one, owned in the RACI | 41 |
| **Late veto** | Security or compliance blocks the launch | Not consulted early | Bring security and compliance in at scoping | 30, 33 |
| **Pilot without a baseline** | "Users like it" is the only evidence | No pre-pilot measurement | Measure the as-is process first | 39, 40 |
| **Adoption ignored** | Launched; usage drops after week 2 | Change management treated as optional | Champions, training, workflow fit, usage tracking | 40 |
| **Hero FDE** | Only you can run or fix it | No documentation or handover | Runbooks, a pairing plan, and handover as an explicit stage | 40, 42 |
| **Scope creep** | Every meeting adds a request | No change process; fear of saying no | A change log, trade-offs made visible, scope versioning | 39, 42 |
| **The octopus** | Many one-off custom pieces on the platform | Never generalising field work | Ask "will the next customer need this?"; reusable components | 43 |
| **Cost surprise** | The bill grows faster than usage | No unit-cost model | Cost per task modelled at scoping, tracked in the pilot | 31 |

Two of these come straight from practitioners cited in Chapter 01. First Round Review's panel warns that FDEs "could crank out a ton of random features that don't improve the core product," and against "throwing human labor at a product problem" ([First Round Review](https://review.firstround.com/so-you-want-to-hire-a-forward-deployed-engineer/), Feb 2026). Ramp's FDE team warns against becoming "a core platform with a lot of 'tentacles' to maintain" (*The Pragmatic Engineer*).

> **Pause and think (2):** Map Gartner's four stated reasons for abandonment (data quality, risk controls, cost, unclear value) onto the anti-pattern table. Which stage should have caught each one?

**So what.** Keep this table open during every weekly review and ask "are any of these symptoms showing?" Catching an anti-pattern in week 2 costs a conversation; catching it in week 10 costs the engagement.

## 6. How FDE success is measured

**Core idea:** an FDE is measured at four levels (customer, commercial, product and personal), and the strongest FDEs deliver at all four.

| Level | What "good" looks like | Example evidence |
|---|---|---|
| **Customer** | Production adoption and measurable workflow impact | Weekly active users; triage time vs baseline; accuracy on the eval set |
| **Commercial** | Fast time to value, renewal, expansion | First measurable benefit in weeks, not quarters; second use case signed |
| **Product** | Field work makes the product better for everyone | Components moved into the product; feature requests adopted; eval sets shared with research |
| **Personal** | Trust, reputation, a reusable playbook | Customer asks for you by name; your patterns are used by other FDEs |

OpenAI's FDE postings (as of Nov 2026) make the first and third levels explicit. They describe owning delivery "from first prototype to stable production" and sharing "field feedback that helps Research and Product understand where the models succeed and where they can improve" ([OpenAI careers](https://openai.com/careers/forward-deployed-engineer-(fde)-sf-san-francisco/)). Ramp's fourth FDE principle, quoted in *The Pragmatic Engineer*, is "We win when our customers win."

**So what.** In every engagement, write down at the start one target for each level. In interviews, describe past work using all four.

## 7. Where enterprises actually are

**Core idea:** most enterprises are still between experimenting and scaling, and that gap is the FDE's market.

McKinsey's *State of AI in 2025* survey is widely reported as finding that nearly two-thirds of organisations had not yet begun scaling AI across the enterprise, that 62% were at least experimenting with AI agents, and that no more than 10% reported scaling agents in any single function. It also reportedly found that high performers were nearly three times as likely to have fundamentally redesigned workflows ([McKinsey](https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai-2025) ⚠ unverified link: the page could not be loaded this session; figures are from search summaries of the report. ⚠ Verify against the original before quoting.)

Whatever the exact numbers, the pattern matches the field: **experimentation is common, scaling is rare, and the organisations that scale change the workflow rather than adding AI on top of it.** Workflow redesign is exactly what an FDE does in discovery and the pilot.

**So what.** When a customer says "we've done lots of AI POCs," don't hear "they're advanced." Hear "they may be stuck in the gap." Your first question becomes: "Which of those reached production, and what stopped the others?"

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| POC scope | **One thin slice, end to end** | Several features, shallow | Almost always: you learn about integration, data and users early | The customer must compare several use cases quickly (use cheap discovery spikes, not POCs) | Shallow POCs hide integration risk until the pilot |
| Where to build the POC | **In the customer's environment** | In your environment with sample data | Data can't leave their tenant; integration is the main risk | Access will take weeks and the model fit is the main risk | Building outside can mean rebuilding everything later |
| First use case | **High value, moderate risk, data available** | Highest value, high risk | You need a credible early win to earn trust | The sponsor accepts risk and the timeline allows it | A failed first use case can end the engagement |
| Pilot cohort | **Small, motivated cohort with a champion** | Broad rollout | You need clean measurement and fast iteration | The value only appears at network scale | Broad pilots are noisy and hard to fix |
| Custom vs general | **Build it generalisable** | Build a one-off | The pattern will recur across customers | It's truly customer-specific, and fast matters most | Too many one-offs make the octopus; too much generality makes a slow delivery |
| Gate decision | **Iterate for a fixed time** | Re-scope or stop | The gap is understood and fixable | The gap is structural (no data, no owner, no value) | Iterating without a deadline means an endless POC |

## Sahyadri Mutual: the 12-week plan

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Kickoff day at Sahyadri's Baner office. Meera Kulkarni (CIO) opens with "We want a GenAI chatbot for agents and customers." You've prepared for this. Instead of agreeing to a chatbot, you propose a plan that earns the right to build. Here it is: the spine the rest of this book follows.

```mermaid
gantt
  title Sahyadri Mutual engagement - 12 weeks (fictional)
  dateFormat YYYY-MM-DD
  axisFormat %d %b
  section Discover and scope
  Discovery - interviews, shadowing, data audit :d1, 2027-01-04, 14d
  Scoping - metrics, baseline, RACI, gates       :d2, after d1, 7d
  section Build
  POC - policy Q&A thin slice                   :b1, 2027-01-25, 14d
  POC - claims triage thin slice                :b2, 2027-01-25, 14d
  Security and compliance review                :b3, 2027-02-01, 10d
  section Pilot
  Pilot - 25 agents and 10 adjusters            :p1, 2027-02-08, 28d
  Weekly eval and iteration                     :p2, 2027-02-08, 28d
  section Production
  Hardening and staged rollout                  :r1, 2027-03-08, 14d
  Handover, impact report, next phase           :h1, 2027-03-22, 7d
```

**The three use cases** (the ones discovery will confirm or change in Chapter 38):
1. **Agent-assist policy Q&A:** a retrieval assistant over policy wordings and procedures, for agents and call-centre staff.
2. **Health-claims intake and triage:** extracting data from claim documents, checking it against policy rules, and routing claims, with a human adjuster approving every decision above a threshold.
3. **Multilingual voice line for claim status:** planned as Phase 2, *after* the pilot. You argue that customer-facing voice carries more risk and should follow internal tools.

**Stage gates, as agreed with Meera and Rajesh Iyer (Head of Claims).** All targets are fictional:

| Gate | Week | Exit criteria | Kill or re-scope criteria | Decision owner |
|---|---|---|---|---|
| G1: Discovery → Scope | 2 | Use cases ranked with Rajesh; baseline triage time measured on 200 recent claims; read access to SharePoint and a claims-data extract confirmed | No claims-data access by week 3 → do policy Q&A only | Meera |
| G2: POC → Pilot | 5 | Q&A: correct clause cited in ≥ 85% of a 100-question eval set; triage: field extraction ≥ 90% on 150 labelled documents; security review has no critical findings | Extraction below 75% after a 1-week iteration → a human-in-the-loop extraction design only | Meera, advised by Rajesh and Vikram Rao (CISO) |
| G3: Pilot → Production | 9 | Pilot cohort triage time down ≥ 30% vs baseline at equal or better accuracy; weekly active usage ≥ 70% of the cohort; compliance sign-off from Farah Shaikh | Impact below half the target → re-scope to the highest-performing claim types | Meera and Rajesh |
| G4: Production → Handover | 12 | Staged rollout complete; runbooks accepted by Sahyadri IT; no critical incidents for 2 weeks | | Meera |

**The RACI** follows the template in §3.2, with names: Rajesh is accountable for discovery and the pilot go/no-go, Farah for data access and compliance, and Vikram for the security review. Anita D'Souza (call-centre manager) and Sunil (a senior adjuster and sceptic) are the champions; you recruit Sunil precisely *because* he is sceptical, since his approval will carry weight with other adjusters.

**The rhythm:** a Monday 10:00 sync with Rajesh and Anita, a Thursday working session with Sahyadri IT, a steering committee every other Friday, and a one-page status update every Friday at 17:00.

**Your reasoning, as you explain it to Meera:** "A chatbot for customers is where you want to end up. Starting there puts your riskiest, most regulated surface first, and you'd have no evidence yet that the answers are correct. If we start with your agents and adjusters, we get a measurable win inside the company within nine weeks, build the evaluation data and controls along the way, and arrive at the customer-facing voice line with proof." Meera agrees. Priya, the account executive, is quietly relieved: a pilot with measured impact is also the best case for the Phase 2 contract.

## Build spec: Engagement plan kit

- **Goal:** create a reusable engagement-planning kit and use it to plan a realistic AI engagement.
- **Stack:** Markdown templates plus a small Python CLI that renders a plan from YAML into Markdown, with a Mermaid Gantt chart.
- **Inputs:** pick a realistic *fictional* scenario, for example a mid-size Indian NBFC that wants AI for loan-document processing, or a hospital chain that wants discharge-summary drafting. Don't use a real company as a fictional client.
- **Steps:**
  1. Write `engagement.yaml` with: the customer profile, stakeholders (name, role, cares about), use cases, stages with dates, gates (exit criteria, kill criteria, decision owner), RACI rows and the rhythm.
  2. Build `plan.py`, which validates the YAML (every gate has measurable exit criteria and exactly one decision owner; every RACI row has exactly one "A") and renders `plan.md` with a stage table, a Gantt chart, a RACI table and a gate table.
  3. Write a one-page weekly status-update template and fill in one example week.
  4. Write an anti-pattern review checklist (from §5) and score your plan against it, noting which risks your plan mitigates and which remain.
- **Acceptance criteria:**
  - [ ] The validator rejects a gate without a numeric threshold and a RACI row without exactly one "A" (write tests for both)
  - [ ] `plan.md` renders a valid Mermaid Gantt chart in the book build
  - [ ] At least 4 gates, each with exit criteria, kill criteria and an owner
  - [ ] An anti-pattern review covering all 12 rows, with a one-line response each
- **Stretch:** add a `status.py` command that takes this week's metrics and produces the weekly status update in the five-part format.

**Hand this to your coding agent:**
```text
Build a Python CLI `engagekit` with two commands. `engagekit validate engagement.yaml` loads the YAML
into pydantic models: Customer, Stakeholder, UseCase, Stage(start, end), Gate(exit_criteria: list[str],
kill_criteria: list[str], decision_owner: str), RaciRow(activity, assignments: dict[str, 'R'|'A'|'C'|'I'|'R/A']).
Rules: every exit criterion must contain a number; every RACI row must have exactly one A (count 'R/A' as A);
the decision_owner must be a stakeholder name. `engagekit render engagement.yaml -o plan.md` writes Markdown with
a stage table, a mermaid gantt block (dateFormat YYYY-MM-DD), a RACI table and a gate table. Include pytest tests
for the validation rules and one sample engagement.yaml for a fictional company.
```

## Mental game

The operating model is how you stay calm under ambiguity. When a customer meeting goes sideways, or a stakeholder adds three requests, you don't need to improvise: you ask which stage you're in, what that stage's question is, and whether the request helps answer it. A plan isn't a promise that nothing will change. It's a shared map, so that when things *do* change, everyone can see where you are and decide together.

## Interview corner

1. **"Walk me through how you would take a customer from first call to production."**
   *Testing:* whether you have a structured model of an engagement.
   *Outline:* name the stages and each one's question; stress discovery before building, measurable exit criteria at scoping, a thin-slice POC on real data, a pilot with a baseline, a readiness review, staged rollout, adoption and handover. Mention gates and kill criteria.

2. **"Why do most AI POCs never reach production, and how do you prevent it?"**
   *Testing:* field realism.
   *Outline:* the reasons are data, risk controls, cost and unclear value (cite Gartner's framing), not model quality. Prevent them with discovery tied to a business owner, success metrics and baselines before building, early security and compliance involvement, a unit-cost model, and written gates.

3. **"What would you put in the exit criteria for a RAG POC?"**
   *Testing:* concreteness.
   *Outline:* an accuracy or citation-correctness threshold on an agreed eval set built with domain experts, latency and cost per query within budget, no critical security findings, a confirmed path to production data access, and a named sign-off owner.

4. **"The sponsor loves the demo, but the problem owner is unconvinced. What do you do?"**
   *Testing:* stakeholder judgement.
   *Outline:* the problem owner's metric is what counts. Understand their objection, test it on their real cases, build the eval set with their experts, and don't let sponsor enthusiasm skip the gate.

5. **"Halfway through the pilot the customer asks for a new feature. How do you handle it?"**
   *Testing:* scope management.
   *Outline:* acknowledge it, log it, assess its impact on the pilot's question and timeline, make the trade-off visible, and let the decision owner choose: swap it in, defer it, or extend with explicit approval.

6. **"How do you know when to stop an engagement?"**
   *Testing:* integrity and commercial judgement.
   *Outline:* kill criteria agreed in advance, structural gaps (no data, no owner, no value) versus fixable ones, stopping early with evidence and documented learnings, and proposing a better-fit use case if one exists.

7. **"What does a good handover look like?"**
   *Testing:* thinking beyond your own tenure.
   *Outline:* runbooks, architecture docs, eval sets and dashboards owned by the customer, trained owners, a support path, a defined escalation, and a field-feedback report to your own product team.

## Checklist

- [ ] I can name the 8 stages and the question each one answers.
- [ ] I can write exit and kill criteria for a POC and a pilot.
- [ ] I can draft a RACI for an AI engagement and explain why each row has one "A".
- [ ] I can describe a weekly status update in five parts.
- [ ] I can name 8 or more anti-patterns, with their early symptoms and prevention.
- [ ] I can explain how FDE success is measured at four levels.
- [ ] I can draw the 12-week Sahyadri plan from memory and justify the order of the use cases.

## Key takeaways

- An engagement is a sequence of stages; **each stage answers one question**, and you move on only when it's answered.
- **Gates with exit criteria, kill criteria and a named owner** are the cure for the endless POC.
- The reasons analysts give for abandoned AI projects (**data, risk, cost, unclear value**) are engagement failures, not model failures.
- Name the cast early: the **sponsor, problem owner and champion** are different people, and security and compliance must join before the pilot.
- A steady **rhythm** of weekly syncs, steering committees and written updates makes progress visible and bad news manageable.
- Measure your success at four levels: **customer, commercial, product, personal.**
- Start internal and measurable, then move to customer-facing and high-risk. That's the logic of the Sahyadri plan.

## Answers to "Pause and think"

**(1) "Skip discovery, we want a chatbot."** Now unanswered: *what problem* it solves (the discovery question), *how success is measured* (scoping), and often *who owns the outcome*. The risks: you build the wrong thing, you can't prove value at the pilot gate, and the project joins the "unclear business value" statistic. A useful response: "Let's do a fast, 1–2-week discovery so the chatbot we build is the one that moves your metric."

**(2) Mapping Gartner's reasons to stages.** *Poor data quality*: discovery (the data-readiness assessment) and the POC (testing on real data). *Inadequate risk controls*: scoping (bringing compliance in) and the pre-pilot security review. *Escalating costs*: scoping (a unit-cost model) and the pilot (cost tracking). *Unclear business value*: discovery (the problem owner and baseline) and scoping (success metrics and acceptance criteria).

## What's next

Chapter 03 turns from the operating model to the person running it: the mindset and habits that make an FDE effective when the plan meets reality.

## Sources

- [THE Journal, "Gartner: 30% of Gen AI Projects Will Be Abandoned", 6 Aug 2024](https://thejournal.com/articles/2024/08/06/gartner-30-of-gen-ai-projects-will-be-abandoned.aspx): quotes Gartner's prediction (at least 30% of GenAI projects abandoned after POC by end of 2025), the four reasons, and Rita Sallam's remarks. Read this session.
- [Gartner press release, 29 Jul 2024](https://www.gartner.com/en/newsroom/press-releases/2024-07-29-gartner-predicts-30-percent-of-generative-ai-projects-will-be-abandoned-after-proof-of-concept-by-end-of-2025): the original release. ⚠ unverified link: the site blocked automated reading this session; content is cited via THE Journal.
- [SD Times, "Gartner: More than 40% of agentic AI projects will be canceled in the next few years", 30 Jun 2025](https://sdtimes.com/agentic-ai/gartner-more-than-40-of-agentic-ai-projects-will-be-canceled-in-next-few-years/): Gartner's agentic-AI cancellation prediction, its reasons, Anushree Verma's quotes, and the recommendations on value and workflow redesign. Read this session.
- [Gartner press release, 25 Jun 2025](https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027): the original release. ⚠ unverified link: the site blocked automated reading this session; content is cited via SD Times.
- [Gergely Orosz, "What are Forward Deployed Engineers, and why are they so in demand?", *The Pragmatic Engineer*, Aug 2025](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers): OpenAI's FDE phases (scoping → validation → delivery) and the validation question; Ramp's principles and the octopus warning. Read this session (for Ch 01).
- [First Round Review, "So You Want to Hire a Forward Deployed Engineer", Feb 2026](https://review.firstround.com/so-you-want-to-hire-a-forward-deployed-engineer/): failure modes (random features, scope creep, human labour substituting for product). Read this session (for Ch 01).
- [OpenAI careers, "Forward Deployed Engineer (FDE) – SF"](https://openai.com/careers/forward-deployed-engineer-(fde)-sf-san-francisco/): "first prototype to stable production" ownership and field-feedback expectations. Read this session (for Ch 01); postings change.
- [McKinsey, "The state of AI in 2025: Agents, innovation, and transformation"](https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai-2025): scaling vs experimentation figures and the workflow-redesign finding. ⚠ unverified link: the page timed out this session; figures come from search summaries and are tagged ⚠ Verify.
- MIT NANDA, "The GenAI Divide: State of AI in Business 2025": the widely quoted "95%" figure is mentioned only as an example of a headline statistic to treat with caution. ⚠ Verify: the original was not read; no link is given because no authoritative public URL was confirmed.
