# Chapter 25: Multi-agent Systems, Human-in-the-Loop, Agentic AI vs AI Automation, and Durable Execution

> **In one minute:** Real enterprise processes run for hours or days, wait for people, touch systems of record, and must survive crashes and restarts. This chapter covers the four ideas you need to build them. First, the **automation spectrum**, from rules and RPA through AI-assisted automation to agentic AI, and how to place a customer's process on it, without "agent washing." Second, **multi-agent systems**: when several agents beat one (breadth-first, parallel work) and when they just multiply failures. Third, **human-in-the-loop** approval: pausing for a person, safely. Fourth, **durable execution**: workflows that resume after a crash without repeating side effects. We built a claims workflow with LangGraph and a SQLite checkpointer. It **paused for an adjuster's approval in one process and resumed in another**, and it **survived a hard crash**. It also exposed two traps the documentation warns about. A notification placed before the approval point was **sent twice** on resume without an idempotency key. And with the default asynchronous checkpointing, a crash **re-ran a completed step**. Idempotency keys and synchronous checkpointing fixed both.

**You will be able to:**
- Place a process on the automation spectrum (rules, RPA, AI-assisted, agentic, multi-agent) and justify the choice.
- Decide when multi-agent architectures help, and recognise their characteristic failures.
- Design human approval points: where they go, what reviewers see, timeouts and audit.
- Build durable workflows that pause, resume and survive crashes, with exactly-once *effects* through idempotency.
- Explain checkpoint durability modes and the "side effect before interrupt" trap.

**Key terms:**
- **RPA (robotic process automation):** software that drives existing user interfaces with scripted steps.
- **AI-assisted automation:** a deterministic workflow with one or more AI steps (extraction, classification, drafting).
- **Agentic AI:** systems where a model decides the sequence of steps and tool uses (Chapter 22).
- **Agent washing:** marketing existing chatbots, assistants or RPA as "agentic" without real agentic capability.
- **Multi-agent system:** several LLM agents with separate roles or contexts collaborating on one task.
- **Orchestrator / subagent:** a lead agent that plans and delegates, and the workers it delegates to.
- **Human-in-the-loop (HITL):** a process step where a person approves, edits or decides before the process continues.
- **Interrupt:** pausing a running workflow to wait for external input (for example an approval), then resuming.
- **Durable execution:** running a workflow to completion despite process crashes, by persisting its progress and resuming.
- **Checkpoint durability mode:** when progress is persisted, either synchronously before continuing, or asynchronously.
- **Idempotency key:** a unique key that makes repeating a side effect harmless (Chapter 06).
- **Outbox pattern:** recording intended side effects durably, then sending them exactly once from a separate step.

## Mind map

```mermaid
mindmap
  root((Long-running AI processes))
    Automation spectrum
      Rules and scripts
      RPA
      AI-assisted automation
      Agentic AI
      Multi-agent
      Agent washing
    Multi-agent
      Orchestrator and subagents
      Breadth-first tasks
      Token cost
      Failure taxonomy
    Human in the loop
      Approval points by risk
      Reviewer context
      Timeouts and escalation
      Audit
    Durable execution
      Checkpoints
      Resume after crash
      Durability modes
      Deterministic workflow, side effects in steps
    Exactly-once effects
      Idempotency keys
      Outbox pattern
      Side effects after interrupts
    Operations
      Queues
      Versioning in-flight runs
      Monitoring stuck work
```

## Why this matters for an FDE

Demos run in seconds. Enterprise processes don't. A claim waits for a missing document, an adjuster approves it the next morning, and a payment file goes out at night. Meanwhile, servers restart for patches, deployments roll out, and processes crash. A system that loses its place, or worse, *repeats* a customer notification or a payment instruction after a restart, fails the most basic test of production readiness. At the same time, customers are hearing that "agentic AI" will automate everything, often from vendors repackaging older automation. The FDE has to place each process honestly on the automation spectrum, keep humans in charge of consequential decisions, and make the whole thing durable.

> **Common misconception:** "With an approval step, the action can't happen twice." → Approval permits an action. It doesn't guarantee it happens *once*. OpenAI's Agents SDK documentation is explicit: "Approval permits a tool call to execute; it does not guarantee exactly-once execution." In our experiment, a notification placed before the approval point was sent twice on resume. Idempotency, not approval, prevents duplicates.

