# Chapter 13: Prompt and Context Engineering

> **In one minute:** A prompt isn't a magic spell. It's a specification for a capable but literal colleague who knows nothing about your customer. *Prompt engineering* is writing that specification well: role, task, rules with their reasons, examples, output format. *Context engineering* is the wider job of deciding everything that goes into the model's window on each call: which documents, how much history, which tool results, in what order, within a token budget. It's also about keeping that window stable enough to cache. This chapter covers both, using the providers' own guidance (which sometimes disagrees, so you test), and treats prompts as code: versioned, reviewed and protected by regression tests. The context assembler and prefix-stability check shown here were run in this session.

**You will be able to:**
- Write a structured prompt (role, task, rules with reasons, examples, format) that a reviewer can understand.
- Explain when examples help, how many to use, and why reasoning models need different prompting.
- Assemble the context window deliberately: rank, budget, order and trim, and explain each choice.
- Design prompts that benefit from prompt caching, and spot the changes that silently break it.
- Treat prompts as code: version them, review them, and gate changes on regression tests.

**Key terms:**
- **System / developer prompt:** instructions from the application builder that take priority over user messages.
- **Few-shot examples:** sample inputs with ideal outputs, included in the prompt to show the expected pattern.
- **Structured prompt:** a prompt divided into labelled sections (for example with XML tags or Markdown headers).
- **Context engineering:** curating everything placed in the model's context window on each call: instructions, documents, history, tool results.
- **Context rot:** the decline in a model's ability to use information as the context grows longer.
- **Token budget:** the share of the context window allocated to each component.
- **Prompt caching:** reusing the provider's processed form of an unchanged prompt prefix, to cut cost and latency.
- **Prefix stability:** keeping the cacheable beginning of the prompt byte-identical across requests.
- **Compaction:** summarising a long conversation so it can continue within the window.
- **Prompt regression test:** a test that checks a prompt change hasn't broken previously correct behaviour.

## Mind map

```mermaid
mindmap
  root((Prompt and context engineering))
    Prompt anatomy
      Role
      Task
      Rules with reasons
      Examples
      Output format
    Provider guidance
      Clear and direct
      Explain motivation
      Structure with tags
      Long docs first, question last
      Reasoning models need less prescription
    Context engineering
      What goes in
      Ranking and budget
      Order and placement
      History trimming
      Compaction and notes
      Just-in-time retrieval
    Caching
      Prefix match
      Stable content first
      Silent invalidators
      Minimum length
    Prompts as code
      Versioning
      Review
      Regression tests
      Change log
    Anti-patterns
      Shouting rules
      Contradictions
      Example overfitting
      Stuffing the window
```

## Why this matters for an FDE

In customer work, the prompt is where the business rules live: "never promise a claim outcome," "cite the clause," "answer in the customer's language." When something goes wrong in a pilot, the first suspect is usually the prompt or the context, not the model. Three field realities make this a core FDE skill:

1. **Prompts encode commitments.** Compliance (Chapter 33) will ask what the assistant is instructed to do and not do. A clear, versioned prompt is the answer. A prompt that lives in a notebook cell isn't.
2. **Small prompt changes have large, invisible effects.** Fixing one failure can break three others. Without regression tests you won't know until users tell you.
3. **Context decides cost and quality together.** What you put in the window drives token cost (Chapter 11), latency, and whether the right evidence is even there.

> **Common misconception:** "Prompt engineering is a bag of tricks: magic phrases, 'think step by step', threats and bribes." → The providers' own guidance is mostly about *clear specification*: explain the task and why, structure the input, show examples, define the output. Treat a prompt like a design document for a smart new colleague, not like an incantation.

## 1. The anatomy of a good prompt

**Core idea:** a good prompt answers the questions a smart new colleague would ask on day one: who am I helping, what's the task, what are the rules and *why*, what does good look like, and in what format?

**Intuition.** Anthropic's guidance puts it well: "Think of Claude as a brilliant but new employee who lacks context on your norms and workflows" ([Anthropic prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md)). You wouldn't hand a new employee a list of shouted rules. You'd explain the job.

**Precision. The parts, in a common order:**

