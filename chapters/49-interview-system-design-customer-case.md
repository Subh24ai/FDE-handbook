# Chapter 49: Interview Loop II: AI System Design and the Customer Case

> **In one minute:** The rounds that most distinguish FDE candidates are the ones that look like the job: designing an AI system under constraints, breaking an ambiguous business problem into a plan, and handling a role-played customer. This chapter shows how to run Chapter 34's framework inside 45 minutes, how to approach decomposition or case rounds (which third-party prep guides describe as a vague real-world problem, 45–60 minutes, scored on "how you move toward a solution, not whether you reach a specific one"), and how to handle customer role-plays with difficult stakeholders. Two mock transcripts are critiqued line by line. Since many candidates now practise with AI graders, we tested one. A local model scored six mock design answers whose quality we'd set by construction. It **ranked them broadly correctly (Spearman 0.88)** and **wasn't fooled by padding**: a strong answer and the same answer at nearly twice the length scored the same (7.9 vs 7.9). But it **compressed the scale** (strong 7.9 rather than 9; vague 3.9 rather than 2) and **rewarded rubric keywords**: an answer that only listed clarifying questions scored 5.5 against our 4, because the rubric mentions clarifying. Use AI graders for practice ordering, and calibrate them with a human mock.

**You will be able to:**
- Run the 11-step design framework in 45 minutes, with time checks and a diagram.
- Handle decomposition or case rounds: restate, clarify, structure, estimate, prioritise, recommend.
- Play your part in a customer role-play: discover, push back respectfully, explain limits, and close with next steps.
- Recognise the signals interviewers listen for, and the common failures.
- Practise effectively, including with AI graders, and know their limits.

**Key terms:**
- **System design round:** design an AI system for a stated need; scored on structure, judgement, depth and practicality (Chapter 34).
- **Decomposition / case round:** an ambiguous business problem to break into parts and a plan, often with little or no code.
- **Customer role-play:** an interviewer plays a customer stakeholder (sponsor, sceptic, compliance), and you run the conversation.
- **MECE:** "mutually exclusive, collectively exhaustive", a way of splitting a problem into parts that don't overlap and cover everything.
- **Time check:** a deliberate pause to tell the interviewer where you are, and ask where to go deeper.
- **Calibration (of a grader):** checking an automated scorer against human judgement before trusting it (Chapter 27).

## Mind map

```mermaid
mindmap
  root((Design and case rounds))
    System design
      11 steps in 45 min
      Clarify first
      Simplest rung
      Deep dive
      Eval and safety
      Estimates
      Time checks
    Decomposition
      Restate and clarify
      MECE parts
      Assumptions explicit
      First 90 days
      Recommend
    Customer role play
      Discover
      Push back with options
      Explain limits
      Next steps
    Signals
      Structure
      Judgement
      Depth
      Practicality
      Communication
    Practice
      Mocks with humans
      AI graders calibrated
      Record and review
```

## Why this matters for an FDE

Coding rounds (Chapter 48) show you can build. These rounds show you can decide *what* to build, with whom, under which constraints, and how you'd know it worked. That's the FDE's distinctive value (Chapter 01's three hats). They're also the rounds where experienced engineers most often underperform: they jump to architecture, overbuild, skip evaluation, or treat the role-played customer as an obstacle rather than a partner.

The good news: everything in this book's Parts V and VI is preparation for these rounds. Chapter 34 is the framework, Chapters 35–37 are the case library, Chapter 38 is discovery, Chapter 39 is metrics, and Chapter 42 is communication.

> **Common misconception:** "The best design answer is the most sophisticated architecture." → Interviewers generally reward the simplest design that meets the need, with clear trade-offs, evaluation and safety. In our grader test, the buzzword answer (multi-agent, fine-tuned, autonomous refunds) scored lowest of all with a rubric (2.1/10), below even the vague answer. Sophistication without judgement reads as risk.

## 1. System design in 45 minutes

