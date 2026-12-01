# Chapter 12: Model Landscape and Selection

> **In one minute:** "Which model should we use?" is the question every customer asks, and the one most often answered badly: by leaderboard rank, by brand, or by whatever the team used last. The right answer comes from the customer's own task examples, constraints and economics. This chapter gives you a map of the model landscape (as of November 2026), explains why public benchmarks can't make the decision for you, and lays out a selection rubric with eleven criteria, from task quality and cost per task to data residency, licence and lifecycle. It then covers multi-model strategies (routing and cascades), and how to plan for the certainty that today's model will be retired. A bake-off harness on your own examples turns all of this into a defensible decision.

**You will be able to:**
- Describe the current model landscape (frontier closed, open-weight, Indic-focused) and its trade-offs, without relying on hype.
- Explain why benchmark and leaderboard rankings are weak evidence for a specific customer task.
- Choose a model with an eleven-criterion rubric, and justify the choice to a customer.
- Compute cost per task and per month, and design routing or cascade strategies.
- Plan for model deprecation, so the customer's system survives a model being retired.

**Key terms:**
- **Frontier model:** among the most capable models available, usually closed and accessed through an API.
- **Open-weight model:** a model whose trained weights are published, so it can be self-hosted (licence terms vary).
- **Model tier:** the size and price class within a family, from large and capable to small and cheap.
- **Benchmark contamination:** test questions leaking into training data, which inflates scores.
- **Bake-off:** a head-to-head comparison of candidate models on the customer's own task examples.
- **Cost per task:** the full token cost of completing one unit of work, including retries and reasoning tokens.
- **Router:** a component that sends each request to the most suitable model.
- **Cascade:** trying a cheaper model first and escalating to a stronger one only when needed.
- **Deprecation / retirement:** a provider announcing a model's end of life, then switching it off.
- **Model pinning:** referencing an exact model version, so behaviour doesn't change under you.

## Mind map

```mermaid
mindmap
  root((Model selection))
    Landscape
      Frontier closed
      Open-weight
      Indic-focused
      Tiers large to small
    Evidence
      Benchmarks
      Contamination
      Leaderboard limits
      Your own bake-off
    Rubric
      Task quality
      Cost per task
      Latency
      Context and modality
      Language and tokenizer
      Residency and privacy
      Licence
      Availability and capacity
      Lifecycle
      Tool and format support
      Customer fit
    Strategies
      Single model
      Router
      Cascade
      Fallback
    Lifecycle
      Pin versions
      Track retirements
      Re-qualify with evals
      Silent rerouting
```

## Why this matters for an FDE

Model choice is a one-way-ish door (Chapter 03). It shapes cost, latency, deployment, compliance, and the prompts and evals you build around it. Getting it wrong shows up in three predictable ways:
- **Too big:** a frontier model on every request, a bill that kills the business case, and latency users complain about.
- **Too small or too generic:** quality that fails the pilot gate, especially in Indian languages or on domain-specific tasks.
- **Wrong constraints:** a model that isn't available in the required region, isn't allowed by the customer's policy, or is retired six months after go-live.

Customers also ask this question to test *you*. An FDE who answers "it depends" and stops sounds evasive. One who answers "GPT/Claude/Gemini is best" sounds naive. The strong answer is: "Here's how we'll decide, on your examples, within your constraints, and here's what I expect."

> **Common misconception:** "Just pick the top model on the leaderboard." → Leaderboards measure *general* ability on *someone else's* tasks, sometimes with contamination and gaming risks (§2). Your customer's task, language, constraints and budget decide the right model, and the right answer is often a smaller or cheaper one.

## 1. The landscape (as of November 2026)

**Core idea:** the market has three broad groups: frontier closed models from a few large providers, open-weight models you can host yourself, and regional or language-focused models. Each group offers several size tiers.

**Precision. A snapshot of the major closed lineups, from the providers' own pages read this session:**

