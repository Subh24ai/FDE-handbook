# Chapter 37: Design Case Studies III: Platforms and Scale

> **In one minute:** After the first few AI use cases succeed, the questions change. It's no longer "can we build this assistant?" but "how do 30 teams use models safely without each rebuilding keys, limits, logging and evals?", "how do we run this for 2,000 concurrent calls?", and "how do we process two million archived pages before the quarter ends?". This chapter works through five platform- and scale-shaped designs with Chapter 34's framework: an **internal LLM gateway and platform**, an **evaluation platform**, a **voice agent at call-centre scale**, a **batch document-extraction pipeline for millions of pages**, and a **coding assistant for an enterprise codebase**. Two new measurements anchor the cases. A minimal Python gateway (key check, token bucket, trace ID, logging, forwarding) added **about 0.55 ms per request**, roughly **0.05% of a one-second model call**. The gateway's cost is in operating it, not latency. And text extraction from born-digital PDFs ran at **600–1,000 pages per second on one core**, while OCR on rendered pages ran at **0.6 pages per second**: a gap of about **1,000×**. At two million pages, that's the difference between **under an hour** and **about 926 core-hours**. Classifying pages before processing them is the biggest lever in the batch design.

**You will be able to:**
- Design an internal LLM gateway and platform: tenancy by team, keys, budgets, routing, policies and observability.
- Design an evaluation platform that teams actually use: datasets, graders, runs, gates and calibration.
- Design a voice agent for call-centre volume: concurrency, latency budgets, telephony and handoff.
- Design a batch extraction pipeline for millions of pages, with throughput and cost estimates you can defend.
- Design an enterprise coding assistant with the right context, permissions and review controls.

