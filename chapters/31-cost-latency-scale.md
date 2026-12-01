# Chapter 31: Cost, Latency and Scale

> **In one minute:** A pilot that works is not yet a product the customer can afford, or one that feels fast at ten times the volume. This chapter gives you the tools to make it both. They are: a **unit-cost model** (cost per question, per claim, per call) built from measured tokens and official prices; **latency budgets** per step, with time-to-first-token as the number users feel; and the levers, roughly in order of safety: prompt caching, prompt trimming, batching, model routing and cascades, streaming, and capacity planning. We measured them on Sahyadri's pipeline. Generation was **95% of request time**, and retrieval took 0.12 ms. **Prefix caching cut time to first token from 3.6 s to 90 ms** for a 1,361-token shared prefix, and gave nothing when the question came before the shared text. A **1.5B → 3B cascade** matched the 3B model's strict accuracy (0.73, n = 22) at 45% of its latency, escalating only 1 of 22 questions. A **semantic cache**, meanwhile, would have served wrong answers: a question about a *different product* was on average more similar to a cached question (0.945) than a genuine paraphrase was (0.937). The safe levers are measurable and boring. The risky ones need an eval before they ship.

**You will be able to:**
- Build a unit-cost model from measured token counts and official prices, and answer "what will it cost at 10×?" with stated assumptions.
- Set latency budgets per step, and know which number users feel (time to first token vs total time).
- Apply prompt caching correctly (stable prefix first), and verify it from the usage fields.
- Use batching, routing and cascades, with quality measured on your eval set.
- Recognise when semantic caching is unsafe, and plan capacity, rate limits and quotas.
- Investigate "our LLM bill tripled" systematically.

**Key terms:**
- **Unit cost:** cost per unit of business work (per answered question, per triaged claim, per call minute), not per token.
- **Input / output tokens:** billed separately. Output usually costs several times more per token.
- **Prompt (prefix) caching:** reusing the computed state of an identical prompt prefix, which reduces cost and time to first token.
- **Semantic cache:** returning a stored *answer* when a new query is similar enough to an old one.
- **Batch API:** asynchronous bulk processing at a discount, with a completion window instead of an immediate response.
- **Model routing / cascade:** sending each request to a suitable model; a cascade tries a cheaper model first and escalates when a check fails.
- **TTFT (time to first token):** how long before the first output appears. The latency users notice most when output is streamed.
- **Latency budget:** the time each step may take within an end-to-end target.
- **Tail latency (p95/p99):** the slow end of the distribution. At scale, it can "come to dominate overall service performance" (Dean and Barroso).
- **Rate limit / quota:** caps on requests or tokens per minute, set by providers or by your own gateway.

## Mind map

```mermaid
mindmap
  root((Cost latency scale))
    Unit cost
      Tokens in and out
      Calls per task
      Price as of month
      Per question per claim
    Latency
      TTFT vs total
      Per step budget
      p95 and p99
      Streaming
    Safe levers
      Prompt caching
      Trim prompts
      Cap output
      Batch async work
    Measured levers
      Routing
      Cascades
      Smaller models
    Risky levers
      Semantic cache
      Aggressive truncation
    Scale
      Rate limits
      Quotas per tenant
      Capacity planning
      Self host vs API
    Investigate
      Bill tripled
      Usage fields
      Tokens per task trend
```

## Why this matters for an FDE

Cost questions arrive late and carry weight. After the pilot succeeds, the CFO asks, "What will this cost when every branch uses it?" If your answer is a guess, the rollout stalls. If your answer is a spreadsheet built from measured tokens per task, official prices with dates, and stated volume assumptions, the rollout gets budgeted.

Latency decides adoption. Adjusters on a call with a policyholder won't wait four seconds for an answer. They'll stop using the assistant and go back to searching PDFs. An FDE who knows where the time goes (here, almost all of it in generation) works on the right thing, instead of tuning retrieval that already takes a fraction of a millisecond.

> **Common misconception:** "To cut cost, switch to the cheapest model." → Model choice is one lever among several, and the riskiest for quality. In our measurements, prompt caching roughly halved per-request cost in the cost model *with no quality change*. The cascade kept quality equal only because we checked it on the eval set. Use the safe levers first, then measure the risky ones.

