# Chapter 28: Observability, Tracing and Feedback Loops

> **In one minute:** Evals (Chapter 27) tell you how the system behaves on the cases you thought of. Observability tells you how it behaves on the cases users actually bring. This chapter covers how to instrument an LLM application with **OpenTelemetry traces** (a span for retrieval, a span for each model call, a span for each tool), using the GenAI semantic conventions (`gen_ai.*`, still at "Development" status). It also covers what to record and what never to record, the dashboards that matter, capturing user feedback, detecting drift, and the loop that turns every production failure into an eval case. We ran a simulated week of pilot traffic (210 real requests through a traced RAG pipeline) with two planted problems: a missing document set and a rising share of Hindi/Marathi questions. The language shift was obvious in the telemetry (chi-square p = 0.0045). The missing documents were **invisible to retrieval scores** (AUROC 0.42, worse than chance) but showed up clearly as a **thumbs-down cluster** (11 of 16 queries in one cluster were about the missing product). Daily accuracy appeared to fall from 0.53 to 0.19, but reading the traces showed the cause was mostly the traffic mix plus a strict grader, not a broken system. The lesson: dashboards point you at problems, and traces explain them.

**You will be able to:**
- Instrument an LLM application with OpenTelemetry spans and GenAI attributes, and know where content capture is opt-in.
- Decide what to log, what to redact, and what never to record, and verify that redaction works.
- Build dashboards for latency, traffic, errors and cost, plus the quality signals that matter for LLM apps.
- Capture user feedback linked to traces, and know its blind spots.
- Detect input, content and quality drift, and investigate "users say it got worse".
- Run the failure-to-eval loop: production failure → trace → triage → eval case → fix → regression gate.

**Key terms:**
- **Observability:** being able to understand what a system is doing from the data it emits.
- **Trace:** the record of one request's path through the system, made of spans. OpenTelemetry: "Traces give us the big picture of what happens when a request is made to an application."
- **Span:** "a unit of work or operation. Spans are the building blocks of Traces." It has a name, a start and end time, attributes, events and a status.
- **Span attribute / event / status:** key-value metadata; a timestamped annotation ("a structured log message"); and Unset, Ok or Error.
- **GenAI semantic conventions:** OpenTelemetry's standard names for LLM spans and metrics (`gen_ai.operation.name`, `gen_ai.usage.input_tokens`, …).
- **Head / tail sampling:** deciding to keep a trace at the start of a request, or after seeing all of its spans.
- **Feedback signal:** an explicit user rating (thumbs up/down, a correction) or an implicit one (rephrasing, abandoning, escalating), linked to a trace ID.
- **Drift:** a change over time in inputs (input drift), in the world the system depends on (content drift), or in output quality (quality drift).
- **Mix shift:** an aggregate metric changing because the traffic composition changed, while per-segment quality stayed the same.
- **Failure-to-eval loop:** turning production failures into golden-set cases so they're tested forever.

## Mind map

```mermaid
mindmap
  root((Observability))
    Traces
      Request span
      Retrieve span
      Model call span
      Tool spans
      Trace context propagation
    GenAI conventions
      gen_ai attributes
      Token usage
      Content capture opt-in
      Status Development
    What to record
      IDs timing tokens
      Retrieval scores and doc IDs
      Versions of prompt model index
      Redacted inputs
      Never raw PII or secrets
    Dashboards
      Four golden signals
      Cost per request
      Refusals and escalations
      Feedback rate
      Per segment views
    Feedback
      Thumbs and corrections
      Implicit signals
      Blind spot confident errors
    Drift
      Input mix
      Missing content
      Quality on samples
    Loop
      Cluster failures
      Triage
      New eval cases
      Fix and gate
```

## Why this matters for an FDE

On the first day of a pilot, the system leaves your controlled environment. Users ask about products you didn't index, write in languages your eval set underweights, paste in phone numbers, and give up silently when an answer looks wrong. Without observability, the first you'll hear about problems is a complaint that has travelled up to the steering committee: "the adjusters say it's got worse."

An FDE with good telemetry can answer that complaint in an hour, with evidence: which requests, which segments, what changed, and whether it's real. Telemetry is also the raw material for everything after launch: cost control (Chapter 31), guardrail tuning (Chapter 29), the golden-set refresh Rajesh asked for (Chapter 27), and the case for expanding the deployment (Chapter 43).

