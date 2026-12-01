# Chapter 32: Reliability and Deployment

> **In one minute:** Two things break AI systems in production: the world (provider outages, overloads, slowdowns, rate limits) and your own changes (a prompt edit, a model upgrade, a re-built index). This chapter covers defences against both. Against the world: timeouts, retries with capped, jittered backoff, fallbacks, circuit breakers and graceful degradation, usually in an **LLM gateway**. Against your own changes: one **release manifest** that versions prompt, model, index and guardrails together; a **CI eval gate**; shadow and canary rollouts; SLOs with error budgets; and runbooks and incident response. We measured both halves. With a simulated primary model whose capacity was exhausted by hung requests, **plain retries made things worse** (success fell from 50% to 44.5% while each request made 2.3 calls to the primary). Retries plus a fallback model reached 100% success with a p95 of 5.8 s, and **adding a circuit breaker cut the p95 to 1.0 s** while sending 80% fewer calls to the struggling primary. With real model calls, the CI gate **blocked a safety-motivated prompt edit** that caused over-refusals (code-mixed accuracy fell from 3/4 to 1/4). It **passed** a "friendlier" prompt that we expected to be worse, and which actually scored higher (0.82 vs 0.73). Measure; don't guess.

**You will be able to:**
- Configure timeouts, retries, backoff with jitter, fallbacks and circuit breakers, and explain why retries alone can hurt.
- Design graceful degradation for an AI feature (what the user gets when the model isn't available).
- Version prompt, model, index and guardrail configuration together, and ship them through a CI eval gate.
- Run shadow, canary and A/B rollouts with comparison metrics and rollback.
- Define SLIs and SLOs (including a quality SLI), manage an error budget, and run incident response with runbooks.

**Key terms:**
- **Timeout / deadline:** the maximum time to wait for an operation, or for the whole request (a deadline propagated across steps).
- **Retry with capped exponential backoff and jitter:** retry after waits that grow exponentially up to a cap, randomised to avoid synchronised retries.
- **Retry budget:** a limit on the share of traffic that can be retries.
- **Fallback:** an alternative path when the primary fails: another deployment, region, model or a degraded mode.
- **Circuit breaker:** stops calling a failing dependency for a while after repeated failures, then lets a trial request through (half-open).
- **Graceful degradation:** delivering a reduced but useful service instead of an error.
- **LLM gateway:** a service between your apps and model providers that handles routing, keys, limits, retries, fallbacks, logging and cost tracking.
- **Release manifest:** a versioned record of everything that defines behaviour: prompt, model, index, guardrails, tools, eval set.
- **Shadow / canary / A/B:** run a new version on copied traffic without serving it; serve it to a small share and compare; split users to measure impact.
- **SLI / SLO / error budget:** an indicator of service level; a target for it; the allowed amount of missing the target.
- **Runbook:** written steps for responding to a specific alert or incident.

## Mind map

```mermaid
mindmap
  root((Reliability and deployment))
    Failure from the world
      Overload 529
      Rate limit 429
      Outage
      Slowdown brownout
    Defences
      Timeouts and deadlines
      Retries with jitter
      Retry budget
      Fallback models and regions
      Circuit breaker
      Graceful degradation
    Gateway
      Keys and routing
      Limits and budgets
      Logging and cost
    Failure from changes
      Prompt edits
      Model upgrades
      Index rebuilds
      Guardrail changes
    Safe change
      Release manifest
      CI eval gate
      Shadow
      Canary
      AB test
      Rollback
    Operations
      SLIs and SLOs
      Error budget
      Alerts
      Runbooks
      Incidents and postmortems
```

## Why this matters for an FDE

Pilots are forgiving. Production isn't. On the day a provider's region is overloaded, or a model is retired, or someone "improves" the prompt on a Friday afternoon, the customer finds out whether you built a system or a demo. Reliability work is also how you earn the right to keep changing the system. A customer who trusts your release process lets you ship improvements weekly. A customer who was burned by one bad release freezes everything.

FDEs often own this layer directly, because it sits between the customer's systems (their network, their identity, their change-management process) and the AI platform. Knowing the patterns, and having measured them, lets you set the right expectations: "if the provider's region fails, users get search results and a queued answer within a minute, not an error page."

> **Common misconception:** "Add retries and the system becomes reliable." → Retries help with brief, random failures. When the failure is overload or slowness, retries *add* load. In our brownout test, retries cut success from 50% to 44.5% and more than doubled the calls to the failing service. Retries need timeouts, jitter, budgets, a fallback, and a circuit breaker that stops calling a dependency that's clearly unwell.

## 1. How LLM dependencies fail

**Core idea:** an LLM call is a remote dependency with unusual properties. It's slow (seconds, not milliseconds), its latency varies widely, it's capacity-constrained, and it's often shared with other tenants.

| Failure | What you see | Retry? | Better response |
|---|---|---|---|
| **Overload** | `529 overloaded_error` (Anthropic), 503s, rising latency | Yes, with backoff ("Retryable: Yes" in the error reference) | Back off, use a fallback deployment or model, shed low-priority work |
| **Rate limit** | `429 rate_limit_error`, often with a `retry-after` header | Yes, after `retry-after`, except a spend-cap 429 (retries fail until access resumes) | Respect `retry-after`; raise quotas; queue; per-tenant limits (Chapter 31) |
| **Outage** | Connection errors, 5xx for minutes to hours | Briefly | Circuit breaker → fallback region/provider → degraded mode |
| **Brownout (slow)** | Some requests hang or take many times longer | Only with tight timeouts | Timeouts + breaker; hung requests consume capacity |
| **Bad request** | 4xx (validation, context too long) | No | Fix the request; alert; don't retry |
| **Content / safety stop** | A refusal or a filtered response | No | Handle in the application (Chapter 29) |

(Error classes from the Claude API error reference, read locally this session. Other providers use similar codes ⚠ Verify yours.) Note that the Anthropic SDKs "automatically retry 429 and 5xx errors with exponential backoff (default: `max_retries=2`)". Know your SDK's defaults before you add your own retries on top, or you'll multiply them.

## 2. Timeouts, retries, fallbacks and circuit breakers

**Core idea:** each pattern answers one question. How long do I wait? (timeout). Should I try again? (retry with backoff). Where else can I go? (fallback). Should I even try? (circuit breaker).

**Precision, from sources read this session:**
- **Retries add load.** "Retries are 'selfish.' In other words, when a client retries, it spends more of the server's time," and "When failures are caused by overload, retries that increase load can make matters significantly worse." The fix: "capped exponential backoff" plus "jitter," which "adds some amount of randomness to the backoff to spread the retries around in time." And "retry at a single point in the stack" ([AWS Builders' Library](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)).
- **Google SRE:** "Always use randomized exponential backoff when scheduling retries"; "Limit retries per request"; "Consider having a server-wide retry budget" ("if the retry budget is exceeded, don't retry; just fail the request"); and use **deadline propagation**, so all steps of a request share "the same absolute deadline" ([SRE book, Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/)).
- **Circuit breaker:** "Once the failures reach a certain threshold, the circuit breaker trips." While open, it returns an error (or the fallback) without calling. Later it goes "half open," ready to make "a real call as trial to see if the problem is fixed" ([Fowler](https://martinfowler.com/bliki/CircuitBreaker.html)).

```mermaid
flowchart TD
    R["Request + deadline (10 s)"] --> B{"Breaker open<br/>for primary?"}
    B -- yes --> F["Fallback model / region<br/>(timeout 3 s)"]
    B -- no --> P["Primary call<br/>(timeout min(5 s, time left))"]
    P -- ok --> OK["Return; breaker resets"]
    P -- "fail or timeout" --> C["Breaker counts failure"]
    C --> T{"Retries left, time left,<br/>breaker still closed?"}
    T -- yes --> W["Wait: random(0, min(2 s, 0.2 s × 2^n))"] --> P
    T -- no --> F
    F -- ok --> OK2["Return (marked degraded)"]
    F -- fail --> D["Graceful degradation<br/>(section 3)"]
```

**The measurement.** Two local HTTP model servers stood in for the providers: a primary with latencies drawn to match Chapter 31's measured 3B model (mean 0.97 s, p95 1.64 s) and capacity for 40 concurrent requests, and a fallback matching the 1.5B model (mean 0.39 s). There were 20 requests per second for 20 seconds per run (about 400 requests). Four conditions:

- **Normal.**
- **Overload:** primary capacity cut to 12 concurrent, with `529` beyond that.
- **Brownout:** 20% of primary requests hang for 30 s.
- **Outage:** primary returns `503` for 10 of the 20 seconds.

Four policies:

- **Naive:** one call, 60 s timeout.
- **Retry:** 5 s timeout, up to 3 attempts, capped exponential backoff with full jitter, 10 s deadline.
- **Retry + fallback.**
- **Retry + fallback + circuit breaker:** opens after 5 consecutive failures, half-open after 5 s.

| Condition | Policy | Success | p95 latency | Primary calls per request | Served by fallback |
|---|---|---|---|---|---|
| Overload | Naive | 0.55 | 1.45 s | 1.00 | 0 |
| | Retry | 0.59 | 1.57 s | **2.32** | 0 |
| | + Fallback | 1.00 | 1.59 s | 2.12 | 0.34 |
| | + Breaker | 1.00 | 1.49 s | 1.61 | 0.35 |
| **Brownout** | Naive | 0.50 | **30.0 s** | 1.00 | 0 |
| | Retry | **0.45** | 5.45 s | 2.30 | 0 |
| | + Fallback | 1.00 | 5.78 s | 2.62 | 0.67 |
| | + Breaker | 1.00 | **1.01 s** | **0.49** | 0.92 |
| Outage | Naive | 0.51 | 1.38 s | 1.00 | 0 |
| | Retry | 0.49 | 1.44 s | 2.05 | 0 |
| | + Fallback | 1.00 | 1.52 s | 2.01 | 0.48 |
| | + Breaker | 1.00 | 1.37 s | **0.51** | 0.63 |

(Normal conditions: all four policies reached 1.00 success with p95 of about 1.65–1.68 s. *Simulated upstreams on one machine: failures are injected, and the fallback is always healthy. Real providers fail in messier ways, so treat the numbers as an illustration of the mechanisms.*)

**What the numbers teach:**
- **Slow is worse than down.** In the brownout, hung requests held the primary's capacity for 30 s each, so even the requests that would have been fast got rejected. Naive success was 50%, with a 30-second p95. Timeouts are not optional.
- **Retries alone didn't help, and in the brownout they hurt** (50% → 45%). They more than doubled the load on a service that was failing *because* of load, exactly as the AWS and SRE sources warn.
- **The fallback delivered availability.** Every condition reached 100% success.
- **The breaker delivered latency and kindness.** It cut the brownout p95 from 5.8 s to 1.0 s, and the outage primary calls from 2.0 to 0.5 per request, giving the failing service room to recover.
- **The hidden cost is quality.** With the breaker in the brownout, 92% of users got the fallback model. Chapter 31's cascade showed the small model matched on 22 English-heavy questions, *not* that it matches everywhere. Label fallback responses as degraded in telemetry (Chapter 28), and know the fallback's eval results per segment before you depend on it.

## 3. Graceful degradation: what users get when models fail

**Core idea:** decide in advance, per feature, the best thing you can do without the primary model. Rank the options from "almost as good" to "honest and useful".

For Sahyadri:

| Feature | Degraded mode 1 | Degraded mode 2 | Last resort |
|---|---|---|---|
| Policy Q&A | The self-hosted open model in Sahyadri's own tenant (Chapter 20's on-prem fallback), validated on the golden set | Smaller model, with a "simplified answer" banner | **Search-only mode:** the top clauses from retrieval, no generated answer. Still useful to an adjuster |
| Claims triage (Chapter 25) | Fallback model | **Queue it:** the durable workflow (Chapter 25) pauses and resumes when the model returns | Manual triage, flagged on the dashboard |
| Voice line (Chapter 21) | Fallback speech or model provider | Pre-recorded status messages from the claims system | Transfer to the call centre (Anita's team) |

**Constraints shape fallbacks.** Data residency (Chapter 08) may rule out a provider or region in another country. Guardrails (Chapter 29) and evals (Chapter 27) must cover the fallback model too. A fallback that's never tested is a fallback that fails. Exercise it regularly in staging, and briefly in production during low traffic.

## 4. The LLM gateway

**Core idea:** centralise the cross-cutting concerns of calling models in one place, so every application gets them consistently.

**What a gateway typically does:** provider and model routing; key management (Chapter 08's vault); per-tenant and per-user rate limits and budgets (Chapter 31); timeouts, retries, fallbacks and breakers (§2); request and response logging with redaction (Chapter 28); token and cost accounting; caching (Chapter 31); and a single place to switch models. Options include open-source proxies, cloud provider gateways, and building a thin one yourself ⚠ Verify the current products. Choose by deployment model (it must run inside the customer's network, Chapter 08), the providers it supports, and whether the customer's team can operate it.

**Gateway rules of thumb:**
- **One retry layer.** If the gateway retries, configure the SDK in your app not to, and vice versa (AWS: "retry at a single point in the stack").
- **Propagate the deadline.** Pass the remaining time from the app to the gateway, so it doesn't start a 5 s attempt with 1 s left.
- **Mark degraded responses** (`app.degraded=true`, which model actually served) in the response and in telemetry.

## 5. Safe change: versioning everything together

**Core idea:** an AI system's behaviour is defined by several artefacts that change independently. Version them as one unit, so you can say exactly what was running, reproduce it, and roll it back.

**A release manifest** (illustrative):

```yaml
release: policy-qa-2026.12.03-1
prompt: { id: policy_qa_system, version: v5, sha256: "…" }
model: { provider: azure-openai, deployment: pqa-primary-sin, model: "<model id>", fallback: pqa-fallback-cin }
index: { name: policies, build: 2026-12-02T22:10, docs_manifest: sha256 "…", embedding_model: multilingual-e5-large }
guardrails: { policy_file: v3, classifier_prompt: v2, thresholds: { promise: 0.5 } }
tools: { mcp_claims_readonly: 1.4.2 }
eval: { golden_set: v7, judge_prompt: v4, results: s3://…/policy-qa-2026.12.03-1.json }
```

Every request's trace carries the release ID (Chapter 28), so "what changed?" is one query. Index rebuilds count as releases too: Chapter 28's missing Arogya Senior documents were fixed by a re-index, and a re-index can just as easily *break* things (a dropped folder, a changed chunker).

## 6. The CI eval gate

**Core idea:** no prompt, model, index or guardrail change merges without running the eval set and passing explicit thresholds, per segment.

**The measurement (real model calls, Qwen2.5-3B, 22 questions, Chapter 27's strict numbers grader):**

| Version | Change | Strict accuracy | Paired difference vs v5 (95% CI) | Gate |
|---|---|---|---|---|
| v5 (baseline) | "Answer from the context only, briefly, including any numbers." | 0.73 | n/a | n/a |
| v6 | "Friendly… short and conversational; summarise the policy position in plain words rather than quoting the clause." | **0.82** | +0.09 [+0.00, +0.23] | **Pass** |
| v7 | v5 + "If the context does not clearly answer the question for the exact product asked about, reply exactly: NOT_IN_DOCS" | 0.59 | −0.14 [−0.32, +0.05] | **Fail**: code-mixed 3/4 → 1/4, exact-ref 4/4 → 3/4, overall drop; 3 refusals |

(Gate rules: fail if the overall paired drop is more than 0.05, or any category with n ≥ 3 drops by more than 0.20.)

**What this shows:**
- **Intuition about prompts is unreliable.** We wrote v6 expecting it to lose numbers ("rather than quoting the clause"). It scored higher. v7 looked like a *safety improvement* (it's Chapter 28's refusal instruction) and caused over-refusals on code-mixed questions.
- **The gate caught the regression before users did.** Per-category rules matter: the code-mixed drop is the kind of change an overall average hides.
- **A gate is a policy, not a proof.** v7's confidence interval crosses zero (−0.32 to +0.05), and the exact-ref "regression" is one question out of four. With small n, a failing gate should mean "a human reviews the diff and the examples", not "reject forever". Grow the golden set where decisions are close (Chapter 27).
- **Passing the gate isn't shipping.** v6 next goes to shadow and canary, because 22 offline questions don't cover tone, length or production traffic.

**Make the gate practical:** a fast subset on every commit, the full set nightly and before release, several runs for non-deterministic configurations (Chapter 22's pass^k), judge-based criteria with calibrated judges (Chapter 27), guardrail rates (Chapter 29), red-team suites (Chapter 30), and cost and latency budgets (Chapter 31). All of these are checks on one release manifest.

## 7. Shadow, canary, A/B and rollback

```mermaid
flowchart LR
    PR["Change (manifest)"] --> G["CI eval gate"]
    G -- pass --> SH["Shadow: run on copied<br/>production traffic, not served"]
    SH --> C1["Canary 5% (time-limited)"]
    C1 --> C2["25% → 50%"]
    C2 --> FULL["100%"]
    C1 -- "metrics worse than control" --> RB["Roll back to previous manifest"]
    C2 -- "metrics worse" --> RB
    G -- fail --> FIX["Review diff, fix, or grow eval"]
```

- **Shadow:** send copies of real requests to the new version and log its outputs without serving them. Compare with the live version: disagreement rate, judge scores (Chapter 27), guardrail triggers, latency and cost. It's ideal for model upgrades and index rebuilds, because it's safe. It costs double inference on the shadowed share.
- **Canary:** "a partial and time-limited deployment of a change in a service and its evaluation," compared "against the other segment (the control)" ([SRE Workbook, Canarying Releases](https://sre.google/workbook/canarying-releases/)). For AI systems, compare quality signals (thumbs-down, refusal, escalation and guardrail rates, sampled judge scores) as well as errors and latency. Canary by user cohort (for example, one branch office) so the experience is consistent per user.
- **A/B test:** a planned experiment for business impact (handling time, adoption). It's slower and needs enough traffic. The SRE Workbook notes that "Canarying is effectively an A/B testing process."
- **Rollback:** one command, back to the previous manifest, *including* the index build. Keep the previous index available until the new one has served for a while.

## 8. SLOs, alerts, runbooks and incidents

**SLIs and SLOs.** "An SLI is a service level indicator—a carefully defined quantitative measure of some aspect of the level of service," and "An SLO is a service level objective: a target value or range of values for a service level that is measured by an SLI." "It's both unrealistic and undesirable to insist that SLOs will be met 100% of the time," so "it is better to allow an error budget" ([SRE book, SLOs](https://sre.google/sre-book/service-level-objectives/)).

**For an AI assistant, define at least:**
- **Availability:** the share of requests that receive a useful response (degraded modes count, by agreement) within the deadline.
- **Latency:** the share with time to first token under the target (Chapter 31).
- **Quality:** the share of sampled responses passing the calibrated judge or programmatic checks (Chapter 27), over a rolling window. This is the SLI most teams forget.
- **Safety:** guardrail misses found in sampled review (Chapter 29), with a near-zero objective for hard rules.

When the error budget is spent, slow down changes and spend the time on reliability. That's the deal that lets you move fast the rest of the time.

**Runbooks** (the ones referenced in Chapters 28–31). Each alert gets one page: what it means, how to confirm it, the first actions, who to call, and how to roll back. The minimum set:
- **Primary model errors or latency high:** check the provider status and the breaker state; confirm the fallback is serving; communicate degraded mode.
- **Quality SLI drop:** compare by release ID and segment; read 20 traces (Chapter 28); roll back if a release correlates.
- **Cache hit rate drop / tokens per request up** (Chapter 31): diff the prompt assembly; check for a new dynamic field.
- **Guardrail trigger spike** (Chapter 29): an attack, a release, or a traffic shift? Check examples; consider the red-team suite (Chapter 30).
- **Spend alert** (Chapter 31): the "bill tripled" flowchart.

**Incidents.** Name an incident lead. Communicate early to the customer's named contacts (status, impact, next update time). Mitigate first (rollback, fallback, degraded mode) and diagnose second. Afterwards, write a blameless postmortem: timeline, impact, causes, what went well, and actions with owners. Turn the incident into eval or red-team cases where relevant (Chapters 27 and 30).

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Failure handling | **Timeouts + jittered retries + fallback + breaker** | Retries only | Always in production | Never | Retry storms: 45% success, 2.3× load in our brownout |
| Retry location | **One layer (gateway or SDK)** | Every layer retries | Always | Never | Multiplied retries during overload |
| Fallback | **Tested fallback with known eval results; degraded mode labelled** | Untested "backup" | Always | Never | A fallback that fails or silently lowers quality |
| Change control | **Release manifest + CI eval gate + shadow/canary** | Edit the prompt in production | Always | Never | Unnoticed regressions (v7's over-refusals) |
| Gate result with small n | **Human review of the diff** | Automatic hard reject | Close calls, small categories | Large, clear regressions | Blocking good changes, or shipping bad ones on noise |
| SLOs | **Availability, latency, quality and safety SLIs** | Uptime only | AI features | Non-AI infrastructure | "Up" but answering badly, with no alert |

## Sahyadri Mutual: claim-settlement day

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

The last working day of the month is claim-settlement day: adjusters close as many claims as they can, and policy Q&A and triage traffic runs at three times normal. At 10:40, the primary model deployment's error rate climbs to 30% with long tail latencies. The provider's status page later confirms capacity problems in the region.

**What happens, because it was built and rehearsed:**
- **10:41:** the circuit breaker opens. Policy Q&A traffic moves to the fallback: the self-hosted open model on Sahyadri's own GPU capacity (Chapter 20), which keeps data inside the tenant, so no residency question arises (Chapter 08 found no second Indian region with the hosted model available). Its golden-set results are already in the system card (Chapter 29), and answers show a small "backup model" note.
- **10:43:** the fallback's utilisation alert fires at 80% (it was sized for the normal peak, not three times normal). The gateway starts routing English product questions to the smaller model, as validated in Chapter 31, with a "simplified answer" banner. Marathi questions stay on the larger self-hosted model, and wait longer.
- **10:44:** claims triage switches to **queued mode**. The durable workflow (Chapter 25) holds new claims, the dashboard shows "triage delayed, estimated 40 minutes", and urgent claims are routed to manual triage.
- **10:45:** you post the first update to Rajesh, Meera and Deepak's operations channel: impact, mitigations, next update at 11:15.
- **12:10:** the primary recovers. The breaker's half-open trials succeed, traffic returns, and the triage queue drains in 25 minutes.

**The postmortem (blameless), three actions:** pre-scale the self-hosted fallback for settlement days (a calendar-based rule); add settlement-day load to the capacity plan (Chapter 31); and run a game-day exercise of the fallback path each month. Rajesh's verdict in the steering committee: "Nobody had to stop working." The quality SLI shows a dip on the smaller-model share, within the agreed error budget.

## Build spec: A gateway with fallback, and a CI eval gate

- **Goal:** put a gateway in front of your models with tested failure handling, and block regressions with a CI eval gate tied to a release manifest.
- **Stack:** Python 3.12; FastAPI + httpx (gateway); two model endpoints (local llama.cpp/vLLM servers, Chapter 20, or two hosted deployments); your Chapter 27 `evalkit`; GitHub Actions (Chapter 08); your Chapter 28 tracing.
- **Requirements:**
  1. Gateway: per-attempt timeouts, a propagated deadline, retries with capped exponential backoff and full jitter, a retry budget, a fallback endpoint, and a circuit breaker; degraded responses marked.
  2. A fault-injection harness: overload (capacity limit plus 529s), brownout (hung requests), outage (5xx window); report success, p50/p95/p99, primary calls per request and the fallback share, per policy.
  3. A degraded mode for your assistant (for example, search-only results).
  4. A release manifest (prompt, model, index, guardrails, tools, eval versions) logged on every trace.
  5. A CI workflow: on any manifest change, run the eval set; fail on overall or per-category regressions beyond the thresholds; post a report with examples of lost cases.
  6. A canary switch: route a configurable cohort to a new manifest, with a comparison dashboard and a one-command rollback.
- **Acceptance criteria:**
  - [ ] A fault-injection table showing retries-only vs fallback vs breaker under at least two failure types
  - [ ] Degraded mode demonstrated with the primary down
  - [ ] The CI gate blocks a deliberately harmful prompt change and passes a benign one, with the report attached
  - [ ] Rollback to the previous manifest (including the index) in one command
  - [ ] Four SLIs defined (availability, latency, quality, safety), with alert rules and a runbook page each
- **Stretch:** shadow mode for a model upgrade, with disagreement and judge-score comparison; a monthly game-day script.

**Hand this to your coding agent:**
```text
Create gateway/ (Python 3.12, FastAPI, httpx). POST /v1/chat: deadline from header (default 10 s); primary attempt with
timeout min(5 s, remaining); up to 2 retries with capped exponential backoff + full jitter (base 0.2 s, cap 2 s); a
global retry budget (retries <= 10% of requests per minute); circuit breaker per upstream (open after 5 consecutive
failures, half-open trial after 5 s); fallback upstream with timeout 3 s; if all fail, return degraded=true with a
search-only payload from my retriever. Respect 429 retry-after; never retry 4xx. Add response fields served_by, degraded,
release_id, and OTel span attributes for each. faults/: a fake upstream with modes overload (capacity N, 529 beyond),
brownout (p% hang 30 s), outage (5xx window); bench.py prints success, p50/p95/p99, upstream calls per request and the
fallback share for policies naive|retry|fallback|breaker. release/manifest.yaml + .github/workflows/eval-gate.yml running
evalkit on manifest changes; fail on overall paired drop > 0.05 or any category (n >= 3) drop > 0.20; comment a report
with lost examples. A canary router by cohort, and `make rollback` restoring the previous manifest and index alias.
```

## Mental game

Reliability work pays off only on bad days, so it's tempting to defer it. Don't. The FDE who rehearsed the fallback, wrote the runbook and drilled the rollback is calm when the provider goes down on settlement day, and that calm is what customers remember. Hold the same discipline for your own changes: the gate, the canary and the manifest protect you from your own good intentions, as v7's "safety improvement" showed.

## Interview corner

1. **"How do you deploy a prompt change safely?"**
   *Testing:* release discipline.
   *Outline:* version it in a release manifest with model, index and guardrails; run the CI eval gate (overall and per segment, paired comparison, examples of lost cases); review close calls by hand; shadow on copied traffic; canary to a cohort with quality and safety metrics against a control; ramp; one-command rollback. Our example: a "safety" edit was blocked for over-refusals, and a "friendlier" edit passed and scored higher, which you only learn by measuring.

2. **"The model provider is down. What happens to your users?"**
   *Testing:* graceful degradation.
   *Outline:* timeouts, a breaker that trips quickly, a fallback deployment or region (within residency rules), a smaller validated model for some segments, a degraded mode (search-only, queued workflows), communication, recovery via half-open trials, and a postmortem.

3. **"Why can retries make an outage worse?"**
   *Testing:* systems thinking.
   *Outline:* they add load to a service failing under load (AWS: retries are "selfish"); multi-layer retries multiply; synchronised retries cause spikes. Fix with capped backoff and jitter, a retry budget, one retry layer, a circuit breaker and deadlines. Ours: retries alone took brownout success from 50% to 45% at 2.3× load.

4. **"What SLOs would you set for an AI assistant?"**
   *Testing:* AI-specific SLIs.
   *Outline:* availability (useful response within the deadline, degraded modes by agreement), latency (TTFT), quality (sampled judge pass rate), safety (hard-rule misses); error budgets; alerts on symptoms; a runbook per alert.

5. **"What do you version in an AI system?"**
   *Testing:* reproducibility.
   *Outline:* prompt, model or deployment, index build and document manifest, embedding model, guardrail configuration, tools and MCP versions, eval set and judge versions, as one release ID logged on every trace.

6. **"Shadow vs canary: when do you use each?"**
   *Testing:* rollout strategy.
   *Outline:* shadow when the risk of serving is high or you need a large comparison with no user impact (model upgrades, index rebuilds), at double inference cost; canary to measure real user signals on a small, time-limited cohort with a control; A/B for business impact.

## Checklist

- [ ] Every model call has a timeout and a propagated deadline; retries are jittered, capped, budgeted, and happen in one layer.
- [ ] A tested fallback and a circuit breaker exist; degraded responses are marked.
- [ ] Each feature has a defined degraded mode that users can still work with.
- [ ] Prompt, model, index, guardrails, tools and evals are versioned together in a release manifest.
- [ ] A CI eval gate with per-segment thresholds blocks regressions; close calls get human review.
- [ ] Changes go through shadow or canary with comparison metrics and one-command rollback.
- [ ] Availability, latency, quality and safety SLOs, alerts and runbooks exist; incidents end in blameless postmortems.

## Key takeaways

- **LLM dependencies fail by overload, rate limits, outages and slowdowns.** Slow can be worse than down (a 30 s p95 in our brownout).
- **Retries alone can hurt** (brownout success 50% → 45% at 2.3× load). Pair them with timeouts, jitter, budgets, fallbacks and a circuit breaker.
- **The fallback delivers availability, and the breaker delivers latency and relief** (p95 5.8 s → 1.0 s; primary calls 2.6 → 0.5 per request). Know the fallback's quality.
- **Design graceful degradation per feature:** search-only answers, queued workflows, honest banners.
- **Version everything together** in a release manifest, and log it on every trace.
- **Gate changes with evals per segment.** Our gate blocked a well-meant over-refusing prompt and passed a "friendlier" one that scored higher. Treat small-n failures as review triggers.
- **Ship through shadow and canary, define quality and safety SLOs, and keep runbooks.**

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Try question 2 aloud, for your own current project, before reading the outline.

## What's next

Chapter 33 covers data privacy, governance and compliance: the DPDP Act and Rules, consent and purpose limitation, data minimisation in prompts and logs, residency, retention, vendor terms, and the compliance officer's sign-off meeting. That's the deep version of the data questions raised throughout Part IV.

## Sources

- [AWS Builders' Library, "Timeouts, retries, and backoff with jitter"](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter): retries are "selfish"; overload amplification; capped exponential backoff; jitter; retry at a single point. Read this session (redirected from aws.amazon.com/builders-library).
- [Google SRE book, "Addressing Cascading Failures"](https://sre.google/sre-book/addressing-cascading-failures/): randomised exponential backoff, limits on retries, retry budgets, multi-level retry amplification, deadline propagation. Read this session (page partially read).
- [Google SRE book, "Service Level Objectives"](https://sre.google/sre-book/service-level-objectives/): SLI and SLO definitions; error budgets; not targeting 100%. Read this session.
- [Google SRE Workbook, "Canarying Releases"](https://sre.google/workbook/canarying-releases/): the canary definition; comparison against a control; canarying as A/B testing. Read this session.
- [Martin Fowler, "CircuitBreaker" (2014)](https://martinfowler.com/bliki/CircuitBreaker.html): tripping on failure thresholds; open and half-open behaviour. Read this session.
- Claude API skill reference, `shared/error-codes.md` (bundled with Claude Code): 429 `rate_limit_error` and 529 `overloaded_error` are retryable; `retry-after`; the spend-cap exception; SDK automatic retries (`max_retries=2`). Read locally this session.
- **Measurements (this session, Apple M4):** fault injection with two local FastAPI upstreams (lognormal latencies fitted to Chapter 31's measured means and p95s; capacity limits with 529s; 20% hangs of 30 s; a 10 s 503 window), Poisson arrivals at 20 requests per second for 20 s per run, and an httpx gateway client implementing the four policies. Simulated upstreams, not a real provider. The CI gate used real Qwen2.5-3B calls (4-bit, temperature 0) over 22 questions with Chapter 27's strict grader and a 5,000-resample paired bootstrap; prompts v5, v6 and v7 as quoted.
