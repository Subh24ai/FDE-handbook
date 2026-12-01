# Chapter 23: Agent Design Patterns and Frameworks

> **In one minute:** Chapter 22 showed that a bare agent loop is fragile, and that workflows win wherever the path is known. This chapter is about the patterns that sit between "plain code" and "fully autonomous agent," and the frameworks that implement them. Anthropic's five workflow patterns (prompt chaining, routing, parallelisation, orchestrator-workers, evaluator-optimiser) and a few agent patterns (reflection, plan-and-execute) cover most enterprise designs. We tested two of them on Chapter 22's tasks with the 3B local model. **Routing** (an intent classifier that refuses out-of-scope requests and sends simple lookups to code) lifted success from **8/10 to 9/10**. An **evaluator** that checks answers against tool results turned wrong answers into escalations. Combined, they gave **8 correct, 2 escalated and 0 confidently wrong**, at the cost of one *false* escalation, which we'll examine. Rebuilding the same design as a **LangGraph** state graph reproduced the results exactly, and added checkpoints and an auto-generated diagram. The framework landscape also shifts underneath you: Microsoft **archived AutoGen in November 2026** in favour of its Agent Framework.

**You will be able to:**
- Name and apply the five workflow patterns and the main agent patterns, and match each to a problem.
- Use routing and evaluator patterns to raise reliability, and measure the trade-offs they introduce.
- Model an agentic process as an explicit state machine (graph) with checkpoints.
- Choose between plain code and a framework, and among frameworks, using stable criteria.
- Plan for framework churn, so the customer's system outlives any one library.

**Key terms:**
- **Prompt chaining:** a fixed sequence of LLM calls, each using the previous output, with checks in between.
- **Routing:** classifying an input and sending it to a specialised path.
- **Parallelisation:** running independent LLM calls at once (sectioning), or the same call several times (voting).
- **Orchestrator-workers:** a lead model splits a task dynamically and delegates the parts to workers.
- **Evaluator-optimiser:** one step produces an output, another evaluates it, and the first revises.
- **Reflection / self-critique:** the model reviews and revises its own output.
- **Plan-and-execute:** generate a plan first, then execute the steps (possibly re-planning).
- **State machine / graph:** an explicit set of states (nodes) and transitions (edges) that defines how the process moves.
- **Checkpoint:** a saved snapshot of the process state, which allows resuming, inspection and human review.
- **Handoff:** an agent passing control of a conversation or task to another agent.

## Mind map

```mermaid
mindmap
  root((Patterns and frameworks))
    Workflow patterns
      Prompt chaining
      Routing
      Parallelisation
      Orchestrator-workers
      Evaluator-optimiser
    Agent patterns
      Reflection
      Plan and execute
      Tool-using loop
      Handoffs
    Measured here
      Router lifts success
      Evaluator trades errors for escalations
      False escalations
    State machines
      Explicit nodes and edges
      Checkpoints
      Human review points
    Frameworks
      LangGraph
      OpenAI Agents SDK
      Claude Agent SDK
      Google ADK
      Microsoft Agent Framework
      CrewAI
      LlamaIndex
    Choosing
      Plain code vs framework
      Lock-in and churn
      Observability
```

## Why this matters for an FDE

Customers rarely need a novel architecture. They need a familiar pattern applied carefully, and a design their team can understand and maintain after you leave. Patterns give you a shared vocabulary ("this is a router followed by an evaluator-optimiser"), which makes design reviews, documentation and handovers much easier. Frameworks can save time, but they also add dependencies, abstractions and churn. In 2026 alone, one major multi-agent framework was archived (§5). An FDE's job is to pick the simplest pattern that solves the problem, implement it so its behaviour is observable, and choose a framework only when it clearly earns its place.

> **Common misconception:** "A more sophisticated agent framework makes the agent more reliable." → Reliability comes from the *design* (routing, validation, evaluation, limits, approvals) and from the model's capability. A framework can make a design easier to express, observe and resume, but our LangGraph version produced exactly the same results as the hand-written one, because the logic was the same.

## 1. The five workflow patterns