## 1. The unit-cost model

**Core idea:** cost per business task = (calls per task) × (input tokens × input price + output tokens × output price), adjusted for caching and batching. Everything in the formula is something you can measure or look up.

**Prices (Anthropic API, read from the official pricing page, as of November 2026; per million tokens):**

| Model | Input | Output | Cache read | 5-min cache write | Batch (input / output) |
|---|---|---|---|---|---|
| Claude Haiku 5.5 (prompts ≤ 100K tokens) | $0.10 | $0.50 | $0.01 | $0.125 | $0.05 / $0.25 |
| Claude Sonnet 5.5 | $2 | $10 | $0.10 | $2.50 | $1 / $5 |
| Claude Opus 5.5 | $4 | $20 | $0.20 | $5 | $2 / $10 |

The page states: "The Batch API allows asynchronous processing of large volumes of requests with a 50 percent discount on both input and output tokens." OpenAI's Batch API likewise offers a "50% cost discount compared to synchronous APIs," and "Each batch completes within 24 hours (and often more quickly)." Other providers' and Azure's prices differ ⚠ Verify on the day you quote. Prices change often, so put the date next to every price in a customer document.

**Measuring tokens.** Our Chapter 16/17 pipeline used about **188 input and 13–24 output tokens** per question (measured with the Qwen tokenizer: three short clauses plus the question). A production prompt is larger: rules, examples, format instructions, more context and conversation history. **Tokenizers differ**: the same text yields different counts on different models. For example, the reference notes that Claude Haiku 5.5's newer tokenizer "counts the same text as about 30% more tokens" than its predecessor. Measure with the target provider's token counting, not your local model's tokenizer.

**A worked model for Sahyadri's policy Q&A** (assumptions stated; volumes fictional): 2,000 input tokens per question, of which 1,500 are a shared, cacheable prefix (rules, examples, format) and 500 are unique (retrieved clauses and the question), plus 150 output tokens.

| Model | Per 1,000 questions, no caching | …with prefix caching (reads only) | Pilot: 33,000/month (cached) | **10×: 330,000/month (cached)** |
|---|---|---|---|---|
| Haiku 5.5 | $0.28 | $0.14 | $5 | **$46** |
| Sonnet 5.5 | $5.50 | $2.65 | $87 | **$874** |
| Opus 5.5 | $11.00 | $5.30 | $175 | **$1,749** |

(Computed from the prices above. Cache-write costs are omitted, because with continuous traffic one write per five minutes is small next to the reads. Pilot volume assumed: 25 pilot Q&A users × 60 questions × 22 working days ≈ 33,000.)

**What the model shows:**
- **Caching halves the cost at every tier** under these assumptions, because the shared prefix is 75% of the input.
- **Output tokens matter more than their count suggests.** At five times the input price, 150 output tokens cost about as much as 750 input tokens. Capping verbosity is a cost lever.
- **Model choice spans a 40× range** in this table. That's why quality per segment, not price alone, has to decide it (Chapter 12).
- **Agents multiply calls.** A triage run with 8 model calls, 6,000 input tokens each (4,000 cached) and 400 output tokens costs about $0.067 per claim on Sonnet 5.5 with caching, against $0.128 without. Steps per task is a cost metric (Chapter 22).

**Add the rest of the bill:** embeddings (small), vector database and hosting (Chapter 15), OCR (Chapter 18), speech for the voice line (Chapter 21, priced per minute or per character ⚠ Verify), observability storage (Chapter 28), and people (the expert-review sampling in Chapter 27 is a real cost). The full unit cost is what goes in front of the CFO.

## 2. Latency: where the time goes

**Core idea:** measure every step before optimising any of them. Users feel time to first token when output is streamed, and total time when it isn't.

**Measured on our pipeline** (22 questions, M4, local models, mean):

| Step | 3B model | 1.5B model |
|---|---|---|
| Query embedding (e5-large) | 52 ms | 39 ms |
| Vector search (33 clauses, in memory) | 0.12 ms | 0.02 ms |
| Time to first token | 413 ms | 212 ms |
| Generation total (p95) | 965 ms (1,641 ms) | 388 ms (611 ms) |

