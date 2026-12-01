# Chapter 34: The AI System Design Framework

> **In one minute:** Parts II–IV gave you the parts: models, prompts, retrieval, agents, evaluation, observability, guardrails, security, cost, reliability and privacy. This chapter gives you the **order to use them in**, a repeatable framework for designing any AI system, whether in a 45-minute interview or a customer design review. There are eleven steps: clarify → users and success metrics → constraints → data → high-level architecture → deep dive → evaluation → safety, security and privacy → cost and latency → rollout → iteration. Each step has a few questions that matter, and each points back to the chapter with the detail. The chapter also teaches **back-of-envelope maths** for LLM systems, and we checked it against measurements. Using two calibrated rates (prefill **372 tokens/s** and decode **41 tokens/s** for a 3B model on our laptop), a simple formula predicted the mean latency of 22 real requests at **1.07 s against 1.05 s measured**. Individual predictions, however, were off by **30%** when the output length wasn't known. Estimates are good for capacity and cost, and poor for individual latencies or tails. You'll also learn how to draw the diagram, how to narrate trade-offs, what interviewers listen for, and the mistakes that sink most designs.

**You will be able to:**
- Run the 11-step framework on any AI design question, spending time where it matters.
- Turn a vague brief into users, success metrics and constraints you can design against.
- Choose the simplest architecture that meets the need (prompt, RAG, workflow, agent, fine-tune), and defend it.
- Do back-of-envelope estimates for traffic, concurrency, tokens, cost and latency, and know their error bars.
- Draw a clear diagram, narrate trade-offs, and avoid the common design mistakes.

**Key terms:**
- **Functional / non-functional requirements:** what the system must do, and how well (latency, availability, cost, compliance).
- **Success metrics:** business outcomes (handling time, deflection), quality metrics (correctness per segment), and operational metrics (p95 latency, cost per task).
- **Architecture ladder:** prompt → RAG → workflow → agent, with fine-tuning as a side option, climbed only as far as needed.
- **Workflow vs agent:** "systems where LLMs and tools are orchestrated through predefined code paths" vs systems where "LLMs dynamically direct their own processes and tool usage" (Anthropic).
- **Back-of-envelope estimate:** a quick calculation from a few rates and assumptions, used to size a design.
- **Prefill / decode rate:** tokens per second processed for the input, and generated for the output.
- **Little's law:** average requests in flight = arrival rate × average time in the system.
- **Deep dive:** the part of the design you examine in detail. Choose the riskiest or most interesting component.
- **Trade-off narration:** saying aloud what you chose, what you gave up, and when you'd choose differently.

## Mind map

```mermaid
mindmap
  root((AI system design))
    Clarify
      Who what why
      Scope in and out
    Users and metrics
      Business outcome
      Quality per segment
      Latency and cost
    Constraints
      Data and residency
      Compliance
      Budget and team
      Integration
    Data
      Sources and freshness
      Access and PII
      Quality
    Architecture
      Simplest that works
      Prompt RAG workflow agent
      Fine tune if needed
    Deep dive
      Riskiest component
    Evaluation
      Golden set
      Online signals
    Safety
      Guardrails
      Security
      Privacy
    Cost and latency
      Back of envelope
      Levers
    Rollout
      Gates
      Canary
    Iterate
      Failure to eval loop
```

## Why this matters for an FDE

System design is the FDE's daily work, not just an interview round. Every engagement starts with a vague brief ("we want AI for claims"), and you must turn it into a design that a CIO funds, a CISO approves, a compliance officer signs and a team can build in weeks. A framework stops you from jumping to the architecture before you know the users, from forgetting evaluation until the end, or from discovering a residency constraint after the design is drawn.

In interviews, the framework is what separates candidates. Many people can name RAG, agents and vector databases. Fewer can ask the clarifying question that changes the design, estimate the load, pick the simplest architecture, explain how they'd know it works, and say what would make them change their mind. That's what this chapter trains.

> **Common misconception:** "A good AI design uses the most capable architecture: agents, multi-agent, fine-tuning." → Anthropic's guidance is the opposite: "we recommend finding the simplest solution possible, and only increasing complexity when needed." Designs fail more often from unnecessary complexity than from missing sophistication. Start at the bottom of the ladder and climb only with evidence.