**Core idea:** most enterprise "agents" are compositions of five well-understood workflow patterns, named in Anthropic's "Building effective agents" (Dec 2024): prompt chaining, routing, parallelisation, orchestrator-workers and evaluator-optimiser ([Anthropic](https://www.anthropic.com/engineering/building-effective-agents)).

```mermaid
flowchart TB
  subgraph Chain["Prompt chaining"]
    c1["Step 1"] --> g1{"check"} --> c2["Step 2"] --> c3["Step 3"]
  end
  subgraph Route["Routing"]
    r0["Classify"] --> r1["Path A"]
    r0 --> r2["Path B"]
    r0 --> r3["Refuse or human"]
  end
  subgraph Para["Parallelisation"]
    p0["Split"] --> p1["Part 1"] & p2["Part 2"] & p3["Part 3"] --> pj["Combine or vote"]
  end
  subgraph Orch["Orchestrator-workers"]
    o0["Orchestrator plans"] --> w1["Worker"] & w2["Worker"] --> o1["Orchestrator synthesises"]
  end
  subgraph Eval["Evaluator-optimiser"]
    e1["Generate"] --> e2{"Evaluate"} -->|revise| e1
    e2 -->|pass| e3["Output"]
  end
```

| Pattern | What it is | Use it when | Enterprise example |
|---|---|---|---|
| **Prompt chaining** | A fixed sequence of LLM steps with programmatic checks between them | The task splits cleanly into known stages | Extract claim fields → validate → summarise for the adjuster (Chapter 14) |
| **Routing** | Classify, then dispatch to a specialised handler | Inputs fall into distinct categories that need different handling | Intent routing: policy Q&A vs claim status vs complaint vs out of scope (Chapter 19) |
| **Parallelisation** | Independent sub-tasks at once (sectioning), or repeated attempts (voting) | Sub-tasks are independent; you want speed or extra confidence | Check a claim against several policy rules at once; three extraction attempts that must agree |
| **Orchestrator-workers** | A lead model decides the sub-tasks dynamically and delegates them | The sub-tasks can't be known in advance | Researching a complex claim across documents, history and tariffs |
| **Evaluator-optimiser** | Generate, evaluate against criteria, revise | Clear evaluation criteria exist, and revision improves results | Draft an answer → check citations and groundedness → revise or escalate |

**Composing them is normal:** a router in front, a chain for each route, parallel checks inside a step, an evaluator at the end.

## 2. Agent patterns

**Core idea:** when the path genuinely can't be fixed, a few agent patterns structure the model's freedom.

- **The tool-using loop** (Chapter 22): the base pattern.
- **Reflection / self-critique:** the model reviews its own output before finalising. It's cheap to add and sometimes helpful, but a model can be confidently wrong about its own work too. Prefer *external* checks (code, retrieval, a separate evaluator) for facts.
- **Plan-and-execute:** produce an explicit plan, then execute it step by step, re-planning when observations contradict it. The plan is reviewable by a human or a checker, which makes it a natural approval point (Chapter 25).
- **Handoffs:** an agent transfers the conversation to a specialised agent or a human (for example from a general assistant to a complaints-handling flow). The OpenAI Agents SDK makes handoffs a primitive: "Handoffs, which allow agents to delegate to other agents for specific tasks" ([OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)).
- **Multi-agent systems** (several agents collaborating) are covered in Chapter 25, including when they help and when they just multiply failure points.

## 3. Measured: routing and evaluator-optimiser on Chapter 22's tasks