**The framework under time pressure** (Chapter 34's split, adapted):

| Minutes | Steps | What to say or produce |
|---|---|---|
| 0–7 | 1–3: clarify, users and metrics, constraints | 3–5 questions whose answers change the design; state your assumptions; success metrics with numbers |
| 7–10 | 4: data | Sources, access, quality, personal data |
| 10–20 | 5: architecture | A diagram (≤12 boxes); the rung chosen and why not the one below; one trade-off sentence per choice |
| 20–30 | 6: deep dive | The riskiest component, or the interviewer's choice; failure modes; expected numbers |
| 30–40 | 7–9: eval, safety, cost | A golden set with experts; guardrails; the threat model; quick estimates |
| 40–45 | 10–11: rollout, iteration | Pilot with a control; gates; the first two weeks; open risks |

**Time checks:** at about 10, 20 and 30 minutes, say "Here's where I am. Shall I go deeper on X or move on to evaluation?" It shows control, and lets the interviewer steer you to what they want to assess.

**The diagram:** draw early, keep it simple, label the arrows with what flows, and mark trust boundaries and where data leaves the tenant (Chapters 30 and 33).

## 2. Mock 1: system design, with critique

**Prompt:** "Design an AI assistant that helps a bank's call-centre agents answer customer questions."

**Candidate (condensed), with critique:**

> **C:** "Before designing, a few questions. Do agents use it live on calls or after? Which languages? Can it see account data or only product documents? Any regulatory constraints on where data goes?"

✅ *Strong: four questions, each of which changes the design (latency budget, multilingual retrieval, tool access and security, residency). Chapter 34's "questions whose answers change the design".*

> **Interviewer:** "Live on calls. English, Hindi, Tamil. Read-only balance and card status after the customer is verified. Data must stay in India."
>
> **C:** "Success: handle time down 15% at equal accuracy; per-language correctness on a 150-question eval set built with senior agents; zero financial advice beyond policy. Constraints: RBI and DPDP; core banking via read-only APIs."

✅ *Metrics with numbers and a guardrail. ⚠️ "15%" should be framed as a hypothesis to validate with a baseline (Chapter 39). A good interviewer might ask "why 15?"*

> **C:** "Architecture: RAG over product documents, pre-filtered by product and permissions; two read-only tools behind verification; no write actions. Not an agent: the steps are known. Streaming answers with citations into the agent's desktop."

✅ *Simplest rung, with the reason; no autonomy where none is needed (Chapter 34's ladder). Citations; workflow placement (Chapter 40).*

> **Interviewer:** "Go deep on retrieval."
>
> **C:** "Hybrid search plus a multilingual reranker, because keyword search can't match Hindi queries to English documents (Chapter 17 saw this). The main failure mode is the wrong product variant, so I'd extract the product from the question and filter on it. I'd measure recall@5 per language and per product on the eval set, and expect weak spots in Tamil until we have enough Tamil questions."

✅ *A depth signal: names a specific failure mode, a fix, and how it would be measured per segment. Honest about the weak segment.*

> **C:** "Safety: a guardrail against financial advice and outcome promises, measured for catch and false-positive rates per language; verification before any account data; no account data in logs. Estimates: 2,000 agents, about 1 request per second at peak, about 3 in flight; cost per answer from tokens. Rollout: one team with a control group, staggered start, a CI eval gate. First two weeks: build the eval set with senior agents and measure the current handle time."

✅ *Covers safety, privacy, estimates and rollout, all specific. ⚠️ Missing: what happens when retrieval finds nothing (a refusal or escalation path), and the fallback if the model provider is down (Chapter 32). Both are worth a sentence.*

**Overall:** a strong answer. Structured, simplest rung, specific evaluation, honest about weak segments. The two gaps are common: the "nothing found" path, and degraded modes.

## 3. Decomposition and case rounds

**What they are.** Third-party prep guides describe Palantir's decomposition round, and similar rounds elsewhere, as "an open-ended, collaborative session" with a deliberately vague real-world problem, usually 45–60 minutes, where "Interviewers score how you move toward a solution, not whether you reach a specific one." The same guide lists "Jumping straight to a solution" as "The single most common failure" ([Aced, formerly Exponent, "How to Answer Decomposition Interview Questions," 2026](https://www.aced.io/blog/decomposition-interview)). *(A prep site's description, not Palantir's; candidate-reported formats vary.)*

**Example prompts from that guide:** reducing a city's emergency response times given call, traffic and ambulance GPS data; a regional bank unifying fraud detection across three legacy systems ("scope the first 90 days"); diagnosing a product launch that missed its revenue target by 40%.

**An approach (this book's, consistent with Chapters 34 and 38):**
1. **Restate the problem** in one sentence, and confirm the goal and who owns it.
2. **Clarify:** users, current process, data available, constraints, what success means, time horizon.
3. **Decompose into parts that don't overlap** (MECE): for fraud across three legacy systems, that's data integration, detection logic, investigator workflow, governance and measurement.
4. **Make assumptions explicit,** and say which you'd check first.
5. **Estimate where it matters:** volumes, costs, effects (Chapter 34's maths).
6. **Prioritise:** value × feasibility × risk (Chapter 38), and explain why one part comes first.
7. **Recommend a plan:** first 2 weeks, first 90 days, with measurable milestones and a kill criterion.
8. **Name the risks and trade-offs,** and what would change your mind.

**Mock 2 (condensed), a case round:** "A regional bank wants to unify fraud detection across three legacy systems. Scope the first 90 days."

> **C (strong pattern):** "Goal: catch more fraud with fewer false alerts, across three systems that don't talk to each other? Who owns fraud losses, and what's measured today: losses, alert volume, investigator time? Let me split it into five parts: data access and a shared customer key; detection; the investigator workflow; governance and model-risk review; and measurement. I'd assume the data is the bottleneck, as it usually is (Chapter 41's access critical path), so weeks 1–2 are discovery, access requests and a baseline of current alerts and losses. Weeks 3–6: a joined dataset for one product line and a simple rules-plus-model baseline, measured against investigators' labels. Weeks 7–12: a pilot with one investigator team, a control group, and a false-positive budget agreed with them. Kill criterion: if we can't join the systems on a customer key by week 6, re-scope to the largest system alone."

✅ *Restates, clarifies with business owners and metrics, decomposes cleanly, makes an explicit assumption, plans by risk, sets measurable milestones and a kill criterion. ⚠️ Could add a rough volume estimate (alerts per day) to size investigator workload.*

## 4. Customer role-play rounds

**What happens:** the interviewer plays a stakeholder: an enthusiastic CEO, a sceptical operations head, a compliance officer, an angry customer whose launch slipped. You're assessed on discovery, honesty, judgement and relationship skills (Chapters 38 and 42).

**Mock 3 (condensed), a difficult stakeholder:** the interviewer plays a bank's CEO: "Our competitor launched an AI that approves personal loans instantly. I want ours live next quarter. Can you do it?"

> **C:** "I can see why: speed matters for customers. Can I ask what you'd want 'instant' to achieve? More approvals, lower cost, a better experience?"
>
> **CEO:** "All of it. And we can't fall behind."
>
> **C:** "Understood. Two things I'd want to protect you from: an AI approving loans on its own creates regulatory and fairness risk, and RBI's expectations for AI in lending would need your risk and compliance teams' view, so I'd confirm that with them rather than guess. What I can propose for next quarter is instant *pre-assessment*: the AI gathers documents, checks completeness and drafts the credit memo in minutes, and your credit officers decide. That cuts the wait substantially while a human owns the decision. In parallel, we'd measure where automated decisions could be safe, for which segments, with what error rates, so you can decide on more automation with evidence."
>
> **CEO:** "My competitor doesn't have humans in the loop."
>
> **C:** "Maybe not, and they may also be carrying risk you don't want. I'd rather you launch something fast that holds up in front of the regulator and your board. If the pilot shows a segment where automated decisions are accurate and fair, we can propose expanding there with the evidence in hand."

✅ *Starts with curiosity about the goal; names the risk without lecturing; defers the legal interpretation to the customer's experts; offers a fast, safe alternative ("not that way, but this way," Chapter 42); keeps the CEO's goal central; proposes evidence-based expansion. ⚠️ Could close with a concrete next step ("Could we meet your credit head and compliance lead this week to scope it?").*

**Failure patterns in role-plays:** agreeing to everything (promising unsafe autonomy); lecturing (winning the argument, losing the customer); vagueness ("it depends") without a proposal; ignoring the other stakeholders (compliance, operations, users); no next step.

## 5. What interviewers listen for

Prep sites describe signals such as clarifying before solving, finding natural boundaries between subproblems, handling edge cases, making assumptions explicit, reasoning about trade-offs, communicating under pressure, and thinking about the end user (Aced's list for decomposition rounds). This book's design chapters add AI-specific signals:

| Signal | Strong | Weak |
|---|---|---|
| Problem framing | Questions that change the design; the owner and metric named | Jumps to architecture |
| Judgement | The simplest rung, trade-offs named, no unnecessary autonomy | Buzzword stacks; autonomy for show |
| Evaluation | Expert-built golden sets per segment; online signals; gates | "We'll test it" |
| Safety and privacy | Specific guardrails, threat model, data flow | Not mentioned, or generic |
| Practicality | Estimates, costs, rollout, degraded modes | No numbers; no failure handling |
| Communication | Structure, time checks, a diagram, a calm narration | Monologue; silence; no diagram |
| Customer skill | Curiosity, honest limits, options, next steps | Agreeing to everything, or lecturing |

## 6. Practising, and the limits of AI graders

**Practise with humans first:** a friend or colleague playing interviewer or customer, a timer, and a recording to review. Use the case library (Chapters 35–37) and the interview corners throughout the book (collected in Appendix E).

**Can an AI grade your practice answers?** We tested this. We wrote six answers to the bank call-centre prompt, with quality levels set by construction against this chapter's signals: strong (A); the same content padded to nearly twice the length (E); good architecture with no clarification (C); clarifying questions only, with a thin design (D); a buzzword stack with autonomous refunds (B); and a vague two-liner (F). A local model (Qwen2.5-3B) scored each 8 times (temperature 0.7), with and without a rubric listing the signals.

| Answer | Our score (by design) | Grader with rubric (mean, sd) | Grader without rubric |
|---|---|---|---|
| A: strong (125 words) | 9 | 7.9 (0.3) | 7.5 |
| E: strong, padded (226 words) | 9 | 7.9 (0.3) | 7.2 |
| C: no clarification | 6 | 5.0 (0.0) | 5.1 |
| D: clarifying questions only | 4 | **5.5** (0.7) | 3.9 |
| B: buzzwords, unsafe autonomy | 3 | **2.1** (0.3) | 3.4 (1.6) |
| F: vague | 2 | **3.9** (0.3) | 3.9 |

Rank agreement with our scores: Spearman **0.88**, with or without the rubric.

**What it means for your practice:**
- **Useful for ordering:** the grader separated strong from weak answers, and didn't reward padding.
- **Not useful for absolute scores:** it compressed the scale. Your "7.9" may be excellent, and a "3.9" may be poor.
- **It rewards rubric words:** listing clarifying questions scored well with the rubric even without a design. Don't optimise for the grader's keywords.
- **Without a rubric, its scores were noisier** on the most problematic answer (sd 1.6 on the buzzword answer).
- **Calibrate it (Chapter 27):** score three of your answers with a human mock interviewer, compare, and adjust your reading of the grader. *(One small model, six constructed answers; an illustration, not a general result.)*

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Opening | **Clarify 3–5 questions that change the design** | Start drawing | Always | The interviewer insists on a given scope | Designing the wrong system |
| Architecture | **The simplest rung, with trade-offs** | The most sophisticated | Default | Evidence demands more | Reads as poor judgement (buzzword answer 2.1/10) |
| Time | **Time checks at ~10/20/30 min** | Monologue | Always | Never | Running out before eval and safety |
| Case rounds | **Restate, MECE parts, assumptions, plan with milestones** | Jump to a solution | Always | Never | "The single most common failure" (prep guide) |
| Role-play | **Curiosity, honest limits, options, next step** | Agree, or lecture | Always | Never | Unsafe promises, or a lost customer |
| Practice | **Human mocks + a calibrated AI grader** | An AI grader alone | Regularly | Quick self-checks | Compressed scores and keyword-gaming |

## Anvaya Labs: the final-round case

*Anvaya Labs and the candidates are fictional.*

Anvaya's final round for the Pune FDE role pairs a system design prompt ("an assistant for a TPA's claims staff") with a 20-minute role-play: you play Rajesh-like "Mr Rao", a claims head who wants "full automation of claim approvals by Diwali".

**Candidate R** asks four design-changing questions, proposes RAG plus a triage workflow with adjuster approval, and goes deep on extraction failure modes from phone photos. In the role-play, R asks what "full automation" is meant to achieve, proposes instant pre-assessment with human approval plus a measured path to automating simple claims, and closes with "Could we review last month's claims together on Thursday to find the safest claim types?" The panel notes: excellent judgement and customer skills; a slightly thin estimate section.

**Candidate T** draws a multi-agent architecture with autonomous approvals in the first five minutes. Pressed on evaluation, T mentions "accuracy metrics". In the role-play, T agrees to the Diwali deadline. The panel notes: strong enthusiasm, risky judgement. No hire for this role, with feedback offered on the simplest-rung principle.

The panel recommends R for an offer (Chapter 51 picks up the negotiation).

## Build spec: A mock-interview practice kit

- **Goal:** practise design, case and role-play rounds until the frameworks feel natural, with feedback you can trust.
- **Deliverables:**
  1. Ten timed design mocks (45 minutes each) from Chapters 35–37's cases, recorded, each scored against the §5 signals by you and, for at least three, by a human.
  2. Five case-round mocks with a written "first 90 days" plan each.
  3. Five role-plays with a partner playing a difficult stakeholder (an eager CEO, a sceptical operations head, a cautious compliance officer, an angry user, an IT gatekeeper).
  4. An AI-grader setup with a rubric, calibrated against your human-scored mocks (report rank agreement and the score compression you see).
  5. A one-page "my patterns" sheet: your recurring gaps (e.g. no degraded mode, thin estimates) and fixes.
- **Acceptance criteria:**
  - [ ] Every mock reaches evaluation and safety within 40 minutes
  - [ ] Every case plan has milestones and a kill criterion
  - [ ] Every role-play ends with a concrete next step
  - [ ] AI-grader calibration reported, and grader scores read relative to the human ones

**Hand this to your coding agent:**
```text
Create mock-kit/ (Python 3.12). prompts/: 10 design prompts, 5 case prompts, 5 role-play briefs (stakeholder, goal,
hidden concern). timer.py: a CLI that announces the 45-minute phases (clarify, data, architecture, deep dive, eval/safety/
cost, rollout) and time checks. grade.py: score a transcript or notes file against signals.yaml with an LLM via my
gateway (JSON score per signal + overall), N samples, mean and sd; calibrate.py: compare with my human scores (Spearman,
mean difference per signal) and print how to read grader scores. patterns.md template for recurring gaps.
```

## Mental game

These rounds feel like performances, so treat them as working sessions. Be curious about the problem, think aloud, and collaborate with the interviewer as you would with a customer's architect. When a role-played stakeholder pushes, remember that the "right answer" is rarely yes or no. It's a better option, explained respectfully, with a next step. And don't over-trust any score, including an AI grader's or your own mood after a round. Review the recording, find one pattern to fix, and practise it.

## Interview corner

1. **"Design an AI assistant for a bank's call-centre agents."** *Outline:* §2's mock, including the two gaps (the nothing-found path, degraded modes).
2. **"A regional bank wants to unify fraud detection across three legacy systems. Scope the first 90 days."** *Outline:* §3's mock: restate, MECE parts, explicit assumptions, risk-ordered plan, milestones, kill criterion, a volume estimate.
3. **"Our CEO wants AI to approve loans instantly next quarter."** *Outline:* §4's mock: curiosity, risks without lecturing, the customer's experts on regulation, a fast safe alternative, evidence-based expansion, a next step.
4. **"Design a system to process 2 million archived claim pages."** *Outline:* Chapter 37's case 4: page triage, queues, idempotent workers, batch APIs, sampled audits, estimates.
5. **"You've got 10 minutes left and haven't covered evaluation. What do you do?"** *Outline:* say so, summarise the eval plan and safety in two minutes each, name the rollout gate, and ask what the interviewer wants to probe.

## Checklist

- [ ] I can run the design framework in 45 minutes, with time checks and a simple diagram.
- [ ] I open every design and case with questions that change the answer.
- [ ] My case plans have MECE parts, explicit assumptions, milestones and a kill criterion.
- [ ] In role-plays, I discover, give honest limits, offer options and close with a next step.
- [ ] I practise with humans, and use AI graders only after calibrating them.

## Key takeaways

- **Design, case and role-play rounds test the FDE's core: judgement with customers.**
- **Run the framework in 45 minutes:** clarify → metrics → constraints → data → simplest architecture → deep dive → eval/safety/cost → rollout.
- **Case rounds:** restate, decompose into parts that don't overlap, state assumptions, plan by risk with milestones. Prep guides call jumping to a solution the most common failure.
- **Role-plays:** be curious, honest about limits, offer a better option and a next step. Never promise unsafe autonomy.
- **AI graders ranked answers broadly correctly (ρ 0.88) and ignored padding,** but compressed scores and rewarded rubric keywords (a clarify-only answer: 5.5 vs 4). Calibrate before trusting them.

## Answers to "Pause and think"

This chapter's checks are the mocks and the Interview corner. Record yourself answering prompt 1 before reading §2's critique, then compare.

## What's next

Chapter 50 covers the behavioural and values round: the stories interviewers ask for (failure, conflict, pushback, ambiguity, customer obsession, ethics), how to structure them, and how to prepare a story bank from your own work and this book's projects.

## Sources

- [Aced (formerly Exponent), "How to Answer Decomposition Interview Questions: The Definitive Guide (2026)"](https://www.aced.io/blog/decomposition-interview): the round's description, typical length, evaluation signals, common mistakes and example prompts. Read this session (redirected from tryexponent.com). A third-party prep site, not an official Palantir description.
- Other candidate-reported and prep-site descriptions of Palantir's FDSE loop, found via search (e.g. [Scaler](https://www.scaler.com/topics/palantir-fde-interview), [Blind threads](https://www.teamblind.com/post/advice-wanted-palantir-fdse-interview-decomp-round-1ffoysoz)). ⚠ unverified link (not read this session; formats vary).
- Chapters 17, 27, 32, 34–39 and 42 for the frameworks, case library, evaluation, discovery, metrics and communication techniques used in the mocks.
- **Measurement (this session, Apple M4):** six constructed answers to one design prompt, with quality set by construction against this chapter's signals; Qwen2.5-3B-Instruct (4-bit, temperature 0.7, seeds 0–7) scoring 1–10 in JSON, with and without a rubric; mean and standard deviation per answer; Spearman rank correlation with our scores via SciPy.