> **Common misconception:** "We log every prompt and response, so we have observability." → Logging everything raw is both too much and too little. It's too much because it puts customer PII in a log store nobody approved (Chapter 07). It's too little because raw text without structure (which step, which documents, which versions, how long, what score, what feedback) can't be aggregated, and can't explain *why* a request failed.

## 1. Traces and spans for LLM applications

**Core idea:** model each request as a trace whose spans mirror your pipeline's steps, so a slow or wrong answer can be traced to the step that caused it.

**Precision.** In OpenTelemetry, a span has a name, timing, **attributes** ("key-value pairs that contain metadata that you can use to annotate a Span"), **events** (for "a meaningful, singular point in time") and a **status** (Unset, Ok, or Error: "some error occurred in the operation it tracks") ([OpenTelemetry, Traces](https://opentelemetry.io/docs/concepts/signals/traces/)). Spans nest: a child span's parent is the span that was active when it started, so one request becomes a tree.

**The span tree for Sahyadri's policy Q&A**, as instrumented in this chapter's experiment:

```mermaid
flowchart TD
    R["policy_qa.request<br/>app.query.redacted, app.refused,<br/>prompt / index / model versions"]
    R --> S1["retrieve<br/>top_k, top1_score, doc_ids"]
    R --> S2["chat qwen2.5-3b-instruct<br/>gen_ai.operation.name = chat<br/>gen_ai.request.model, temperature<br/>gen_ai.usage.input_tokens / output_tokens<br/>gen_ai.response.finish_reasons"]
    R --> S3["guardrail checks (Chapter 29)"]
    F["feedback<br/>app.feedback.trace_id, thumbs_down"] -. "linked by trace ID" .-> R
```

For an agent (Chapters 22–26), the tree grows: an `invoke_agent` span containing a model-call span for each step and an `execute_tool {tool name}` span for each tool call. MCP calls, A2A delegations and durable-workflow steps each become spans too. **Trace context propagation** (the W3C `traceparent` header, set automatically by OpenTelemetry's HTTP instrumentation) carries the trace ID across services, so the API gateway, the RAG service and the claims-system adapter (Chapter 09) appear in one trace.

**Measured cost of tracing:** in our run, creating a span with two attributes cost **14.6 microseconds** (OpenTelemetry Python SDK 1.45, in-memory exporter, simple processor). That's against a mean of **760 ms** for the model-call span and **28 ms** for retrieval. The tracing overhead is negligible next to LLM latency. What costs money is storing and querying the data, which is where sampling comes in (§5). In production, use a batching span processor and an OTLP exporter rather than the simple one.

## 2. The GenAI semantic conventions

**Core idea:** use the standard attribute names, so any OpenTelemetry-compatible backend can show token usage, models and latency without custom mapping. Keep your own app-specific attributes under your own prefix.

**Precision** (read this session from the [GenAI semantic conventions repository](https://github.com/open-telemetry/semantic-conventions-genai); the old opentelemetry.io pages now say "GenAI semantic conventions have moved"):
- **Status:** the documents are marked **"Development"**. Names can still change, so pin your instrumentation library versions and expect renames.
- **Inference span name:** "`{gen_ai.operation.name} {gen_ai.request.model}`", with span kind CLIENT.
- **Key attributes:** `gen_ai.operation.name` (required; for example `chat`), `gen_ai.provider.name` (required), `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.request.temperature`, `gen_ai.response.finish_reasons`, `gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens` (the input count "SHOULD include cached tokens"), `gen_ai.conversation.id` (only when the library has a real one available).
- **Agents and tools:** `create_agent`, `invoke_agent` and `execute_tool` operations, with `gen_ai.agent.name`, `gen_ai.tool.name`, `gen_ai.tool.call.id` and `gen_ai.tool.type`.
- **Metrics:** for example, `gen_ai.client.inference.duration` and `gen_ai.client.inference.time_to_first_chunk` (client side), and `gen_ai.server.time_to_first_token` and `gen_ai.server.time_per_output_token` (server side) ⚠ Verify the current metric names; this part of the spec is changing.
- **Content is opt-in.** Prompts and completions (`gen_ai.input.messages`, `gen_ai.output.messages`, `gen_ai.system_instructions`, tool arguments and results) are "likely to contain sensitive information including user/PII data", and instrumentations "SHOULD NOT capture them by default, but SHOULD provide an option for users to opt in." The switch is `OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT`, which defaults to `NO_CONTENT`.

Vendor SDKs are adopting the same conventions. For example, Anthropic's SDKs can emit OpenTelemetry spans with `gen_ai.*` attributes. They default to a **metadata-only** content mode, with full content as an explicit choice, and the feature is labelled beta (Claude API skill reference, `shared/opentelemetry.md`, read locally this session).

**Retrieval spans** have no settled standard in what we read, so our experiment used an app prefix (`app.retrieval.top1_score`, `app.retrieval.doc_ids`). Whatever you choose, document it in the runbook (Chapter 32) so the customer's operations team can query it.

## 3. What to record, and what never to record

**Core idea:** record enough structure to explain any request (IDs, versions, timings, scores, decisions), record content only under an approved policy, and test that redaction actually works.

| Record | Why | Notes |
|---|---|---|
| Trace and span IDs, timings, status | Find slow and failing steps | Always |
| Versions: prompt, model, index, guardrail config, eval set | Tie quality changes to deployments | Chapters 13, 16 and 32. The most useful attributes in an incident |
| Retrieval: doc IDs, scores, filters applied | Diagnose retrieval failures and permission filtering (Chapter 17) | IDs, not document text |
| Token usage, cost estimate | Cost dashboards (Chapter 31) | From `gen_ai.usage.*` |
| Decisions: refused, escalated, guardrail triggered, tool called | Quality and safety signals | Booleans and enums are cheap to aggregate |
| User feedback, linked by trace ID | Find failures users noticed | §4 |
| **Redacted** query text | Clustering, triage, eval-case mining | Redact *before* the span is created |
| Full prompts and responses | Deep debugging, eval mining | **Only** under an approved policy: who can see them, retention, region (Chapter 08's South India residency). Content-capture opt-in |
| **Never:** secrets, auth tokens, raw identity numbers, health details outside the approved store | DPDP Act obligations, the customer's security policy (Chapters 07 and 33) | Test for it |

**Redaction is something you test, not something you assume.** In our experiment, 10% of queries had a fake policy number and phone number appended ("My policy SM-POL-…, call me on 9…"). A redaction function ran *before* any text went into a span, and a check over all **840 exported spans found 0 raw phone or policy numbers**. Put that check in CI (Chapter 32) with planted values, and re-run it whenever a new attribute is added. Regex redaction catches formats (phone, PAN, policy numbers), not free-text health details. For those, keep content capture off, or route content to a store approved for it (Chapter 29 covers PII detection in more depth).

## 4. Dashboards and user feedback

**Core idea:** start with the classic service signals, add LLM-specific quality signals, and always show them per segment, because averages hide problems.

**The baseline.** Google's SRE book: "The four golden signals of monitoring are latency, traffic, errors, and saturation." It also advises: "it's better to spend much more effort on catching symptoms than causes," and "Every page should be actionable" ([Google SRE book, Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)).

**For an LLM application, add:**
- **Latency per step:** retrieval, each model call, tools, and time to first token for streaming UIs (Chapter 20).
- **Cost:** tokens per request and estimated spend per day, per use case and per customer segment.
- **Behaviour rates:** refusals, escalations to humans (Chapter 25), guardrail triggers, tool errors, retries.
- **Quality on samples:** calibrated judge scores and programmatic checks on a sample of live traffic (Chapter 27). Expert review of a smaller sample.
- **Feedback rate:** thumbs-down per hundred requests, and the rate of corrections.
- **Segments:** language, product, channel, user group, prompt/model version.

**User feedback.** Put a thumbs up/down (with an optional "what was wrong?" picker using the error-analysis categories from Chapter 27) next to every answer, and record it as a span or event linked by trace ID. Also capture implicit signals: the user rephrasing the same question, copying the answer (a positive signal), escalating to a human, or abandoning the session.

**Feedback's blind spot.** Users can't flag errors they don't notice. In our simulation, users gave a thumbs-down to confident wrong answers *less* often than to refusals. That was a behaviour we built into the simulated users (a 0.3 probability vs 0.5, a modelling assumption, not a measurement), but it matches the risk. Of 20 confident answers about the undocumented product, only 4 got a thumbs-down. Feedback finds failures users notice. Sampled judging and expert review (Chapter 27) find the ones they don't.

## 5. Sampling and retention

**Core idea:** keep every trace that matters for debugging (errors, negative feedback, guardrail triggers, slow requests), and a representative sample of the rest.

**Precision.** "Head sampling is a sampling technique used to make a sampling decision as early as possible," which means "it is not possible to make a sampling decision based on data in the entire trace." "Tail sampling is where the decision to sample a trace takes place by considering all or most of the spans within the trace" ([OpenTelemetry, Sampling](https://opentelemetry.io/docs/concepts/sampling/)).

**For LLM apps:** pilot volumes are often small enough to keep every trace (metadata only). At scale, use tail sampling. Keep 100% of traces with an error status, negative feedback, a refusal, an escalation, a guardrail trigger or high latency, plus a random sample of the rest for unbiased quality estimates. Agree retention periods with the customer's data protection officer (Chapter 33). Content, where captured, usually gets a shorter retention than metadata.

## 6. Drift: three kinds, three detectors

**Core idea:** inputs change, the world changes, and quality can change. Each needs its own detector, and one of them is easy to miss.

**Our simulated pilot week.** We ran 30 requests a day for 7 days through the traced pipeline. All the requests were real: multilingual e5 retrieval over Chapter 17's fictional corpus, a Qwen2.5-3B model answering at temperature 0, and an instruction to reply `NOT_IN_DOCS` when the context doesn't cover the product. From day 4, two drifts were planted. Nine questions a day asked about **"Arogya Senior"**, a product whose documents were **not in the index**, and the Hindi/Marathi share rose from 10% to 27%. User feedback was **simulated** (thumbs-down probabilities fixed by answer type), so the feedback *rates* are illustrative, but every answer, score and span is real.

| Day | Mean top-1 retrieval score | Refusal rate | Thumbs-down rate | Strict accuracy on known-answer questions | Hindi/Marathi share | p95 latency (s) |
|---|---|---|---|---|---|---|
| 1 | 0.870 | 0.10 | 0.30 | 0.53 | 0.10 | 1.30 |
| 2 | 0.862 | 0.13 | 0.30 | 0.60 | 0.10 | 1.57 |
| 3 | 0.871 | 0.20 | 0.30 | 0.43 | 0.10 | 1.23 |
| 4 | 0.871 | 0.17 | 0.30 | 0.43 | 0.27 | 1.71 |
| 5 | 0.859 | 0.20 | 0.43 | 0.33 | 0.27 | 1.59 |
| 6 | 0.856 | 0.23 | 0.27 | 0.19 | 0.27 | 1.38 |
| 7 | 0.863 | 0.23 | 0.37 | 0.43 | 0.27 | 1.71 |

(n = 30 per day. "Strict accuracy" uses Chapter 27's programmatic check: the first two key numbers of the gold clause must appear in the answer.)

**Detector 1, input drift: easy.** Comparing the language mix of days 1–3 against days 4–7 gives chi-square 8.1, **p = 0.0045**. A segment-share chart shows the shift at a glance. Input drift matters because your eval set's mix (Chapter 27) may no longer match reality.

**Detector 2, missing content: retrieval scores failed.** It seems natural to expect that questions about an unindexed product would get low retrieval scores. They didn't. Arogya Senior questions had a *higher* mean top-1 score (0.873) than answerable ones (0.863). Using "low top-1 score" as a flag for missing documents gave an **AUROC of 0.42, worse than a coin flip.** The embedding model sees "Arogya Senior co-payment for 70 year olds" as very similar to Arogya Plus's senior-citizen co-payment clause. The model then **answered 20 of the 36 Senior questions anyway** (it refused the other 16), often with another product's numbers: Chapter 17's "wrong product" failure, now in production. Similarity scores measure how alike texts are, not whether the *answer* is there.

**What found it: the thumbs-down cluster.** We embedded the 41 thumbs-down queries from days 4–7 (redacted) and clustered them (k-means, k = 4). One cluster of 16 held **11 Arogya Senior queries**. Reading three examples ("Room rent limit in Arogya Senior?", "What is the ICU limit in Arogya Senior plan?", "Arogya Senior mein cataract surgery covered hai?") named the problem in under a minute. A per-product view (an attribute recording the product the query mentions) would show it too, *if* someone had thought to add it. The cluster found it without anyone anticipating the problem.

**Detector 3, quality drift: read the traces before you raise the alarm.** Strict accuracy "fell" from 0.53 on day 1 to 0.19 on day 6. That looks like a regression. The system hadn't changed. Reading the traces showed two causes:
- **Mix shift:** the Hindi/Marathi share almost tripled, and those questions scored 0 on the strict check in every period (0/9 on days 1–3, 0/32 on days 4–7). More of them pulls down the average, with no change in the system.
- **A grader artefact:** many of those "failures" were correct but partial. For example, "फैमिली फ्लोटर में मातृत्व खर्च 9 महीने के बाद कवर होता है" ("maternity is covered after 9 months") is right, but it leaves out the ₹50,000 limit, and the strict grader requires both numbers. Other "failures" were over-refusals: `NOT_IN_DOCS` returned for answerable questions such as the family-floater room-rent cap (3 of the 22 base questions in a diagnostic run).

So the honest diagnosis was "partial answers on Hindi/Marathi questions, over-refusal after the NOT_IN_DOCS instruction, and a mix shift that made both more visible." That's not "the system broke on day 4." Each cause has a different fix: prompt for complete answers (Chapter 13), tune the refusal instruction, and add graded partial credit to the eval (Chapter 27). **Compare per-segment rates over time, not raw daily averages.**

## 7. The failure-to-eval loop

**Core idea:** every production failure that matters becomes a permanent test. That's how the golden set keeps up with reality.

```mermaid
flowchart LR
    A["Production traffic<br/>(traced)"] --> B["Signals<br/>thumbs-down, refusals,<br/>escalations, judge flags"]
    B --> C["Cluster and segment<br/>(redacted queries)"]
    C --> D["Triage with expert<br/>Chapter 16 taxonomy"]
    D --> E["New eval cases<br/>needs_label = true"]
    E --> F["Expert labels<br/>(Chapter 27)"]
    F --> G["Fix<br/>docs, prompt, retrieval, guardrail"]
    G --> H["CI gate<br/>(Chapter 32)"]
    H --> A
```

**In our experiment,** the 41 thumbs-down queries from days 4–7 were written out as candidate eval cases (`source: pilot-thumbs-down`, `needs_label: true`), already redacted. They aren't eval cases until a domain expert labels them. Some need "refuse: product not covered by documents" until the Senior documents are indexed; others need complete reference answers.

**Running the loop week by week:**
1. **Daily:** check the dashboard (per segment) and the alerts on symptoms (error rate, latency, refusal or thumbs-down spikes).
2. **Weekly triage (30–60 minutes with the customer's expert):** review the clusters and a sample of the flagged traces, assign categories, decide the fixes.
3. **Add the cases** to the golden set (versioned), with labels.
4. **Fix, run the eval, deploy through the gate,** and confirm on the dashboard that the segment recovers.

## 8. Investigating "users say it got worse this week"

```mermaid
flowchart TD
    A["Complaint: it got worse"] --> B{"Did anything deploy?<br/>prompt / model / index / config versions"}
    B -- yes --> C["Compare per-segment metrics<br/>before vs after the version change"]
    B -- no --> D{"Did inputs shift?<br/>language, product, channel mix"}
    D -- yes --> E["Mix shift or new segment:<br/>check per-segment rates"]
    D -- no --> F{"Did the world change?<br/>new products, new docs, provider model update"}
    C --> G["Read 20 failing traces<br/>in the worst segment"]
    E --> G
    F --> G
    G --> H["Name the cause, fix,<br/>add eval cases, report back with evidence"]
```

Two things to remember. First, hosted model providers sometimes update or retire models, so record `gen_ai.response.model` (the model that actually served the request) as well as the requested model. Second, **report back to the complainant** with the evidence and the fix. That turns a complaint into trust.

## 9. Tools (as of November 2026)

The options fall into three groups: general observability backends that accept OpenTelemetry (the customer may already run one; check Chapter 08's inventory), LLM-focused platforms, and your own store for small pilots. Examples, all read this session:
- **Langfuse:** "an open-source AI engineering platform", "open, self-hostable", and "Based on OpenTelemetry" ([docs](https://langfuse.com/docs)).
- **Arize Phoenix:** "built on top of OpenTelemetry and is powered by OpenInference instrumentation", built "by Arize AI and the open-source community" ([docs](https://arize.com/docs/phoenix)).
- **LangSmith:** "LangSmith Observability provides full visibility into your LLM application," with cloud, hybrid and self-hosted options ([docs](https://docs.langchain.com/langsmith/home)).

**Selection criteria for an FDE:** whether it can be self-hosted or kept within the customer's region (Chapter 08), whether it accepts OpenTelemetry (so your instrumentation stays portable), its access control for content, its eval and feedback features, and whether the customer's operations team can run it after you leave (Chapter 40). Chapter 27's lesson applies here too: keep your instrumentation on open standards, so switching backends is a configuration change, not a rewrite.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Instrumentation | **OpenTelemetry + GenAI conventions** | A vendor-specific SDK only | Most engagements; portability | A quick prototype where the vendor's tool is already approved | Lock-in; a rewrite when the backend changes |
| Content capture | **Metadata + redacted text by default** | Full content | Default; regulated data | An approved store, access control and retention agreed | PII in an unapproved log store (DPDP exposure) |
| Sampling | **Keep 100% of the "interesting" traces + a random sample** (tail) | Uniform head sampling | At scale | Small pilots (keep all metadata) | Losing exactly the failures you need |
| Missing-content detection | **Feedback clusters + per-product views + sampled judging** | Retrieval-score thresholds | Always | As one extra signal only | A silent gap: AUROC 0.42 in our run |
| Quality trend | **Per-segment rates, with traces read** | Daily overall average | Always | Never alone | Chasing a mix shift as a regression, or missing a real one |
| Feedback | **Explicit + implicit signals, linked to traces** | Thumbs only | Always | Very early pilot | Missing confident errors users don't notice |

## Sahyadri Mutual: pilot week 2 and the missing documents

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Pilot week 2: 25 agents and call-centre staff using the policy Q&A assistant, and 10 adjusters on triage (Chapter 02). On Thursday, Sunil forwards a message from his team: "It's making things up about senior plans." Rajesh wants to know by Monday whether the pilot is in trouble.

**What the telemetry shows you that afternoon:**
- **The dashboard:** latency and errors are flat. The refusal rate is up a little. The thumbs-down rate is noisy. Nothing alarming on the main charts.
- **The thumbs-down clusters** for the week: the second-largest cluster is almost entirely questions about **Arogya Senior**, a product launched in October. The traces show retrieval confidently returning **Arogya Plus** clauses, and the model answering with Arogya Plus's senior-citizen numbers.
- **The cause, with Deepak:** the Arogya Senior policy wordings live in a new SharePoint library that the ingestion job (Chapter 16) was never configured to read. The documents were missing, so the model was answering from the wrong product's text.
- **The language mix:** Marathi questions have tripled since the pilot reached two branch offices. The traces show their answers are mostly correct but often incomplete, which matches the strict-grader drop.

**What you do:**
1. **Same day:** add Arogya Senior to a "known products without documents" list, so the assistant refuses with "Arogya Senior documents aren't available yet; please check the product guide" (Chapter 29 will turn this into a proper guardrail).
2. **Monday:** Deepak adds the library to the ingestion job, and the index rebuild goes through the CI gate (Chapter 32) with 12 new Senior eval cases labelled by Sunil.
3. **Next sprint:** update the prompt for complete answers on Hindi/Marathi questions, and add 25 Marathi cases to the golden set, as Rajesh's monthly refresh (Chapter 27) requires.
4. **Add a product attribute to every trace,** so a gap like this shows up on a per-product chart next time.

On Monday, you show Rajesh the cluster, three traces, the fix and the new eval results. His response: "So we found it in four days instead of four weeks." The pilot continues.

## Build spec: A traced RAG service with feedback and the failure-to-eval loop

- **Goal:** instrument your Chapter 16/17 RAG system end to end, capture feedback, detect planted drift, and generate eval cases from production failures.
- **Stack:** Python 3.12; your RAG service (FastAPI, Chapter 06); `opentelemetry-sdk` (+ `opentelemetry-exporter-otlp`); a backend: Jaeger, or Phoenix or Langfuse self-hosted in Docker (Chapter 08); scikit-learn and SciPy for analysis.
- **Requirements:**
  1. Spans: request → retrieve → rerank → generate (→ tools/guardrails), with `gen_ai.*` attributes on model calls, app-prefixed retrieval attributes, and version attributes (prompt, model, index).
  2. Redaction before span creation, plus a CI test with planted PII that asserts zero leaks across all exported spans.
  3. A `/feedback` endpoint (thumbs plus an optional category) recorded with the trace ID.
  4. A traffic simulator: a week of requests with two planted drifts (a missing document set and a language-mix shift).
  5. A dashboard or notebook: the four golden signals, cost, refusal rate, feedback rate, all per segment.
  6. Drift detection: an input-mix test, thumbs-down clustering, and a per-segment quality trend from sampled judging.
  7. The failure-to-eval export: candidate cases (redacted, `needs_label: true`) in your Chapter 27 `evalkit` format.
- **Acceptance criteria:**
  - [ ] One trace per request, with the full span tree visible in the backend
  - [ ] Zero planted PII values in exported telemetry (CI test)
  - [ ] Both planted drifts detected, with the method and evidence written up (include what *didn't* detect them)
  - [ ] A per-segment quality chart that separates mix shift from a real regression
  - [ ] Candidate eval cases generated from the failure clusters, and at least 10 labelled
- **Stretch:** tail sampling with the OpenTelemetry Collector (keep errors, negative feedback and slow traces); alerts on symptom metrics, with a written runbook entry for each alert (Chapter 32).

**Hand this to your coding agent:**
```text
Add OpenTelemetry tracing to my FastAPI RAG service (Python 3.12, opentelemetry-sdk, OTLP exporter to a local Jaeger or
Phoenix in docker-compose). Spans: policy_qa.request (root; attributes app.prompt_version, app.index_version, app.model,
app.product, app.language, app.query.redacted, app.refused), retrieve (app.retrieval.top_k, top1_score, doc_ids), and
"chat {model}" with GenAI attributes gen_ai.operation.name, gen_ai.provider.name, gen_ai.request.model,
gen_ai.response.model, gen_ai.usage.input_tokens/output_tokens, gen_ai.response.finish_reasons. NEVER put raw text in
spans: redact() phone, PAN and policy numbers first; content capture off. Add POST /feedback {trace_id, thumbs_down,
category}. tools/simulate.py: 7 days x N requests from a query pool with two planted drifts (unindexed product from day
4; language mix shift). analysis/drift.ipynb: per-day per-segment metrics from exported spans; chi-square on language mix;
AUROC of top1_score for the unindexed product; KMeans clusters of thumbs-down queries; export candidate eval cases to
evalkit/data/candidates.jsonl with needs_label=true. tests/test_redaction.py: plant PII, export spans, assert zero leaks.
```

## Mental game

Production is where your assumptions get tested. Most problems that reach a steering committee aren't model problems. They're a missing folder, a new product, a changed traffic mix, or a prompt instruction with side effects. The FDE who calmly says "let me look at the traces," and comes back with evidence and a fix, earns more trust than one who never has incidents. Build the telemetry before the pilot, so you're never guessing when the complaints arrive.

## Interview corner

1. **"Users say it got worse this week. Investigate."**
   *Testing:* structured diagnosis.
   *Outline:* clarify the scope (who, what, since when); check deployments (prompt, model, index, config versions in the traces); check input shifts (segment mix); check world changes (new products or docs, provider model updates via `gen_ai.response.model`); compare per-segment rates, not averages (our "drop" from 0.53 to 0.19 was mostly mix shift plus a strict grader); read 20 failing traces in the worst segment; cluster negative feedback; name the cause, fix it, add eval cases, report back with evidence.

2. **"How would you instrument an LLM application?"**
   *Testing:* practical observability.
   *Outline:* OpenTelemetry traces with a span per pipeline step; GenAI conventions (`gen_ai.*`; status "Development", so pin versions); version attributes; retrieval IDs and scores; redaction before span creation; content capture opt-in under an approved policy; feedback linked by trace ID; tail sampling at scale; a backend the customer can run.

3. **"What would you put on the dashboard?"**
   *Testing:* the right signals.
   *Outline:* the four golden signals per step; cost per request; refusal, escalation and guardrail rates; feedback rate; sampled judge scores; all broken down by language, product, channel and version. Alert on symptoms, and make every alert actionable.

4. **"How do you detect that the system is missing documents?"**
   *Testing:* knowing the trap.
   *Outline:* not with retrieval-score thresholds alone (our AUROC was 0.42: similar products score high); use negative-feedback clusters, per-product views, refusal patterns, sampled judging against coverage, and a document-inventory reconciliation with the customer's sources.

5. **"What shouldn't you log?"**
   *Testing:* privacy discipline.
   *Outline:* secrets and tokens, raw identity numbers, and health details outside approved stores; prompt and response content only under an agreed policy (access, retention, region); redact before span creation and test with planted values (our check: 0 leaks across 840 spans).

6. **"How do production failures improve the system?"**
   *Testing:* closing the loop.
   *Outline:* signals → clusters → weekly expert triage → labelled eval cases → fix → CI gate → confirm on the dashboard; the golden set grows with reality (Chapter 27).

## Checklist

- [ ] Every request produces one trace, with a span per pipeline step and version attributes.
- [ ] I use GenAI conventions for model calls, and app-prefixed attributes for the rest.
- [ ] Redaction happens before span creation, and a CI test with planted PII proves it.
- [ ] My dashboards show golden signals, cost, behaviour rates and feedback, per segment.
- [ ] Feedback is linked to traces, and I know it misses confident errors.
- [ ] I detect input drift, missing content and quality drift with separate methods.
- [ ] Weekly triage turns production failures into labelled eval cases.

## Key takeaways

- **Observability shows how the system behaves on real traffic.** Evals measure the cases you expected; traces show the ones you didn't.
- **Use OpenTelemetry spans per step, with `gen_ai.*` attributes** (Development status, so pin versions) and version attributes. Tracing overhead is microseconds (14.6 µs per span against a 760 ms model call).
- **Record structure, redact content, and test the redaction:** 0 leaks across 840 spans with planted PII.
- **Watch the golden signals plus LLM signals**, per segment, with alerts on symptoms.
- **Feedback finds what users notice.** Only 4 of 20 confident wrong answers were flagged in our (simulated) week.
- **Retrieval scores don't detect missing documents** (AUROC 0.42). Feedback clusters did (11 of 16 in one cluster).
- **Read the traces before declaring a regression.** A daily drop from 0.53 to 0.19 was mostly a mix shift plus a strict grader.
- **Every important failure becomes an eval case,** through weekly triage with the customer's experts.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Try question 1 aloud, using the investigation flowchart in §8, before reading the outline.

## What's next

Chapter 29 covers guardrails, safety and responsible AI: stopping harmful, wrong or off-policy outputs before they reach users. That includes the "never promise a claim outcome" rule and a proper version of this chapter's "product not covered" refusal, with a measured false-positive rate.

## Sources

- [OpenTelemetry, "Traces"](https://opentelemetry.io/docs/concepts/signals/traces/): definitions of trace and span; attributes, events and status. Read this session.
- [OpenTelemetry, "Sampling"](https://opentelemetry.io/docs/concepts/sampling/): head vs tail sampling definitions. Read this session.
- [OpenTelemetry GenAI semantic conventions repository](https://github.com/open-telemetry/semantic-conventions-genai): the conventions' new home (the opentelemetry.io GenAI pages say they "have moved"). Read this session: `docs/gen-ai/gen-ai-spans.md` (content opt-in, `OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT`), `client-inference.md` (span name, attributes), `execute-tool.md` and `gen-ai-agent-spans.md` (agent and tool spans), `gen-ai-metrics.md` (metric names; the tail of this page was read only via a summary, hence ⚠ Verify). All marked "Development".
- [Google SRE book, "Monitoring Distributed Systems"](https://sre.google/sre-book/monitoring-distributed-systems/): the four golden signals; symptoms vs causes; actionable pages. Read this session.
- [Langfuse docs](https://langfuse.com/docs): open source, self-hostable, OpenTelemetry-based. Read this session.
- [Arize Phoenix docs](https://arize.com/docs/phoenix): built on OpenTelemetry and OpenInference. Read this session.
- [LangSmith docs](https://docs.langchain.com/langsmith/home): an observability platform; cloud, hybrid and self-hosted options. Read this session.
- Claude API skill reference, `shared/opentelemetry.md` (bundled with Claude Code): SDK spans with `gen_ai.*` attributes, a metadata-only default content mode, beta status. Read locally this session.
- [OpenTelemetry Python documentation](https://opentelemetry.io/docs/languages/python/): SDK setup and exporters. ⚠ unverified link (not fetched this session; the SDK was used directly, version 1.45.2).
- **Measurements (this session, Apple M4):** a traced RAG pipeline (OpenTelemetry Python SDK 1.45.2, in-memory exporter) over Chapter 17's fictional corpus; `multilingual-e5-large` retrieval (top-3); Qwen2.5-3B-Instruct (4-bit) at temperature 0 with a NOT_IN_DOCS instruction. Seven simulated days × 30 real requests, with planted drifts from day 4 (9 questions a day about an unindexed product; Hindi/Marathi share 10% → 27%). 10% of queries had fake PII appended. **User feedback was simulated** with fixed probabilities (wrong answer 0.5, refusal 0.4 or 0.5, confident answer on the unindexed product 0.3, correct 0.05). Analysis: chi-square (SciPy), AUROC (scikit-learn), k-means (k = 4) on e5 embeddings of redacted thumbs-down queries; tracing overhead measured over 20,000 spans. A diagnostic re-run of the 22 base questions inspected answers by hand (partial answers, over-refusals).