## 1. The framework at a glance

```mermaid
flowchart TD
    S1["1 Clarify<br/>problem, scope, who asks"] --> S2["2 Users and success metrics"]
    S2 --> S3["3 Constraints<br/>data, residency, compliance, budget, team"]
    S3 --> S4["4 Data<br/>sources, access, quality, PII"]
    S4 --> S5["5 High-level architecture<br/>simplest that works"]
    S5 --> S6["6 Deep dive<br/>riskiest component"]
    S6 --> S7["7 Evaluation<br/>offline and online"]
    S7 --> S8["8 Safety, security, privacy"]
    S8 --> S9["9 Cost and latency<br/>estimates and levers"]
    S9 --> S10["10 Rollout<br/>gates, canary, rollback"]
    S10 --> S11["11 Iteration<br/>feedback and failure-to-eval loop"]
    S11 -. "new requirement or failure" .-> S2
```

**A suggested time split for a 45-minute design interview:** about 5–8 minutes on steps 1–3 (clarify, metrics, constraints), 2–3 on data, 8–10 on the architecture and diagram, 10 on the deep dive, and 10–12 on evaluation, safety, cost and rollout, leaving a few minutes for questions. Adjust to the interviewer's cues. If they push into one area, follow them. *(This split is a working guide, not a standard.)* In a customer design review, the same steps become the sections of a design document (Appendix D).

**Mapping to industry frameworks.** Cloud providers' architecture guidance covers the same ground from a different angle. AWS's Generative AI Lens is organised around the Well-Architected pillars (operational excellence, security, reliability, performance efficiency, cost optimisation, sustainability) and the "lifecycle stages of scoping, model selection, customization, development, deployment, and continuous improvement" ([AWS Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html), Nov 2025). Microsoft's AI workload guidance "focuses on the architectural challenges of designing AI workloads, including non-deterministic functionality, data and application design, and operations" ([Azure Well-Architected, AI workloads](https://learn.microsoft.com/en-us/azure/well-architected/ai/)). When the customer uses one of these clouds, map your design to its framework in the review. It shows you speak their language.

## 2. Steps 1–3: clarify, users and metrics, constraints

**Step 1: Clarify.** Restate the problem in one sentence, and confirm it. Then ask:
- Who uses it, and in what moment of their work? (An adjuster on a call, or a back-office reviewer in a queue?)
- What happens today without it? What does it cost, and how long does it take?
- What's in scope for the first release, and what's explicitly out?
- Who decides whether it succeeded?