**Core idea:** patterns should be justified with numbers, like any other change (Chapter 17's loop).

**The setup.** We used the same 10 tasks, read-only tools and 3B local model (Qwen2.5-3B-Instruct, 4-bit, temperature 0) as Chapter 22, and added:
- **A router:** Chapter 19's trained intent classifier (multilingual embeddings + logistic regression) sends out-of-scope requests to a polite refusal, and plain claim-status lookups to the deterministic workflow. Everything else goes to the agent.
- **An evaluator:** a structural check of the agent's final answer against the tool observations. If any tool returned an error, the answer must acknowledge it. Every number in the answer must appear in some tool result. On failure, the agent gets one retry with the evaluator's feedback, and if it still fails, the run **escalates**.

**The results:**

| Configuration | Correct | Escalated | Confidently wrong | Paths taken |
|---|---|---|---|---|
| Agent only (Chapter 22) | 8 | 0 | **2** | agent ×10 |
| + Router | **9** | 0 | 1 | agent ×6, workflow ×3, refuse ×1 |
| + Evaluator | 7 | 2 | 1 | agent ×10 (2 escalated) |
| **+ Router + evaluator** | 8 | 2 | **0** | agent ×6 (2 escalated), workflow ×3, refuse ×1 |

**What the numbers teach:**
1. **Routing helped outright.** The out-of-scope request ("tell me a joke about cricket"), which the agent had answered with a joke, never reached the agent. Three simple lookups went to code, which can't get them wrong. That's Chapter 22's lesson applied *inside* one system: give the model only the work that needs it.
2. **The evaluator traded wrong answers for escalations,** which is usually the right trade in regulated work. With both patterns, the system gave **no confidently wrong answers**. Its two failures were handed to a human.
3. **Evaluators have false positives, and you must measure them.** Inspecting the escalations: one was a genuinely wrong answer (the three-step co-payment task, where the agent misread a tool error). The other was **correct**: the agent answered "500,000 INR × 1% = 5,000 INR per day," a helpful *derived* number that doesn't appear in any tool result, so the "numbers must come from the tools" check flagged it. Every check has a precision–recall trade-off. Here, a better check would allow derivations it can recompute (1% × 500,000), or ask the model to show its derivation.

*(Ten tasks and one model at temperature 0 is a small experiment. It shows the mechanics and the trade-offs, not general rates. Repeat with the customer's tasks, models and pass^k measurement; Chapter 22.)*

**So what.** Report patterns in three columns (correct, escalated, wrong), not one. Customers care most about the third, and adjusters' workload depends on the second.

> **Pause and think (1):** Your evaluator escalates 15% of answers, and half of the escalations turn out to be correct answers. What are your options, and how would you decide between them?

## 4. Agents as state machines

**Core idea:** making the process an explicit graph of states and transitions turns hidden control flow into something you can draw, test, checkpoint and resume.

**Precision.** We rebuilt the router + agent + evaluator design in **LangGraph** (1.2.24), which describes itself as a "low-level orchestration framework and runtime for long-running, stateful agents," with persistence ("checkpoint state and resume after failures or pauses") and human-in-the-loop support ("pause execution, inspect or edit state, then continue") ([LangGraph docs](https://docs.langchain.com/oss/python/langgraph/overview)). The graph has six nodes, `router → (refuse | workflow | think ⇄ act) → check → (think | end)`, and LangGraph generated its diagram automatically:

```mermaid
graph TD
  start([start]) --> router
  router -.-> refuse
  router -.-> workflow
  router -.->|agent| think
  think -.-> act
  act --> think
  think -.-> check
  check -.->|retry| think
  check -.-> finish([end])
  refuse --> finish
  workflow --> finish
```

**What we observed:**
- **Same behaviour:** 8 correct, 2 escalated, 0 wrong, identical to the hand-written version (the logic and model were the same).
- **Checkpoints for free:** with an in-memory checkpointer, one run of the three-step task saved **9 checkpoints**, the state after each node (router → think → act → think → check → think → check…). In production, a durable checkpointer (a database) lets you resume after crashes, inspect exactly what the agent saw at each step, and pause for human approval (Chapter 25).
- **Similar code size:** the graph module was 51 lines, against 39 for the hand-written loop, both reusing the same 58-line router and evaluator module. The framework didn't shorten the code. It made the *structure* explicit.

**When to model as a graph:** whenever the process has more than one path, has retry or approval points, or must be resumable and auditable. That describes most enterprise agent work. You can do this with plain code and a state enum too. The point is the explicit states, not the library.

## 5. Frameworks: what's there, and how to choose (as of November 2026)

**Core idea:** frameworks differ in their level of abstraction and their ecosystem, and they change fast. Choose by stable criteria, and keep your core logic portable.

| Framework | What its docs say (read this session) | Notes |
|---|---|---|
| **LangGraph** | "Low-level orchestration framework and runtime for long-running, stateful agents," with durable execution, streaming, human-in-the-loop and persistence | Explicit graphs; good for controlled workflows and agents |
| **OpenAI Agents SDK** | "Build agentic AI apps in a lightweight, easy-to-use package with very few abstractions," "a production-ready upgrade" of the earlier Swarm, with primitives for agents, handoffs, guardrails, sessions and built-in tracing ([docs](https://openai.github.io/openai-agents-python/)) | Lightweight; handoffs and guardrails as first-class concepts |
| **Claude Agent SDK** | "Build production AI agents with Claude Code as a library": "the same tools, agent loop, and context management that power Claude Code, programmable in Python and TypeScript," with built-in tools to read, write and edit files, run commands and search the web, plus hooks, subagents, MCP and permissions ([docs](https://code.claude.com/docs/en/agent-sdk/overview)) | Batteries-included agent harness, strong for file, code and terminal agents |
| **Google ADK** | "The open-source agent development framework," "available in Python, TypeScript, Go, Java, and Kotlin," with graph workflows new in ADK 2.0 ([adk.dev](https://adk.dev/)) | Multi-language; Google Cloud integration |
| **Microsoft Agent Framework** | "Build AI agents and multi-agent workflows in .NET, Python, and Go." "The direct successor" to AutoGen and Semantic Kernel, "created by the same teams" ([Microsoft Learn](https://learn.microsoft.com/en-us/agent-framework/overview/), Oct 2026) | For Microsoft-stack customers |
| **AutoGen** | **Archived on 20 Nov 2026**: "no longer actively maintained by Microsoft… not providing bug fixes, security fixes, new features, or support. New users should start with Microsoft Agent Framework" ([GitHub](https://github.com/microsoft/autogen)) | Migrate existing deployments |
| **CrewAI** | "Build collaborative AI agents, crews, and flows" ([docs](https://docs.crewai.com/)) | Role-based multi-agent "crews" plus event-driven flows |
| **LlamaIndex** | Agents and event-driven workflows over your data (from a summary of its docs ⚠ Verify) | Strong data and retrieval integrations |

**Selection criteria that stay stable while products change:**
1. **Control vs convenience:** do you need explicit control flow (graphs, state machines), or a high-level harness with built-in tools?
2. **The customer's stack:** language (Python, TypeScript, .NET, Java), cloud, and existing platform choices (Chapter 08). A Microsoft-centric customer may prefer Microsoft Agent Framework. A Google Cloud customer may prefer ADK.
3. **Production features:** durable state and checkpoints, human-in-the-loop, tracing (Chapter 28), guardrails (Chapter 29), streaming.
4. **Model neutrality:** can you switch models and providers (Chapter 12), and use your own gateway (Chapter 32)?
5. **Maturity and maintenance:** release cadence, maintainers, the deprecation track record. The AutoGen archive and TGI's maintenance mode (Chapter 20) are both 2026 examples.
6. **Team skills after handover:** who will maintain it at the customer?

**Plain code or a framework?**

| Choose plain code when | Choose a framework when |
|---|---|
| The flow is simple (a chain, a router, one bounded agent step) | You need durable checkpoints, resumable runs, human approval pauses |
| You want minimal dependencies (regulated or air-gapped environments) | Many flows share the same infrastructure (tracing, sessions, guardrails) |
| The customer's team is small and generalist | The customer has standardised on a framework |
| You need full transparency for auditors | The framework's abstractions match your problem closely |

**Portability rules, whichever you choose:**
- Keep **business logic, tools, prompts and evaluators in plain modules** (like our `patterns.py`, which both versions reused), and keep the framework as thin orchestration around them.
- Put models behind your own client and gateway (Chapter 05's `llmkit`), so the framework never owns provider credentials or model choice.
- Keep your **eval suite framework-independent** (Chapter 27), so you can migrate and prove nothing regressed.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Front door | **Router** (classifier) | Send everything to the agent | Distinct input types; out-of-scope traffic | Uniform inputs | Agents handling what code or refusal should (the joke) |
| Output checks | **External evaluator + escalation** | Self-reflection only | Facts, numbers, citations matter | Low-stakes style improvements | Confident wrong answers; or ungrounded self-approval |
| Evaluator strictness | **Strict, with measured false positives** | Lenient | Regulated, high-cost errors | Low-risk, high-volume | Wrong answers through; or a flood of escalations |
| Control flow | **Explicit graph or state machine** | Implicit loop | Retries, approvals, resumability, audit | A single, simple loop | Hidden behaviour; no resume after crashes |
| Framework | **Thin framework or plain code + portable modules** | Deep framework lock-in | Long-lived enterprise systems | Short experiments | Costly migrations when frameworks change (AutoGen archived) |
| Multi-agent | **Single agent + workflow** | Many collaborating agents | Most enterprise tasks | Genuinely separable, parallel sub-tasks (Chapter 25) | Multiplied failure points and cost |

## Sahyadri Mutual: the triage flow as a graph

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 7. Chapter 22's design (a workflow with one agentic step) goes into code. Vikram (CISO) and Farah (compliance) ask the same question from different angles: "When something goes wrong with a claim, can you show us exactly what happened, step by step?"

**Your implementation:**
- **Explicit states:** `received → extracted → validated → policy_resolved → findings (agentic) → findings_checked → routed → (fast_track | standard_review | senior_review)`. Each transition is logged with its inputs and outputs (Chapter 28).
- **Patterns, named in the design doc:** a **router** at intake (document types, and claims needing special handling); a **prompt chain** for extract → validate; **parallelisation** for checking several policy rules at once; an **evaluator-optimiser** around the agentic findings step (every finding must cite a clause or document that exists in the retrieved set, and numbers must be recomputable from the bill lines, with one revision attempt before escalating to "needs senior review").
- **Checkpoints in Postgres,** so a crashed run resumes from the last completed state, and Farah's team can replay any claim's journey.
- **The framework decision, recorded:** LangGraph for the orchestration, because the explicit graph and durable checkpoints matched the audit requirement. Tools, prompts, the validator and the evaluator live in plain modules with their own tests. Arjun asks about AutoGen, which another Sahyadri team had prototyped with. You point to the archive notice, and the team's prototype goes on the migration list.

**What the evaluator taught the team** (fictional): in the first week of shadow running, the evaluator escalated 11% of findings, and the adjusters judged a third of those escalations unnecessary. Most involved derived amounts, such as a room-rent excess computed from the bill. You change the check to recompute derived amounts from the bill lines instead of requiring them verbatim. Unnecessary escalations drop, and the measured rate of wrong findings stays at zero on the review sample. It's the same false-positive lesson as §3, at production scale.

## Build spec: Patterns, measured, and a graph version

- **Goal:** add routing and evaluator-optimiser patterns to your Chapter 22 agent, measure their effect in three columns, then re-implement the design as an explicit graph.
- **Stack:** your Chapter 22 `agentlab/`; Chapter 19's intent classifier (or an LLM router); LangGraph (or another framework you choose), with a checkpointer; pytest.
- **Steps:**
  1. Router: out-of-scope → refuse; structured lookups → workflow; others → agent.
  2. Evaluator: structural checks (tool errors acknowledged; numbers grounded *or* recomputable; citations exist), one revision, then escalate.
  3. Measure four configurations (agent; + router; + evaluator; + both) on at least 20 tasks: correct, escalated, confidently wrong, with pass^3 for the best configuration.
  4. Inspect every escalation, and classify it as justified or a false positive. Improve the evaluator once, and re-measure.
  5. Re-implement as a graph with a checkpointer. Show that the results match, and demonstrate resuming a run from a checkpoint.
- **Acceptance criteria:**
  - [ ] A three-column results table for the four configurations, with measured numbers
  - [ ] An escalation review: justified vs false positives, before and after your evaluator fix
  - [ ] Graph and plain versions produce the same outputs on the test set (a test)
  - [ ] A resume demo: kill a run mid-way, resume from the checkpoint, same final result
  - [ ] A one-page framework decision record using §5's criteria
- **Stretch:** add a parallel step (check three policy rules concurrently) and an orchestrator-workers variant, and compare cost and latency.

**Hand this to your coding agent:**
```text
In `agentlab/`, add patterns.py: route(task) using my intent classifier (out_of_scope -> refuse; regex-detected simple
lookups -> workflow; else agent) and evaluate(final, observations) returning feedback or None (tool errors must be
acknowledged; numbers in the answer must appear in observations OR be recomputable as products/sums of observed numbers;
cited IDs must exist). run_with_patterns(model, task, use_router, use_evaluator): one revision with the feedback, then
Escalation. graph.py: the same design as a LangGraph StateGraph (nodes router, refuse, workflow, think, act, check; conditional
edges) compiled with a SQLite or Postgres checkpointer; thread_id per task. bench.py: four configurations x tasks.yaml ->
correct / escalated / wrong, plus pass^3; escalations.csv for manual review. tests: graph vs plain parity; resume-from-
checkpoint gives the same final result; evaluator unit tests including a derived-number case (1% of 500000 = 5000).
```

## Mental game

Patterns and frameworks are tools for clarity, not for impressing anyone. The best agent designs look almost boring in a diagram: a router, a chain, one bounded judgement step, an evaluator, an escalation path. When a colleague proposes a swarm of collaborating agents, ask the patient question: "Which of these steps actually needs the model to decide?" And when you choose a framework, choose as if you'll have to migrate off it in two years, because you might.

## Interview corner

1. **"LangGraph or plain code? Defend it."**
   *Testing:* pragmatic architecture.
   *Outline:* plain code for simple chains, routers and one bounded loop, with minimal dependencies. A framework when you need explicit graphs, durable checkpoints, human pauses and shared tracing. Either way, keep tools, prompts and evaluators in portable modules, and the eval suite framework-independent. Mention that our graph version matched the plain version's behaviour, and that the value was structure and checkpoints, not shorter code.

2. **"Name the main workflow patterns, and give an enterprise example of each."**
   *Testing:* vocabulary and application.
   *Outline:* chaining (extract → validate → summarise), routing (intent → handler), parallelisation (concurrent rule checks; voting), orchestrator-workers (dynamic research across sources), evaluator-optimiser (draft → check citations → revise or escalate).

3. **"How would you make an agent's answers more reliable without changing the model?"**
   *Testing:* design levers.
   *Outline:* route out-of-scope and simple cases away from the agent; constrain the tools; add external evaluators (groundedness, citations, number checks) with one revision and then escalation; limits; explicit states. Measure correct, escalated and wrong separately, and watch for evaluator false positives.

4. **"Your evaluator is escalating too many correct answers. What do you do?"**
   *Testing:* precision–recall thinking.
   *Outline:* sample and classify the escalations; find the false-positive pattern (for example derived numbers); refine the check (recompute derivations; require shown working); re-measure both escalations and wrong answers; set thresholds by error cost with the business owner.

5. **"A team built on a framework that's now archived. What's your plan?"**
   *Testing:* lifecycle management.
   *Outline:* assess the risk (no security fixes); check the official successor and its migration guides (for example AutoGen → Microsoft Agent Framework); separate portable logic from orchestration; port behind the existing eval suite; migrate incrementally with parity tests; update the runbook.

6. **"When is multi-agent worth it?"**
   *Testing:* restraint (preview of Chapter 25).
   *Outline:* when sub-tasks are genuinely separable and benefit from clean contexts or parallelism. Otherwise a single agent plus workflows is cheaper and more reliable. Every extra agent adds failure points, cost and evaluation burden.

## Checklist

- [ ] I can name the five workflow patterns and the main agent patterns, with examples.
- [ ] I've measured a router and an evaluator in three columns: correct, escalated, wrong.
- [ ] I review escalations for false positives, and tune checks accordingly.
- [ ] I can model an agentic process as an explicit graph with checkpoints, and resume it.
- [ ] I choose plain code vs a framework with stable criteria, and keep core logic portable.
- [ ] I check frameworks' maintenance status (for example AutoGen archived, TGI in maintenance) before adopting them.

## Key takeaways

- **Five workflow patterns** (chaining, routing, parallelisation, orchestrator-workers, evaluator-optimiser) cover most enterprise agent designs. Compose them.
- **Routing gives the model only the work that needs it:** 8 → 9 correct in our test, and the out-of-scope joke disappeared.
- **Evaluators turn wrong answers into escalations:** 0 confidently wrong with router + evaluator, but measure their false positives (one correct derived answer was escalated).
- **Report three columns:** correct, escalated, confidently wrong.
- **Explicit graphs make agents observable and resumable.** LangGraph matched the hand-written behaviour exactly, and added checkpoints and a diagram.
- **Choose frameworks by stable criteria, and keep logic portable.** Frameworks churn: AutoGen was archived in November 2026, with Microsoft Agent Framework as its successor.

## Answers to "Pause and think"

**(1) An evaluator escalating 15%, half of them unnecessarily.** Options: (a) **refine the check** to remove the false-positive pattern (allow recomputable derived numbers, normalise formats, check citations by clause content rather than exact strings); (b) **add a second-stage check** for escalated cases (a stronger model or a different verifier) before involving a human; (c) **adjust the threshold** by risk, keeping the check strict for high-value claims and lenient for low-risk information queries; (d) **improve the generator** so its answers are easier to verify (show derivations, cite clause IDs). Decide by measuring each option's effect on *both* the wrong-answer rate and the escalation rate, priced with the business owner: the cost of a wrong answer reaching a customer vs the cost of an adjuster's review minutes.

## What's next

Chapter 24 covers how agents connect to tools at enterprise scale: the Model Context Protocol (MCP), with its hosts, clients and servers, how to build an MCP server for Sahyadri's systems, and the security questions that come with exposing tools to models.

## Sources

- [Anthropic, "Building effective agents" (Dec 2024)](https://www.anthropic.com/engineering/building-effective-agents): the five workflow patterns; simplicity guidance. Read this session (for Ch 22).
- [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview): "low-level orchestration framework and runtime for long-running, stateful agents"; checkpointing and resume; human-in-the-loop. Read this session.
- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/): lightweight, few abstractions; upgrade of Swarm; agents, handoffs, guardrails, sessions, tracing. Read this session.
- [Claude Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview): Claude Code as a library; the same tools, agent loop and context management; Python and TypeScript; built-in tools; hooks, subagents, MCP, permissions. Read this session.
- [Google Agent Development Kit](https://adk.dev/): an open-source agent framework in Python, TypeScript, Go, Java and Kotlin; graph workflows in ADK 2.0. Read this session (redirected from google.github.io/adk-docs).
- [Microsoft Agent Framework overview](https://learn.microsoft.com/en-us/agent-framework/overview/): .NET, Python, Go; the direct successor to AutoGen and Semantic Kernel. Read this session (Oct 2026).
- [AutoGen repository](https://github.com/microsoft/autogen): archived 20 Nov 2026; no longer maintained; new users directed to Microsoft Agent Framework. Read this session.
- [CrewAI docs](https://docs.crewai.com/): crews and flows. Read this session.
- LlamaIndex framework docs: agents and workflows (description from a summary ⚠ Verify at developers.llamaindex.ai).
- **Measurements (this session, Apple M4):** Chapter 22's 10 tasks and tools; Qwen2.5-3B-Instruct (4-bit GGUF) via llama-cpp-python, temperature 0; router = Chapter 19's intent classifier (multilingual-e5-large + logistic regression) plus a regex rule; evaluator = structural checks (error acknowledgement, numbers present in observations) with one revision, then escalation. LangGraph 1.2.24 with `InMemorySaver`; line counts via `wc -l`. Results as in §3 and §4. A small experiment, at a single temperature.
