# Chapter 06: APIs and Backend Services

> **In one minute:** Customers rarely use your AI directly. They reach it through an API that their portal, CRM, mobile app or batch job calls. That API is a contract, and in an FDE engagement it's often the most important thing you leave behind. This chapter covers how to design that contract for AI workloads, which are slow, variable and expensive. You'll choose between synchronous calls, token streaming and asynchronous jobs. You'll make retries safe with idempotency keys, deliver results by polling or webhooks, authenticate and authorise callers, protect your LLM budget with rate limits, and return errors that machines can act on. You'll also map the OWASP API Security Top 10 onto AI services. Every pattern shown was run on FastAPI 0.165.0.

**You will be able to:**
- Choose sync, streaming or async-job interaction for an AI endpoint from its latency profile.
- Stream tokens to a client with Server-Sent Events, and know when WebSockets are better.
- Design a long-running job API (202 Accepted, a job resource, polling or webhooks) with safe retries.
- Make non-idempotent operations retry-safe with idempotency keys.
- Secure an AI API against the OWASP API Top 10, including cost-exhaustion attacks.

**Key terms:**
- **API contract:** the agreed shape of requests, responses, errors and behaviours that clients rely on.
- **Server-Sent Events (SSE):** a one-way, server-to-client stream of text events over HTTP, using the `text/event-stream` format.
- **202 Accepted / job resource:** a pattern where the server accepts work, returns a job ID immediately, and exposes the job's status at its own URL.
- **Webhook:** an HTTP callback your service makes to the client's URL when something happens (for example, a job finished).
- **Idempotency key:** a unique value the client sends so the server can recognise retries of the same request.
- **At-least-once delivery:** a queue guarantee that a message is delivered one or more times, never zero, so consumers must tolerate duplicates.
- **Problem details:** the standard JSON error format for HTTP APIs, `application/problem+json` (RFC 9457).
- **BOLA:** Broken Object Level Authorization, where a user can access another user's object by changing an ID. It's #1 in the OWASP API Top 10 (2023).
- **Rate limit / quota:** a cap on how many requests (or tokens) a caller may use in a time window.

## Mind map

```mermaid
mindmap
  root((AI APIs))
    Contract
      Resources and versions
      OpenAPI schema
      Problem details errors
    Interaction style
      Sync
      Streaming SSE
      WebSockets
      Async jobs 202
    Long work
      Queues and workers
      Job state machine
      Dead-letter queue
    Safety of retries
      Idempotency keys
      At-least-once delivery
      Idempotent workers
    Delivery
      Polling
      Webhooks with signatures
    Security
      Authentication
      Object-level authorization
      OWASP API Top 10
    Protection
      Rate limits and quotas
      429 and Retry-After
      Size and time limits
    Operations
      Health and readiness
      Request IDs
      Timeouts
```

## Why this matters for an FDE

Three facts make AI APIs different from the CRUD APIs most engineers learn on:

1. **Latency is long and unpredictable.** A database lookup takes milliseconds. An LLM call takes seconds, an agent workflow can take minutes, and a batch of claim documents can take hours. HTTP clients, load balancers and the customer's corporate proxy all have timeouts that your workload will hit.
2. **Every request costs money.** An endpoint that anyone can call in a loop is a way to drain the customer's LLM budget. OWASP lists "Unrestricted Resource Consumption" as API4 in its 2023 API Security Top 10 ([OWASP](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)). For AI services, that risk is a bill.
3. **Retries are everywhere.** Legacy systems, mobile apps and queue consumers all retry on failure. If "submit claim" isn't safe to retry, a flaky network produces duplicate claims.

The API is also usually the **integration seam** between your work and the customer's world. Their engineers will build against it for years. A clear, stable, well-documented contract is one of the most durable things an FDE leaves behind.

> **Common misconception:** "We'll just make a POST endpoint and return the answer." → That works in a demo on fast Wi-Fi. In production, the same endpoint times out behind a corporate proxy, duplicates work when the client retries, and can be called in a loop until the budget is gone. Choosing an interaction style deliberately (§2) avoids all three.

## 1. The API as a contract

**Core idea:** design the API around the customer's resources and workflows, version it, describe it with a machine-readable schema, and make errors as well-structured as successes.

**Intuition.** An API is like a restaurant menu: clients choose from it, rely on it, and get upset when dishes vanish without notice. Write it for the diner, not the kitchen.