| Part | Contents | Provider guidance (read this session) |
|---|---|---|
| **Role / identity** | Who the assistant serves and its purpose | "Setting a role in the system prompt focuses Claude's behavior and tone for your use case" (Anthropic). OpenAI's guide starts the developer message with **Identity**: "purpose, communication style, and high-level goals" |
| **Task and instructions** | What to do, step by step if needed | "Claude responds well to clear, explicit instructions" (Anthropic); Google advises "clear and specific instructions" |
| **Rules with reasons** | Constraints, and *why* they exist | Explaining motivation "can give Claude more information about your goals," and "Claude can generalize from the explanation" (Anthropic) |
| **Examples** | Input → ideal output pairs | See §2 |
| **Context** | Documents, data, retrieved passages | OpenAI: context is "usually best positioned near the end of your prompt"; Anthropic: put long documents near the top, and the question at the end (§4) |
| **Output format** | Structure, length, language | Anthropic: "Tell Claude what to do instead of what not to do"; use format indicators; match your prompt style to the desired output |

**Structure it.** Use labelled sections. Anthropic notes that "XML tags help Claude parse complex prompts unambiguously, especially when your prompt mixes instructions, context, examples, and variable inputs." OpenAI's guide says Markdown headers, lists and XML tags can all mark sections. The labels also make prompts easier for *humans* to review.

**Rules with reasons, in practice.** Compare:
- ❌ "NEVER mention claim approval."
- ✅ "Don't say whether a claim will be approved. Agents read your answer to customers, and only an adjuster can decide a claim. If asked, explain the next step and the expected timeline instead."

The second version tells the model what to do *instead*, and the reason lets it handle cases you didn't anticipate ("Will my bill be covered?" is the same rule in different words).

**So what.** Write prompts that a compliance officer could read and understand. If a rule isn't clear to a human reviewer, it isn't reliably clear to the model either.

## 2. Examples: powerful, and easy to misuse

**Core idea:** examples are one of the strongest steering tools, but they teach the model to copy *everything* about them, including the quirks you didn't intend.