## 1. The automation spectrum: agentic AI vs AI automation

**Core idea:** "automation" ranges from fixed rules to fully agentic systems. Choose the least autonomous level that achieves the outcome, and be sceptical of labels.

```mermaid
flowchart LR
  R["Rules and scripts<br/>deterministic logic"] --> P["RPA<br/>scripted UI steps"]
  P --> A["AI-assisted automation<br/>workflow + AI steps"]
  A --> G["Agentic AI<br/>model chooses the steps"]
  G --> M["Multi-agent<br/>several agents collaborate"]
  R -. "more predictable, cheaper, auditable" .- M
  M -. "more flexible, costlier, harder to verify" .- R
```

| Level | What decides the steps | Strengths | Weaknesses | Typical fit at an insurer |
|---|---|---|---|---|
| **Rules / scripts** | Code | Exact, fast, cheap, auditable | Brittle with messy inputs | Eligibility rules, sub-limit calculations |
| **RPA** | Scripted UI actions | Works with legacy screens without APIs (Chapter 26) | Breaks when screens change; no judgement | Copying data into the green-screen claims system |
| **AI-assisted automation** | Code, with AI for specific steps | Handles unstructured input inside a predictable process | AI steps need validation | Extract bill fields → validate → route (Chapters 14 and 18) |
| **Agentic AI** | The model, within bounds | Handles open-ended, variable tasks | Cost, inconsistency, compounding errors (Chapter 22) | Investigating unusual claims across documents |
| **Multi-agent** | Several models | Parallel, breadth-first work | Highest cost; coordination failures (§2) | Large research-style investigations |