| Provider | Current lineup (as of Nov 2026) | Notes |
|---|---|---|
| **Anthropic** | Claude **Opus 5.5** (the current Opus), **Sonnet 5.5**, **Haiku 5.5**; **Fable 5.2** as the most capable widely released model; older active models (Opus 5, 4.8, 4.7, 4.6; Sonnet 5, 4.6; Haiku 4.5) | 1M-token context on current models (Haiku 4.5: 200K). Published retirement schedule (§5) |
| **OpenAI** | **GPT-6.2 Astra** ("most capable"), **GPT-6.2 Sol** ("go-to model for everyday work"), **GPT-6.1 Terra** (fast and efficient), **GPT-6 Luna** ("most efficient… high-volume tasks") | Configurable reasoning levels; specialised and realtime voice models |
| **Google** | **Gemini 4** family (Carbon, Neon, Hydrogen, Argon; 1M-token context), plus Gemini 3.x Flash and Flash-Lite models | Some models stable, some preview. **Gemini 2.5 Flash and Pro are deprecated, with requests rerouted to newer models from 1 Dec 2026** |

*(Sources: [Anthropic model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations); [OpenAI models](https://developers.openai.com/api/docs/models); [Google AI Studio models](https://aistudio.google.com/docs/models). Lineups change monthly ⚠ Verify at the time of reading.)*

**Open-weight models.** Several labs publish model weights you can run yourself (Chapter 20): Meta's Llama family, Alibaba's Qwen, Mistral, Google's Gemma, DeepSeek, OpenAI's gpt-oss and others. Which versions are current, and their exact licences, change often ⚠ Verify on each model card. The deciding questions are the **licence** (permissive licences such as Apache 2.0 or MIT, versus custom community licences with use or scale restrictions) and **whether you can actually host it** (GPU memory, throughput; Chapter 20).

**Indic-focused models.** India's ecosystem has grown quickly. Sarvam AI launched **Sarvam-30B** and **Sarvam-105B** in February 2026: models trained from scratch with a mixture-of-experts architecture (the 105B activates about 9B parameters per token), the 30B aimed at real-time conversation. It later upgraded the 105B and released document and speech models (Sarvam Vision, Saaras speech-to-text, Bulbul text-to-speech) ([Business Today, Feb 2026](https://www.businesstoday.in/tech-today/story/sarvam-ai-launches-30b-and-105b-open-source-models-516729-2026-02-18); [Analytics India Magazine](https://analyticsindiamag.com/ai-features/sarvams-biggest-leap-yet-all-that-happened-at-epoch); from search results ⚠ Verify). BharatGen launched a Param2 17B mixture-of-experts model at the same summit. These models are backed in part by the IndiaAI Mission. **Benchmark claims in launch coverage are the companies' own.** Test them on your task, as you would any vendor's.

**Tiers inside a family.** Every major provider offers a range from large, capable and expensive to small, fast and cheap. The price gap between tiers is large. In Anthropic's published pricing (as of Nov 2026), for example, Haiku 5.5 is listed at $0.10 / $0.50 per million input / output tokens, Sonnet 5.5 at $2 / $10, and Opus 5.5 at $4 / $20 (pricing from the Claude API reference dated 3 Nov 2026 ⚠ Verify current prices). That's a 20–40× difference between the smallest and largest tiers. **Tier choice usually affects cost more than provider choice does.**

**So what.** Keep a one-page "landscape as of this month" note for your engagement, sourced from the providers' pages, and date it. Customers appreciate a current, sourced map. And it protects you from recommending a model that was renamed or deprecated last week.

## 2. Why benchmarks can't decide for you

**Core idea:** public benchmarks are useful for building a shortlist, and weak evidence for a final choice.

**Precision. Four reasons:**
1. **Contamination.** A 2025 survey defines benchmark contamination as "the inclusion of data from the testing set during the pre-training phase, which artificially inflates model performance" ([arXiv 2502.14425](https://arxiv.org/html/2502.14425v2)). For closed models it's hard to detect, because training data isn't disclosed.
2. **Leaderboard dynamics.** "The Leaderboard Illusion" (Singh et al., 2025; NeurIPS 2025) audited Chatbot Arena (LMArena). It reported, for example, one provider testing 27 private variants before releasing one publicly, and proprietary models receiving 54.3%–70.1% of the arena's data. It argued that these practices risk rewarding leaderboard gaming ([arXiv 2504.20879](https://arxiv.org/abs/2504.20879); from search results ⚠ Verify figures in the paper). LMArena disputed parts of the analysis. The lesson isn't "ignore leaderboards". It's that rankings reflect the arena's population, prompts and policies, not your task.
3. **Task mismatch.** A model that leads on competition maths may not lead on extracting fields from Marathi hospital bills, or on refusing to promise claim outcomes.
4. **Saturation.** When top models all score near the ceiling on a benchmark, small differences are noise.

**What benchmarks *are* good for:** a first filter ("which models are plausibly capable of coding or reasoning at this level?"), spotting language-support gaps (Indic benchmarks, multilingual evaluations), and tracking progress over time. Then your own bake-off (§3) decides.

**So what.** When a customer cites a leaderboard, agree that it's useful context, then propose a two-week bake-off on 30–100 of their real examples. That reframing ("let's test it on your data") is almost always welcome.

## 3. The selection rubric

**Core idea:** score candidates on eleven criteria. Some are hard constraints (pass/fail), and the rest are weighted for the use case.

| # | Criterion | Questions | Type |
|---|---|---|---|
| 1 | **Deployment, residency and privacy** | Is it available in the required cloud and region, under a deployment type whose processing location complies (Chapter 08)? What are the data-use and retention terms? | **Hard constraint** |
| 2 | **Customer policy and procurement** | Is the provider approved? Does the customer have an existing cloud commitment or contract (often decisive)? | **Hard constraint** |
| 3 | **Licence** (open-weight) | Does the licence permit this commercial use, at this scale? | **Hard constraint** |
| 4 | **Task quality** | Performance on *your* eval set (Chapter 27), per language | Weighted, usually the heaviest |
| 5 | **Cost per task** | Tokens in and out (including reasoning tokens) × price, including retries (§4) | Weighted |
| 6 | **Latency** | TTFT and output speed for the interaction style (Chapters 06 and 11) | Weighted |
| 7 | **Language and tokenizer efficiency** | Quality *and* token counts in the customer's languages (Chapter 11) | Weighted |
| 8 | **Context and modality** | Is the context window big enough? Images, PDFs, audio? | Constraint or weighted |
| 9 | **Tool use and structured output** | Reliable function calling and schema-constrained output (Chapter 14) | Weighted |
| 10 | **Availability and capacity** | Rate limits and quota in the region; capacity at peak; SLA | Constraint or weighted |
| 11 | **Lifecycle** | Release date, stated earliest retirement date, provider's notice policy (§5) | Weighted |

Two observations from the field:
- **The hard constraints often decide before quality does.** In regulated Indian enterprises, criterion 1 (residency) and criterion 2 (an existing Azure, AWS or GCP commitment) routinely cut the candidate list to a handful.
- **"Available on our cloud" doesn't mean "runs in our region."** Model marketplaces in the big clouds list many third-party models, but where a given model's inference actually runs can differ by model and deployment option. Some are hosted by the model's own vendor rather than in the cloud region you chose ⚠ Verify for each model and deployment you consider. Check criterion 1 model by model.

**So what.** Put the rubric in the scope document (Chapter 39), with the hard constraints filled in *before* the bake-off. Testing models you can't deploy wastes everyone's time.

## 4. Cost per task, routing and cascades

**Core idea:** compare models on the cost of *completing a task*, not the price per token, and use more than one model when the task mix justifies it.

**Precision: a worked example.** Take a triage task with about 3,000 input tokens and 300 output tokens, run 100,000 times a month. Using the Anthropic list prices above (as of Nov 2026):

| Model | Cost per task | Per 100,000 tasks |
|---|---|---|
| Haiku 5.5 | $0.00045 | **$45** |
| Sonnet 5.5 | $0.00900 | **$900** |
| Opus 5.5 | $0.01800 | **$1,800** |

*(Computed from list prices; excludes reasoning tokens, retries and caching. Real cost per task must include them.)*

**What changes the real number:**
- **Reasoning tokens** are output tokens (Chapter 11). A reasoning-heavy configuration can multiply output cost.
- **Retries and repairs** (Chapter 05) add calls. A cheap model that fails validation 20% of the time and needs a second call isn't as cheap as its list price suggests.
- **Caching** of repeated prompt prefixes can cut input cost substantially (Chapter 31).
- **Batch APIs** offer discounts for non-urgent work, where providers support them ⚠ Verify the terms per provider.
- **Language** changes token counts (Chapter 11's 1.0–5.9×).

**Routing and cascades:**

```mermaid
flowchart LR
  R["Request"] --> C{"Router: classify<br/>difficulty or type"}
  C -->|simple| S["Small model"]
  C -->|complex| L["Large model"]
  S --> V{"Validation passes<br/>and confidence high?"}
  V -->|yes| OUT["Answer"]
  V -->|no| L
  L --> OUT
```

- **Router:** decides upfront which model handles a request (by task type, language, length or a classifier).
- **Cascade:** tries the small model first and escalates on failure (a schema validation failure, low confidence, a failed groundedness check). In our example, if every request goes to Haiku 5.5 and 20% also escalate to Opus 5.5, the cost is **$0.00405 per task ($405 per 100,000)**: about 4.4× cheaper than Opus for everything, and *if* quality holds on the escalated cases, nearly as good.
- **The simpler alternative to measure first:** before building a cascade, test the strong model at a *lower reasoning effort* setting, and test the mid-tier model alone. One model is simpler to operate, cache and evaluate. Cascades pay off when the task mix is genuinely bimodal (many easy cases, some hard ones) and the escalation signal is reliable.
- **Fallback:** a second model or provider used when the primary fails or is unavailable (Chapter 32). It's a reliability choice, not a cost choice, and the fallback must also meet the hard constraints.

**So what.** Always present cost as "per task" and "per month at the expected volume," with the assumptions written down. That's the number the CFO will ask about (Chapter 39), and it's how you'll catch a cost surprise early (Chapter 31).

> **Pause and think (1):** A cascade sends every request to a small model and escalates 40% of them. Using the prices above, is it still cheaper than sending everything to Sonnet 5.5? What does that tell you about when cascades work?

## 5. Lifecycle: plan for the model to disappear

**Core idea:** every model you deploy will be retired, often within a year or two. Design the system so a model change is a routine, tested event, not an emergency.

**Precision.** Providers publish lifecycle policies, and the details matter:
- **Anthropic** defines its stages as *active*, *legacy* ("will no longer receive updates and might be deprecated in the future"), *deprecated* ("still functional but no longer recommended… assigns a retirement date") and *retired* ("Requests to retired models fail"). It provides "at least 60 days' notice before model retirement for publicly released models." Its status table lists, for example, Claude Sonnet 4.5 retiring on 30 Nov 2026 and Opus 4.5 on 22 Jan 2027, and current models with "not sooner than" retirement dates, such as Opus 5.5 "not sooner than September 22, 2027." Dates apply to Anthropic-operated platforms; partner platforms (Bedrock, Google-managed) "set their own retirement schedules" ([Anthropic](https://platform.claude.com/docs/en/about-claude/model-deprecations), read this session).
- **Silent rerouting is a real risk.** Google's model page states that the deprecated Gemini 2.5 Flash and 2.5 Pro will have requests *routed to newer models* from 1 December 2026 ([Google AI Studio](https://aistudio.google.com/docs/models), read this session). Code that keeps calling the old name keeps working, but with a *different model's behaviour*: different outputs, possibly different costs, different failure modes. Without evals, you might not notice until users do.

**How to make model change routine:**
1. **Pin exact model versions** in configuration (Chapter 05), never "latest" aliases in production, unless you deliberately accept automatic upgrades.
2. **Abstract the model** behind your client (Chapter 05's `llmkit`), so switching is a config change.
3. **Keep the eval suite current** (Chapter 27). Re-qualifying a replacement model means running the evals, comparing, and adjusting prompts.
4. **Track retirement dates** for every model in use, in the runbook, with an owner and a calendar reminder well before the notice period ends.
5. **Budget migration effort** in the contract and the support plan (Chapter 39). Prompts often need retuning for a new model.
6. **Watch API parameter changes too.** Providers deprecate request parameters as well as models. Anthropic's page lists, for instance, `temperature`, `top_p` and `top_k` as removed in API version `2026-10-21`, returning an error (read this session). Chapter 11's advice to set temperature deliberately therefore applies only where the provider and API version still support it.

**So what.** In the handover pack (Chapter 40), include a "model lifecycle" page: models in use, pinned versions, retirement dates, the re-qualification procedure, and who owns it. It's the page most often missing, and the one that prevents a production outage a year later.

> **Common misconception:** "Once we pick the model, we're done." → Model selection is a recurring activity. Expect to re-qualify a replacement at least once a year, and build the evals and abstractions that make it cheap.

## 6. Running a bake-off

**Core idea:** a bake-off compares shortlisted models on the customer's own examples with the same prompts, metrics and conditions, and produces a decision table, not an opinion.

**Precision. The procedure:**
1. **Shortlist 3–5 models** that pass the hard constraints (§3), spanning tiers (one small, one mid, one large) and, where relevant, one Indic-focused or open-weight option.
2. **Build the evaluation set:** 30 examples is a minimum for an early signal, and 100+ for a decision that matters. They should be real (masked) examples, stratified by type and language, with expected outputs or grading rubrics agreed with domain experts (Chapter 27).
3. **Use the same prompt structure** for each model, with light model-specific adjustments allowed, documented and capped in time. Some models need different prompting, but don't over-tune one candidate.
4. **Measure:** quality metrics per category and language; cost per task (actual token counts); latency (TTFT, total time; p50 and p95); failure modes (invalid JSON, refusals, hallucinated fields).
5. **Run several trials** per example where outputs vary (Chapter 11's sampling).
6. **Decide with a weighted table,** and record *why* in a decision record (Chapter 03), including what would make you revisit the decision (a new model release, a price change, a quality drift).

**Pitfalls:**
- **Testing on the examples you used to write the prompt.** Keep a held-out set.
- **One aggregate score.** Break results down by language and category, because the averages hide the Marathi failures.
- **Ignoring failure severity.** A model that's 2% more accurate but occasionally promises claim approvals is worse.
- **Comparing without costs.** Always put quality and cost side by side.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Closed API vs open-weight | **Closed API** | Self-hosted open-weight | You need top capability, fast; residency is satisfied by the provider's regional deployments | Strict residency or air-gap; high stable volume; customisation needed | Compliance failure; or a GPU and ops burden for little gain |
| Tier | **Smallest that passes the eval** | The largest model "to be safe" | Most production tasks | Hard reasoning tasks where smaller models measurably fail | 20–40× cost for no gain; or a failed pilot gate |
| Single model vs multi-model | **Single model** (tuned effort) | Router or cascade | Uniform task difficulty; a small team | A bimodal task mix, with a reliable escalation signal | Complexity without savings; or overspending on easy cases |
| Indic-focused model | **Include in the bake-off** | Skip | Significant Indian-language volume | English-only use cases | Missing a cheaper, better-fitting option |
| Version strategy | **Pin versions + re-qualify** | Use "latest" aliases | Production systems | Prototypes, or when you deliberately accept upgrades | A silent behaviour change in production |
| Evidence | **The customer's bake-off** | Leaderboards | Every final choice | An initial shortlist only | Choosing the wrong model with confidence |

## Sahyadri Mutual: choosing models under constraints

*Everything about Sahyadri Mutual, its people and its numbers is fictional. Provider facts are as of Nov 2026 and cited above.*

Week 3. You present the model plan to Meera (CIO), Vikram (CISO) and Farah (compliance).

**Hard constraints first:**
- **Processing in India** (Chapter 08): candidates must be available as **Standard (regional) deployments in South India** in Sahyadri's Azure tenant. That rules out Global and Data Zone deployment types, and any model whose inference would run outside the tenant's geography.
- **Procurement:** Sahyadri has an Azure commitment, so models procured through Azure are strongly preferred. A third-party model listed in the marketplace is considered only if you can document where its inference runs. For one attractive option, you can't confirm that yet, so it's parked pending written confirmation ⚠.
- **Fallback for sovereignty:** Farah asks for an option that could run entirely in Sahyadri's environment if needed. You add one self-hosted open-weight candidate (Chapter 20), plus an Indic-focused open model whose licence permits commercial use (checked on its model card).

**The bake-off** (two weeks; numbers fictional): 120 examples for policy Q&A (in English, Hindi and Marathi, built with Sunil's adjusters) and 150 labelled claim documents for extraction.

| Use case | Decision | Why |
|---|---|---|
| **Agent-assist policy Q&A** | A **mid-tier** model from the regionally available set | It matched the large model's citation correctness within the noise on the eval set, at a fraction of the cost, with better TTFT. Its tokenizer was about 2× English for Marathi, versus about 5× for another candidate (Chapter 11), and it met the latency target in all three languages |
| **Claims extraction and triage** | A **cascade**: a small model extracts and validates; claims failing validation, or above ₹2 lakh, escalate to a stronger model, and then to a human adjuster | 78% of documents passed on the small model. The escalation signal (schema validation plus business rules) was reliable, and the projected cost was well under the business case's limit |
| **Phase 2: multilingual voice** | Deferred to Chapter 21's evaluation | Speech quality in Marathi and Hindi, latency and the telephony constraints need their own bake-off. Indic speech models (for example Sarvam's speech-to-text and text-to-speech) are on the shortlist |

**Lifecycle plan:** each model is pinned by version in config. Its earliest retirement date and the provider's notice policy are recorded in the runbook. A quarterly "model review" re-runs the eval suite against newly released candidates, and Arjun is named as the owner.

Meera's question at the end, "So which AI are we using?", gets a one-line answer: "The cheapest model that passes your adjusters' tests for each job, all running in South India, with a plan for when they change."

## Build spec: Model bake-off harness

- **Goal:** a reusable harness that compares candidate models on a customer's task and produces a decision table, with quality, cost, latency and failure modes side by side.
- **Stack:** Python 3.12, your `llmkit` client (Chapter 05) with adapters for 2–4 providers or local models, pydantic, pandas or Polars, and a simple HTML or Markdown report.
- **Inputs:** 30+ of your own task examples (for example extracting fields from synthetic invoices, or Q&A over public policy-style documents you write), each with an expected output or a rubric. At least two languages if you can.
- **Requirements:**
  1. A config file with candidates (provider, model ID, pinned version, prices with an as-of date, deployment notes) and hard-constraint fields (region, licence, approved yes/no). Candidates failing hard constraints are excluded, with the reason shown.
  2. Run each example N times per model (N configurable). Capture the output, token counts (actual, from the API), latency (TTFT and total) and errors.
  3. Scoring: exact or field-level matching for extraction; rubric grading (by a human, or an LLM judge calibrated per Chapter 27) for Q&A.
  4. Report: per model × category × language: quality, cost per task, cost per 100,000 tasks, p50/p95 latency, and failure counts by type.
  5. Cascade simulator: given a small and a large model and an escalation rule, compute the combined quality and cost from the recorded runs.
- **Acceptance criteria:**
  - [ ] Excluded candidates are listed with their hard-constraint reason
  - [ ] The results table breaks quality down by language and category, not just in total
  - [ ] Cost uses *measured* token counts and dated prices from config
  - [ ] The cascade simulation reports quality and cost for at least two escalation rules
  - [ ] A one-page decision record names the chosen model(s), the reasons and the revisit triggers
- **Stretch:** add a "re-qualification" mode that compares a new model against the current production model on the same eval set and flags regressions per category.

**Hand this to your coding agent:**
```text
Build `bakeoff/` (Python 3.12, pydantic, polars, jinja2) on top of my `llmkit` package.
candidates.yaml: list of {name, provider, model_id, pinned_version, price_in_per_mtok, price_out_per_mtok, prices_as_of,
region, deployment_type, licence, approved: bool, notes}; constraints.yaml: required_region, allowed_deployment_types,
allowed_licences. examples.jsonl: {id, category, language, input, expected (optional), rubric (optional)}.
run.py: exclude candidates failing constraints (record reason); for each remaining candidate x example, run N times via
llmkit, recording output, usage tokens (from the API response), ttft_ms, total_ms, error_class. score.py: field-level F1
for extraction examples; rubric scoring via a pluggable grader (human CSV or LLM judge). report.py: per candidate x
category x language -> quality, cost/task (measured tokens x dated prices), cost per 100k, p50/p95 latency, failures by
type; plus cascade.py simulating small->large escalation for configurable rules (e.g. on validation failure, on
low score, on category). Output report.md + report.html. Tests for constraint filtering, cost arithmetic, cascade math.
```

## Mental game

Model selection invites two bad instincts: following the crowd (pick the famous model) and following the excitement (pick the newest model). The FDE instinct is quieter: *what does this customer's data say, within this customer's constraints?* Be comfortable saying "the smaller model is enough." Customers rarely thank you for an impressive model choice, but they do thank you for a sustainable bill and a system that still works next year.

## Interview corner

1. **"A customer asks: GPT, Claude, Gemini or an open model? How do you decide?"**
   *Testing:* a structured method.
   *Outline:* hard constraints first (residency and deployment type, customer policy and cloud commitments, licence); then a bake-off on their own examples, measuring quality per language and category, cost per task, latency and failure modes; choose the smallest model that passes; consider routing or a cascade; pin versions and plan re-qualification.

2. **"Why not just use the top model on the leaderboard?"**
   *Testing:* evidence literacy.
   *Outline:* contamination, arena dynamics (The Leaderboard Illusion), task mismatch, saturation. Leaderboards are for shortlisting; the customer's eval decides.

3. **"How would you estimate the monthly cost of this AI feature?"**
   *Testing:* cost modelling.
   *Outline:* measure tokens per task (input, output and reasoning) on real examples; multiply by dated prices; add retries and repairs; subtract caching and batch discounts; multiply by expected volume per language; present ranges and assumptions; check against the business case.

4. **"When does a model cascade make sense?"**
   *Testing:* systems judgement.
   *Outline:* when the task mix is bimodal and there's a reliable escalation signal (validation, rules, confidence). Measure the escalation rate; compare with a single model at lower effort; account for added latency and complexity on escalated cases.

5. **"The model we built on is being retired in 60 days. What do you do?"**
   *Testing:* lifecycle maturity.
   *Outline:* we pinned versions and kept evals, so: shortlist replacements, run the eval suite, compare per category, adjust prompts, canary rollout (Chapter 32), update the runbook. If we didn't have evals, build a minimal one now. And watch for silent rerouting on providers that redirect deprecated names.

6. **"How do you evaluate a model for Indian languages?"**
   *Testing:* India-specific depth.
   *Outline:* build eval sets per language (including code-mixed and romanised text) with native-speaker reviewers; measure quality and token efficiency (Chapter 11); include Indic-focused models in the bake-off; treat vendor benchmark claims as claims; check speech separately for voice use cases.

## Checklist

- [ ] I keep a dated, sourced landscape note for each engagement.
- [ ] I can explain contamination and leaderboard limits in two sentences.
- [ ] I fill in the hard constraints before running any bake-off.
- [ ] I compute cost per task from measured tokens, including reasoning tokens and retries.
- [ ] I can design and cost a cascade, and know when to test a single model at lower effort first.
- [ ] My systems pin model versions, and track retirement dates with an owner.
- [ ] I've run a bake-off that reports quality by language and category, side by side with cost and latency.

## Key takeaways

- The right model comes from **the customer's examples, constraints and economics**, not from brand or leaderboard rank.
- **Hard constraints first:** residency and deployment type, procurement and policy, licence. They often decide before quality does.
- **Benchmarks shortlist; bake-offs decide.** Contamination, arena dynamics and task mismatch limit public rankings.
- **Tier choice dominates cost:** a 20–40× price spread between the smallest and largest tiers in one family. Choose the smallest model that passes.
- **Compute cost per task**, including reasoning tokens, retries, caching and language effects. Use cascades only when the task mix and escalation signal justify them.
- **Every model will be retired.** Pin versions, keep evals, track dates, and watch for silent rerouting.
- **"Available on our cloud" is not the same as "runs in our region."** Verify where inference happens, model by model.

## Answers to "Pause and think"

**(1) A cascade with 40% escalation.** Cost per task = small for every request ($0.00045) + 0.4 × Opus 5.5 ($0.018) = $0.00765. That's still a little cheaper than Sonnet 5.5 alone ($0.009), but only by about 15%, and it adds latency and complexity for 40% of requests. If the cascade escalates to Sonnet instead of Opus, it's $0.00045 + 0.4 × $0.009 = $0.00405. **Lesson:** cascades work when most requests stay on the small model. As the escalation rate rises, a single mid-tier model (or a strong model at lower effort) becomes the simpler and similarly priced choice. Measure the escalation rate before committing.

## What's next

Chapter 13 turns from choosing the model to talking to it well: prompt and context engineering, meaning how to write prompts that are reliable, testable and maintainable, and how to decide what goes into the context window and in what order.

## Sources

- [Anthropic, "Model deprecations"](https://platform.claude.com/docs/en/about-claude/model-deprecations): lifecycle stage definitions, the at-least-60-days notice policy, the model status table with retirement dates, platform-specific schedules, the removal of the sampling parameters in API version 2026-10-21, the weight-preservation commitment. Read this session.
- Anthropic current model lineup and prices: from the Claude API reference (models table cached 3 Nov 2026) used this session ⚠ Verify against the live [pricing page](https://platform.claude.com/docs/en/about-claude/pricing).
- [OpenAI, "Models"](https://developers.openai.com/api/docs/models): the GPT-6.2 Astra / Sol, GPT-6.1 Terra and GPT-6 Luna lineup and descriptions. Read this session (no page date shown).
- [Google AI Studio, "Models"](https://aistudio.google.com/docs/models): the Gemini 4 and 3.x lineups; deprecation of Gemini 2.5 Flash and Pro with request rerouting from 1 Dec 2026. Read this session (no page date shown).
- [Business Today, "Sarvam AI launches 30B and 105B open-source models" (18 Feb 2026)](https://www.businesstoday.in/tech-today/story/sarvam-ai-launches-30b-and-105b-open-source-models-516729-2026-02-18) and [Analytics India Magazine on Sarvam's Epoch event](https://analyticsindiamag.com/ai-features/sarvams-biggest-leap-yet-all-that-happened-at-epoch): Sarvam's models and their architecture claims. From search results this session ⚠ Verify; benchmark claims are the company's own.
- [A Survey on Data Contamination for Large Language Models (arXiv 2502.14425)](https://arxiv.org/html/2502.14425v2): the definition of benchmark contamination. From search results this session ⚠ Verify.
- [Singh et al., "The Leaderboard Illusion" (arXiv 2504.20879; NeurIPS 2025)](https://arxiv.org/abs/2504.20879): the audit of Chatbot Arena practices, private variant testing, data-share asymmetries. From search results this session ⚠ Verify figures in the paper.
- Open-weight model families and licences: not verified model by model this session ⚠ Verify on each model card before use.
- **Computations (this session):** cost per task and cascade figures computed with Python from the stated token counts and the Anthropic list prices above.