**Precision.**
- **Resources, not functions.** Prefer `POST /v1/claim-intakes` (creates an intake, returns an ID) and `GET /v1/claim-intakes/{id}` over `POST /processClaimNow`. Resources give you natural places for status, history and authorization.
- **Version from day one.** Put `/v1/` in the path (or use a header). AI responses evolve: new fields, new citation formats. Adding fields is fine within a version; removing or renaming them needs a new version.
- **Schema-first.** FastAPI generates an OpenAPI description from your pydantic models. Hand the customer that schema and a short guide; it's how their engineers will build their client.
- **Typed requests and responses.** Chapter 05's rule applies: parse at the boundary. Reject malformed requests with a clear 422 before any LLM is called.
- **Machine-readable errors.** RFC 9457, "Problem Details for HTTP APIs," defines a standard error body so you don't have to invent one. Its media type is `application/problem+json`, with standard members `type`, `title`, `status`, `detail` and `instance`. Extensions are allowed, and "clients consuming problem details MUST ignore any such extensions that they don't recognize" ([RFC 9457](https://www.rfc-editor.org/rfc/rfc9457)).

A problem-details response from our test service, returned for a bad API key:

```json
{"type": "about:blank", "title": "invalid API key", "status": 401, "instance": "/v1/answers:stream"}
```

For AI-specific failures, add extension members the client can act on, for example `"retryable": false` or `"reason": "content_policy"`, and keep internal details (stack traces, prompts, provider error text) out of the response.

**So what.** Write the OpenAPI schema and three example requests *before* building the endpoint, and review them with the customer's integration engineer. Changing a contract on paper costs minutes; changing it after their portal is built costs weeks.

## 2. Choose the interaction style from the latency

**Core idea:** match the interaction style to how long the work takes and whether partial results are useful.

**Intuition.** You order coffee at the counter and wait (sync). You watch a match live as it happens (streaming). You drop off clothes for dry cleaning and get a ticket (async job). Each fits a different kind of wait.

```mermaid
flowchart TD
  A["How long does the work take?"] --> B{"Under a few seconds<br/>and one result?"}
  B -- Yes --> S["Synchronous<br/>request - response"]
  B -- No --> C{"Is partial output useful<br/>to a waiting human?"}
  C -- Yes --> D{"Need two-way<br/>real-time messages?"}
  D -- No --> SSE["Stream with SSE"]
  D -- Yes --> WS["WebSocket"]
  C -- No --> J["Async job<br/>202 + job resource"]
  J --> P{"Can the client<br/>receive callbacks?"}
  P -- Yes --> WH["Webhook on completion<br/>plus polling as fallback"]
  P -- No --> PO["Polling with<br/>Retry-After hints"]
```

| Style | Typical AI use | Strengths | Watch out for |
|---|---|---|---|
| **Sync** | Classification, short extraction, embeddings | Simplest for clients | Timeouts as prompts or models grow; no progress feedback |
| **SSE streaming** | Chat answers, drafting, explanations | Users see output immediately; plain HTTP | One-way only; proxies may buffer; harder to retry mid-stream |
| **WebSocket** | Voice agents, collaborative or interactive sessions | Two-way, low latency | Stateful connections; harder to load-balance, authenticate and scale |
| **Async job** | Document batches, agent workflows, reports | Survives long work, retries and restarts | More moving parts: queue, workers, job store, delivery |

**So what.** Put the expected p95 latency of each endpoint in your design doc. If it's above the shortest timeout anywhere in the path (client, gateway, proxy), it can't be sync, however fast it was in the demo.

## 3. Streaming with Server-Sent Events

**Core idea:** for answers a human is waiting to read, stream tokens as they're generated, so the time to the first visible word is short even when the full answer takes a while.

**Precision.** SSE is plain HTTP with a special format. Per MDN, the server "needs to respond using the MIME type `text/event-stream`." Each event has fields such as `event`, `data`, `id` and `retry` (the client's reconnection time in milliseconds). It's "a one-way connection, so you can't send events from a client to a server," and "by default, if the connection between the client and server closes, the connection is restarted" ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)).