**Precision. What the providers say, and where they differ:**
- **Anthropic:** "Examples are one of the most reliable ways to steer Claude's output format, tone, and structure," with the tip to "include 3–5 examples," make them relevant and diverse, and wrap them in `<example>` tags.
- **Google:** "We recommend to always include few-shot examples in your prompts," while warning that "if you include too many examples, the model may start to overfit the response to the examples" ([Google AI Studio prompting strategies](https://aistudio.google.com/docs/prompting-strategies)).
- **Anthropic's context-engineering guidance:** recommends curating "a set of diverse, canonical examples" rather than stuffing in every edge case ([Anthropic Engineering, Sep 2025](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).
- **OpenAI:** advises showing "a diverse range of possible inputs with the desired outputs," and notes that reasoning models "provide better results on tasks with only high-level guidance," whereas other GPT models "benefit from precise instructions" ([OpenAI prompt engineering guide](https://developers.openai.com/api/docs/guides/prompt-engineering)).

**Reconciling them:** examples almost always help with *format and tone*. How many you need, and how prescriptive the instructions should be, varies by model and task, especially for reasoning models. **That's an empirical question: test it with your eval set** (Chapter 27), as you would any other design choice.

**Example hygiene:**
- **Diverse:** cover languages (English, Hindi, Marathi), easy and hard cases, and at least one "not found" case.
- **Canonical:** each example shows the *ideal* behaviour, including citations and length.
- **Not from your test set:** examples drawn from the eval set inflate scores (Chapter 12's held-out rule).
- **Watch for copying:** if every example answer is exactly two sentences, every answer will be. If every example cites clause 4.2, the model may over-cite 4.2.

## 3. Prompting reasoning models and newer models

**Core idea:** newer and reasoning-capable models often need *less* prescriptive prompting. Instructions written to push older models can make newer ones overdo things.

**Precision.** OpenAI's guide compares a reasoning model to "a senior co-worker" who can be given a goal, and other GPT models to "a junior coworker" who performs best "with explicit instructions." Anthropic's guidance for its recent models warns that emphatic instructions written for older models can cause over-triggering. For example, "Instructions such as 'If in doubt, use [tool]' cause overtriggering," and the fix is to "soften any aggressive language": "Use this tool when..." rather than "CRITICAL: You MUST use this tool when...".

**Practical rules:**
- **State the goal and the constraints; let the model plan.** Don't script every step for a reasoning model unless testing shows it helps.
- **Remove legacy shouting** ("CRITICAL", "MUST", repeated warnings) when migrating to a newer model, then re-run the evals.
- **Don't ask a reasoning model to "think step by step"** in its visible answer if it already reasons internally. Ask for the final answer in the format you need.
- **Re-tune prompts on every model change** (Chapter 12, §5). A prompt is tuned to a model, not universal.

## 4. Context engineering: deciding what goes in the window

**Core idea:** each call's context window is a scarce budget. Decide what goes in, how much of each, and in what order, and treat that assembly as a component you design and test.

**Intuition.** Anthropic's engineering team describes LLMs as having "an 'attention budget' that they draw on when parsing large volumes of context," where "every new token introduced depletes this budget by some amount." They call the degradation with length **context rot**: "as the number of tokens in the context window increases, the model's ability to accurately recall information from that context decreases" ([Anthropic Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). That's consistent with the "lost in the middle" findings in Chapter 11.

**Precision. What competes for the window:**

```mermaid
flowchart LR
  subgraph Window["Context window, as a budget"]
    A["System prompt<br/>stable, cacheable"]
    B["Tool definitions<br/>stable, cacheable"]
    C["Retrieved documents<br/>ranked, budgeted"]
    D["Conversation history<br/>trimmed or summarised"]
    E["Tool results<br/>cleared when stale"]
    F["Current question<br/>last"]
  end
  R["Retriever<br/>Ch 16-17"] --> C
  M["Memory or notes<br/>outside the window"] --> D
```

**Design rules:**
1. **Order for both quality and caching:** stable material first (system prompt, tool definitions, reusable examples), then variable material (retrieved documents, history), with the **question last**. Anthropic's long-context guidance says to place long documents "near the top of your prompt, above your query," and reports that "queries at the end can improve response quality by up to 30 percent in tests," especially with complex multi-document inputs. Google's guidance for long contexts likewise says to place specific instructions or questions at the very end.
2. **Budget in tokens, per component.** For example: documents up to 70% of the input budget, history in what remains, a hard cap overall. Measure with the deployed model's token counter (Chapter 11), because Indian languages change the arithmetic.
3. **Rank, then cut.** Include documents in relevance order until the document budget is used, rather than "top-k regardless of size."
4. **Trim history from the oldest end, or summarise it.** Keep the latest turns verbatim, and summarise or drop older ones.
5. **Clear stale tool results.** In agent loops (Chapters 22–25), old tool outputs pile up fast. Anthropic calls tool-result clearing "one of the safest lightest touch forms of compaction."
6. **Load just in time.** Rather than pre-loading everything, agents can hold "lightweight identifiers (file paths, stored queries, web links, etc.)" and fetch data when needed (Anthropic Engineering).
7. **Keep notes outside the window.** For long tasks, have the agent write notes ("structured note-taking") or delegate focused work to sub-agents that return "a condensed, distilled summary" (Anthropic Engineering; Chapter 25).

**A context assembler we ran** (token counts from tiktoken `o200k_base` as a stand-in for the deployed model's counter):

```python
def assemble(system, docs, history, question, budget):
    used = ntok(system) + ntok(question)
    kept_docs = []
    for d in docs:                                  # ranked by relevance
        if used + ntok(d) > budget * 0.7: break     # documents get up to 70% of the budget
        kept_docs.append(d); used += ntok(d)
    kept_hist = []
    for turn in reversed(history):                  # newest turns first
        if used + ntok(turn) > budget: break
        kept_hist.insert(0, turn); used += ntok(turn)
    ...
```

With a 1,500-token budget, 8 ranked documents and 29 short history turns, it kept **4 documents and all 29 turns**, using 1,416 tokens by the component count (1,427 for the assembled prompt, including the wrapping tags). The point isn't the specific split. It's that the split is **explicit, testable and tunable**, instead of whatever happened to fit.

**So what.** Log the assembler's decisions on every call (how many documents kept, how many tokens per component) in your traces (Chapter 28). When an answer is wrong, the first question is "was the right evidence even in the window?", and the log answers it.

> **Pause and think (1):** A user's tenth question gets a worse answer than their first. List three context-engineering causes, and how you'd check each.

## 5. Prompt caching: design for a stable prefix

**Core idea:** providers can cache the processed form of an unchanged prompt prefix, which reduces cost and latency. But only if the prefix is *exactly* the same, so design prompts with the stable parts first and keep them byte-identical.

**Precision (Anthropic's documented behaviour, as of Nov 2026):**
- **Prefix order and hierarchy:** "Cache prefixes are created in the following order: `tools`, `system`, then `messages`," and "changes at each level invalidate that level and all subsequent levels." For example, "modifying tool definitions (names, descriptions, parameters) invalidates the entire cache."
- **Lifetime:** "By default, the cache has a 5-minute lifetime," refreshed at no cost on each use. A 1-hour option exists at additional cost.
- **Pricing multipliers:** cache writes cost 1.25× the base input price (5-minute TTL) or 2× (1-hour TTL), and cache reads 0.1× base, with lower read multipliers listed for some newer models ([Anthropic prompt caching docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md)).
- **Minimum length:** "Shorter prompts cannot be cached, even if marked." Minimums range from 512 to 4,096 tokens depending on the model.
- **Breakpoints:** up to 4 cache breakpoints per request.

OpenAI's guide gives the same design advice in its own terms: put reusable instructions first, and put "examples and reference material you reuse before the user's changing input," which "keeps the shared prefix eligible for prompt caching" ([OpenAI](https://developers.openai.com/api/docs/guides/prompt-engineering)).

**Silent invalidators: a test we ran.** A system prompt identical across requests produced the same prefix hash every time. Adding the current timestamp to the system prompt (a common habit: "Today is …") produced a **different prefix on every request**, so it would never be cached. Other silent invalidators: per-user names in the system prompt, unsorted JSON in tool definitions, tool lists that vary by request, and request IDs placed early.

**And one surprise from the same test:** our 102-token system prompt is **below** the smallest minimum cacheable length (512 tokens on Anthropic's newest models), so on its own it wouldn't be cached at all. Caching pays off when the stable prefix is substantial: a long system prompt, tool definitions, a reusable example set, or a fixed document set queried repeatedly.

**Design checklist:**
- Stable content first; variable content (the date, user details, retrieved documents, the question) after the last cache breakpoint.
- Keep tool definitions deterministic (sorted, versioned).
- Put dates and user context in the variable part, if you need them at all.
- Verify caching works: providers report cache-read tokens in the usage data. If it's zero across repeated requests, something is invalidating the prefix (Chapter 31).

## 6. Prompts as code

**Core idea:** a production prompt is code. It lives in version control, changes through reviewed pull requests, and is protected by tests.

**Precision.**
- **Store prompts in the repository**, as files or templates with a version identifier (`qa-system-v6`), and log that version with every call (Chapter 05). OpenAI's guide notes that it is deprecating its reusable prompt objects (`v1/prompts` "is scheduled to shut down on November 30, 2026"), and recommends storing prompts in code instead (read this session).
- **Template safely.** Separate fixed instructions from inserted variables, escape or delimit user and document content (inside tags), and never build prompts by concatenating untrusted text into the instructions. That's where prompt injection lives (Chapter 30).
- **Review prompt changes like code:** what behaviour is intended to change, which eval cases cover it, and what might regress.
- **Keep a change log** of what changed and why (the failure that motivated it). Six iterations in, this is the only way to know why a rule exists.
- **Regression tests (prompt tests):**
  - *Golden cases:* questions with expected properties ("cites a clause", "says not found", "no claim promise", "answers in Marathi").
  - *Property checks:* automated assertions on the output (format valid, citation present and real, language matches, length within limits), plus LLM-as-judge checks where needed (Chapter 27).
  - *Run on every prompt change*, and block the merge if previously passing cases fail (Chapter 32).
  - Keep these separate from unit tests (Chapter 05, §7): they call a real model, cost money and are non-deterministic.

## 7. Anti-patterns

| Anti-pattern | Why it fails | Better |
|---|---|---|
| **SHOUTING rules** ("NEVER!!!", "CRITICAL") | Over-triggering on newer models; no reasoning to generalise from | A calm rule with its reason and the alternative behaviour |
| **Contradictory instructions** ("be concise" … "explain thoroughly") | The model picks one unpredictably | One clear priority order |
| **Only negative instructions** ("don't use bullet points") | Says what not to do, not what to do | State the desired format |
| **Kitchen-sink system prompt** (every edge case ever seen) | Context rot; rules interfere with each other | Canonical examples plus general principles; handle rare cases in code |
| **Examples copied from the eval set** | Inflated scores; overfitting | A held-out eval set |
| **Stuffing the window** | Cost, latency, lost-in-the-middle effects | Rank, budget and cut (§4) |
| **Volatile prefix** (timestamps first) | No caching | Stable content first (§5) |
| **Untrusted text in the instructions** | Prompt injection | Delimit untrusted content as data (Chapter 30) |
| **Fixing one failure without regression tests** | Silent breakage elsewhere | Prompt regression suite (§6) |

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Instruction style | **Goal + constraints + reasons** | Step-by-step script | Capable or reasoning models; varied inputs | Smaller models; rigid procedures | Over-scripted, brittle answers; or under-specified behaviour |
| Examples | **3–5 diverse, canonical** | Many edge cases | Most tasks | Format-heavy tasks where testing shows more helps | Overfitting and context rot; or format drift |
| Long documents | **Documents first, question last** | Question first | Long-context and multi-document prompts | Short prompts (little difference) | Lower answer quality on complex inputs |
| History | **Recent turns verbatim + summary** | Full history | Long conversations | Short sessions | Context overflow and drift; or lost earlier facts |
| Caching | **A stable prefix of at least the model's minimum** | Ignore caching | Repeated system prompts, tools or document sets | One-off prompts | Paying full input price repeatedly |
| Prompt storage | **In the repo, versioned, tested** | In a console or notebook | Any pilot or production system | A throwaway spike | Untraceable behaviour changes; failed audits |

## Sahyadri Mutual: six versions of the policy Q&A prompt

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Over weeks 4–7 the agent-assist prompt went through six versions. Each was driven by a real failure from the eval set or pilot traces, and each was recorded in the change log:

| Version | Failure that triggered it | Change |
|---|---|---|
| **v1** | (Baseline) | Role + "answer the agent's question from the documents" |
| **v2** | It answered from general knowledge when documents lacked the answer, inventing a waiting period | Added "answer only from the `<documents>`; if not found, say so and suggest escalation," with the reason (agents relay answers to customers) |
| **v3** | It cited clauses that didn't exist | Required clause IDs in a fixed format, `[PW-v3 4.2]`, and added a post-check (Chapter 29) that every cited ID exists in the retrieved chunks |
| **v4** | An agent pasted "will this claim be approved?" and it said "likely yes" | Added the no-promises rule *with its reason* and the alternative (next steps and timeline). Added 6 golden cases for promise-style questions, including in Hindi and Marathi |
| **v5** | Marathi answers were long and slow (Chapter 11) | Answer-first format (one or two sentences, then the clause), "in the language of the question," plus a Marathi example. Output tokens fell, and so did latency |
| **v6** | The compliance review found the rules hard to audit | Restructured into `<role>` and `<rules>` sections in plain language. Removed two "CRITICAL" lines from v2 that had started causing over-refusals ("Not found" on answerable questions) after the model upgrade (Chapter 12) |

Two lessons for the team retrospective:
1. **Each fix was tested against all earlier cases.** At v4, the no-promises rule initially made the assistant refuse to state the *documented* claim timeline ("I cannot discuss claims"). The regression suite caught it before the pilot users did.
2. **Context changed alongside the prompt:** documents were moved above the question, the document budget was set in tokens (70% of input), and history beyond the last 6 turns was summarised. Several "prompt problems" were actually context problems: the right clause hadn't been in the window.

## Build spec: Prompt regression suite

- **Goal:** a prompt-testing harness that makes prompt changes as safe as code changes.
- **Stack:** Python 3.12, `llmkit` (Chapter 05), pydantic, pytest (separate marker, e.g. `-m prompt`), a token counter for your model, and optionally an LLM judge (Chapter 27).
- **Inputs:** a small document set you write (10 policy-style documents with clause IDs), and 40 golden cases: 15 answerable, 8 "not found", 8 promise-style or out-of-scope, 9 in a second language.
- **Requirements:**
  1. Prompts stored as versioned templates (`prompts/qa-system-v1.md` …) with a manifest. The version is logged on every call.
  2. A context assembler with per-component token budgets and logged decisions (docs kept, tokens per component).
  3. Golden cases with property checks: citation present *and* the ID exists in the retrieved chunks; "not found" when expected; no promise language (a pattern list, plus a judge for paraphrases); answer language matches the question; length within limits; valid format.
  4. A comparison run: old prompt version vs new on all cases, reporting newly passing, newly failing and unchanged, with N runs per case for non-determinism.
  5. A prefix-stability check: assert the cacheable prefix is identical across requests, and fail if a timestamp or user-specific value is detected in it.
- **Acceptance criteria:**
  - [ ] Iterate at least 4 prompt versions, each with a change-log entry naming the failure it fixed
  - [ ] A comparison report for each version, showing *no unexplained regressions*
  - [ ] The prefix-stability test fails when you deliberately add a timestamp to the system prompt
  - [ ] Context-assembler logs show token use per component for every case
  - [ ] Report measured pass rates per category and language for your final version
- **Stretch:** measure the cache-read tokens reported by your provider across 20 repeated requests, before and after fixing a deliberate prefix invalidator.

**Hand this to your coding agent:**
```text
Build `prompttests/` on my `llmkit` package. prompts/: versioned templates (qa-system-v1.md...) + manifest.yaml.
context.py: assemble(system, ranked_docs, history, question, budget, doc_share=0.7) -> (prompt, stats) using a
pluggable token counter; docs added in rank order until doc budget; history newest-first until total budget; log stats.
cases.yaml: golden cases {id, category, language, question, expect: {cites: bool, not_found: bool, no_promise: bool,
lang: str, max_words: int}}. checks.py: citation IDs must match regex \[PW-v\d+ [\d.]+\] AND exist in retrieved chunk IDs;
not_found phrase check; promise-language patterns + optional LLM judge; language detection; length. compare.py: run two
prompt versions on all cases (N=3 runs each), output newly_passing / newly_failing / unchanged per case and pass rates per
category x language. test_prefix.py: build the cacheable prefix for two requests and assert byte equality; detect ISO
timestamps or user names in the prefix. Mark live-model tests with @pytest.mark.prompt so unit tests stay offline.
```

## Mental game

Prompt work tempts you to tinker endlessly: one more phrase, one more rule. Discipline is what separates engineering from tinkering. Every change has a reason (a failing case), every change is tested against everything that worked before, and the change log tells the story. When you catch yourself adding "CRITICAL" to a rule, stop and ask why the model isn't following it. Usually the rule is unclear, conflicts with another rule, or the needed evidence isn't in the context.

## Interview corner

1. **"Your prompt works 80% of the time. How do you get it to 95%?"**
   *Testing:* a systematic method.
   *Outline:* build or extend an eval set; do error analysis to group the failures by cause; check context before blaming the prompt (was the evidence in the window, in the right place?); fix the largest cause with a clear rule plus its reason, or with an example; regression-test against all cases; iterate; consider model or retrieval changes if prompt fixes plateau.

2. **"What's the difference between prompt engineering and context engineering?"**
   *Testing:* current understanding.
   *Outline:* prompt engineering is writing the instructions. Context engineering curates *everything* in the window on each call (instructions, documents, history, tool results, examples) within a budget. Mention context rot and the attention budget, ordering, trimming, compaction, notes and just-in-time retrieval.

3. **"How do you stop the model from making promises on the company's behalf?"**
   *Testing:* rule design and verification.
   *Outline:* a clear rule *with its reason* and the alternative behaviour; examples including in other languages; golden test cases; an output check (pattern plus judge) as a guardrail (Chapter 29); regression tests so the rule doesn't cause over-refusals.

4. **"How would you design prompts to take advantage of prompt caching?"**
   *Testing:* cost engineering.
   *Outline:* stable content first (tools, system prompt, reusable examples or documents); variable content after the breakpoint; avoid silent invalidators (timestamps, user data, unstable tool JSON); make sure the prefix exceeds the minimum cacheable length; verify via the cache-read token metrics.

5. **"How do you manage and deploy prompt changes safely?"**
   *Testing:* prompts as code.
   *Outline:* versioned templates in the repository, the version logged per call, reviewed PRs, a change log, a regression suite comparing old vs new with multiple runs, CI gating, and a canary rollout (Chapter 32).

6. **"Should we use few-shot examples?"**
   *Testing:* nuance.
   *Outline:* usually yes for format and tone. Providers differ: Google recommends them always, Anthropic suggests 3–5 diverse canonical examples, and OpenAI notes that reasoning models do well with high-level guidance. Test on your eval set; keep examples diverse; don't take them from the test set; watch for copying.

## Checklist

- [ ] My prompts have labelled sections: role, task, rules *with reasons*, examples, format.
- [ ] I can explain the providers' differing guidance on examples and reasoning models, and test instead of guessing.
- [ ] My context assembly is explicit: ranked, token-budgeted, ordered, with documents before the question, and logged.
- [ ] My cacheable prefix is stable, long enough to cache, and verified with usage metrics.
- [ ] My prompts are versioned in the repository, with a change log and a regression suite gating changes.
- [ ] I can name five prompt anti-patterns and their fixes.

## Key takeaways

- A prompt is a **specification for a smart new colleague**: role, task, rules with reasons, examples, format.
- **Explain why.** Rules with reasons generalise. Shouted rules over-trigger on newer models.
- **Examples steer strongly,** so keep them few, diverse, canonical and out of your test set. Provider advice differs, so test.
- **Context engineering** decides what's in the window: rank, budget in tokens, documents before the question, trimmed history, cleared stale tool results.
- **Caching needs a stable prefix** longer than the model's minimum. Timestamps and per-user details in the prefix silently break it.
- **Prompts are code:** versioned, reviewed, change-logged and protected by regression tests.
- **Many "prompt problems" are context problems.** Check whether the evidence was in the window first.

## Answers to "Pause and think"

**(1) The tenth answer is worse than the first.** (a) **History crowding out documents:** the growing conversation used the token budget, so fewer documents were included. Check the assembler logs for documents kept per turn. (b) **Context rot and placement:** the relevant evidence now sits in the middle of a long window. Check its position, and try trimming or summarising older turns. (c) **Stale or conflicting context:** earlier answers or tool results in the history contradict the current documents, or anchor the model on an earlier topic. Check what's in the history, and test with a fresh context. A fourth possibility is **retrieval drift**: the question depends on earlier turns ("what about the other rider?"), but retrieval used only the latest message. Check whether the query is rewritten using the conversation context (Chapter 17).

## What's next

Chapter 14 turns prompts into reliable *actions*: structured outputs and function calling. That means getting typed, validated data and tool calls out of a model every time, the foundation for extraction pipelines and agents.

## Sources

- [Anthropic, "Prompting best practices"](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md): clear and direct instructions, the "new employee" framing, motivation behind instructions, examples (3–5), XML tags, role in the system prompt, long-context placement and the "up to 30 percent" query-at-end note, quoting for grounding, format guidance, softening aggressive instructions for newer models. Read this session (the first half verbatim; the rest summarised).
- [Anthropic Engineering, "Effective context engineering for AI agents" (29 Sep 2025)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents): definitions of prompt vs context engineering, context rot, the attention budget, the "right altitude" for system prompts, canonical examples, just-in-time retrieval, compaction and tool-result clearing, structured note-taking, sub-agents. Read this session.
- [Anthropic, "Prompt caching"](https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md): prefix order and the invalidation hierarchy, 5-minute default TTL and 1-hour option, write and read price multipliers, minimum cacheable lengths by model, 4 breakpoints. Read this session (the requested sections verbatim).
- [OpenAI, "Prompt engineering" guide](https://developers.openai.com/api/docs/guides/prompt-engineering): developer vs user message priority; the identity / instructions / examples / context structure; few-shot guidance; prompt caching advice; reasoning vs GPT model prompting; the deprecation of `v1/prompts` (30 Nov 2026). Read this session.
- [Google AI Studio, "Prompting strategies"](https://aistudio.google.com/docs/prompting-strategies): clear instructions, the recommendation to always include few-shot examples with the overfitting warning, adding context, prefixes, breaking down and chaining tasks, placing questions at the end for long context. Read this session.
- [Liu et al., "Lost in the Middle" (TACL 2023)](https://arxiv.org/abs/2307.03172): the position effects referenced in §4. Read this session (for Ch 11).
- **Code verification (this session):** the context assembler and the prefix-stability check ran on Python 3.14.6 with tiktoken 0.14.0 (`o200k_base` as a stand-in counter). Results: 4 of 8 documents and 29 of 29 history turns kept within a 1,500-token budget; a stable prefix matched across requests, while a timestamped prefix did not; the system prompt measured 102 tokens.