**Agent washing.** Gartner warned in 2025 that vendors are "agent washing" (rebranding existing products as agentic), and estimated that only about 130 of the thousands of vendors claiming agentic AI offer genuine agentic capability. It recommended pursuing agentic AI only where it delivers clear value or ROI (as reported by [SD Times](https://sdtimes.com/agentic-ai/gartner-more-than-40-of-agentic-ai-projects-will-be-canceled-in-next-few-years/), Jun 2025; the Gartner release itself couldn't be accessed ⚠). When a vendor says "agentic," ask: *what does the model actually decide, and what happens when it's wrong?*

**Choosing the level.** OpenAI's guide suggests agents where there's "complex decision-making," "difficult-to-maintain rules," or "heavy reliance on unstructured data" (Chapter 22). In practice, most enterprise value today sits at **AI-assisted automation**, with agentic steps where judgement over messy information is unavoidable. That was the Sahyadri design in Chapter 22.

## 2. Multi-agent systems: when more agents help, and when they hurt

**Core idea:** multiple agents help when a task splits into *independent* parts that benefit from parallel work and separate contexts. They hurt when the parts depend tightly on each other.

**Precision. The strongest public evidence for multi-agent benefits:** Anthropic's research system uses "an orchestrator-worker pattern, where a lead agent coordinates the process while delegating to specialized subagents that operate in parallel," with the lead spinning up "3-5 subagents in parallel rather than serially." A configuration with Claude Opus 4 leading Claude Sonnet 4 subagents "outperformed single-agent Claude Opus 4 by 90.2% on our internal research eval." The costs and limits are stated just as clearly ([Anthropic Engineering, 13 Jun 2025](https://www.anthropic.com/engineering/multi-agent-research-system)):
- **Tokens:** "agents typically use about 4× more tokens than chat interactions, and multi-agent systems use about 15× more tokens than chats."
- **Fit:** "multi-agent research systems excel especially for breadth-first queries," but "domains that require all agents to share the same context or involve many dependencies between agents are not a good fit," and "most coding tasks involve fewer truly parallelizable tasks than research."
- **Operations:** "Agents are stateful and errors compound." The team built systems that "can resume from where the agent was when the errors occurred," with "retry logic and regular checkpoints," plus full production tracing.

**The evidence on failures:** a study of multi-agent systems ("Why Do Multi-Agent LLM Systems Fail?") analysed over 1,600 annotated traces across 7 popular frameworks. It identified "14 unique modes, clustered into 3 categories": "system design issues, inter-agent misalignment, and task verification," and found that "performance gains on popular benchmarks are often minimal" ([Cemri et al., arXiv 2503.13657](https://arxiv.org/abs/2503.13657); abstract read).

**Decision rules:**

| Use multi-agent when | Avoid it when |
|---|---|
| The task is breadth-first (many independent sources or sub-questions) | Steps depend on each other's outputs in tight sequence |
| Sub-tasks benefit from clean, separate contexts | All agents need the same full context |
| Parallelism reduces wall-clock time meaningfully | Cost per task matters more than speed (about 15× chat tokens) |
| You can evaluate the final outcome well | You can't verify intermediate hand-offs |

**Design rules if you do use it:** give each subagent a clear, bounded task and output format; have the orchestrator verify and synthesise, not just concatenate; log every hand-off; set budgets per agent; and evaluate end-to-end outcomes plus a sample of trajectories (Chapter 27).

## 3. Human-in-the-loop: designing approval points

**Core idea:** put a person exactly where a wrong action would be costly or irreversible, give them everything needed to decide quickly, and make the wait itself safe and observable.

**Where to place approvals** (Chapter 22's autonomy levels):
- Before **irreversible or financial actions**: approving a payout, rejecting a claim, sending regulated communications.
- Before **actions on behalf of a customer**: changing records, sending documents.
- When **confidence is low** or validation failed (Chapters 14 and 23).
- On **policy thresholds**: amounts, customer segments, regulatory categories.

**How approvals work in practice:**
- **LangGraph:** "When you call interrupt within a node, LangGraph saves the current graph state and waits for you to resume execution with input." It requires "a checkpointer to persist the graph state (use a durable checkpointer in production)" and "a thread ID," and resumes "by invoking it again with a Command that contains the resume value" ([LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)).
- **OpenAI Agents SDK:** tools marked `needs_approval` pause the run, and the pending approvals are returned for a person to approve or reject, after which the run resumes. The state can be serialised to JSON and resumed later ([OpenAI Agents SDK, HITL](https://openai.github.io/openai-agents-python/human_in_the_loop/)).

**What a reviewer must see:** the proposed action in plain language; the evidence behind it (extracted fields with source highlights, cited clauses; Chapters 16 and 18); what the AI is unsure about; the consequences of approving or rejecting; and one-click approve, edit or reject, with a reason.

**Operational rules:**
- **Timeouts and escalation:** a pending approval can't wait forever. Remind, escalate to a supervisor, or fall back to the manual process after a defined time.
- **Separation of duties:** the person who approves high-value claims must have that authority (Chapter 09's roles and approval limits).
- **Audit every decision:** who approved, when, what they saw, and any edits (Chapter 33).
- **Measure the humans too:** approval rates, edit rates and time-to-decision are signals of AI quality. If adjusters approve 99.9% without edits, you may be able to raise autonomy for that category. If they edit 40%, the AI step needs work.

## 4. Durable execution: surviving crashes without repeating yourself

**Core idea:** persist the workflow's progress after each step, so a crash or restart resumes from the last completed step. And make every side effect safe to repeat, because "resume" sometimes means "re-run."

**Precision.** Temporal, a widely used durable-execution engine, describes the guarantee: "Once a Workflow starts, it runs to completion, whether that takes a second or a year. If the process running it crashes, the Temporal Service hands the work to another process, which rebuilds the state of the execution and resumes at the point where it stopped." It also sets the key design rule: "A Workflow Definition must be deterministic because Temporal reruns it to rebuild state after a failure. Anything that talks to the outside world belongs in an Activity," with failed activities retried with backoff ([Temporal docs](https://docs.temporal.io/evaluate/understanding-temporal), updated Sep 2026). Graph frameworks with persistent checkpointers (LangGraph), and other durable-execution systems, offer similar resume-from-checkpoint behaviour.

**Our experiment.** A LangGraph claims workflow (LangGraph 1.2.24, `langgraph-checkpoint-sqlite` 3.1.3): `triage → approval (interrupt if amount > ₹2,00,000) → notify (sends a customer message, recorded in an outbox file) → record`. Each command ran as a *separate process*, as in real deployments where an approval may arrive hours later, on a different server.

| Scenario | What we did | Result |
|---|---|---|
| **A. Pause and resume across processes** | Process 1 started a ₹3,50,000 claim; process 2 resumed it with `Command(resume={"approved": True, "by": "sunil"})` | Process 1: **paused at `approval`**. Process 2: **resumed and completed**; one notification sent; audit: triage → approval → record |
| **B. Hard crash after the notification** | A ₹60,000 claim; the process was killed (`os._exit(1)`) inside `record`, after `notify` had sent the message; then resumed | **Completed after resume, with one notification sent.** But see the durability-mode result below |
| **C1. Side effect *before* the interrupt, no idempotency key** | The approval node sent "Your claim is with an adjuster" *before* calling `interrupt()`; resumed after approval | **The message was sent twice** |
| **C2. The same, with an idempotency key** | Same, with the key `claim:with-adjuster` | **Sent once** (the duplicate was suppressed) |

**What C teaches, matching the documentation's warning:** on resume, "the node restarts from the beginning of the node where the interrupt was called… so any code before the interrupt runs again," and "side effects called before interrupt must be idempotent" ([LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)). Put side effects *after* the interrupt, or in their own step, *and* make them idempotent.

**Durability modes: the subtle one.** In scenario B, the audit log showed `triage` running **twice** after the crash: the resumed run had gone back further than the last completed step. We re-ran the crash test with both checkpoint durability settings:

| Durability mode | Steps recorded after crash + resume | Notifications |
|---|---|---|
| `async` (our default run) | triage, **triage**, record: work was repeated | 1 (the idempotency key suppressed the repeat) |
| `sync` | triage, record: resumed exactly after the last step | 1 |

With asynchronous persistence, checkpoints are written in the background, so a hard crash can lose the most recent ones, and the resumed run repeats steps. Synchronous persistence writes each checkpoint before continuing (slower, but no lost progress). **Either way, the idempotency key is what kept the customer from receiving a duplicate message.** Durability settings reduce re-execution, and idempotency makes the re-execution that does happen harmless. You need both.

*(A small, single-machine experiment with SQLite. Production uses a durable database checkpointer, or a durable-execution engine. Verify the semantics of the engine you use ⚠, especially its default durability mode.)*

**Design rules for durable AI workflows:**
1. **Make every external side effect idempotent:** notifications, record updates, payment instructions. Use idempotency keys derived from the business identity (`claim:outcome`) (Chapter 06).
2. **Put side effects in their own steps, after decisions and approvals,** never before an interrupt in the same step.
3. **Choose durability per workflow:** synchronous checkpoints for steps with side effects or expensive LLM calls, asynchronous where repeating a step is cheap and safe.
4. **Keep orchestration deterministic,** and put LLM calls and I/O in steps whose results are checkpointed, so that a replay doesn't produce *different* decisions (Temporal's "workflow must be deterministic" rule).
5. **Use an outbox for critical messages:** record "send X" durably, then deliver it from a dedicated sender that de-duplicates by key.
6. **Plan for code changes while runs are paused.** A claim paused for approval may resume after you deploy new code. Version workflows, and test resuming old checkpoints with new code.
7. **Monitor stuck work:** count runs paused longer than the SLA, failing retries, and dead-lettered steps (Chapters 06 and 28).

> **Pause and think (1):** A workflow calls an LLM to draft a rejection letter, then pauses for approval. After approval it sends the letter. The server crashes during approval. On resume, would the letter be redrafted? Why might that matter, and how would you design it?

## 5. Queues, audit trails and operations

- **Queues decouple intake from processing** (Chapter 06): claims arrive at the API, jobs go on a durable queue, and workers run the durable workflow.
- **The audit trail is a first-class output:** every step, decision, approval, edit and side effect, with timestamps, actors and inputs (masked; Chapter 07). For a regulated insurer, it's what makes AI-assisted decisions defensible (Chapter 33).
- **Observability:** trace each run end to end (Chapter 28), including time spent waiting for humans, which is often the biggest component of cycle time.
- **Back-pressure:** if reviewers fall behind, the queue grows. Alert on approval backlog, not just on errors.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Automation level | **AI-assisted automation** | Agentic / multi-agent | The process is known, with messy inputs | Steps are genuinely open-ended | Cost and unpredictability; or rigidity |
| Multi-agent | **A single agent + workflow** | Orchestrator + subagents | Dependent steps; cost matters | Breadth-first, parallel, separable tasks | About 15× tokens, coordination failures; or slow serial research |
| Approval placement | **Before irreversible or financial actions** | After the fact | Consequential actions | Low-risk, reversible ones | Irreversible errors; or review overload |
| Side effects | **A separate step after the interrupt + idempotency key** | Inline before the interrupt | Always | Never | Duplicate customer messages (2× in our test) |
| Checkpoint durability | **Synchronous for side-effect steps** | Asynchronous everywhere | Steps with side effects or high cost | Cheap, idempotent steps where speed matters | Re-executed steps after crashes (seen in our test) |
| Engine | **A durable checkpointer / workflow engine** | In-memory state | Anything that waits for humans or runs long | Short-lived demos | Lost work and duplicates after restarts |

## Sahyadri Mutual: high-value claims always go to a human

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 9, the production-readiness review (Chapter 40). Farah (compliance) states the non-negotiable rule: "No claim above ₹2 lakh is approved without an adjuster, and we must be able to show who approved it, what they saw, and when." Vikram (CISO) adds his: "Patching restarts servers every week. Nothing may be lost or done twice."

**The design you present:**
- **On the automation spectrum:** AI-assisted automation for the claims workflow (Chapters 14, 18 and 22), with one bounded agentic step for findings (Chapter 23). There's no multi-agent system: the steps depend on each other, and the cost would not be justified. You park a possible multi-agent "complex investigation" assistant for fraud analysts as a later idea, with its token cost noted.
- **Approval points:** every claim above ₹2,00,000, every rejection, and every case where validation failed. The adjuster's review screen shows the extracted fields with highlighted sources, the cited clauses, the agent's findings, and what the AI is unsure about. Approve, edit and reject each require a reason.
- **Durability:** the LangGraph workflow with a **Postgres checkpointer** (Chapter 23), **synchronous durability** for the notification and record-update steps, and **idempotency keys** on every external action (`claim:<id>:outcome-notice`, `claim:<id>:status-update`). Customer messages go through an **outbox** that de-duplicates by key.
- **Timeouts:** approvals pending for more than 24 working hours (fictional SLA) are escalated to the regional supervisor. Anything pending for more than 72 hours falls back to the manual queue.
- **The test that convinced Vikram:** in a staging drill, his team restarted the workflow servers in the middle of a batch of 200 synthetic claims, including some paused for approval and some mid-notification. Every claim completed, no customer message was sent twice, and the audit trail showed each claim's full journey, including the restart. You showed the team the C1/C2 result from your laptop experiment to explain *why* the idempotency keys matter.

Rajesh asks one more question: "Can we raise autonomy later?" Your answer is the metric you've built in: for each claim category, the adjusters' approve-without-edit rate. When a category shows consistently high clean approval over a sustained period (a threshold you'll set with Farah), you'll propose moving it to "act within limits," with the evidence.

## Build spec: A durable claims workflow with approvals

- **Goal:** a claims workflow that pauses for human approval, survives crashes and restarts, and never repeats a side effect.
- **Stack:** Python 3.12; LangGraph with a SQLite (local) or Postgres (production-like) checkpointer, or Temporal; your Chapter 14/18 extraction steps (or fakes); an outbox table; pytest.
- **Requirements:**
  1. Steps: intake → extract → validate → triage → (approval interrupt for high value or failed validation) → notify (outbox) → record.
  2. Approval payload: the proposed decision, evidence, uncertainty, amount; resume with approve, edit or reject plus a reason; an audit entry for each.
  3. Idempotency keys for every external side effect; an outbox sender that de-duplicates.
  4. Durability: synchronous for side-effect steps; document your choice for each step.
  5. A timeout for pending approvals → escalation event.
  6. Separate processes for start and resume (simulate approvals arriving later, on another worker).
- **Acceptance criteria:**
  - [ ] Pause in one process and resume in another (a test)
  - [ ] Crash injection after each step (kill the process), then resume: every run completes, each side effect occurs exactly once (a test over all steps)
  - [ ] A demonstration that a side effect placed before an interrupt duplicates without a key and doesn't with one (a test)
  - [ ] A durability-mode comparison: steps re-executed after a crash under each mode (measured)
  - [ ] An audit trail per claim showing every step, decision and actor
  - [ ] A one-page placement of your process on the automation spectrum, with reasons
- **Stretch:** run 200 synthetic claims while restarting workers randomly, and report completion, duplicates and time-to-decision.

**Hand this to your coding agent:**
```text
Create `durable-claims/` (Python 3.12, langgraph + langgraph-checkpoint-sqlite or postgres, pytest). flow.py: StateGraph with
nodes intake, extract, validate, triage, approval (interrupt() with payload {claim_id, amount, proposed_decision, evidence,
uncertainty}), notify (writes to an outbox table with idempotency key f"{claim_id}:outcome"), record. Conditional edge:
approval only if amount > THRESHOLD or validation failed. Compile with a durable checkpointer; thread_id = claim_id; pass
durability="sync" for runs that include side-effect steps (make it configurable). outbox_sender.py: reads pending outbox rows,
sends once, marks sent (dedupe by key). cli.py: start <claim>, approve <claim> --by --reason, reject, continue. tests:
cross-process resume; crash injection (os._exit) after each node with resume -> exactly one outbox row per key; a
side-effect-before-interrupt test with and without a key; a durability-mode comparison counting re-executed nodes; approval
timeout escalation using an injected clock.
```

## Mental game

Long-running systems reward a pessimistic imagination. Before you ship, ask "what if the server dies right *here*?" for every step, and "what if this runs twice?" for every side effect. It feels paranoid until the first patch weekend, when your system resumes quietly while someone else's sends every customer two messages. In regulated work, being boringly reliable is the feature.

## Interview corner

1. **"Design an agent that processes claims but never pays out without approval."**
   *Testing:* HITL and durability together.
   *Outline:* AI-assisted workflow; approval interrupt before any payout, with evidence and uncertainty shown; a durable checkpointer; side effects in separate steps after approval, with idempotency keys and an outbox; synchronous durability on side-effect steps; timeouts and escalation; separation of duties; a full audit trail; crash tests.

2. **"What's the difference between AI automation and agentic AI?"**
   *Testing:* clear thinking beyond buzzwords.
   *Outline:* the spectrum: rules → RPA → AI-assisted automation (code controls the path, AI handles specific steps) → agentic (the model chooses the steps) → multi-agent. Choose the least autonomous level that works. Watch for agent washing: ask what the model actually decides.

3. **"When would you use a multi-agent architecture?"**
   *Testing:* evidence-based judgement.
   *Outline:* breadth-first, parallelisable tasks with separable contexts (Anthropic reported a 90.2% gain on its research eval) at much higher token cost (about 15× chat). Avoid it for tightly dependent tasks such as most coding. Failure modes fall into system design, inter-agent misalignment and verification (MAST). Evaluate end-to-end.

4. **"Our workflow sent customers duplicate messages after a restart. Why, and how do you fix it?"**
   *Testing:* durability depth.
   *Outline:* likely causes: a side effect before an interrupt or checkpoint, re-run on resume; asynchronous checkpoints lost in a crash; retries without idempotency. Fixes: idempotency keys from business identity, an outbox, side effects in their own steps after decisions, synchronous durability for those steps, and crash-injection tests.

5. **"How do you design the human review step?"**
   *Testing:* product and operational sense.
   *Outline:* place it by risk and confidence; show the proposed action, evidence with sources, uncertainty and consequences; approve, edit or reject with a reason; timeouts and escalation; role-based authority; audit; measure approval and edit rates to tune autonomy over time.

6. **"What does 'durable execution' mean, and what constraints does it impose?"**
   *Testing:* concepts.
   *Outline:* a workflow runs to completion despite crashes, by persisting progress and resuming elsewhere. Constraints: deterministic orchestration (replay mustn't change decisions), side effects in checkpointed or retried steps that are idempotent, versioning for in-flight runs, and durable storage for state.

## Checklist

- [ ] I can place a process on the automation spectrum, and justify the level.
- [ ] I can state when multi-agent helps, its token cost, and its main failure categories.
- [ ] I design approval points by risk, with reviewer context, timeouts and audit.
- [ ] I've demonstrated pause and resume across processes, and crash recovery.
- [ ] I make every side effect idempotent, and keep side effects out of pre-interrupt code.
- [ ] I choose checkpoint durability deliberately, and have measured re-execution after crashes.
- [ ] I test resuming paused runs after a code change.

## Key takeaways

- **Automation is a spectrum:** rules → RPA → AI-assisted → agentic → multi-agent. Most enterprise value today is AI-assisted automation with bounded agentic steps. Watch for agent washing.
- **Multi-agent pays off for breadth-first, parallel work** (a 90.2% gain on Anthropic's research eval) at much higher token cost (about 15× chat). It hurts tightly dependent tasks.
- **Human approval belongs before irreversible or financial actions,** with evidence, uncertainty, timeouts and audit.
- **Approval doesn't mean exactly-once.** Idempotency keys do. Our pre-interrupt notification was sent twice without a key, and once with one.
- **Durability modes matter:** asynchronous checkpointing re-ran a completed step after a crash in our test, and synchronous didn't.
- **Durable workflows need deterministic orchestration, idempotent side effects, an outbox for critical messages, versioning for paused runs, and crash tests.**

## Answers to "Pause and think"

**(1) Drafting a letter, pausing for approval, crashing.** It depends where the draft is produced. If the LLM call happens *in the same step as the interrupt* (before `interrupt()`), it re-runs on resume, and the redraft may differ from what the adjuster was shown. That's dangerous: the adjuster approved text A, and the customer receives text B. Design: generate the draft in its **own step**, so its output is checkpointed (with synchronous durability), show *that stored draft* to the approver, and have the send step use exactly the stored, approved text, keyed by an idempotency key. The approval should reference a hash of the draft, so the system can verify that what was approved is what gets sent.

## What's next

Chapter 26 covers automating systems that have no API at all: computer-use and browser agents, coding agents, and how they compare with RPA, with honest limits and the sandboxing they require.

## Sources

- [Anthropic Engineering, "How we built our multi-agent research system" (13 Jun 2025)](https://www.anthropic.com/engineering/multi-agent-research-system): the orchestrator-worker architecture; the 90.2% improvement on an internal research eval; about 4× (agents) and 15× (multi-agent) tokens vs chat; good and poor fits; resume, retry and checkpoint safeguards; tracing. Read this session.
- [Cemri et al., "Why Do Multi-Agent LLM Systems Fail?" (arXiv 2503.13657)](https://arxiv.org/abs/2503.13657): 14 failure modes in 3 categories (system design issues, inter-agent misalignment, task verification); 1,600+ traces across 7 frameworks; often-minimal benchmark gains. Abstract read this session.
- [Temporal, "Understanding Temporal"](https://docs.temporal.io/evaluate/understanding-temporal): the durable execution definition; crash recovery by another process; deterministic workflows; side effects in activities; retries with backoff. Read this session (updated Sep 2026).
- [LangGraph, "Interrupts"](https://docs.langchain.com/oss/python/langgraph/interrupts): `interrupt()` saves state and waits; checkpointer and thread ID requirements; resume via `Command(resume=...)`; the node restarts on resume, so side effects before the interrupt must be idempotent. Read this session.
- [OpenAI Agents SDK, "Human in the loop"](https://openai.github.io/openai-agents-python/human_in_the_loop/): `needs_approval`, interruptions, approve and reject, serialisable state; approval doesn't guarantee exactly-once execution. Read this session.
- [SD Times on Gartner's agentic AI prediction (Jun 2025)](https://sdtimes.com/agentic-ai/gartner-more-than-40-of-agentic-ai-projects-will-be-canceled-in-next-few-years/): agent washing; about 130 genuine vendors; pursue agentic AI only for clear value. Read this session (for Ch 02); the Gartner release returned 403 ⚠.
- [OpenAI, "A practical guide to building agents"](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf): when to build agents. Read this session (for Ch 22).
- **Measurements (this session):** LangGraph 1.2.24 with `langgraph-checkpoint-sqlite` 3.1.3 on Python 3.14.6; separate processes per command; scenarios A–C and the durability comparison as in §4; side effects recorded in a JSONL outbox, with idempotency keys checked before writing; a crash simulated with `os._exit(1)` inside a later node.