**Step 2: Users and success metrics.** Define three layers, with numbers where possible:
- **Business:** for example, triage time down 30% at equal accuracy (Chapter 02's G3 criteria), or call deflection.
- **Quality:** correctness per segment (language, product), refusal correctness, guardrail catch and false-positive rates (Chapters 27 and 29).
- **Operational:** time to first token at p95, availability, cost per task (Chapters 31 and 32).

**Step 3: Constraints.** These often decide the design before any architecture discussion:
- **Data and residency:** where data may be processed (Chapter 08), and which models are available there.
- **Compliance:** DPDP, sector regulators, and approvals needed (Chapter 33).
- **Integration:** identity, systems of record, network (Chapter 09).
- **Scale and latency:** users, peak traffic, response-time needs.
- **Budget and timeline:** what the pilot can cost; when it must show value.
- **Team:** who will run it after you leave (Chapter 40).

A good clarifying question is one whose answer changes the design. "Can data leave India?" changes the model menu. "Do adjusters need answers during live calls?" changes the latency budget. "Will the AI ever submit decisions?" changes the oversight design.

## 3. Step 4: Data

**Questions:** what sources exist (documents, databases, APIs), in what formats (scanned PDFs, Chapter 18), in which languages, with what freshness and versioning (Chapter 16), with what access rules (Chapter 17's permission filters), containing what personal data (Chapter 33), and of what quality? Who owns each source? Is there labelled data for evaluation, or do experts need to create it (Chapter 27)?

Data problems are the most common reason AI projects slip. Chapter 28's missing Arogya Senior documents and Chapter 18's scanned bills are typical. Name the data risks early in the design.

## 4. Step 5: High-level architecture, climbing the ladder

**Core idea:** choose the lowest rung that meets the requirements, and say why the rung below isn't enough.

| Rung | Use when | Example | Chapter |
|---|---|---|---|
| **Single prompt** (with structured output) | The task needs only the input and general knowledge | Classifying an email's intent; extracting fields from a form | 13, 14 |
| **RAG** | Answers depend on documents the model doesn't know | Policy Q&A over wordings and SOPs | 15–17 |
| **Workflow** ("predefined code paths") | The steps are known; each step may use an LLM | Claim intake: OCR → extract → validate → route | 18, 23, 25 |
| **Agent** (LLM "dynamically direct[s] their own processes and tool usage") | Steps vary by case, and open-ended tool use adds value | Investigating an unusual claim across systems | 22–26 |
| **Fine-tuning** (side option) | Consistent format or style, or a cheaper small model, after prompting and RAG fall short | A small model for high-volume classification | 19 |

(Workflow and agent definitions from [Anthropic, "Building effective agents"](https://www.anthropic.com/engineering/building-effective-agents), Dec 2024.)

**Drawing the diagram.** Draw boxes for users and channels, the gateway and auth, the orchestration (RAG pipeline, workflow or agent), data stores (index, systems of record), the model endpoints, guardrails, and telemetry, with arrows labelled by what flows. Mark the trust boundaries (Chapter 30) and the data that leaves the tenant (Chapter 33). Keep it to around a dozen boxes, because detail belongs in the deep dive.

**Narrate the trade-offs as you draw:** "I'm using a workflow rather than an agent for intake, because the steps are fixed, and a workflow is easier to test and cheaper. I'd reconsider if the cases vary a lot." One sentence per choice, naming the alternative and when you'd switch.

## 5. Step 6: The deep dive

**Core idea:** go deep on the component most likely to fail, or the one the interviewer cares about. Don't spread evenly.

**Typical deep dives, with what to cover:**
- **Retrieval** (Chapters 15–17): chunking, hybrid search, reranking, metadata and permission filters, versioning, evaluation (recall@k).
- **Agent loop** (Chapters 22–26): tools and their scopes, the stopping rule, step limits, approvals, durable state, failure handling.
- **Extraction** (Chapters 14 and 18): OCR choice, schemas, validation, confidence and human review.
- **Multilingual handling** (Chapters 21 and 28): language detection, per-language evaluation, the model's weak segments.
- **Serving** (Chapters 20 and 31): self-hosting, batching, caching, routing.

Show the numbers you'd expect, and how you'd check them: "Hybrid search plus a reranker should lift recall@5. On our corpus it moved from X to Y (Chapter 17), and I'd re-measure on the customer's documents in week 2."

## 6. Steps 7–8: Evaluation, safety, security and privacy

These steps separate a design from a demo. Cover them briefly but specifically.

- **Evaluation (Chapters 27–28):** a golden set built with domain experts, stratified by segment; programmatic checks plus calibrated judges; acceptance thresholds agreed in advance; online signals (feedback, refusals, sampled judging); the failure-to-eval loop.
- **Safety (Chapter 29):** the customer's hard rules as testable guardrails, layered, with catch and false-positive rates; refusal design; human oversight for decisions that affect people.
- **Security (Chapter 30):** the threat model, the lethal trifecta broken, least-privilege tools, output sanitisation, red-team suite.
- **Privacy (Chapter 33):** the data-flow diagram, minimisation in prompts and logs, residency, retention, deletion with lineage.

A sentence each is enough in an interview, *if* each sentence is specific. "We'll evaluate it" isn't. "A 120-question golden set labelled by two adjusters, kappa-checked, broken down by language, with a CI gate" is.

## 7. Step 9: Back-of-envelope maths for LLM systems

**Core idea:** a few formulas and a few measured rates are enough to size most designs. Know their error bars.

**The formulas:**
1. **Average traffic:** requests per second = monthly volume ÷ working seconds in the month. **Peak** = average × a peak factor (from the customer's data; assume 3–5× if unknown, and say so).
2. **Concurrency (Little's law):** requests in flight = arrival rate × time per request.
3. **Tokens per minute:** requests per minute × tokens per request (input and output, separately), times calls per task for workflows and agents. Compare with provider quotas (Chapter 31).
4. **Cost per task:** calls × (input tokens × input price + output tokens × output price), with caching and batch discounts (Chapter 31).
5. **Latency of one model call:** ≈ input tokens ÷ prefill rate + output tokens ÷ decode rate (+ network and queueing).

**Checking formula 5 against measurements.** On our laptop (Qwen2.5-3B, 4-bit, llama.cpp), we calibrated two rates: **prefill about 372 tokens/s** (a 2,699-token prompt) and **decode about 41 tokens/s** (300 tokens of output). Then we predicted the latency of 22 real RAG requests (mean 188 input tokens, median output 22 tokens):

| Prediction method | Mean predicted | Mean measured | Per-request error |
|---|---|---|---|
| Actual output length known | 1.07 s | 1.05 s | **5%** |
| Output length unknown (the mean, 23 tokens, used for all) | 1.07 s | 1.05 s | **30%** |
| Worst case (max_tokens = 120) | 3.45 s | max measured 1.79 s | An upper bound |

The formula predicts **averages** well, which is what capacity and cost planning need. It predicts **individual requests and tails** poorly, because output length varies (here from 3 to 51 tokens). For p95 targets, use a measured output-length distribution, or the max_tokens bound, and then measure.

**A worked example: Sahyadri policy Q&A at 10×** (assumptions stated; volumes fictional, from Chapter 31):
- 330,000 questions a month, over 22 working days × 9 hours ≈ **0.46 requests/s on average**. With an assumed 4× peak factor ≈ **1.9 requests/s**.
- Little's law at 1.5 s per request: about **3 requests in flight** at peak. That's small, so concurrency isn't the risk here.
- Tokens at peak: 1.9 × 60 × 2,100 ≈ **233,000 input tokens/min** and 1.9 × 60 × 150 ≈ **17,000 output tokens/min**. Compare with the deployment's quota (Chapter 31). That *can* be a risk on settlement day (Chapter 32).
- Claims triage: 4,000 claims a month × 7 calls ≈ 28,000 calls, about **140 per working hour**. Batchable where it isn't urgent.

**State your assumptions aloud,** round generously, and say which number you'd measure first. In interviews, the reasoning earns more credit than the precision.

## 8. Steps 10–11: Rollout and iteration

- **Rollout (Chapter 32, and Chapter 40 for the delivery side):** the POC → pilot → production gates with criteria (Chapter 02); a pilot cohort; a release manifest, a CI eval gate, shadow and canary; rollback; training and change management for users.
- **Iteration (Chapters 27 and 28):** weekly triage of failures into eval cases; a monthly golden-set refresh; telemetry by segment; a product feedback loop to your own company (Chapter 43).

End the design with "what I'd do in the first two weeks", the riskiest assumptions and how you'll test them. It shows you can execute, not just draw.

## 9. What interviewers listen for, and common mistakes

**Signals that usually count** (from experience across interview loops; companies differ):
- **Problem framing:** clarifying questions that change the design; explicit scope.
- **Structure:** a visible, logical order, and time managed well.
- **Judgement:** the simplest architecture that works, with trade-offs named.
- **Depth:** one component explained thoroughly, with failure modes and numbers.
- **Evaluation and safety:** how you'd *know* it works, and how it fails safely.
- **Practicality:** cost, latency, operations and rollout. Could this actually ship?
- **Communication:** a clear diagram, a calm narration, and responsiveness to hints.

**Common mistakes:**
1. **Jumping to the architecture** before clarifying users and constraints.
2. **Over-engineering:** multi-agent systems and fine-tuning where RAG or a workflow would do.
3. **No evaluation plan,** or "we'll test it" with no specifics.
4. **Ignoring the data:** assuming clean, complete, accessible documents.
5. **Forgetting constraints:** residency, compliance and integration surface late, and break the design.
6. **No numbers:** no estimate of load, cost or latency.
7. **Treating the LLM as reliable:** no guardrails, no fallbacks, no human oversight.
8. **Ignoring the interviewer:** missing hints to go deeper or move on.

> **Pause and think (1):** An interviewer says, "Design an AI assistant for a bank's call-centre agents." Write your first three clarifying questions, the ones whose answers would most change your design.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Starting point | **Clarify users, metrics, constraints** | Draw the architecture | Always | Never | A design for the wrong problem, or one that breaks a constraint |
| Architecture rung | **The lowest that meets the need** | The most capable | Default | Evidence shows the lower rung fails | Complexity, cost and fragility |
| Deep dive | **The riskiest component** | Even coverage | Always | The interviewer asks for breadth | Shallow everywhere; no depth signal |
| Estimates | **Formulas + stated assumptions + error bars** | No numbers, or false precision | Always | Never | Undersized quotas, or unconvincing designs |
| Latency targets | **Measured distributions for p95** | Mean-based formula | Tail-sensitive SLOs | Capacity and cost planning | Missed p95 (30% per-request error with unknown output length) |
| Design artefact | **A one-page template, then a design doc** | Free-form slides | Customer reviews, interviews | Quick internal sketches | Missed sections (eval, privacy, rollout) |

## Sahyadri Mutual: the whole architecture, through the framework

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

At the week-6 architecture review, just after the pilot gate (G2, Chapter 02) and before production planning, Meera asks you to present the full Sahyadri design on one page, using the same framework the team will use for future use cases. Here is the summary.

**1–3. Clarify, metrics, constraints.** Three use cases: agent-assist policy Q&A, health-claims intake and triage, and a multilingual claim-status voice line. Users: a pilot of 25 agents and call-centre staff (Q&A) and 10 adjusters (triage), then all branches; policyholders (voice). Success: triage time down 30% at equal accuracy, weekly use by 70% of the cohort, correctness per language above the agreed thresholds, and zero outcome promises (Chapters 02, 27 and 29). Constraints: processing inside Sahyadri's Azure tenant in South India, no public endpoints (Chapter 08); DPDP and IRDAI (Chapter 33); Entra identity and SharePoint permissions (Chapter 09); a legacy Java claims portal (Deepak's).

**4. Data.** Policy wordings and SOPs (versioned, Chapter 16); scanned bills and discharge summaries (Chapter 18); claims records via a read-only adapter; English, Hindi, Marathi and code-mixed input.

**5. Architecture.**

```mermaid
flowchart LR
    subgraph Users
      ADJ["Adjusters (Teams)"]
      CC["Call-centre staff"]
      PH["Policyholders (voice)"]
    end
    subgraph Tenant["Sahyadri Azure tenant, South India"]
      GW["Gateway: Entra auth, limits,<br/>retries, fallback (Chapter 32)"]
      QA["Policy Q&A: RAG<br/>(hybrid + rerank, Chapter 17)"]
      WF["Claims intake workflow<br/>OCR, extract, validate (Chapter 18)"]
      AG["Triage agent, durable,<br/>human approval (Chapter 25)"]
      VB["Voice pipeline<br/>ASR, TTS (Chapter 21)"]
      GR["Guardrails (Chapter 29)"]
      IDX["Vector + keyword index"]
      MCP["MCP: claims read-only (Chapter 24)"]
      OBS["Telemetry + evals (Chapters 27, 28)"]
      SH["Self-hosted fallback model (Chapter 20)"]
    end
    LLM["Hosted model endpoint<br/>(regional)"]
    CP["Claims portal (legacy)"]
    ADJ --> GW
    CC --> GW
    PH --> VB --> GW
    GW --> QA --> IDX
    GW --> WF --> AG
    AG --> MCP --> CP
    QA --> GR
    AG --> GR
    GR --> LLM
    GR -. "fallback" .-> SH
    QA --> OBS
    AG --> OBS
```

The rungs chosen: **RAG** for Q&A, a **workflow** for intake (fixed steps), and an **agent** only for triage reasoning across claim history, with every decision approved by an adjuster. No fine-tuning yet; a small-model router came only after the evidence (Chapter 31).

**6. Deep dive (the review's choice): triage.** Durable workflow state; a tool-less extraction step feeding schema fields to the agent (Chapter 30); read-only claims access; approvals; step limits; per-language evaluation.

**7–9. Evaluation, safety, cost.** A 120-case Q&A golden set and 150 claim documents with adjuster labels (Chapter 27); guardrails with measured rates (Chapter 29); a security review (Chapter 30); a data-flow diagram and deletion lineage (Chapter 33); cost per question and per claim, with the 10× projection (Chapter 31).

**10–11. Rollout and iteration.** The G2 → G3 gates; release manifests, a CI gate and a canary by branch (Chapter 32); weekly triage of failures into eval cases (Chapter 28).

Meera's reaction: "This is the template for every AI project we do from now on." Deepak asks for a copy for the IT architecture board.

## Build spec: A reusable one-page design template

- **Goal:** create a one-page design template you can use in interviews and customer reviews, then fill it in for two designs.
- **Deliverables:**
  1. The template (Markdown), with the 11 steps as sections and prompt questions under each (below). It becomes part of Appendix D.
  2. A back-of-envelope calculator (a spreadsheet or Python): volume → average and peak rps → concurrency → tokens per minute → cost per month, plus the prefill/decode latency formula with *your* measured rates.
  3. Two completed designs: your Chapter 16–33 assistant, and one new problem (for example, "an AI assistant for a bank's call-centre agents"), each with a Mermaid diagram.
- **Acceptance criteria:**
  - [ ] Every section filled, including evaluation, safety, privacy, cost and rollout
  - [ ] Estimates with stated assumptions, and one measured rate
  - [ ] A trade-off sentence for each architectural choice
  - [ ] A "first two weeks" plan naming the riskiest assumptions
  - [ ] Timed practice: present one design aloud in 40 minutes

**The template:**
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

**Hand this to your coding agent:**
```text
Create design-kit/: template.md (the 11-section one-page template above); estimator.py with functions avg_rps(monthly,
days, hours), peak_rps(avg, factor), in_flight(rps, latency_s), tokens_per_min(rps, tok_in, tok_out, calls_per_task),
monthly_cost(volume, calls, tok_in, tok_out, cached_frac, prices) and call_latency(tok_in, tok_out, prefill_tps,
decode_tps); a calibrate.py that measures prefill and decode tokens/s against my local or hosted endpoint (long prompt
with 2 output tokens; short prompt with 300 output tokens); and an example notebook that sizes a given design and prints
all assumptions. Unit tests for each formula.
```

## Mental game

Design conversations reward calm structure over brilliance. When you feel the urge to start drawing, ask one more clarifying question. When you're unsure, say what you'd assume and what would change your mind. When the interviewer pushes, treat it as collaboration. In a customer review, the person who asks the right questions and names the trade-offs honestly ends up leading the room, even when they're the most junior person there.

## Interview corner

This chapter *is* the interview. Practise these with the template, aloud, in 40 minutes each.

1. **"Design an AI assistant for a bank's call-centre agents."**
   *Testing:* the full framework.
   *Outline:* clarify (which queries, live calls or not, languages, systems); metrics (handle time, first-contact resolution, correctness per segment); constraints (RBI, DPDP, residency, core-banking integration); data (product docs, customer records via read-only APIs); architecture (RAG for products, read-only tools for account facts, no write actions at first); deep dive on retrieval and permissions; evals; guardrails (no financial advice beyond policy, no account changes); estimates; a pilot with one team.

2. **"Design a system that triages 10,000 insurance claims a day."**
   *Testing:* workflows vs agents, scale.
   *Outline:* a workflow for intake (OCR → extract → validate), with an agent only for complex cases; human approval; durable state; batch where possible; estimates (10,000/day → rps, calls, cost); per-claim-type evaluation; fraud and injection risks from documents.

3. **"Design a multilingual voice bot for claim status."**
   *Testing:* latency and languages.
   *Outline:* clarify the languages and channels; ASR → intent → tools (claim status) → TTS; a latency budget per step; per-language evaluation (WER, intent accuracy); fallback to a human; privacy (caller verification); cost per minute.

4. **"Your design has to run without internet access. What changes?"**
   *Testing:* constraint-driven redesign.
   *Outline:* self-hosted models (Chapter 20); offline packaging; on-prem vector store; no external tools; evaluation and updates through controlled releases; capacity sized for peak with hardware lead times.

5. **"How would you estimate the infrastructure needed?"**
   *Testing:* back-of-envelope maths.
   *Outline:* volume → average and peak rps → Little's law for concurrency → tokens per minute vs quotas or GPU throughput → cost per month; calibrate prefill and decode rates; formulas predict averages well (1.07 s vs 1.05 s in our test) but individual latencies poorly (30% error), so measure the p95.

6. **"What would make you choose an agent over a workflow?"**
   *Testing:* judgement.
   *Outline:* steps that vary by case, and open-ended tool use that adds measurable value; otherwise prefer workflows (predictable, testable, cheaper); start simple and climb with evidence (Anthropic: "only increasing complexity when needed").

## Checklist

- [ ] I clarify users, scope, success metrics and constraints before drawing anything.
- [ ] I name the data sources, their quality and their access rules early.
- [ ] I choose the lowest architecture rung that meets the need, and say why.
- [ ] I deep-dive on the riskiest component, with failure modes and expected numbers.
- [ ] My design includes evaluation, safety, security, privacy, cost, rollout and iteration.
- [ ] I can estimate traffic, concurrency, tokens, cost and latency, with assumptions and error bars.
- [ ] I've practised two full designs aloud, against the clock.

## Key takeaways

- **Use the 11 steps in order:** clarify → metrics → constraints → data → architecture → deep dive → eval → safety → cost and latency → rollout → iteration.
- **Clarifying questions that change the design** are the most valuable minutes.
- **Climb the ladder only as needed:** prompt → RAG → workflow → agent, with fine-tuning as a side option.
- **Deep-dive on the riskiest part,** with numbers and failure modes.
- **Evaluation, safety and privacy** belong in every design, specifically.
- **Back-of-envelope formulas size systems well** (mean latency 1.07 s predicted vs 1.05 s measured), but not tails (30% per-request error). Measure the p95.
- **Map your design to the customer's cloud framework** (AWS Generative AI Lens, Azure Well-Architected for AI).

## Answers to "Pause and think"

**(1) Three clarifying questions for a bank's call-centre assistant:**
- **"Are agents using it during live calls, or after?"** Live calls mean a tight latency budget and streaming; after-call means batch and summaries.
- **"Can it access customer account data, and can it take actions, or only answer from product documents?"** That decides between RAG only, RAG plus read-only tools, or agents with approvals, and it shapes the security and privacy design.
- **"Where may data be processed, and under which regulations?"** RBI and DPDP requirements, and the residency constraint, decide the model menu and the deployment.

Other good ones: which languages; current handle time and the target; who signs off.

## What's next

Chapter 35 applies the framework to the most common design family, knowledge assistants and search: enterprise Q&A, document search, support copilots. It works through full case studies with trade-offs and numbers.

## Sources

- [Anthropic, "Building effective agents" (19 Dec 2024)](https://www.anthropic.com/engineering/building-effective-agents): "finding the simplest solution possible, and only increasing complexity when needed"; the workflow and agent definitions. Read this session (the page notes that tooling has changed since publication).
- [AWS Well-Architected, Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html): the six pillars and the lifecycle stages. Read this session (published Nov 2025).
- [Microsoft Azure Well-Architected Framework, AI workloads](https://learn.microsoft.com/en-us/azure/well-architected/ai/): the focus on non-deterministic functionality, data and application design, and operations. Read this session (updated May 2026).
- [Google SRE book, Introduction](https://sre.google/sre-book/introduction/): demand forecasting and capacity planning ("sufficient capacity and redundancy to serve projected future demand"). Read this session.
- **Measurements (this session, Apple M4):** Qwen2.5-3B-Instruct (4-bit, llama.cpp, KV cache reset per call). Prefill rate from a 2,699-token prompt with 2 output tokens; decode rate from 300 output tokens; 22 RAG requests from Chapter 17's corpus (top-3 e5 retrieval) predicted with latency ≈ input/prefill + output/decode, compared with measured wall time. The worked Sahyadri estimate uses the fictional volumes from Chapter 31 and a stated 4× peak factor.