**Key terms:**
- **Platform team:** the team that provides shared AI capabilities (gateway, evals, observability) to product teams.
- **Paved road:** the supported, easy default way to build. Teams can deviate, but the default is safe.
- **Virtual key:** a gateway-issued key per team, app or user, mapped to allowed models, budgets and limits.
- **Chargeback / showback:** billing (or reporting) AI spend back to the teams that incur it.
- **Concurrent calls:** voice sessions active at the same time; the driver of voice capacity.
- **Barge-in:** a caller interrupting the bot while it speaks (Chapter 21).
- **Work queue / backpressure:** a durable queue feeding workers; slowing intake when workers fall behind.
- **Page triage:** classifying pages (born-digital text, scanned, handwritten, blank, duplicate) before choosing the processing path.
- **Repository context:** the code, docs and conventions a coding assistant can see (Chapter 10's context files).

## Mind map

```mermaid
mindmap
  root((Platforms and scale))
    LLM gateway platform
      Virtual keys per team
      Budgets and limits
      Routing and fallback
      Policies and logging
      Chargeback
    Eval platform
      Datasets and versions
      Graders and calibration
      Runs and comparisons
      CI gates
    Voice at scale
      Concurrent calls
      Latency budget
      Telephony
      Handoff to agents
    Batch extraction
      Page triage
      Queues and workers
      OCR vs text layer
      Batch APIs
      Exceptions
    Coding assistant
      Repo context
      Permissions and sandbox
      Review and tests
      Supply chain
```

## Why this matters for an FDE

Platform designs come up at the second and third stage of an account, when the customer's CIO asks how to scale what you've proved, or when your own company productises patterns (Chapter 43). They also come up in senior interviews, where "design an LLM platform for a 50,000-person company" tests whether you can think beyond one application: about many teams, shared limits, governance and cost.

Scale designs are where back-of-envelope maths (Chapter 34) earns its keep. A design for two million pages that doesn't distinguish born-digital pages from scans is off by three orders of magnitude, in time and in money. Those are the numbers this chapter teaches you to produce.

> **Common misconception:** "A gateway adds latency, so we'll call providers directly from each app." → In our measurement, a gateway hop added about 0.55 ms against model calls that take around a second (Chapters 31 and 34). The real costs of a gateway are operational (availability, capacity, ownership), and they're outweighed by what it centralises: keys, budgets, routing, fallback, redaction and logging (Chapters 28–32).

## Case 1: Internal LLM gateway and platform for a large enterprise

**The brief.** "Thirty teams want to use LLMs. Security wants one control point, finance wants spend by team, and teams want to move fast."

**Requirements:** many teams and apps; several providers and models (hosted regional deployments plus self-hosted models, Chapters 08 and 20); per-team budgets and rate limits; central redaction, logging and policy; fallback and routing; self-service onboarding; an internal SLA.

**Architecture:**

```mermaid
flowchart LR
    subgraph Teams
      A1["Claims app"]
      A2["HR assistant"]
      A3["Analytics bot"]
    end
    subgraph Platform["AI platform (customer tenant)"]
      GW["LLM gateway<br/>virtual keys, budgets, limits,<br/>routing, retries, fallback, breaker"]
      POL["Policy layer<br/>redaction, guardrails, model allow-list"]
      OBS["Telemetry + spend<br/>(per team, per key)"]
      EV["Eval platform (case 2)"]
      CAT["Model catalogue<br/>approved models + eval cards"]
    end
    subgraph Backends
      H1["Hosted model A (regional)"]
      H2["Hosted model B (regional)"]
      SH["Self-hosted models (Chapter 20)"]
    end
    A1 --> GW
    A2 --> GW
    A3 --> GW
    GW --> POL --> H1
    POL --> H2
    POL --> SH
    GW --> OBS
    CAT --> GW
```

**Key decisions:**
1. **Build or buy the gateway.** Products exist for both models. Azure API Management's "AI gateway" offers a token-limit policy (`llm-token-limit`), token metrics (`llm-emit-token-metric`), semantic caching, backend load balancing ("round-robin, weighted, priority-based, and session-aware") and a circuit breaker that honours `Retry-After` ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities)). LiteLLM describes itself as "a self-hosted server" giving "one OpenAI-compatible endpoint for 100+ LLM providers," with virtual keys, spend tracking, fallbacks and guardrails ([LiteLLM docs](https://docs.litellm.ai/docs/simple_proxy)). Choose by where it must run (inside the tenant), which providers it supports, the policies you need, and who will operate it.
2. **Virtual keys per team and app,** mapped to approved models, budgets (tokens or money per month), rate limits and data classification. Keys live in the vault (Chapter 08). No team gets raw provider keys.
3. **One retry layer and a propagated deadline** (Chapter 32): the gateway owns retries, fallback and breakers. App SDKs are configured not to retry.
4. **Central policies, with teams owning their use-case policies:** the platform enforces redaction (Chapter 28), the model allow-list and residency (Chapter 08), and baseline safety. Teams own their domain guardrails (Chapter 29) and evals.
5. **Showback first, then chargeback:** per-team token and cost dashboards from gateway telemetry (Chapter 31) build cost awareness before anyone is billed.
6. **A model catalogue with eval cards:** each approved model lists its per-language and per-task results on shared benchmarks and on the platform's eval suites, so teams choose with evidence (Chapter 12).
7. **The semantic-cache caveat:** gateway semantic caching is available, but Chapter 31 showed it can serve wrong answers in entity-dense domains. Off by default; teams enable it only with a measured wrong-hit rate.

**Gateway overhead (our measurement).** A minimal FastAPI gateway (API-key check, token bucket, a trace ID, a JSON log line, forwarding with httpx) in front of a stub upstream that responds instantly:

| Load | Direct p50 | Via gateway p50 | Added |
|---|---|---|---|
| 1 request at a time | 0.55 ms | 1.10 ms | **~0.55 ms** |

(At 50 concurrent requests, the client, gateway and upstream all ran in one Python process on the laptop, so latencies mostly measured machine contention; we don't draw conclusions from them. Production gateways run as separate, horizontally scaled services. Load-test yours with realistic concurrency, Chapter 20.)

**Failure modes:** the gateway as a single point of failure → run several instances across zones, with health checks, and treat it as tier-1 infrastructure. Noisy teams → per-key limits and budgets. Policy bypass (teams calling providers directly) → network egress rules allow provider endpoints only from the gateway. Stale model catalogue → a release process for adding and retiring models (Chapter 32).

**Interviewer follow-ups:** *"How do you prevent one team from exhausting the quota?"* Per-key token limits and budgets, priority tiers, and separate deployments for critical workloads. *"How do you roll out a new model?"* Add it to the catalogue with eval results, canary through the gateway for opted-in teams, and track per-team quality (Chapter 32).

## Case 2: Evaluation platform

**The brief.** "Every team builds its own eval scripts, and results can't be compared. Build a shared evaluation platform."

**What the platform provides** (the capabilities from Chapter 27, made shared and self-service):
- **Datasets:** versioned golden sets per use case, with segments, splits (dev and held-out), provenance and access control. Personal data is masked (Chapter 33).
- **Graders:** a library of programmatic checks (numbers, citations, schemas, refusals), and judge prompts with **calibration records** (agreement, kappa and confusion matrix against human labels, Chapter 27). Uncalibrated judges are visibly marked.
- **Runs:** "system version X × dataset version Y × grader version Z", stored with the release manifest (Chapter 32), repeated runs for non-deterministic systems, and paired comparisons with confidence intervals.
- **Gates:** CI integration with per-segment thresholds (Chapter 32), and human review for close calls.
- **Human review tooling:** labelling queues for experts, inter-annotator agreement, and the failure-to-eval loop from production traces (Chapter 28).

**Architecture (sketch):** a dataset store (versioned) → a run orchestrator (calls systems through the gateway, batch where possible, Chapter 31) → graders (code + judges via the gateway) → a results store keyed by manifest → dashboards and CI hooks → labelling queues fed by production sampling.

**Key decisions:**
1. **Portable formats** (JSONL datasets, graders as code) so teams aren't locked in, a lesson from OpenAI's Evals platform shutting down on 30 Nov 2026 (Chapter 27).
2. **Calibration as a first-class object:** every judge has a calibration score on the criterion it grades. The platform refuses to gate on a judge below the agreed kappa.
3. **Statistics built in:** confidence intervals, paired comparisons, and minimum-n warnings per segment (Chapter 27's 0.55–0.91 interval at n = 22).
4. **Cost controls:** eval runs can be expensive at scale. Use batch APIs (50% off, Chapter 31), caching of system outputs per manifest, and sampled judging.

**Failure modes:** teams gaming the gate (tuning on the test split) → enforce held-out splits, with access logged. Judge drift after a judge-model change → re-calibrate automatically on the stored human labels. Eval sets that go stale → refresh cadences and production sampling.

**Interviewer follow-up:** *"How do you make teams trust the platform's numbers?"* Calibrated judges with visible agreement scores, held-out data, confidence intervals, and reproducible runs tied to manifests.

## Case 3: Voice agent at call-centre scale

**The brief.** "Anita's call centre handles claim-status calls in Marathi, Hindi, Kannada, Konkani and English. Automate the routine ones, at peak volumes, with a smooth handoff."

**Sizing first (Chapter 34's maths).** Voice capacity is driven by **concurrent calls**, and Little's law gives it: concurrent calls = calls per second × average call duration. For example (fictional), 6,000 claim-status calls a day, 60% in the busiest four hours, averaging 3 minutes, gives about 0.25 calls/s at peak × 180 s ≈ **45 concurrent calls**. Each concurrent call needs streaming speech-to-text, a model turn and text-to-speech capacity in parallel. Size for peak plus headroom, and check provider concurrency limits ⚠ Verify.

**The latency budget per turn** (Chapter 21): a pause of more than a second or two feels broken. Chapter 21 measured Whisper "small" taking about 1.4 s to transcribe a 5.6 s English clip and about 3 s for Hindi on CPU, and the larger model running at about real-time on CPU. That's too slow for live conversation without streaming STT and GPU or provider-hosted speech services.

**Architecture:**

```mermaid
flowchart LR
    PSTN["Caller (phone)"] --> TEL["Telephony / SIP gateway"]
    TEL --> VAD["Streaming audio + VAD,<br/>barge-in (Chapter 21)"]
    VAD --> STT["Streaming STT<br/>(language ID, per-language models)"]
    STT --> NLU["Intent + slots<br/>(claim number, DOB for verification)"]
    NLU --> TOOLS["Read-only claim status<br/>(verified caller only)"]
    TOOLS --> RESP["Response text (templated where possible)"]
    RESP --> TTS["Streaming TTS"]
    TTS --> TEL
    NLU -- "complex / upset / unverified" --> AGT["Handoff to human agent<br/>with transcript summary"]
```

**Key decisions:**
1. **A cascaded pipeline (STT → model → TTS)** for control, language coverage and logging, rather than speech-to-speech, for a regulated insurer. Revisit as speech-to-speech models mature (Chapter 21).
2. **Templated responses for facts:** claim status, amounts and dates come from the claims system and are spoken through templates, not generated freely. This avoids hallucinated numbers, and it's faster.
3. **Verification before data:** the claim number plus a second factor (date of birth or OTP), with retries limited.
4. **Language handling:** language ID on the first utterance, per-language STT, Chapter 21's domain-term problem ("बीमा" heard as "भीमा") handled with domain vocabularies and evaluated per language (WER and intent accuracy).
5. **Handoff as a feature:** a warm transfer with a summary, measured by handoff precision and repeat-call rates (Chapter 35, case 2).
6. **Capacity and degradation:** provider limits, autoscaling for STT and TTS workers, and a fallback to the human queue or IVR menus when the AI path is degraded (Chapter 32).

**Evaluation:** per-language WER on real (consented, masked) call audio; end-to-end task success on scripted calls; latency per turn at p95; containment and repeat-call rates; CSAT.

**Interviewer follow-up:** *"How many servers do you need?"* Concurrent calls from Little's law at peak, times per-call STT/TTS/model resource use measured under load, plus headroom; or provider concurrency limits if hosted.

## Case 4: Batch document extraction for millions of pages

**The brief.** "Sahyadri has two million pages of archived claim files. Extract structured data for fraud analytics within a quarter."

**Our throughput measurements** (one core, Apple M4):

| Path | Throughput | Two million pages on one core |
|---|---|---|
| Born-digital PDF, pypdf text extraction | ~600 pages/s | **~0.9 hours** |
| Born-digital PDF, pdfium text extraction | ~1,000 pages/s | ~0.5 hours |
| Rendered page (200 dpi) + OCR (RapidOCR) | **~0.6 pages/s** (1.7 s/page) | **~926 hours** |

(300 generated bill pages with 45 lines each; OCR on 10 rendered pages. Real scans vary in quality and density. Measure on a sample of the customer's archive.)

**The design consequence: triage pages first.** Check for a text layer (Chapter 18) and route born-digital pages to text extraction, which is a thousand times cheaper, and only scans to OCR. If the archive were 70% born-digital and 30% scanned, the single-core total drops from 926 hours to about **278 core-hours**: roughly 4.4 hours on 64 cores.

**Architecture:**

```mermaid
flowchart LR
    SRC["Archive (blob storage)"] --> INV["Inventory + dedupe<br/>(hashes)"]
    INV --> TRI["Page triage: text layer? scan?<br/>blank? language? document type?"]
    TRI --> Q1["Queue: digital"] --> W1["Text extraction workers"]
    TRI --> Q2["Queue: scanned"] --> W2["OCR workers (autoscaled)"]
    W1 --> EXT["Field extraction<br/>(rules + LLM via Batch API)"]
    W2 --> EXT
    EXT --> VAL["Validation + confidence"]
    VAL --> OUT["Structured store"]
    VAL -- "low confidence / errors" --> EXQ["Exception queue<br/>(sampled human review)"]
```

**Key decisions:**
1. **Inventory and dedupe first:** archives contain duplicates and blank pages. Hash and skip them.
2. **Durable queues with idempotent workers:** each page or document is a job with a deterministic ID. Workers can crash and retry without duplicating outputs (Chapter 25). Track progress per batch.
3. **Rules where possible, LLMs where needed:** many fields (dates, amounts, policy numbers) come from layout rules and regexes. LLM extraction handles the variable parts, through **batch APIs** at 50% off (Chapter 31).
4. **A cost estimate before starting** (Chapter 31's prices, as of Nov 2026): at about 700 input and 200 output tokens per page, LLM extraction of two million pages costs about **$170 with Haiku 5.5 batch**, or **$3,400 with Sonnet 5.5 batch** ($6,800 at standard prices). Then decide by measured extraction accuracy per model on a labelled sample (Chapter 27), not by price alone.
5. **Validation and exceptions:** schema plus business-rule validation (Chapter 14), confidence routing, and a sampled human review of both exceptions *and* accepted records, to estimate the error rate in what was accepted.
6. **Privacy:** archived claims are sensitive. Process in-region (Chapter 08), keep extracted outputs under the same retention rules, and register lineage (Chapter 33).

**Failure modes:** an OCR bottleneck → page triage, autoscaled OCR workers, and GPU or cloud OCR for the scanned share. Poison pages (corrupt files) → timeouts, a dead-letter queue, and skip-and-log. Silent extraction errors → sampled audits of accepted records, not just exceptions (Chapter 36's silent-error lesson). Provider rate limits → batch APIs and backpressure.

**Interviewer follow-up:** *"How long will it take, and what will it cost?"* Page count × (digital share ÷ text rate + scanned share ÷ OCR rate) ÷ workers, plus LLM tokens × batch prices. Measure the rates on a sample, and state the triage assumption.

## Case 5: Coding assistant for an enterprise codebase

**The brief.** "Deploy a coding assistant for our 400 engineers working on a large, regulated monorepo, including Deepak's legacy Java claims portal."

**Key decisions** (building on Chapters 10 and 26):
1. **Context, not magic:** repository context files (CLAUDE.md, AGENTS.md and their equivalents, Chapter 10) describing the architecture, conventions and commands; code search over the monorepo; and up-to-date internal docs. Coding assistants are only as good as the context they get.
2. **Enforcement, not instructions:** permissions, sandboxes and hooks restrict what agents can run (Chapter 10's distinction). No production credentials in developer environments. Network egress is allow-listed.
3. **Review and tests remain mandatory:** AI-written changes go through the same review, tests and CI as human code. For legacy systems without tests, the first agent task is characterisation tests (Chapter 10's migration guidance).
4. **Supply-chain guardrails:** dependency allow-lists or a vetted registry proxy, to stop hallucinated package names (Chapter 10's "slopsquatting"); lockfiles with hashes (Chapter 30).
5. **Prompt injection through repository content:** issues, comments and third-party code can carry instructions (Chapters 10 and 30). Treat repository text as untrusted when agents act autonomously, and keep autonomous agents in sandboxes without secrets.
6. **Data and residency:** code is confidential. Use enterprise agreements with appropriate data terms (Chapter 33), route through the gateway (case 1), and check where processing happens (Chapter 08).
7. **Measure honestly:** cycle time, review findings, defect rates and developer satisfaction, rather than "lines generated". Chapter 10 discusses why productivity evidence is mixed and context-dependent.

**Architecture (sketch):** IDE and CLI assistants → the enterprise gateway (keys, limits, logging, model allow-list) → models; a context service (repo index, docs, context files); sandboxes for autonomous tasks (no secrets, allow-listed egress); CI with tests, security scans and required human review.

**Interviewer follow-up:** *"How do you stop an agent from leaking secrets or pushing bad code?"* No secrets in sandboxes; egress allow-lists; branch protection with required human review; tests and scans in CI; audit logs through the gateway.

## Cross-case comparison

| | LLM gateway | Eval platform | Voice at scale | Batch extraction | Coding assistant |
|---|---|---|---|---|---|
| Scale driver | Teams × requests | Runs × dataset size | **Concurrent calls** | **Pages × path cost** | Engineers × sessions |
| Key estimate | Tokens/min per team vs quotas | Judge calls × cost | Little's law at peak | Triage mix × rates | Seats × usage |
| Main risk | Single point of failure; bypass | Untrusted numbers | Latency, languages | OCR bottleneck, silent errors | Injection, secrets, bad code |
| Key control | HA gateway, egress rules, budgets | Calibration, held-out data, CIs | Streaming, templates, handoff | Page triage, queues, audits | Sandboxes, review, supply chain |

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Model access | **Central gateway with virtual keys** | Direct provider keys per app | More than a couple of teams | A single small app | No spend control; scattered keys; no central policy |
| Gateway latency worry | **Accept (~0.5 ms measured)** | Bypass the gateway | Almost always | Ultra-low-latency, non-LLM paths | Losing controls to save a negligible delay |
| Eval judges | **Calibrated, with visible kappa** | Any judge | Shared platforms | Private exploration | Teams gating on unreliable judges |
| Voice facts | **Templated from systems of record** | Generated speech | Amounts, dates, statuses | Small talk and clarifications | Spoken hallucinated numbers |
| Batch processing | **Triage pages, then route** | OCR everything | Mixed archives | All pages scanned | ~1,000× more compute on digital pages |
| Coding agents | **Sandboxes + review + supply-chain rules** | Trust the assistant | Enterprise code | Personal experiments | Leaked secrets; malicious packages; bad merges |

## Sahyadri Mutual: the archive project and the platform

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Eight months after go-live, two requests arrive in the same week.

**Rajesh's fraud team** wants two million pages of archived claim files extracted for pattern analysis. Before quoting, you sample 2,000 pages: 62% born-digital, 35% scanned and 3% blank or duplicate. Using measured rates on Sahyadri's own sample, the estimate is about 330 core-hours of OCR for the scanned share and under an hour for the digital share, with LLM extraction via the batch API priced in a range across two models. The extraction accuracy per model on 300 labelled pages decides the choice. The plan includes a sampled audit of accepted records, because Chapter 36's silent-error lesson applies here too.

**Meera** wants every new AI project to go through "the Sahyadri AI platform": the gateway (with Vikram's egress rules, so nothing bypasses it), the eval platform (Farah asks that guardrail results live there too), and showback dashboards by department. Deepak's team asks for the coding assistant for the legacy portal migration, which you scope as characterisation tests first, inside sandboxes with no production credentials.

## Build spec: Size and prototype one platform-scale design

- **Goal:** produce a defensible sizing and a working prototype for one of the five cases.
- **Options:**
  - **Gateway:** virtual keys, token budgets, retries and fallback (reuse Chapter 32), per-key spend metrics, egress-only-from-gateway notes; measure added latency under concurrency on separate processes or machines.
  - **Batch pipeline:** page triage, two queues, idempotent workers, a dead-letter queue; measure throughput per path on a sample; produce the time and cost estimate for 1 million pages.
  - **Voice:** a Little's law sizing sheet; a streaming STT → template → TTS loop; latency per turn at p95.
- **Acceptance criteria:**
  - [ ] An estimate with stated assumptions and at least two measured rates
  - [ ] A prototype demonstrating the case's key control (budgets, page triage, or templated facts with handoff)
  - [ ] Failure handling demonstrated (fallback, dead-letter, or handoff)
  - [ ] A one-page design (Chapter 34 template) with a Mermaid diagram

**Hand this to your coding agent:**
```text
Create batchx/ (Python 3.12). inventory.py: hash files/pages, mark duplicates and blanks. triage.py: per page, detect a
text layer (pypdf/pdfium text length), else mark scanned; record language guess. queues: two SQLite-backed durable queues
(digital, scanned) with job IDs = page hash; workers.py: text extraction (pdfium) or render+OCR (RapidOCR), idempotent
writes, retries with a dead-letter table after 3 failures. extract.py: rules for dates/amounts/policy numbers + LLM
extraction via a batch-request file for remaining fields. estimate.py: read measured pages/s per path and token counts,
print time on W workers and cost per model from prices.yaml. audit.py: sample N accepted records for human review.
Report throughput per path and the estimate for 1M pages.
```

## Mental game

Platform work shifts your role from builder to enabler. Success is measured by how many other teams ship safely, not by what you build yourself. That needs a different patience: writing docs, setting defaults, saying no to bypasses, and making the paved road genuinely easier than going around it. Scale work needs a different honesty: estimates with ranges, measured rates and stated assumptions, rather than optimistic round numbers that collapse at 30% through the archive.

## Interview corner

1. **"Design an LLM platform for a 50,000-person enterprise."**
   *Outline:* a gateway with virtual keys per team, budgets, limits, routing, fallback and breakers; central redaction, logging and model allow-lists; egress rules preventing bypass; a model catalogue with eval cards; a shared eval platform; showback then chargeback; HA deployment; self-service onboarding with paved-road templates.

2. **"Design an evaluation platform."**
   *Outline:* versioned datasets with splits and access control; graders as code; judges with calibration records; runs tied to release manifests; paired comparisons with CIs; CI gates per segment; labelling queues fed from production; batch and caching for cost; portable formats.

3. **"Design a voice bot for a call centre at peak load."**
   *Outline:* size concurrency with Little's law; a cascaded streaming pipeline with VAD and barge-in; per-language STT with domain vocabularies; templated facts from systems of record; verification; warm handoff; a p95 latency budget per turn; degradation to human queues or IVR.

4. **"Process 10 million pages of documents. How long and how much?"**
   *Outline:* inventory and dedupe; triage by text layer (digital ~600–1,000 pages/s/core vs OCR ~0.6 pages/s/core in our measurement); queues and idempotent workers; rules first, then LLM via batch APIs; cost = pages × tokens × batch prices; sampled audits; measure the rates on the customer's sample.

5. **"Should every app call model providers directly?"**
   *Outline:* no, for multiple teams: a gateway centralises keys, budgets, policies, routing, fallback and logging; its latency overhead was about 0.55 ms in our test; the real costs are availability and ownership, which you handle with HA and a platform team.

6. **"Roll out a coding assistant to 400 engineers safely."**
   *Outline:* context files and code search; sandboxes without secrets; egress allow-lists; supply-chain controls; mandatory review, tests and scans; gateway routing and audit; honest measurement (cycle time, defects), not lines of code.

## Checklist

- [ ] I can size a platform design with Little's law, token budgets or page-path rates, stating assumptions.
- [ ] My gateway designs include virtual keys, budgets, a single retry layer, fallback, policies and egress controls.
- [ ] My eval platform designs make calibration and statistics visible.
- [ ] My voice designs budget latency per turn, template facts, and hand off well.
- [ ] My batch designs triage pages, use durable idempotent workers, batch APIs and sampled audits.
- [ ] My coding-assistant designs enforce sandboxes, review and supply-chain controls.

## Key takeaways

- **Platforms make many teams safe and fast:** gateways, eval platforms and paved roads.
- **A gateway hop cost ~0.55 ms in our test.** Its real costs are availability and ownership, not latency.
- **Eval platforms earn trust** through calibrated judges, held-out data and confidence intervals.
- **Voice capacity is concurrent calls** (Little's law). Facts should be templated, and handoff designed in.
- **Batch extraction lives or dies on page triage:** ~600–1,000 pages/s for text layers vs ~0.6 pages/s for OCR, a ~1,000× gap.
- **Coding assistants need context, enforcement, review and supply-chain controls.**

## Answers to "Pause and think"

This chapter's checks are the follow-ups in each case and the Interview corner. Re-estimate case 4 aloud for a 90% scanned archive before reading question 4's outline.

## What's next

Part VI begins with Chapter 38, discovery and problem framing: how an FDE finds the right problem inside a customer before any design starts. That's where Sahyadri's three use cases were actually discovered.

## Sources

- [Microsoft Learn, "AI gateway capabilities in Azure API Management"](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities): token-limit and token-metric policies, semantic caching, load balancing, circuit breaker with `Retry-After`. Read this session (updated May 2026).
- [LiteLLM AI Gateway docs](https://docs.litellm.ai/docs/simple_proxy): a self-hosted OpenAI-compatible gateway for 100+ providers; virtual keys, spend tracking, fallbacks, guardrails, logging. Read this session (partly via summary).
- [Kubernetes, Autoscaling workloads](https://kubernetes.io/docs/concepts/workloads/autoscaling/): HPA, VPA and event-driven autoscaling (KEDA) for queue-based workers. Read this session (via summary).
- Earlier chapters' measurements and sources cited: Chapter 10 (coding-agent practices and risks), Chapter 18 (text layers vs scans), Chapter 20 (batching throughput), Chapter 21 (STT latency and Hindi domain-term errors), Chapter 27 (judge calibration; OpenAI Evals shutdown), Chapter 31 (prices as of Nov 2026, batch discounts, semantic cache risk), Chapter 32 (retries, fallback, breakers).
- **Measurements (this session, Apple M4):** (a) gateway overhead: FastAPI gateway (key check, token bucket, trace ID, JSON log, httpx forwarding) and a stub upstream in one process; 2,000 requests at concurrency 1 (p50 1.10 ms vs 0.55 ms direct); concurrency-50 results discarded as single-process contention. (b) Page throughput: 300 generated born-digital pages (reportlab), pypdf 7.2 (~600 pages/s) and pypdfium2 (~1,000 pages/s) text extraction; RapidOCR on 10 pages rendered at 200 dpi (~1.7 s/page). Cost estimates computed from Chapter 31's listed prices with stated token assumptions.
