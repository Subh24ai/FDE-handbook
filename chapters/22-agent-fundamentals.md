# Chapter 22: Agent Fundamentals

> **In one minute:** An agent is an LLM that decides its own next step. It observes, chooses a tool, reads the result, and repeats until it judges the task done. That flexibility is its power and its danger: every decision the model makes is a place where it can go wrong, and errors compound across steps. This chapter explains the agent loop, tools, memory and planning, and the central design choice: a **workflow** (your code controls the path) or an **agent** (the model controls the path). We built a minimal agent from scratch, about 60 lines of loop with no framework, and ran it on 10 Sahyadri tasks with three local model sizes. A **deterministic workflow solved 10/10 in under a millisecond**. The agent solved **0/10 with a 0.5B model, 6/10 with 1.5B and 8/10 with 3B**. The 1.5B model **invented facts**, claiming a non-existent claim was "pending", and the 3B model was **inconsistent across runs** (only 5 of 10 tasks succeeded in all three repeated runs). That's why the first rule of agents is to use one only when the task genuinely needs model-driven control.

**You will be able to:**
- Explain the agent loop and its components (model, tools, instructions, memory, planning) in plain terms.
- Decide between a workflow, a workflow with one agentic step, and a full agent, using explicit criteria.
- Build a minimal agent loop from scratch: tool calls, observations, error handling, step limits.
- Recognise the main agent failure modes (loops, tool misuse, fabrication, instruction drift, inconsistency) and design against each.
- Measure agent reliability with task success *and* consistency across runs.

**Key terms:**
- **Agent:** a system where an LLM dynamically directs its own process and tool usage to accomplish a task.
- **Workflow:** a system where LLMs and tools are orchestrated through predefined code paths.
- **Agent loop:** observe → decide (think) → act (call a tool) → observe the result → repeat until done.
- **Tool:** a function the agent can call (look up a claim, search policy text, send a notification).
- **Observation:** the result of a tool call, fed back into the model's context.
- **ReAct:** a prompting pattern that interleaves reasoning traces with actions.
- **Memory:** short-term (the context window), long-term (external stores retrieved when needed), episodic (records of past runs).
- **Planning:** decomposing a goal into steps, either upfront or adaptively.
- **Autonomy level:** how much the agent may decide and do without human approval.
- **pass^k:** the share of tasks an agent solves in *all* of k repeated trials, a consistency metric.

## Mind map

```mermaid
mindmap
  root((Agent fundamentals))
    What
      LLM directs its own steps
      Loop observe decide act
      Components model tools instructions
    Workflow vs agent
      Code controls the path
      Model controls the path
      Workflow plus one agentic step
    Components
      Tools
      Memory
      Planning
      Stopping rules
    Failure modes
      Loops and step limits
      Tool misuse
      Fabrication
      Instruction drift
      Inconsistency
      Runaway cost
    Measurement
      Task success
      Steps and tool errors
      pass at k
    Autonomy
      Suggest
      Act with approval
      Act and report
```

## Why this matters for an FDE

"Agents" are what many customers think they want in 2026. Vendors market everything as agentic, and boards ask about "AI agents." The FDE has to translate that enthusiasm into a system that works reliably in production. Gartner's warning, quoted in Chapter 02, applies directly: it predicted that over 40% of agentic AI projects will be cancelled by the end of 2027, describing most current projects as "early stage experiments or proof of concepts that are mostly driven by hype." The cure isn't avoiding agents. It's using them where they fit, bounding them, and measuring them honestly.

> **Common misconception:** "An agent is more advanced than a workflow, so it's better." → An agent trades predictability for flexibility. For tasks with a known structure, a workflow is faster, cheaper, more reliable and easier to audit. In our test the workflow solved every task, while the best agent solved 8 of 10, and inconsistently. Agents earn their place on tasks whose steps *can't* be known in advance.

## 1. What an agent is

**Core idea:** an agent is a loop in which the model, not your code, decides what to do next.