**Generation was about 95% of request time.** Retrieval over a small in-memory index cost almost nothing. A real deployment adds network hops, reranking (Chapter 17), guardrails (Chapter 29, which measured 20–500 ms per check) and a larger index. Even so, the pattern is typical: **model calls dominate**. That's where to look first.

**Setting a latency budget.** Start from the user's need, then divide it up:

```mermaid
flowchart LR
    A["Target: answer starts<br/>within 1.5 s (p95)"] --> B["Auth + gateway<br/>~50 ms"]
    B --> C["Embed + retrieve + rerank<br/>~200 ms"]
    C --> D["Input guards<br/>~50 ms"]
    D --> E["Model TTFT<br/>~800 ms"]
    E --> F["Stream tokens;<br/>output guard per sentence"]
```

(Illustrative budget. Set yours from user research and measurements.)

**Levers on latency, in rough order:**
1. **Stream the output** (Chapter 20): perceived latency becomes TTFT. For agent-assist answers that are checked by output guardrails, stream sentence by sentence (Chapter 29).
2. **Prefix caching** (§3): it cuts TTFT on long shared prompts.
3. **Shorter prompts and outputs:** fewer tokens to prefill and decode.
4. **Smaller or faster models for easy requests** (§4).
5. **Parallelise independent steps:** for example, run input guards alongside retrieval.
6. **Watch the tail.** "The Tail at Scale" warns that latency variability "may come to dominate overall service performance at large scale" ([Dean and Barroso, CACM 2013](https://research.google/pubs/the-tail-at-scale/)). Report p95 and p99, not just the mean, and set timeouts and fallbacks (Chapter 32).

## 3. Prompt caching: the safest big lever

**Core idea:** if many requests share the same beginning, the model can reuse the work it did on that beginning. You save cost on hosted APIs and time to first token everywhere. It only works if the shared part comes **first** and stays **byte-identical**.

**Measured (llama.cpp, 3B):** a 1,361-token shared prefix (instructions plus all policy clauses), followed by varying questions.

| Prompt layout | Time to first token |
|---|---|
| First request (cold) | 3,597 ms |
| **Next 7 requests, shared prefix first** | **90 ms on average** |
| Question placed *before* the shared text | 3,647 ms on average (no reuse) |

A **40× faster first token**, from prompt ordering alone. Put the question before the shared text and the benefit disappears. vLLM's automatic prefix caching works on the same principle: it "caches the KV cache of existing queries, so that a new query can directly reuse the KV cache" ([vLLM docs](https://docs.vllm.ai/en/latest/features/automatic_prefix_caching.html)). *(Our local measurement reuses the cache between consecutive requests in one process. Servers such as vLLM manage cached prefixes across many concurrent requests.)*

**On hosted APIs** (Anthropic's rules, from the Claude API reference read this session):
- Cache reads cost about 0.1× the input price, or 0.05× on Sonnet 5.5 and Opus 5.5. Writes cost 1.25× for the 5-minute TTL and 2× for 1 hour. "With 5-minute TTL, two requests break even."
- There is a **minimum cacheable prefix** that depends on the model; shorter prefixes "silently won't cache".
- **Put the breakpoint at the end of the shared part**, not the end of the whole prompt. Otherwise every request writes a new entry, and none is ever read.
- **Verify from the usage fields** (`cache_read_input_tokens`). "The costliest caching failure in production is silent: requests keep succeeding, the bill is just higher." Add an integration test asserting that a second identical request reads from the cache.

**Designing for caching:** order the prompt as stable instructions → stable examples → stable tool definitions → semi-stable context → the per-request part. Don't put timestamps, user names or request IDs at the top of the system prompt.

## 4. Routing and cascades: cheaper models where they're good enough

**Core idea:** not every request needs your strongest model. Send each one to the cheapest model that meets the quality bar, and **prove it on your eval set**, per segment.

**Measured cascade:** the 1.5B model answers first. A programmatic check accepts its answer if it contains numbers and every number appears in the retrieved clauses (a groundedness check, Chapter 29). Otherwise the 3B model answers.

| Configuration | Strict accuracy (n = 22) | Mean latency | Escalated |
|---|---|---|---|
| 3B only | 0.73 | 965 ms | n/a |
| 1.5B only | 0.73 | 388 ms | n/a |
| **Cascade 1.5B → 3B** | **0.73** | **430 ms** | **1/22** |

**How to read this honestly:**
- On this question set, the smaller model was as accurate as the larger one, so the cascade mostly saved time. With n = 22, the confidence interval for both runs is wide, about ±0.18 (Chapter 27). **Equal on 22 questions doesn't mean equal**, so validate on the full golden set per language before routing real traffic.
- **The escalation check is the design.** A cascade is only as good as its acceptance test. Numbers-in-context is cheap and catches some failures. It doesn't catch a wrong-but-grounded answer (another product's numbers, as in Chapter 28).
- **Routers can use the request too:** language, product, question type (Chapter 28's segments), user tier, or a small classifier. Route the segments where the small model underperforms (Hindi and Marathi partial answers, Chapter 28) straight to the strong model.

## 5. Semantic caching: often a trap in factual domains

**Core idea:** a semantic cache returns a stored answer when a new question is "similar enough". In entity-dense domains, questions that look similar can need different answers.

**Measured:** 5 cached questions; 10 genuine paraphrases (for example, "Arogya Basic mein room rent kitna milega?" for "Room rent limit on Arogya Basic?"); 10 near-neighbours that need *different* answers (a different product, or a different attribute of the same product).

| Similarity threshold | Paraphrases correctly served | **Near-neighbours wrongly served a cached answer** |
|---|---|---|
| 0.85 | 10/10 | **10/10** |
| 0.90 | 9/10 | **10/10** |
| 0.92 | 8/10 | 9/10 |
| 0.94 | 4/10 | 6/10 |
| 0.96 | 1/10 | 3/10 |

On average, near-neighbours were *more* similar to a cached question (0.945) than paraphrases were (0.937). "Room rent limit on Arogya Plus?" looks almost identical to "Room rent limit on Arogya Basic?", and the answer differs by a factor of two. **There is no threshold that works.** Adding a product-key check (the cache entry's product must match) still served wrong answers to 3–8 of 10 near-neighbours. For example, "ICU charge limit for Arogya Basic?" got the cached Basic *room-rent* answer.

**When caching answers is safe:**
- **Exact or normalised keys:** cache by (intent, product, attribute, document version), extracted deterministically or by a validated classifier, and invalidate when documents change (Chapter 16's versioning).
- **Cache intermediate results instead of answers:** embeddings of repeated queries, retrieval results, OCR output for the same document hash.
- **FAQ-style traffic** with few entities, *after* measuring the wrong-hit rate on your own near-neighbour set.

## 6. Batching, scale and capacity

**Batch what can wait.** Nightly re-embedding (Chapter 15), bulk document extraction (Chapter 18), offline eval runs (Chapter 27) and backfills don't need instant answers. Batch APIs give 50% off on the providers above, with a completion window (OpenAI: "the completion window can only be set to `24h`"). Combined with caching where the provider supports it, this is the cheapest way to run offline work.

**Rate limits and quotas.** Providers cap requests and tokens per minute per account or deployment (Azure OpenAI deployments have their own quotas ⚠ Verify the current terms). Plan for:
- **Peak, not average:** claims and call volumes spike on Monday mornings and after catastrophes. Size quotas for the peak hour.
- **Your own gateway limits** per tenant, user and use case, so one runaway agent or abusive user can't consume everyone's capacity (OWASP LLM10, Chapter 30).
- **Backoff, retries, fallbacks** to a second deployment or region (Chapter 32).

**Capacity planning in one line:** peak requests per second × tokens per request (in and out) × steps per task = the token throughput you need from the provider or from your own servers (Chapter 20). Check it against quotas, or against measured server throughput, with headroom.

**Self-hosting vs API at scale.** At high, steady volume, dedicated capacity (provisioned throughput, or your own GPUs, Chapter 20) can cost less per token than pay-as-you-go. At low or spiky volume, it usually costs more, because you pay for idle hardware. Compare total cost (hardware or reservation, operations staff, utilisation) against the API's unit cost, using real prices on the day ⚠ Verify. Chapter 20's measurements show how throughput rises with batching on a single machine.

## 7. "Our LLM bill tripled": the investigation

```mermaid
flowchart TD
    A["Bill tripled"] --> B{"Traffic tripled?<br/>requests per day by use case"}
    B -- yes --> C["Expected growth or abuse?<br/>per tenant and user (rate limits)"]
    B -- no --> D{"Tokens per request up?<br/>input vs output, by version"}
    D -- "input up" --> E["Prompt growth, longer history,<br/>more chunks, cache hit rate dropped<br/>(check cache_read_input_tokens)"]
    D -- "output up" --> F["Verbosity change, max_tokens raised,<br/>reasoning effort increased"]
    D -- no --> G{"Calls per task up?"}
    G -- yes --> H["Agent loops, retries,<br/>a new step, failing tool causing re-plans"]
    G -- no --> I["Price or model change:<br/>new model, new tokenizer,<br/>batch jobs moved to sync"]
```

Telemetry from Chapter 28 makes this a one-hour investigation: `gen_ai.usage.*` per span, version attributes, and steps per trace. Two of the most common silent causes are **a cache regression** (a dynamic field added to the top of the prompt) and **an agent retry loop** (a failing tool causing repeated re-plans). Both are invisible in quality metrics, and obvious in tokens per task.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| First cost lever | **Prompt caching + prompt trimming** | Switch to a cheaper model | Always first; no quality risk | After the eval shows the cheaper model meets the bar per segment | Quality regression in weak segments |
| Prompt layout | **Stable prefix first, per-request last** | Question or ID first | Always | Never | No cache reuse (3.6 s TTFT instead of 90 ms) |
| Answer caching | **Exact/normalised keys with version invalidation** | Similarity threshold | Entity-dense factual domains | FAQ traffic, with a measured wrong-hit rate | Wrong answers served confidently (10/10 near-neighbours at 0.90) |
| Model strategy | **Cascade or router, validated per segment** | One model for everything | High volume with many easy requests | Low volume, or uniformly hard requests | Overpaying, or degrading a segment |
| Offline work | **Batch API** | Synchronous calls | Embeddings, extraction, evals, backfills | Interactive use | Paying double for work that could wait |
| Capacity | **Size for peak, with headroom and per-tenant limits** | Size for average | Production | Early pilot | 429s at peak; one tenant starves the others |

## Sahyadri Mutual: the CFO's question

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 11. The pilot cohort (25 Q&A users and 10 adjusters, Chapter 02) is now in production, and Meera, the CIO, is preparing the business case for all branches. The CFO's question, forwarded by Meera: "What will this cost at ten times the volume, and what stops it from costing more than that?"

**What you bring, on one page:**
- **Measured tokens per task from production telemetry** (Chapter 28): policy Q&A averages 2,100 input tokens (1,500 cached) and 140 output; claims triage averages 7 model calls per claim.
- **The unit costs,** at the deployed model's list price, dated, converted to rupees at that day's rate: cost per answered question, cost per triaged claim, and cost per voice-line minute (Chapter 21). Plus hosting, search, OCR and observability as fixed monthly lines.
- **The 10× projection with ranges:** volume assumptions from Rajesh's branch data (with a high case for the post-monsoon claims spike), and the model cost moving almost linearly with volume while fixed costs don't.
- **Three levers already pulled:** prompt caching (the cache hit rate is on the dashboard, with an alert if it drops), batch extraction overnight for non-urgent claim documents, and output capped at the length adjusters actually read.
- **One lever proposed, with evidence:** routing English product questions to a smaller model, validated on the golden set: equal correctness on English (n = 60), but not on Marathi, so Marathi stays on the larger model.
- **The controls on runaway cost:** per-user and per-workflow token budgets in the gateway, a maximum number of agent steps, a daily spend alert, and the "bill tripled" runbook (Chapter 32).

The CFO's follow-up: "What's the cost per claim compared with the adjuster time it saves?" Rajesh has that number from the pilot's triage-time measurement (Chapter 02's G3 criteria). The business case goes to the board with both columns side by side.

## Build spec: Cost and latency model, then a measured cut

- **Goal:** build a cost and latency model for your Chapter 16/17 assistant from measured data, then cut cost or latency by an amount you measure, with quality unchanged on your eval.
- **Stack:** Python 3.12; your pipeline with Chapter 28 tracing; your Chapter 27 `evalkit`; a hosted API (with prompt caching) or a local server (llama.cpp/vLLM, Chapter 20).
- **Requirements:**
  1. Per-step timing (embed, retrieve, rerank, guards, TTFT, total) and tokens in/out per request, from traces.
  2. A cost model (a spreadsheet or Python): calls per task × tokens × dated official prices; per-task cost; a 10× projection with stated assumptions.
  3. Prompt caching: restructure the prompt (stable prefix first), and show TTFT and/or `cache_read_input_tokens` before and after.
  4. A cascade or router: a cheap model plus an acceptance check plus escalation, evaluated on the golden set per segment.
  5. A semantic-cache test: paraphrases vs near-neighbours from your domain, with the wrong-hit rate reported (and a decision).
  6. Gateway limits: a per-user token budget, and a max steps per agent task.
- **Acceptance criteria:**
  - [ ] Latency breakdown per step with p50/p95; the dominant step identified
  - [ ] A dated cost per task and a 10× projection
  - [ ] A measured cost or latency reduction (for example, cache hits) with no eval regression in any segment
  - [ ] The semantic-cache decision backed by a wrong-hit measurement
  - [ ] A "bill tripled" runbook entry using your telemetry fields
- **Stretch:** a batch pipeline for offline extraction, with cost compared against synchronous calls; a load test (Chapter 20) to find the quota you need at peak.

**Hand this to your coding agent:**
```text
Add costkit/ to my RAG assistant (Python 3.12). From my OpenTelemetry spans (Chapter 28), compute per-step latency p50/p95
(embed, retrieve, rerank, guards, ttft, total) and tokens in/out per request and per task. prices.yaml: {model: {input,
output, cache_read, cache_write_5m, batch_input, batch_output, as_of}} (I'll fill from official pages). cost_model.py:
cost per task with/without caching, per-month at volume V and 10V, printing all assumptions. Restructure prompt assembly
so stable instructions/examples/tool defs come first and per-request content last; add a test that a second identical
request has cache_read_input_tokens > 0 (hosted) or lower TTFT (local). cascade.py: small model -> acceptance check
(grounded numbers + citation exists) -> escalate; evaluate with evalkit per segment. semcache_test.py: paraphrase vs
near-neighbour sets from my domain, sweep thresholds, report correct-hit and wrong-hit rates. Gateway middleware:
per-user daily token budget and max agent steps, with 429 + a clear message.
```

## Mental game

Cost work can feel like a distraction from "real" engineering, but it decides whether the system you built survives the next budget meeting. Treat the CFO's question as a design review: they're asking whether the system makes economic sense, and you should have that answer before they ask. Lead with measurements and dated prices, separate what's safe from what needs evidence, and never promise savings you haven't measured on the eval set.

## Interview corner

1. **"Your LLM bill tripled. What do you do?"**
   *Testing:* systematic diagnosis.
   *Outline:* decompose the bill: traffic × tokens per request (input vs output) × calls per task × price. Check the telemetry by version and tenant; look for cache regressions (the usage fields), prompt or history growth, verbosity or effort changes, agent loops and retries, abuse, and model or tokenizer changes. Fix the cause, add budgets and alerts, and write the runbook.

2. **"How would you estimate the cost of this system at 10× scale?"**
   *Testing:* unit economics.
   *Outline:* measure tokens and calls per task from the pilot; use official dated prices; separate variable from fixed costs; state the volume assumptions with high and low cases; include caching and batch effects; add non-model costs (search, OCR, speech, observability, review time); compare with the value per task.

3. **"How do you reduce latency for a RAG assistant?"**
   *Testing:* measure first.
   *Outline:* a per-step breakdown (generation dominated ours at ~95%); stream for TTFT; prefix caching with a stable prefix first (3.6 s → 90 ms TTFT in our test); shorter prompts and outputs; smaller models for easy requests; parallel guards; watch p95/p99; timeouts and fallbacks.

4. **"Would you add a semantic cache?"**
   *Testing:* knowing the trap.
   *Outline:* only after measuring the wrong-hit rate on near-neighbour questions from the domain; in our insurance test, different-product questions were more similar than paraphrases, and every threshold served wrong answers; prefer exact or normalised keys with version invalidation, or cache intermediate results.

5. **"When would you route to a smaller model?"**
   *Testing:* evidence-based routing.
   *Outline:* when the golden set shows equal quality for a segment; use a cascade with a solid acceptance check; keep weak segments (for example, Marathi) on the stronger model; monitor quality per segment after the switch.

6. **"API or self-hosted at scale?"**
   *Testing:* total cost thinking.
   *Outline:* steady high volume may favour dedicated capacity; spiky or low volume favours pay-per-token; include utilisation, operations staff, compliance (residency, Chapter 08), and quality differences; compare using dated prices and a measured throughput (Chapter 20).

## Checklist

- [ ] I can state the cost per business task, with measured tokens and dated official prices.
- [ ] I have a per-step latency breakdown with p95, and I know the dominant step.
- [ ] My prompts put stable content first, and a test verifies cache reads.
- [ ] Any cheaper model or cascade is validated on the golden set per segment.
- [ ] I've measured the wrong-hit rate before considering a semantic cache.
- [ ] Offline work uses batch APIs; quotas are sized for peak; per-tenant budgets exist.
- [ ] I have a runbook for "the bill tripled".

## Key takeaways

- **Think in unit cost per business task,** built from measured tokens, calls per task and dated prices.
- **Measure latency per step.** Generation was ~95% of our request time, and retrieval was 0.12 ms.
- **Prompt caching is the safest big lever:** 3.6 s → 90 ms TTFT with the stable prefix first, nothing with the question first, and about half the cost in our model. Verify it from the usage fields.
- **Routing and cascades save real money and time,** but only with evidence: our 1.5B → 3B cascade matched 3B accuracy at 45% of the latency on n = 22, so validate on the full set.
- **Semantic caches can serve confident wrong answers** in entity-dense domains (10/10 near-neighbours at a 0.90 threshold). Use exact keys instead.
- **Batch offline work** at a 50% discount, size capacity for peak, and enforce budgets per tenant and per agent.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Try question 1 aloud, using the flowchart in §7, before reading the outline.

## What's next

Chapter 32 covers reliability and deployment: retries, timeouts and fallbacks across models and providers; LLM gateways; versioning prompts, models and indexes together; CI for prompts and evals; canary and shadow rollouts; incident response; and the runbooks referenced throughout Part IV.

## Sources

- [Anthropic, "Pricing" (Claude API docs)](https://platform.claude.com/docs/en/about-claude/pricing): per-token prices for Haiku 5.5, Sonnet 5.5 and Opus 5.5; cache read and write prices; "50 percent discount" for the Batch API. Read this session (30 Nov 2026).
- Claude API skill reference, `shared/prompt-caching.md` and `shared/models.md` (bundled with Claude Code): cache economics (read 0.1× / 0.05×, write 1.25× / 2×, break-even), shared-prefix breakpoint placement, minimum cacheable prefix, verifying with usage fields, and the Haiku 5.5 tokenizer note. Read locally this session.
- [OpenAI, Batch API guide](https://developers.openai.com/api/docs/guides/batch): "50% cost discount", the 24-hour completion window. Read this session.
- [vLLM, Automatic Prefix Caching](https://docs.vllm.ai/en/latest/features/automatic_prefix_caching.html): KV-cache reuse for shared prefixes. Read this session.
- [Dean and Barroso, "The Tail at Scale," CACM 2013](https://research.google/pubs/the-tail-at-scale/): tail latency at scale. Read this session (abstract page).
- **Measurements (this session, Apple M4):** the Chapter 17 fictional corpus; multilingual-e5-large retrieval; Qwen2.5-3B and 1.5B (4-bit, llama.cpp, temperature 0, streaming) on 22 single-turn questions with Chapter 27's strict numbers grader. Prefix caching: a 1,361-token shared prefix, 8 questions per layout, llama.cpp KV reuse in one process. Cascade: 1.5B answers accepted if every number appears in the retrieved context, otherwise 3B (latency = sum when escalated). Semantic cache: 5 cached questions, 10 paraphrases, 10 near-neighbours written by us; e5 cosine similarity; a product-key variant. The cost table is computed from the listed prices and stated fictional volumes.