FastAPI has built-in SSE support (added in 0.135.0): "use `yield` in your *path operation function* and set `response_class=EventSourceResponse`." When you need fields like `event` or `id`, "you can yield `ServerSentEvent` objects instead of plain data" ([FastAPI docs](https://fastapi.tiangolo.com/tutorial/server-sent-events/)). The pattern we ran:

```python
from fastapi.sse import EventSourceResponse, ServerSentEvent

@app.post("/v1/answers:stream", response_class=EventSourceResponse)
async def stream_answer(q: Question, client: Annotated[str, Depends(caller)]):
    async for token in llm.stream(q.text):
        yield ServerSentEvent(data={"delta": token}, event="delta")
    yield ServerSentEvent(data={"citations": citations}, event="done")
```

On the wire, the client received `Content-Type: text/event-stream` and events like:

```text
event: delta
data: {"delta": "Room "}

event: done
data: {"citations": ["Policy wording v3, clause 4.2"]}
```

**Design rules for AI streams:**
- **Send structured events, not raw text.** Separate `delta`, `done` (with citations, usage and a request ID) and `error` events, so clients don't have to parse prose.
- **Stop the LLM when the client leaves.** If the user closes the tab, keep generating and you keep paying. Make sure disconnects cancel the upstream call. FastAPI's custom-response docs note that its streaming style "handles cancellation for you" ([FastAPI](https://fastapi.tiangolo.com/advanced/custom-response/)). Test it anyway.
- **Keep the connection alive.** FastAPI's SSE implementation sends a keep-alive ping comment every 15 seconds when there hasn't been a message, which helps with idle-timeout proxies.
- **Check the path for buffering.** Some reverse proxies and corporate gateways buffer responses, so the stream arrives all at once at the end. Test streaming through the *customer's* actual network path, not just from your laptop ⚠ Verify each proxy's behaviour.
- **Validate after streaming.** A streamed answer can't be schema-validated until it's complete. For structured outputs (Chapter 14), validate the final result in the `done` step, and tell the client if it failed.

**SSE or WebSockets?** For "a user asks, the model answers", SSE is simpler: it's ordinary HTTP, works with standard auth headers, and reconnects automatically. Choose WebSockets when you need *two-way* real-time traffic, such as voice (Chapter 21), where audio flows both ways and the user can interrupt.

> **Pause and think (1):** A user closes the browser tab 2 seconds into a 20-second streamed answer. List what should happen on the server, in order.

## 4. Long-running work: jobs, queues and workers

**Core idea:** for work that outlives a request, accept it quickly, put it on a durable queue, process it with workers, and expose its progress as a resource.

**Intuition.** A hospital's admissions desk doesn't perform surgery. It registers you, gives you a number, and sends your file to the right ward. The desk stays fast because the slow work happens elsewhere.

```mermaid
sequenceDiagram
  participant C as Client (legacy portal)
  participant A as API
  participant Q as Queue
  participant W as Worker
  participant S as Job store
  C->>A: POST /v1/claim-intakes (Idempotency-Key)
  A->>S: create job (queued)
  A->>Q: enqueue job_id
  A-->>C: 202 Accepted {job_id, status_url}
  W->>Q: take job_id
  W->>S: status = running
  W->>W: extract, validate, triage (LLM calls)
  W->>S: status = succeeded + result
  alt client has a webhook
    W->>C: POST callback (signed)
  else polling
    C->>A: GET /v1/jobs/{id}
    A-->>C: {status, result}
  end
```

**Precision.**
- **In-process background tasks are for small things.** FastAPI's docs say background tasks run "*after* returning a response." For heavy computation that doesn't need to share memory with the API process, "you might benefit from using other bigger tools like Celery" ([FastAPI](https://fastapi.tiangolo.com/tutorial/background-tasks/)). If the API process restarts, in-process tasks are lost, which is unacceptable for a claim.
- **Use a durable queue** that the customer's platform supports: a managed cloud queue, Redis-based queues (RQ, arq), or Celery with a broker. Fit their stack (Chapter 08).
- **Model the job explicitly** as a state machine: `queued → running → succeeded | failed | cancelled`, with timestamps, attempt count, error details (in problem-details shape) and the result or a link to it.
- **Expect duplicates.** Most queues guarantee **at-least-once** delivery, so a worker may receive the same job twice (for example after a crash mid-processing). Workers must be idempotent: check the job's state before acting, and make side effects (writing results, notifying systems) safe to repeat.
- **Retries and dead letters.** Retry transient failures with backoff (Chapter 05). After N attempts, move the job to a **dead-letter queue** and mark it `failed`, with a reason a human can act on. Nothing should vanish silently.
- **Progress.** For long jobs, expose progress (`{"documents_done": 7, "documents_total": 12}`) so users and operators can see that it's moving.

**So what.** The job store is also your audit trail: who submitted what, when, what happened, and why. In regulated engagements that's not optional (Chapters 25 and 33). Design it as a first-class table, not a log line.

## 5. Making retries safe: idempotency keys

**Core idea:** let clients retry any request without fear of duplicate effects, by having them send a unique key that the server uses to recognise repeats.

**Intuition.** You pay a bill online, the page freezes, and you click "Pay" again. Have you paid twice? With an idempotency key, the bank recognises the second click as the same payment and shows you the original receipt.

**Precision.** The IETF draft "The Idempotency-Key HTTP Header Field" (draft-ietf-httpapi-idempotency-key-header-09, 21 Nov 2026; still an Internet-Draft, not an RFC, as of Nov 2026) explains that the header "can be used to make non-idempotent HTTP methods such as POST or PATCH fault-tolerant," with the key being "a unique value generated by the client which the resource uses to recognize subsequent retries of the same request" ([IETF Datatracker](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)). Stripe's widely copied implementation saves "the status code and body of the first request made with a given idempotency key," returns that saved response to retries, and lets keys be removed after "they're at least 24 hours old" (its v1 API; [Stripe docs](https://docs.stripe.com/api/idempotent_requests)).

The server-side logic:

```mermaid
flowchart TD
  R["POST with Idempotency-Key K"] --> L{"K seen for this client?"}
  L -- No --> N["Atomically record K + request hash,<br/>create job, store response"]
  N --> A["Return 202 + job"]
  L -- Yes --> H{"Same request hash?"}
  H -- Yes --> O["Return the ORIGINAL response"]
  H -- No --> E["Return 422:<br/>key reused with a different body"]
```

Our test confirmed the behaviour: two identical POSTs with the same key returned **the same job ID**, and reusing the key with a different body returned **422**.

**The production detail that our demo got wrong.** The test service checked for the key and then stored it in two separate steps. Two retries arriving at the same moment could both pass the check and create two jobs. In production, make the "record the key" step **atomic**: use a database unique constraint on `(client_id, idempotency_key)` and insert first, or use an atomic set-if-absent operation in Redis. The losing request then reads and returns the winner's response. It's a small detail that separates a demo from a system.

**Rules:**
- Scope keys **per client** (one client's key must never collide with another's).
- Store a **hash of the request body** to detect misuse.
- **Expire** keys after a documented window (for example 24 hours, as Stripe does), and tell clients what it is.
- Require keys on **every POST that creates something or triggers side effects**. GET, PUT and DELETE are defined as idempotent by HTTP semantics, but they still need careful implementation.

**So what.** Idempotency is one of the first things to ask about when you integrate with a legacy system: "What does your client do on a timeout?" The answer is almost always "it retries," and often "it retries forever."

## 6. Delivering results: polling and webhooks

**Core idea:** offer polling as the always-works baseline, add webhooks for clients that can receive them, and make both robust.

**Polling.** The client calls `GET /v1/jobs/{id}` until the job finishes. It's simple and works through any firewall. To keep it efficient, return a `Retry-After` hint telling the client how long to wait before the next poll. RFC 9110 defines Retry-After as either an HTTP date or a number of seconds ⚠ Verify against the RFC text; the exact section wasn't fully captured this session.

**Webhooks.** When the job finishes, your service POSTs the result (or a notification) to a URL the client registered. That's efficient, but it brings its own engineering:
- **Sign every webhook** (for example an HMAC over the body and a timestamp, using a shared secret), so receivers can verify it came from you and reject replays.
- **Retry deliveries** with backoff when the receiver fails, and record each attempt.
- **Make receivers idempotent.** Your retries mean receivers may get the same event twice. Include an event ID.
- **Keep polling available** as the fallback for when webhooks are blocked by the customer's network or temporarily failing.
- **Never put sensitive data in the webhook unless required.** A thin "job X finished" notification, followed by an authenticated fetch, keeps sensitive data behind your access controls.

**So what.** In enterprise environments inbound webhooks are often blocked by firewalls, at least at first. Design polling first; treat webhooks as an optimisation you add after the customer's network team approves them.

## 7. Authentication and authorization

**Core idea:** authentication answers "who is calling?" and authorization answers "may they do *this* to *this* object?" Most real API breaches happen in the second question.

**Precision.**
- **Service-to-service callers** (a portal backend, a batch job): API keys or client credentials, stored hashed, rotated, scoped to specific operations, sent in a header. In FastAPI, a dependency resolves the key to a caller identity on every request. FastAPI's docs describe dependency injection as a way for path operations "to declare things that it requires to work," including enforcing security and authentication ([FastAPI](https://fastapi.tiangolo.com/tutorial/dependencies/)).
- **End users** (agents, adjusters): the customer's identity provider via OAuth2/OpenID Connect, so your API receives a token (often a JWT) that it validates on every request: signature, issuer, audience and expiry. FastAPI's security docs describe OAuth2 as "a specification that defines several ways to handle authentication and authorization" ([FastAPI](https://fastapi.tiangolo.com/tutorial/security/)). Chapter 09 covers enterprise single sign-on in depth.
- **Object-level authorization on every access.** OWASP's #1 API risk is **Broken Object Level Authorization**: an authenticated user fetches `/v1/claims/1043` and then tries `/v1/claims/1044`. Every handler that takes an ID must check that *this caller* may access *that object*. In AI systems this extends to retrieval: the documents a RAG system retrieves must be filtered by the user's permissions (Chapter 09).
- **Least privilege for the AI itself.** If an agent acts through your API, it should hold the narrowest permissions possible, with high-impact actions requiring human approval (Chapters 25 and 30).

**So what.** Write a test for every endpoint that takes an ID: "user A cannot access user B's object." It's the test most often missing, and the bug most often exploited.

## 8. Rate limits, quotas and resource limits

**Core idea:** protect three things (your service, the upstream LLM provider's limits, and the customer's budget) with explicit limits per caller.

**Precision.** HTTP has a standard signal: RFC 6585 defines 429 Too Many Requests as indicating "that the user has sent too many requests in a given amount of time ('rate limiting')," and says responses "MAY include a Retry-After header indicating how long to wait" ([RFC 6585](https://www.rfc-editor.org/rfc/rfc6585#section-4)).

For AI services, limit more than request counts:

| Limit | Why it matters for AI |
|---|---|
| Requests per minute, per caller | The basic abuse and accident guard |
| **Tokens per minute or day, per caller or tenant** | Cost scales with tokens, not requests. One huge prompt can cost more than 100 small ones |
| Concurrent jobs per caller | Stops one client from starving others |
| Max request size, documents per job, pages per document | Bounds the worst-case cost and latency |
| Max output tokens and a per-request time budget | Bounds runaway generations |
| Daily spend cap per tenant, with alerts | The last line of defence for the customer's budget (Chapter 31) |

The usual algorithm is a **token bucket**: each caller has a bucket that refills at a steady rate, and each request (or each token used) takes from it. When it's empty, you return 429 with `Retry-After`. Use shared storage (for example Redis) for counters when you run multiple instances, or enforce limits at an API gateway the customer already operates.

**So what.** Agree the limits with the customer at scoping (Chapter 39), not after the first surprise bill. The limits are part of the contract: document them alongside the endpoints.

## 9. The OWASP API Security Top 10, seen through AI

OWASP's 2023 list ([OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)), with what each item usually looks like in an AI service:

| OWASP 2023 | What it looks like in an AI API | Defence |
|---|---|---|
| API1 Broken Object Level Authorization | Fetching another user's claim, job result or chat history by ID | An object-level check in every handler; permission-filtered retrieval |
| API2 Broken Authentication | Static shared keys, unvalidated JWTs | Proper token validation; key rotation; the customer's IdP |
| API3 Broken Object Property Level Authorization | Responses leaking internal fields (raw prompts, scores, other customers' data) | Explicit response models; never return internal objects |
| API4 Unrestricted Resource Consumption | Loops that drain the LLM budget; giant uploads | Token-aware rate limits, size caps, spend caps |
| API5 Broken Function Level Authorization | Regular users calling admin endpoints (re-index, change prompts) | Role checks on every privileged route |
| API6 Unrestricted Access to Sensitive Business Flows | Automating claim submissions or queries at scale | Business-flow limits, anomaly detection |
| API7 Server Side Request Forgery | "Summarise this URL" or document-URL fields fetching internal addresses | Allow-lists, no fetches to internal IP ranges, a sandboxed fetcher |
| API8 Security Misconfiguration | Debug mode, verbose errors with stack traces or prompts | Hardened config; problem details without internals |
| API9 Improper Inventory Management | Forgotten demo or v0 endpoints still running | An inventory of versions; retire old endpoints |
| API10 Unsafe Consumption of APIs | Trusting LLM or third-party API output blindly | Validate every upstream response (Chapter 05); treat model output as untrusted (Chapter 30) |

Note that API7 and API10 are especially sharp for AI: a document URL field in the intake API is an SSRF risk if your worker fetches it from inside the customer's network, and model output is exactly the kind of "consumed API" response you must not trust blindly.

## 10. Operational must-haves

- **Health and readiness endpoints:** `/healthz` (the process is alive) and `/readyz` (dependencies reachable: queue, DB, LLM provider). Orchestrators use these (Chapter 08).
- **Request IDs:** accept an incoming `X-Request-ID` or generate one, return it in responses, and put it in every log line (Chapter 05) and in problem-details errors, so the customer's support team can quote it.
- **Timeouts at every hop**, shorter than the caller's. A request that times out upstream but keeps running downstream wastes money.
- **Limits on request bodies** at the server or gateway.
- **CORS** configured narrowly if browsers call you directly.
- **Docs that run:** an OpenAPI page, example requests, and a short integration guide with error codes, limits and retry guidance.
- **Testing tools change too.** In our test run, Starlette warned that using `httpx` with its test client is deprecated in favour of `httpx2` ⚠ Verify the current recommendation before standardising test tooling.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Interaction style | **SSE streaming** | Sync | A human waits for a long, readable answer | Short, structured results under a few seconds | Sync with long answers means timeouts and a poor experience; streaming structured data complicates clients |
| Long work | **Durable queue + workers** | In-process background task | Anything that must survive restarts or takes more than seconds | Tiny, losable side work (a notification) | Lost claims after a restart; or over-engineering a trivial task |
| Result delivery | **Polling first** | Webhooks first | Enterprise networks, early pilot | Clients can receive callbacks and want low latency | Blocked webhooks stall integration; aggressive polling wastes resources |
| Idempotency store | **DB unique constraint** | In-memory map | Always in production | Throwaway demos only | Duplicate claims under concurrent retries |
| Auth for users | **Customer IdP (OIDC)** | Your own user accounts | Enterprise deployments, almost always | Standalone tools with no corporate users | Shadow identity systems fail security review (Chapter 30) |
| Where to rate-limit | **Customer's API gateway** | In your service | The customer runs a gateway with policy support | No gateway exists, or you need token-aware limits | Duplicate or inconsistent limits; or none at all |

## Sahyadri Mutual: the claims-intake API

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 4. The claims-triage POC works in a notebook-free service (Chapter 05). Now it needs to receive claims from Sahyadri's **claims portal**, a 15-year-old Java application that TPAs and branches use to upload claim documents.

You meet Deepak, the portal's maintainer in Sahyadri IT. His answers shape the whole design:
- "Our HTTP client times out after 30 seconds." Triage of a 12-document claim takes 1–3 minutes (fictional). **So no sync endpoint.**
- "On timeout, it retries. Three times. Then the user clicks Submit again." In the past, this created duplicate claim records in another integration. **So idempotency is mandatory.**
- "Inbound calls into our network need a firewall change. That's a 3-week ticket." **So polling first, webhooks later.**
- "Documents are on our file server, not public URLs." **So the API takes document references that the worker fetches through an allow-listed connector, never arbitrary URLs (OWASP API7).**

The contract you agree with Deepak:

| Endpoint | Behaviour |
|---|---|
| `POST /v1/claim-intakes` | Requires an `Idempotency-Key` (the portal uses its own claim-submission ID). Returns `202` with `job_id` and `status_url`. Same key and body → same response; same key with a different body → `422` |
| `GET /v1/jobs/{job_id}` | Returns status, progress and, when done, the triage result. Returns `Retry-After: 10` while running |
| Errors | `application/problem+json` with `request_id` and `retryable` |
| Limits | 30 intakes per minute per branch client; 25 documents per claim; 20 MB per document (fictional) |
| Auth | One API key per portal environment, stored in Sahyadri's Key Vault, scoped to intake and job-read only |

Two weeks later, the decision pays off. A network blip during the pilot makes the portal retry 14 submissions (fictional). The job store shows 14 repeated keys, each returning the original job, and no duplicate triage. Vikram's security team, reviewing the design for the pilot gate (G2 in Chapter 02), notes the allow-listed document fetcher and the object-level checks on job IDs, and moves on to other questions. Unremarkable is the right outcome for a security review.

## Build spec: Streaming Q&A API with jobs

- **Goal:** put Chapter 05's `llmkit` client behind a production-shaped API with streaming answers and asynchronous document jobs.
- **Stack:** FastAPI (0.135+ for built-in SSE), pydantic v2, `llmkit` (Chapter 05), Redis (for the queue, rate limits and idempotency) or Postgres plus a queue library, arq/RQ/Celery for workers, Docker Compose for local runs, pytest.
- **Inputs:** 10 public-domain or self-written documents (for example sample policy wordings you write yourself), and a list of 20 questions.
- **Requirements:**
  1. `POST /v1/answers:stream` (SSE) with `delta`, `done` (citations, usage, request_id) and `error` events; upstream LLM call cancelled on client disconnect.
  2. `POST /v1/document-jobs` (202, Idempotency-Key required, atomic store), `GET /v1/jobs/{id}` (status, progress, result, Retry-After).
  3. Worker process: at-least-once safe, retries with backoff, dead-letter after N attempts, job state machine with timestamps.
  4. API-key auth via a dependency; object-level authorization on job reads (client A can't read client B's jobs).
  5. Token-aware rate limiting per client (requests per minute and tokens per day) → 429 + Retry-After.
  6. Problem-details errors everywhere, with `request_id` and `retryable`.
  7. `/healthz` and `/readyz`; request-ID middleware; structured logs (Chapter 05).
- **Acceptance criteria:**
  - [ ] A test fires 20 concurrent POSTs with the same Idempotency-Key and asserts exactly one job is created
  - [ ] A test shows client B gets 404 (not 403, so existence doesn't leak) for client A's job
  - [ ] A test kills the worker mid-job, restarts it, and asserts the job completes exactly once (no duplicate result)
  - [ ] Closing the SSE connection early stops the upstream LLM call (assert using a fake LLM that records cancellation)
  - [ ] Exceeding the token quota returns 429 with Retry-After
  - [ ] **Measure and report** in the README: time to first token and total time for 20 streamed answers (p50/p95), and job throughput with 1 vs 4 workers
- **Stretch:** add signed webhooks (HMAC with a timestamp), with a receiver example that verifies signatures and rejects replays.

**Hand this to your coding agent:**
```text
Build a FastAPI service `qa-api` (Python 3.12, FastAPI >=0.135 for fastapi.sse) using my existing `llmkit` package.
Endpoints: POST /v1/answers:stream (response_class=EventSourceResponse; yield ServerSentEvent with event types
delta|done|error; cancel the upstream llmkit call if the client disconnects); POST /v1/document-jobs (202; require
Idempotency-Key header; store (client_id, key) -> (sha256 of body, job_id) in Postgres with a UNIQUE constraint,
insert-first so concurrent duplicates resolve to one job; same key + different body -> 422); GET /v1/jobs/{id}
(status queued|running|succeeded|failed, progress, result, Retry-After while running; 404 if the job belongs to
another client). Worker: arq (Redis) consuming job IDs, idempotent (check state before work), retries with
full-jitter backoff, dead-letter after 5 attempts. Auth: X-API-Key resolved by a dependency to a client_id
(keys stored hashed). Rate limits: Redis token bucket per client for requests/min and LLM tokens/day -> 429 +
Retry-After. Errors: RFC 9457 application/problem+json with request_id and retryable. Add /healthz, /readyz,
request-ID middleware, JSON logs. Docker Compose for api, worker, redis, postgres. Pytest tests for every
acceptance criterion in my spec, using llmkit's FakeLLM.
```

## Mental game

APIs are promises other people build on. When you design one, picture the customer's integration engineer two years from now, adding a feature at the end of a long day, with only your docs and error messages to guide them. Clear contracts, honest errors and safe retries are a kindness to that person, and that person decides whether your system survives. Slow down at the contract; speed up everywhere else.

## Interview corner

1. **"Design an API for a long-running document-processing job."**
   *Testing:* async patterns and robustness.
   *Outline:* `POST` returns 202 with a job ID (idempotency key required); a job resource with a state machine, progress and results; a durable queue with idempotent workers, retries and a dead-letter queue; polling with Retry-After, plus optional signed webhooks; object-level auth; limits on documents and size; problem-details errors; an audit trail in the job store.

2. **"How would you stream LLM responses to a web client? SSE or WebSockets?"**
   *Testing:* protocol judgement.
   *Outline:* SSE for one-way answer streaming: plain HTTP, standard auth, auto-reconnect, structured events (delta/done/error). WebSockets for two-way real-time work such as voice or interruptible sessions. Mention cancelling on disconnect, keep-alives, proxy buffering, and validating structured output at the end.

3. **"A client retries requests on timeout and you're getting duplicate records. Fix it."**
   *Testing:* idempotency.
   *Outline:* require an Idempotency-Key on creating POSTs; store the key and a body hash atomically, using a unique constraint and insert-first; return the original response on repeats; 422 on key reuse with a different body; expire keys after a documented window; make downstream workers idempotent too.

4. **"How do you protect an LLM-backed API from running up a huge bill?"**
   *Testing:* cost-aware security (OWASP API4).
   *Outline:* authentication; per-client token-aware rate limits and quotas; request size and document caps; max output tokens; per-request time budgets; per-tenant spend caps with alerts; caching where safe (Chapter 31); monitoring for anomalies.

5. **"What is BOLA, and how does it show up in a RAG system?"**
   *Testing:* security depth.
   *Outline:* Broken Object Level Authorization, OWASP API1:2023, is accessing another user's object by changing an ID. In RAG it also covers retrieval: if the index isn't filtered by the user's permissions, the model can quote documents the user may not see. Defend with object-level checks in every handler and permission-filtered retrieval (Chapter 09).

6. **"Webhooks or polling for delivering results to an enterprise customer?"**
   *Testing:* enterprise realism.
   *Outline:* polling first (works through firewalls, simple), with Retry-After hints. Add webhooks when the network allows: signed, retried, with event IDs and idempotent receivers, and thin notifications followed by an authenticated fetch for sensitive data.

7. **"What should an error response from your API look like?"**
   *Testing:* contract quality.
   *Outline:* RFC 9457 problem details (`application/problem+json`) with type, title, status, detail and instance, plus extensions like request_id and retryable. Never stack traces, prompts or provider internals. Map error classes (transient, permanent, content) to statuses and retry guidance.

## Checklist

- [ ] I can choose sync, SSE, WebSocket or async-job for an endpoint, and justify it with latency numbers.
- [ ] I can write an SSE endpoint with structured events, and explain disconnect cancellation.
- [ ] I can design a job API with a state machine, a durable queue, idempotent workers and a dead-letter queue.
- [ ] I can implement idempotency keys atomically, and explain the race in a naive version.
- [ ] My APIs return RFC 9457 problem details with request IDs.
- [ ] I write object-level authorization tests for every endpoint that takes an ID.
- [ ] I can name the OWASP API Top 10 (2023) and give an AI example for each.
- [ ] I've completed the build spec and recorded my measured latency and throughput.

## Key takeaways

- An AI API is a **contract** the customer builds on for years. Version it, describe it with OpenAPI, and review it with their integration engineer before building.
- **Choose the interaction style from latency:** sync for short work, SSE for readable streams, WebSockets for two-way real-time work, 202 jobs for long work.
- **Long work needs durable queues and idempotent workers**, because delivery is at-least-once.
- **Idempotency keys make retries safe.** Store them atomically, scoped per client, with a body hash and an expiry.
- **Polling first, webhooks second** in enterprise networks. Sign webhooks and make receivers idempotent.
- **Authorization at the object level is where APIs break.** Test it on every endpoint, and extend it to retrieval.
- **Limit tokens, not just requests.** Cost exhaustion is the AI form of OWASP API4.

## Answers to "Pause and think"

**(1) The user closes the tab mid-stream.** (a) The server detects the disconnect. (b) The streaming generator is cancelled. (c) The cancellation propagates to the upstream LLM call, so it stops generating and billing. (d) Partial usage (tokens consumed so far) is still recorded for cost tracking. (e) A log record is written with outcome `client_cancelled` and the request ID. (f) No `done` event is sent; if the client reconnects, it starts a new request.

## What's next

Chapter 07 goes behind the API to the data: getting messy enterprise data out of databases, file shares, emails and scanned documents, and into a shape your AI can use, with quality checks and personal data protected along the way.

## Sources

- [RFC 9457, "Problem Details for HTTP APIs" (Jul 2023)](https://www.rfc-editor.org/rfc/rfc9457): the standard error format, `application/problem+json`, standard members, the extension rule. Read this session.
- [RFC 6585, Section 4: 429 Too Many Requests](https://www.rfc-editor.org/rfc/rfc6585#section-4): the definition of 429 and the optional Retry-After. Read this session.
- [RFC 9110, Retry-After](https://www.rfc-editor.org/rfc/rfc9110#field.retry-after): the Retry-After header as an HTTP date or seconds. Page loaded this session but the exact section text wasn't captured ⚠ Verify the wording.
- [IETF, "The Idempotency-Key HTTP Header Field", draft-ietf-httpapi-idempotency-key-header-09 (21 Nov 2026)](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/): the purpose of the header, the definition of the key, and its status as an Internet-Draft. Read this session.
- [Stripe API docs, "Idempotent requests"](https://docs.stripe.com/api/idempotent_requests): saving the first response per key, replaying it to retries, the 24-hour key pruning in v1, parameter comparison. Read this session.
- [MDN, "Using server-sent events"](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events): the `text/event-stream` MIME type, event fields, one-way connection, auto-reconnect. Read this session.
- [FastAPI docs, "Server-Sent Events"](https://fastapi.tiangolo.com/tutorial/server-sent-events/): built-in SSE (added in 0.135.0), `EventSourceResponse`, `ServerSentEvent`, the 15-second keep-alive ping. Read this session.
- [FastAPI docs, "Background Tasks"](https://fastapi.tiangolo.com/tutorial/background-tasks/): tasks run after the response; the recommendation to use bigger tools like Celery for heavy work. Read this session.
- [FastAPI docs, "Custom Response"](https://fastapi.tiangolo.com/advanced/custom-response/), ["Dependencies"](https://fastapi.tiangolo.com/tutorial/dependencies/) and ["Security"](https://fastapi.tiangolo.com/tutorial/security/): StreamingResponse and cancellation handling; dependency injection for security; OAuth2 description. Read this session.
- [OWASP API Security Top 10 (2023)](https://owasp.org/API-Security/editions/2023/en/0x11-t10/): the API1–API10 list (redirects to api-security.owasp.org). Read this session.
- **Code verification:** the auth dependency, problem-details handler, SSE endpoint (`EventSourceResponse` / `ServerSentEvent`) and idempotent 202-job endpoints were run with FastAPI 0.165.0 and pydantic 2.14.4 on Python 3.14.6 using FastAPI's TestClient. Results: bad key → 401 `application/problem+json`; SSE → `text/event-stream` with the delta and done events shown; duplicate idempotent POST → same job ID; key reuse with a different body → 422; job completed. The demo's non-atomic idempotency check is called out in §5. Run in this session.