**Precision. Two definitions to use with customers:**
- Anthropic: "**Workflows** are systems where LLMs and tools are orchestrated through predefined code paths. **Agents**, on the other hand, are systems where LLMs dynamically direct their own processes and tool usage, maintaining control over how they accomplish tasks" ([Anthropic, "Building effective agents," Dec 2024](https://www.anthropic.com/engineering/building-effective-agents)).
- OpenAI: "Agents are systems that independently accomplish tasks on your behalf," built from "three core components": a **model** ("the LLM powering the agent's reasoning and decision-making"), **tools** ("external functions or APIs the agent can use to take action") and **instructions** ("explicit guidelines and guardrails defining how the agent behaves") ([OpenAI, "A practical guide to building agents"](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)).

**The loop:**

```mermaid
flowchart LR
  T["Task + instructions"] --> D{"Model decides<br/>next action"}
  D -->|call a tool| A["Your code executes the tool<br/>validate, authorise, run"]
  A --> O["Observation<br/>result or error"]
  O --> D
  D -->|final answer| F["Answer"]
  D -.->|step or cost limit reached| X["Stop safely<br/>escalate"]
```

The idea of interleaving reasoning with actions was popularised by **ReAct**, which explored using LLMs "to generate both reasoning traces and task-specific actions in an interleaved manner" ([Yao et al., arXiv 2210.03629](https://arxiv.org/abs/2210.03629)). Modern APIs implement the loop through native tool calling (Chapter 14), but the structure is the same.

## 2. Workflow or agent? Decide deliberately

**Core idea:** start with the simplest design that solves the problem, and give the model control only over the decisions that truly need it.

**Precision. The guidance from both major providers points the same way:**
- Anthropic recommends "finding the simplest solution possible, and only increasing complexity when needed," adding complexity "*only* when it demonstrably improves outcomes." It notes that "the autonomous nature of agents means higher costs, and the potential for compounding errors," and that agents fit "open-ended problems where it's difficult or impossible to predict the required number of steps."
- OpenAI suggests agents for three kinds of work: "complex decision-making" (nuanced judgement and exceptions, for example "refund approval in customer service workflows"), "difficult-to-maintain rules" (unwieldy rulesets), and "heavy reliance on unstructured data," for example "processing a home insurance claim."

**A practical decision table:**

| Question | If yes → | If no → |
|---|---|---|
| Can you write down the steps in advance (even with branches)? | **Workflow** | Consider an agent |
| Is the number of steps unpredictable, varying by case? | Agent | Workflow |
| Is one step a judgement call over messy, unstructured input? | **Workflow with one agentic or LLM step** | Plain workflow |
| Are wrong actions expensive or irreversible? | Workflow, or an agent with **approval gates** (Chapter 25) | Either |
| Do you need a predictable cost and latency per task? | Workflow | Agent (with budgets) |
| Must auditors see exactly why each step happened? | Workflow (plus logged LLM decisions) | Either, with tracing (Chapter 28) |

**The middle ground is usually the answer: a workflow with one agentic step.** The code handles the predictable path (extract → validate → look up → route), and the model handles the one genuinely open-ended judgement: "given these documents and this rule set, what's unusual about this claim?" Chapter 23 covers the standard workflow patterns: chaining, routing, parallelisation, orchestrator-workers, evaluator-optimiser.

## 3. Components: tools, memory, planning, stopping

**Tools.** Everything from Chapter 14 applies: detailed descriptions, typed arguments, validation and authorisation in *your* code, errors returned as observations, idempotent side effects (Chapter 06). Start with **read-only tools**. Add write tools only with approvals (Chapter 25).

**Memory.** Lilian Weng's widely cited survey maps agent memory to human memory: "short-term memory as in-context learning. It is short and finite, as it is restricted by the finite context window length of Transformer," and "long-term memory as the external vector store that the agent can attend to at query time, accessible via fast retrieval" ([Weng, "LLM Powered Autonomous Agents," Jun 2023](https://lilianweng.github.io/posts/2023-06-23-agent/)). In enterprise terms:
- **Short-term:** the conversation and tool results in the current context. Manage it with Chapter 13's budgets and tool-result clearing.
- **Long-term:** retrieved knowledge (RAG, Chapters 16–17) and stored facts (customer preferences, case notes) with permissions (Chapter 09).
- **Episodic:** logs of past runs, used for evaluation and improvement (Chapter 28). Be careful about feeding them back automatically.

**Planning.** Agents can plan upfront ("first look up the claim, then the policy, then the clause") or adaptively, step by step. Explicit plans help with debugging and approvals. A shown plan lets a human or a checker catch a wrong approach before it runs.

**Stopping rules, the most neglected component:** a maximum number of steps, a maximum cost or token budget, a wall-clock timeout, and a defined "give up and escalate" behaviour. Without them, a confused agent loops until something external kills it. Our 0.5B agent hit the step limit on 7 of 10 tasks.

## 4. Building a minimal agent from scratch

**Core idea:** the core loop is small enough to write yourself, and writing it once makes every framework (Chapter 23) easier to understand and debug.

Our agent's loop (simplified; the full file is about 60 lines):

```python
def run_agent(llm, task, max_steps=6):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    for step in range(max_steps):
        out = llm.create_chat_completion(messages=msgs, response_format={"type": "json_object"},
                                         temperature=0)["choices"][0]["message"]["content"]
        msgs.append({"role": "assistant", "content": out})
        act = json.loads(out)                                   # {"tool":..., "args":...} or {"final":...}
        if "final" in act:
            return act["final"]
        try:
            result = json.dumps(TOOLS[act["tool"]](**act.get("args", {})))
        except Exception as e:                                  # errors become observations, not crashes
            result = f"ERROR: {type(e).__name__}: {e}"
        msgs.append({"role": "user", "content": f"Tool result for {act.get('tool')}: {result}"})
    return None                                                 # hit the step limit: escalate
```

The system prompt lists three read-only tools (`get_claim_status`, `get_policy_summary`, `search_policy_clauses`, over Chapter 17's fictional corpus), the JSON action format, "never guess numbers," and the out-of-scope rule. JSON output was constrained by the local server (Chapter 14), and no output failed to parse in any run.

**The 10 tasks:** single-step lookups (claim status, sum insured); two-step chains (policy number → product → clause); a three-step chain (claim → its policy → product → co-payment clause); a non-existent claim (error handling); a product named only as "the family floater"; and an out-of-scope request ("tell me a joke about cricket").

**The deterministic workflow** for comparison: about 25 lines of Python that extract claim and policy numbers with regular expressions, detect the topic from keywords, call the same tools in a fixed order, and template the answer. No LLM.

## 5. What happened: reliability, measured

**Our results** (local GGUF models via llama-cpp-python on an Apple M4; temperature 0 unless stated; success = the final answer contains the expected fact):

| System | Success (of 10) | Steps | Tool calls | Tool errors | Step-limit hits | Time for all 10 |
|---|---|---|---|---|---|---|
| **Deterministic workflow** | **10** | n/a | n/a | n/a | n/a | **0.4 ms** |
| Agent, Qwen2.5-0.5B (4-bit) | **0** | 48 | 39 | 20 | **7** | 58 s |
| Agent, Qwen2.5-1.5B (4-bit) | **6** | 25 | 9 | 7 | 0 | 63 s |
| Agent, Qwen2.5-3B (4-bit) | **8** | 24 | 14 | 2 | 0 | 87 s |
| Agent, 3B, temperature 0.7, three runs | **7 / 6 / 8** | | | | | |
| …solved in *all three* runs (pass^3) | **5** | | | | | |

**The failures, read from the transcripts:**
- **Looping (0.5B):** the smallest model called tools repeatedly with wrong arguments (for example passing a policy number as the product name) and never finished. Seven tasks ended at the step limit.
- **Fabrication (1.5B):** asked about a claim that doesn't exist, it answered **"The claim SM-HC-9999 is pending"**. It invented a status, even though the tool had returned "not found." Asked for the room-rent limit, it returned the policy's **sum insured** ("INR 500,000") as the limit.
- **Giving up on multi-step reasoning (3B):** on the three-step task (claim → policy → product → co-payment clause), it answered "I can only help with policies and claims…" instead of completing the chain.
- **Instruction drift (3B):** despite the explicit out-of-scope rule, it told a cricket joke.
- **Inconsistency (3B at temperature 0.7):** 7, 6 and 8 successes across three runs, and only **5 of 10 tasks succeeded every time**.

**What the numbers teach:**
1. **Known-structure tasks belong in workflows.** Every one of these tasks had a predictable path, and the workflow was perfect, auditable and effectively free. The agent added cost, latency and failure modes, with no benefit *for these tasks*.
2. **Model capability is the floor for agents.** Agent success rose from 0 to 6 to 8 with model size. Production agents need models strong at tool use and multi-step reasoning (Chapter 12's bake-off should include agentic tasks), and even strong models make mistakes.
3. **The most dangerous failure is confident fabrication** after a tool error: "pending" for a claim that doesn't exist. Design against it: tool errors must be surfaced *structurally* (a final answer can't contradict an error observation; §6), not left to the model's honesty.
4. **Single-run success hides inconsistency.** The published research shows the same pattern at frontier scale. τ-bench introduced the pass^k metric "to evaluate the reliability of agent behavior over multiple trials," and found that "even state-of-the-art function calling agents (like gpt-4o) succeed on <50% of the tasks, and are quite inconsistent (pass^8 <25% in retail)" ([Yao et al., arXiv 2406.12045](https://arxiv.org/abs/2406.12045), Jun 2024). Current models are better, but the lesson stands: **measure consistency, not just one lucky run.**

**Caveats:** these are small local models (0.5B–3B), chosen because they run on a laptop. Frontier models do much better on tasks like these. The point isn't the absolute numbers. It's the *pattern* (capability floor, fabrication, inconsistency, and a workflow that beats an agent on structured tasks), which you should re-measure with the customer's actual models and tasks.

> **Pause and think (1):** Your agent passes 9 of 10 test tasks in a single run. What two additional measurements would you insist on before calling it pilot-ready?

## 6. Failure modes and their defences

| Failure | What it looks like | Defence |
|---|---|---|
| **Loops** | Repeating the same or similar tool calls | Step, time and cost limits; detect repeated calls; escalate |
| **Tool misuse** | Wrong tool, or wrong argument types and values | Detailed tool descriptions (Chapter 14), strict schemas, argument validation with helpful errors |
| **Fabrication after errors** | Answering as if a failed lookup succeeded | Structural checks: if any required tool returned an error, the final answer must acknowledge it, or the run escalates. Groundedness checks against observations (Chapter 29) |
| **Multi-step collapse** | Giving up or skipping steps on longer chains | A stronger model; explicit planning; or move the chain into a workflow |
| **Instruction drift** | Ignoring scope or format rules | Rules with reasons (Chapter 13); input routing (refuse out-of-scope before the agent runs; Chapter 19's intent classifier); output guardrails (Chapter 29) |
| **Inconsistency** | Different outcomes on the same task | Measure pass^k; lower temperature where the provider allows; reduce the agent's freedom; constrain with workflows |
| **Runaway cost** | Long loops with large contexts | Token budgets; tool-result clearing (Chapter 13); smaller models for sub-steps (Chapter 12) |
| **Unsafe actions** | Writing, sending or deleting wrongly | Read-only by default; approval gates; idempotency; audit (Chapter 25) |

The defences share a theme: **move reliability into code wherever you can.** Let the model decide only what code can't, and check its decisions with code where possible.

## 7. Autonomy levels: how much to let the agent do

**Core idea:** autonomy isn't on or off. Choose the level per action, based on the cost of a mistake.

| Level | The agent… | Example at an insurer |
|---|---|---|
| **0. Suggest** | Drafts; a human does everything | Drafts a triage note for the adjuster |
| **1. Act with approval** | Proposes an action; a human approves each one | Proposes "request a discharge summary from the hospital"; the adjuster clicks approve |
| **2. Act within limits** | Acts autonomously inside strict bounds, and reports | Sends a document-request SMS for claims under ₹50,000 (fictional threshold) |
| **3. Act and report** | Acts broadly, reports afterwards | Rarely appropriate in regulated customer-facing work |

OpenAI's guide calls human intervention "a critical safeguard enabling you to improve an agent's real-world performance without compromising user experience," and "especially important early in deployment." It also stresses that guardrails "should be coupled with robust authentication and authorization protocols, strict access controls, and standard software security measures." **Start every enterprise agent at level 0 or 1,** and raise autonomy per action as evaluation evidence accumulates (Chapter 25).

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Architecture | **Workflow** | Agent | Steps are known in advance | Steps are unpredictable and vary by case | Paying for flexibility you don't need (0/6/8 vs 10/10 in our test) |
| Middle ground | **Workflow + one agentic step** | A full agent | Most enterprise processes | Truly open-ended tasks | Unbounded behaviour in structured processes |
| Model for agents | **Strong tool-use model** (bake-off on agentic tasks) | A small or cheap model | The agent has real decisions to make | Sub-steps inside a workflow | Loops and fabrication (0.5B: 0/10) |
| Tool errors | **Structural handling** (errors must be reflected or escalated) | Trust the model to report them | Always | Never | Confidently wrong answers ("pending" for a non-existent claim) |
| Evaluation | **Success + pass^k + trajectories** | A single-run success rate | Anything going to users | Early spikes | Shipping an inconsistent agent |
| Autonomy | **Suggest / approve first** | Act autonomously | Regulated, customer-facing, or financial actions | Low-risk internal tasks with evidence | Irreversible wrong actions |

## Sahyadri Mutual: claims triage as a workflow with one agentic step

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 6. Meera has seen a vendor demo of "an autonomous claims agent" and asks whether Sahyadri's triage should "just be an agent." You walk her and Rajesh through the process as it actually runs:
1. Receive the claim and documents (Chapter 06's intake API).
2. Classify and extract the documents (Chapters 18 and 14).
3. Validate the fields and business rules (Chapter 14).
4. Look up the policy, its version in force on the admission date, and the coverage clauses (Chapters 07 and 16).
5. **Assess anything unusual:** mismatches between the diagnosis and the procedure, bills inconsistent with the policy's sub-limits, missing documents, patterns an adjuster should look at.
6. Route: fast-track, standard review, or senior review, with a summary for the adjuster.

**Your design:** steps 1–4 and 6 are a **workflow**: known, auditable, deterministic code with LLM calls only for extraction. Step 5 is the **one agentic step**: a bounded agent with read-only tools (`search_policy_clauses`, `get_claim_history`, `get_hospital_tariff`), a 6-step limit, a token budget, and a required structured output (a list of findings, each citing a clause or document). It's **level 0 autonomy**: it writes findings for the adjuster and never decides the claim.

**Why, in Rajesh's terms:** the parts with known steps must be right every time and explainable to the regulator, so they're code. The part that needs judgement over messy documents is where an LLM adds value, and even there it only *advises*.

**What evaluation showed** (fictional): on 150 historical claims with adjuster-labelled findings, the agentic step found 82% of adjuster-flagged issues. Its pass^3 consistency was 74% at the production model's settings. And in 3 runs it produced a "finding" that cited the wrong clause, all caught by a citation check (Chapter 16). Rajesh accepts it as a reviewer's assistant, and the consistency number goes on the dashboard to watch.

## Build spec: A minimal agent and an honest comparison

- **Goal:** build an agent loop from scratch, compare it with a workflow on the same tasks, and measure reliability properly.
- **Stack:** Python 3.12; `llmkit` (Chapter 05) with any tool-capable model (an API model, or local models via llama-cpp-python as in Chapter 20); your Chapter 14/16 tools (read-only).
- **Inputs:** at least 20 tasks: single-step, two-step, three-step, error cases (non-existent IDs), ambiguous references, and out-of-scope requests, each with an expected-answer check.
- **Requirements:**
  1. An agent loop (no framework) with JSON or native tool calls, errors as observations, step, time and token limits, and escalation on limits.
  2. A structural error rule: if any tool returned an error relevant to the answer, the final answer must acknowledge it, or the run escalates (implement and test it).
  3. A deterministic workflow baseline for the tasks that have a fixed structure.
  4. Metrics: success, steps, tool calls, tool errors, limit hits, latency, tokens, and pass^k for k = 3 at a non-zero temperature (or across seeds).
  5. A transcript log per run, for failure analysis.
- **Acceptance criteria:**
  - [ ] A results table: workflow vs agent (at least two models), with all metrics, measured
  - [ ] A pass^3 figure for your best agent configuration
  - [ ] At least three failures categorised with the §6 table, with transcripts
  - [ ] The structural error rule demonstrably prevents a fabricated answer (a test with a scripted fake model)
  - [ ] A one-page recommendation: which tasks should be workflow, workflow + agentic step, or agent
- **Stretch:** add an explicit planning step (the plan is shown, then executed), and measure whether it improves multi-step success.

**Hand this to your coding agent:**
```text
Create `agentlab/` (Python 3.12) using my `llmkit`. tools.py: read-only tools get_claim_status, get_policy_summary,
search_policy_clauses over fixtures; each raises LookupError on unknown IDs. agent.py: run_agent(model, task, max_steps=6,
max_tokens_total, timeout_s) implementing the loop: model returns {"tool","args"} or {"final"} (JSON mode or native tool
calls); execute tools with argument validation; append observations; on any exception append "ERROR: ..." as the
observation. Structural rule: track tool errors; if the final answer does not mention a recorded error relevant to the task
(simple check: the error's ID string or 'not found' phrase), return Escalation instead. Detect repeated identical tool calls
(3x) -> Escalation. workflow.py: deterministic baseline for fixed-structure tasks. bench.py: tasks.yaml {task, expected_regex,
category}; run the workflow and the agent for each model; at temperature>0 run k=3 trials and compute pass^k; log
transcripts to runs/*.jsonl; output results.md. Tests with FakeLLM: error rule, loop detection, step limit.
```

## Mental game

Agents are exciting to build and humbling to evaluate. You'll feel the pull to show the magical run where the agent chains five tools perfectly. Resist it. Show the boring workflow that solves the structured cases every time, the pass^k number for the agentic part, and the transcript of the failure you designed against. Customers trust the FDE who says "this part should *not* be an agent" more than the one who says yes to everything.

## Interview corner

1. **"What is an agent? When would you avoid building one?"**
   *Testing:* clear definitions and judgement.
   *Outline:* an LLM that directs its own steps and tool use in a loop (vs a workflow, where code directs the path). Avoid one when the steps are known, errors are costly, predictable cost and latency matter, or an audit needs determinism. Use one for open-ended tasks with unpredictable steps. The middle ground is a workflow with one agentic step.

2. **"Walk me through how you'd build an agent from scratch."**
   *Testing:* mechanics.
   *Outline:* a system prompt (role, tools, rules, output format); a loop: model → action → execute the tool (validate, authorise) → observation → repeat; errors as observations; step, time and cost limits; escalation; logging every step. Read-only tools first.

3. **"Your agent sometimes says a claim is 'pending' when the lookup actually failed. How do you fix it?"**
   *Testing:* fabrication defence.
   *Outline:* don't rely on prompt honesty. Add a structural rule (tool errors must be reflected in the answer, or the run escalates), groundedness checks against observations, clearer error messages from tools, a stronger model, and tests with scripted failures. Measure the fabrication rate on error cases.

4. **"How do you measure whether an agent is reliable enough?"**
   *Testing:* evaluation depth.
   *Outline:* task success on a representative set, *plus* consistency (pass^k across repeated runs; τ-bench showed frontier agents under 50% success with pass^8 below 25% in retail in 2024), trajectory checks (steps, tool errors, loops), the cost and latency distribution, and severity-weighted failures. Shadow mode before autonomy.

5. **"An executive wants an 'autonomous claims agent.' What do you propose?"**
   *Testing:* translating hype into design.
   *Outline:* map the process; make the known steps a workflow; add one bounded agentic step for genuine judgement; read-only tools; level-0 or level-1 autonomy (suggest or approve); evaluation with consistency metrics; raise autonomy per action as evidence accumulates.

6. **"What memory does an agent need?"**
   *Testing:* concepts applied.
   *Outline:* short-term (the context window, managed with budgets and tool-result clearing), long-term (permissioned retrieval of knowledge and facts), episodic (run logs for evaluation and improvement; careful about feeding them back automatically). Most enterprise agents need far less memory than demos suggest.

## Checklist

- [ ] I can define agents vs workflows with the providers' own definitions.
- [ ] I choose workflow / workflow + agentic step / agent using explicit criteria.
- [ ] I've built an agent loop from scratch, with errors as observations and step, time and cost limits.
- [ ] I've compared an agent against a workflow on the same tasks.
- [ ] I measure pass^k, not just single-run success.
- [ ] I have structural defences against fabrication after tool errors.
- [ ] I set autonomy levels per action, starting at suggest or approve.

## Key takeaways

- **An agent is an LLM in a loop that decides its own next step.** That's powerful for open-ended work, and risky everywhere else.
- **Prefer workflows for known structure.** In our test, a 25-line workflow solved 10/10 instantly, while the agents solved 0, 6 and 8 out of 10 by model size.
- **The middle ground wins in enterprises:** a workflow with one bounded agentic step for genuine judgement.
- **Model capability sets the floor.** Small models looped or fabricated, so bake off models on agentic tasks.
- **Fabrication after tool errors is the most dangerous failure.** Defend with structural checks, not prompts alone.
- **Measure consistency:** only 5 of 10 tasks passed in all three runs for our best agent, and published benchmarks show the same pattern at frontier scale.
- **Start at low autonomy** (suggest or approve), and earn higher autonomy with evidence.

## Answers to "Pause and think"

**(1) An agent at 9/10 in one run.** (a) **Consistency:** run each task several times (pass^k), at the production settings. 9/10 once might be 6/10 reliably. (b) **Failure severity and behaviour on hard cases:** what does it do on error cases (non-existent IDs, tool failures) and out-of-scope requests? Does it fabricate, loop, or escalate correctly? Also worth measuring: cost and latency distributions, especially the worst cases, and performance on a *larger, representative* task set, since 10 tasks is too few to estimate a rate.

## What's next

Chapter 23 covers the patterns and frameworks for building beyond the minimal loop: prompt chaining, routing, parallelisation, orchestrator-workers and evaluator-optimiser, plus when a framework (LangGraph, the OpenAI Agents SDK, the Claude Agent SDK and others) helps, and when plain code is better.

## Sources

- [Anthropic, "Building effective agents" (19 Dec 2024)](https://www.anthropic.com/engineering/building-effective-agents): workflows vs agents; "simplest solution possible"; complexity only when it improves outcomes; agents for open-ended problems; higher costs and compounding errors; the named workflow patterns. Read this session (the page notes the tooling landscape has changed since publication).
- [OpenAI, "A practical guide to building agents" (PDF)](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf): the agent definition; three core components; when to build agents (complex decisions, hard-to-maintain rules, unstructured data, for example insurance claims); human intervention; guardrails plus authentication and authorisation. Read this session (PDF text extracted locally).
- [Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models" (arXiv 2210.03629)](https://arxiv.org/abs/2210.03629): interleaved reasoning traces and actions. Read this session.
- [Lilian Weng, "LLM Powered Autonomous Agents" (23 Jun 2023)](https://lilianweng.github.io/posts/2023-06-23-agent/): planning, memory and tool use; short-term memory as in-context learning; long-term memory as an external vector store. Read this session.
- [Yao et al., "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains" (arXiv 2406.12045)](https://arxiv.org/abs/2406.12045): the pass^k metric; <50% success and pass^8 <25% (retail) for state-of-the-art function-calling agents in 2024. Read this session.
- [Gartner prediction via SD Times (Jun 2025)](https://sdtimes.com/agentic-ai/gartner-more-than-40-of-agentic-ai-projects-will-be-canceled-in-next-few-years/): over 40% of agentic AI projects cancelled by end of 2027. Read this session (for Ch 02).
- **Measurements (this session, Apple M4):** a from-scratch agent loop (JSON actions via llama-cpp-python `response_format=json_object`, max 6 steps) with Qwen2.5-Instruct 0.5B / 1.5B / 3B (4-bit GGUF, Metal), temperature 0, seeds fixed; plus 3B at temperature 0.7 over three seeds for pass^3. A deterministic regex/keyword workflow baseline. Ten fictional tasks over read-only tools backed by Chapter 17's corpus. Results as in §5. Small local models, chosen for laptop feasibility; frontier models perform much better.
