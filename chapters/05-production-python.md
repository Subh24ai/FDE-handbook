# Chapter 05: Production Python and Software Craft

> **In one minute:** As an FDE, the code you write lives in someone else's company after you leave. Their engineers will run it, debug it at 2 a.m., and extend it without you. That changes what "good code" means. It must be clear, typed, configurable without editing, honest about its failures, observable in logs, and protected by tests that don't need a live LLM. This chapter covers the craft that makes Python code production-grade for AI systems: project layout, types and validation at the boundaries, configuration and secrets, async concurrency for I/O-heavy LLM calls, a taxonomy of errors with the right retry strategy for each, structured logging, a testing strategy for non-deterministic components, and the toolchain that enforces it all. The focus is on design decisions and why they matter. The code snippets are short, and the Sources section says which were run and on which versions.

**You will be able to:**
- Lay out a Python AI service so that a customer's team can understand and extend it.
- Validate everything that crosses a boundary (LLM outputs, config, API inputs) with types.
- Run many LLM calls concurrently with timeouts, rate limits and correct retries.
- Classify errors as transient, permanent or content errors, and handle each correctly.
- Test code that calls LLMs, fast and deterministically, without a live API.

**Key terms:**
- **Boundary:** any place data enters or leaves your code: an LLM response, an HTTP request, a config file, a database row.
- **Parse, don't validate:** convert untrusted input into a typed object once, at the boundary, so the rest of the code can trust it.
- **I/O-bound:** work that spends most of its time waiting on network or disk (LLM calls are), not on CPU.
- **Structured concurrency:** running concurrent tasks inside a scope that guarantees they all finish, or are all cancelled, before the scope exits.
- **Transient / permanent / content error:** a failure that may succeed if retried; one that won't; and a "successful" call whose output is unusable.
- **Exponential backoff with jitter:** waiting increasingly long, randomised intervals between retries, so clients don't retry in synchronised waves.
- **Idempotent:** safe to repeat; doing it twice has the same effect as doing it once.
- **Test double (fake):** a stand-in for a real dependency (here, an LLM) that behaves predictably in tests.
- **Characterisation test:** a test that records what existing code currently does, so you can refactor it safely.

## Mind map

```mermaid
mindmap
  root((Production Python))
    Structure
      src layout
      pyproject and lockfile
      Layers domain adapters entrypoints
    Correctness
      Type hints
      Pydantic at boundaries
      Strict vs lax parsing
    Configuration
      Config in environment
      Secrets never in code
      Settings objects
    Concurrency
      asyncio for I-O
      TaskGroup
      Timeouts
      Semaphores for rate limits
    Failure
      Transient permanent content
      Retries with jitter
      Idempotency
    Observability
      Structured logs
      Request IDs
      What not to log
    Testing
      Fakes for LLMs
      Schema contract tests
      Recorded responses
      Evals are separate
    Tooling
      uv ruff type checker pytest CI
    Craft
      Readable code
      Code review
      Handover-ready
```

## Why this matters for an FDE

A product engineer's code lives in a codebase they'll keep working on, with colleagues who share its history. An FDE's code often ends up in a codebase *the customer* owns. Think about what that means in practice:

- **You won't be there when it breaks.** Whoever is on call at the customer needs to understand the failure from the logs alone.
- **You're inheriting and leaving code at the same time.** Many engagements start with someone else's prototype (often a notebook) and end with a handover to the customer's team.
- **LLM calls behave unlike normal functions.** They're slow (seconds, not milliseconds), they fail intermittently (rate limits, timeouts), they're non-deterministic (the same input can give different outputs), they cost money on every call, and they can "succeed" while returning unusable output. Code written as if an LLM call were a normal function call fails in all five ways.
- **The customer's engineers will judge your company by your code.** Clean, tested, documented code builds trust that helps with renewal. A tangle of scripts does the opposite.

> **Common misconception:** "Production quality is the platform team's job; FDEs build fast prototypes." → Chapter 01's sources describe FDEs as owning delivery "from first prototype to stable production." Chapter 03's quality-by-stage table shows when quick work is fine. But code that reaches a pilot or production must meet the bar in this chapter, because you're the one taking it there.

## 1. Project structure: make the shape obvious

**Core idea:** a newcomer should be able to tell what the system does and where to change it from the folder structure alone.

**Intuition.** A well-organised kitchen has the knives in one place, the spices in another and the plates near the table. A cook who has never been there can still make dinner. Code structure does the same for engineers.

**Precision.** For a typical AI service, separate the code into layers by *what changes for different reasons*:

```mermaid
flowchart TB
  E["Entrypoints<br/>API routes, CLI, workers"] --> S["Services<br/>use cases: triage_claim, answer_question"]
  S --> D["Domain<br/>pydantic models, business rules, no I-O"]
  S --> A["Adapters<br/>LLM client, vector store, DB, SharePoint"]
  A --> X[("External systems")]
  C["Config<br/>settings from environment"] -.-> E & S & A
```

A layout that reflects this:

```text
claims-assist/
  pyproject.toml        # dependencies, tool config
  uv.lock               # exact, reproducible dependency versions
  src/claims_assist/
    domain/             # models.py, rules.py: pure logic, easy to test
    adapters/           # llm.py, vectorstore.py, sharepoint.py: talk to the outside world
    services/           # triage.py, qa.py: orchestrate domain + adapters
    entrypoints/        # api.py, cli.py, worker.py
    config.py           # one settings object
  tests/
    unit/  integration/  fixtures/
  docs/
    architecture.md  runbook.md  decisions/   # decision records (Ch 03)
```

Three rules matter more than the exact folder names:
1. **Domain code does no I/O.** Business rules ("claims above the sum insured need human review") are pure functions on typed models. That makes them trivial to test and easy for the customer to review.
2. **Adapters hide vendors.** All LLM calls go through *your* `LLMClient` interface, so switching providers, or adding a fallback (Chapter 32), touches one file.
3. **Entrypoints are thin.** An API route parses the request, calls a service, and returns. No business logic lives in route handlers.

Use a `pyproject.toml` with a lockfile. uv describes itself as "an extremely fast Python package and project manager, written in Rust" that provides project management "with a universal lockfile", and as "a single tool to replace `pip`, `pip-tools`, `pipx`, `poetry`, `pyenv`, `twine`, `virtualenv`, and more" ([uv docs](https://docs.astral.sh/uv/), as of Nov 2026). Whatever tool the customer uses, the principle is the same: **pin exact versions in a committed lockfile**, so the pilot runs the same code as your laptop.

**So what.** On day one of a new codebase, write `docs/architecture.md` with one diagram like the one above, even if the code doesn't match it yet. It becomes the map for your refactoring, and later the first page of your handover.

## 2. Types and validation at the boundaries

**Core idea:** treat every LLM response, request and config value as untrusted until it's parsed into a typed object, and do that once, at the boundary.

**Intuition.** Airport security checks you once at the entrance, not at every gate. Inside, everyone can assume you were checked. Validating at the boundary gives the rest of your code the same freedom.

**Precision.** Two tools work together:
- **Type hints plus a type checker** catch mistakes before the code runs (passing a `str` where a `ClaimId` is expected). Mainstream choices are mypy and pyright. Astral's ty was in beta as of late 2026 ⚠ Verify its status. Pick one, and run it in CI.
- **Runtime validation with pydantic** checks data that arrives while the code is running. This matters most for LLM outputs, which can be malformed even when you ask for JSON.

A domain model for a triage decision (tested with pydantic 2.14):

```python
from typing import Literal
from pydantic import BaseModel, Field

class ClaimTriage(BaseModel):
    claim_type: Literal["cashless", "reimbursement"]
    amount_inr: float = Field(gt=0)
    needs_human_review: bool
    reason: str = Field(min_length=10)

triage = ClaimTriage.model_validate_json(llm_output_text)  # raises ValidationError if unusable
```

When the model returned `{"claim_type": "cash", "amount_inr": -5, "needs_human_review": "maybe", "reason": "x"}`, validation reported **4 errors**, one per field. That's exactly the signal you need to retry, repair, or send the case to a human.

**A subtlety worth knowing.** In our test, pydantic's default ("lax") mode turned the *string* `"48250.50"` into the float `48250.5` without complaint. That's convenient for messy inputs, but for money and identifiers you may want **strict mode** (`model_config = ConfigDict(strict=True)` or per-field strict types), so that a format change from the model or an upstream system fails loudly instead of being silently coerced. Decide deliberately, field by field.

**Worked example.** Without boundary validation, an LLM that occasionally returns `"amount": "₹48,250"` crashes a calculation three functions later, with a confusing traceback in a different module. With validation, the failure happens at the boundary, with a clear message naming the field, and your error-handling code (§5) can treat it as a *content error*: retry once with the validation errors fed back to the model, then escalate.

**So what.** Every LLM call in your codebase should return a typed object or raise a typed error. No other part of the code should ever see raw model text it has to parse. Chapter 14 goes deeper on structured outputs.

> **Pause and think (1):** Name three boundaries in a RAG service, besides the LLM response, where you'd put validation.

## 3. Configuration and secrets

**Core idea:** everything that varies between environments lives outside the code, and secrets never touch the code, logs or Git history.

**Intuition.** The same car should run in Pune or Panaji. Only the fuel and the destination change. Your code is the car; config is the fuel and the destination.

**Precision.** The Twelve-Factor App defines config as "everything that is likely to vary between deploys (staging, production, developer environments, etc)." It states that "the twelve-factor app stores config in *environment variables*" and requires "strict separation of config from code." Its litmus test is still the best one: "whether the codebase could be made open source at any moment, without compromising any credentials" ([12factor.net](https://12factor.net/config)).

In Python, load config into one typed settings object at startup. Pydantic Settings "provides optional Pydantic features for loading a settings or config class from environment variables or secrets files" ([Pydantic docs](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)):

```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    llm_provider: str = "azure_openai"
    llm_model: str                       # required: startup fails fast if missing
    llm_timeout_s: float = 30.0
    llm_max_concurrency: int = 8
    llm_api_key: SecretStr               # printed as '**********', not the value
    log_level: str = "INFO"

settings = Settings()                    # reads LLM_MODEL, LLM_API_KEY, ... from the environment
```

Rules for FDE work:
- **Fail fast:** a missing required setting stops the service at startup, not on the first customer request.
- **Secrets come from the customer's secret manager** in production (for example Azure Key Vault or AWS Secrets Manager; Chapter 08), injected as environment variables or files. `.env` files are for local development only, and they go in `.gitignore`.
- **Model names, prompt versions, thresholds and feature flags are config.** Changing the review threshold from ₹1 lakh to ₹2 lakh shouldn't require a code deploy.
- **Never log the settings object raw.** Log a redacted summary instead.

**So what.** When you inherit a codebase, the first thing to search for is hard-coded keys and URLs. Rotating a leaked key is a one-way-door problem (Chapter 03); preventing the leak is cheap.

## 4. Concurrency for LLM workloads

**Core idea:** LLM calls spend almost all their time waiting on the network, so run many of them at once with `asyncio`, but bound the concurrency, time out every call, and make sure no task is left running when the work is done.

**Intuition.** A restaurant waiter doesn't stand at the kitchen door waiting for one order before taking the next. They take many orders and serve each one as it's ready. But the kitchen has limited capacity, so a good waiter doesn't send it a hundred orders at once.

**Precision.** Three standard-library tools do most of the work:
- **`asyncio.TaskGroup`** (added in Python 3.11) gives *structured concurrency*. From the docs: "The first time any of the tasks belonging to the group fails with an exception other than `asyncio.CancelledError`, the remaining tasks in the group are cancelled," and the exceptions are raised together as an `ExceptionGroup` ([Python docs](https://docs.python.org/3/library/asyncio-task.html)).
- **`asyncio.timeout()`** (also 3.11) limits how long you wait. When the time runs out, it cancels the work and raises a `TimeoutError` you can handle.
- **`asyncio.Semaphore`** caps how many calls run at once, keeping you under the provider's rate limits and the customer's quota.

A pattern we ran on Python 3.14.6, using a fake LLM that fails every third call with a simulated rate limit (`TransientError`): all 10 results came back correct and in order, after 14 calls including retries:

```python
async def run_all(prompts, call_llm, max_concurrency: int = 8):
    sem = asyncio.Semaphore(max_concurrency)

    async def one(prompt):
        async with sem:                                  # bound concurrency
            return await with_retries(lambda: call_llm(prompt))

    async with asyncio.TaskGroup() as tg:                # all finish, or all cancelled
        tasks = [tg.create_task(one(p)) for p in prompts]
    return [t.result() for t in tasks]                   # results in input order
```

(`with_retries` is shown in §5.)

**Three traps to avoid:**
1. **Blocking the event loop.** CPU-heavy work (PDF parsing, big pandas operations, local embedding models) inside an async function freezes *every* concurrent request. Move it to a thread or process pool with `asyncio.to_thread()` or a `ProcessPoolExecutor`, or to a separate worker (Chapter 06).
2. **Mixing sync clients into async code.** A synchronous HTTP or database client called inside `async def` blocks the loop just the same. Use async clients (for example `httpx.AsyncClient`), or wrap sync ones in `to_thread`.
3. **Unbounded fan-out.** `gather` over 5,000 prompts with no semaphore will hit rate limits immediately and get the whole batch throttled.

**When not to use async:** a batch script that runs nightly can often be simpler as synchronous code with a thread pool. Async pays off for services handling many concurrent requests, and for large fan-outs of I/O.

**So what.** Make `max_concurrency` and `timeout_s` settings (§3), not constants. Rate limits differ between the customer's dev and prod quotas, and you'll tune both during the pilot (Chapter 31).

## 5. Errors and retries: classify before you retry

**Core idea:** every failure belongs to one of three classes, and each class needs a different response. Retrying everything is expensive, slow, and sometimes dangerous.

**Intuition.** If a shop is closed for lunch, come back later (transient). If the shop doesn't exist, coming back won't help (permanent). If the shop sold you the wrong item, you need an exchange, not a revisit (content).

**Precision.**

| Class | Examples with LLMs | Right response |
|---|---|---|
| **Transient** | Rate limit (HTTP 429), timeout, 5xx server error, connection reset | Retry with exponential backoff and jitter, up to a limit |
| **Permanent** | Invalid API key (401), bad request (400), context too long, content-policy block, model not found | Don't retry. Fail fast with a clear error, then fix the input or config, or route elsewhere |
| **Content** | Call "succeeds" but the output fails schema validation, cites a non-existent clause, or is in the wrong language | Bounded repair: retry once with the validation errors as feedback, then fall back to a human or a safe default |

**Backoff with jitter.** When many clients retry on the same schedule, they hit the server in synchronised waves. Adding randomness ("jitter") spreads them out. AWS's architecture blog post on the subject argues that the fix isn't to remove backoff but to add jitter, and it calls the randomised variant "Full Jitter" ([AWS Architecture Blog](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) ⚠ unverified link: the article body couldn't be loaded this session; claims are from search summaries). The tenacity library implements this as `wait_random_exponential` ([tenacity docs](https://tenacity.readthedocs.io/en/latest/api.html) ⚠ unverified link: not opened this session).

The pattern we tested:

```python
def full_jitter(attempt: int, base: float = 0.5, cap: float = 20.0) -> float:
    return random.uniform(0, min(cap, base * 2 ** attempt))

async def with_retries(call, *, attempts: int = 4, timeout_s: float = 30.0):
    for attempt in range(attempts):
        try:
            async with asyncio.timeout(timeout_s):
                return await call()
        except (TransientError, TimeoutError):
            if attempt == attempts - 1:
                raise
            await asyncio.sleep(full_jitter(attempt))
        # PermanentError is deliberately not caught: retrying a bad request wastes money
```

In our test, a call raising `PermanentError` surfaced immediately, with no retries. That's the behaviour you want.

**Rules that matter in production:**
- **Map provider errors to your three classes in one place** (the adapter), so the rest of the code never inspects HTTP status codes.
- **Respect `Retry-After`** headers when the provider sends them.
- **Only retry idempotent operations automatically.** Re-sending a question is safe. Re-sending "create the claim record" or "send the email" may duplicate side effects. Use idempotency keys for those (Chapter 06).
- **Set a total time budget**, not just a retry count. A user waiting 4 × 30 seconds is a failed request, whatever the logs say.
- **Count retries as a metric.** A rising retry rate is often the first warning of an outage or a quota problem (Chapter 28).

**So what.** Write the error-classification table for each provider you use and put it in the adapter's docstring. It's one of the most useful pages in a runbook.

> **Common misconception:** "Retries make the system more reliable." → Retries make *transient* failures less visible. Applied to permanent failures, they waste money and time. Applied to overloaded services without jitter or caps, they can make an outage worse.

## 6. Logging: write for the engineer at 2 a.m.

**Core idea:** logs are a product for the person debugging a failure without you. Make them structured, correlated and safe.

**Intuition.** A good logbook on a ship records the time, position, conditions and decisions in a standard format, so the next watch can understand what happened without asking the last one.

**Precision.**
- **Structured, not free text.** Emit key-value records (JSON in production) that log tools can filter and aggregate. structlog describes itself as "*the* production-ready logging solution for Python" ([structlog](https://www.structlog.org/en/stable/)). The standard library's `logging` module with a JSON formatter also works. Consistency matters more than the library.
- **Correlate.** Attach a `request_id` (and, for engagements, a `tenant` or `business_unit`) to every log line in a request, so one request's journey can be reconstructed across services.
- **Log the facts of every LLM call:** provider, model, prompt template *version*, latency, input and output token counts, cache hit, retry count, outcome class (ok/transient/permanent/content), and the validation result.
- **Don't log by default:** raw prompts and outputs containing personal data, secrets, or full documents. In a regulated customer (Chapter 33) these logs are themselves a data store that falls under privacy law. If you need samples for debugging, log them to a separate, access-controlled, retention-limited store, with redaction.

An example log record for one call:

```json
{"event": "llm_call", "request_id": "a1f3...", "service": "triage", "model": "<model-id>",
 "prompt_version": "triage-v6", "latency_ms": 2140, "tokens_in": 3120, "tokens_out": 210,
 "retries": 1, "outcome": "ok", "schema_valid": true}
```

(The values are an illustrative shape, not measured results.)

**So what.** Before the pilot, run a "2 a.m. drill": break something deliberately (a wrong API key, a malformed document), then try to diagnose it *only from the logs*. Wherever you get stuck, add a log field.

## 7. Testing code that calls LLMs

**Core idea:** separate what must be *deterministic* (your code's logic) from what is *probabilistic* (the model's behaviour), and test each with the right tool.

**Intuition.** A car manufacturer crash-tests the frame in a lab with dummies (repeatable), and separately road-tests the whole car (realistic, variable). It doesn't skip the lab tests just because road tests exist.

**Precision. The test layers for an LLM application:**

| Layer | Tests what | How | Runs |
|---|---|---|---|
| **Unit** | Domain rules, parsing, prompt assembly, error mapping, retry logic | Pure functions; a **fake LLM client** returning scripted responses or errors | Every commit; seconds |
| **Contract** | Your schemas and the provider's response shape | Validate saved real responses against your pydantic models | Every commit |
| **Recorded integration** | End-to-end flow through adapters | Replay recorded HTTP responses (record once, replay in CI) | Every commit |
| **Live smoke** | Credentials, network, quotas actually work | A handful of real calls in a staging environment | On deploy |
| **Evals** | *Quality* of model behaviour (accuracy, groundedness) | A golden dataset and metrics (Chapter 27) | On prompt or model changes, and nightly |

The key design move is **dependency injection through an interface**:

```python
from typing import Protocol

class LLMClient(Protocol):
    async def complete(self, prompt: str, *, schema: type[BaseModel]) -> BaseModel: ...

class FakeLLM:
    """Scripted responses for tests: values are returned, exceptions are raised."""
    def __init__(self, script: list): self.script, self.calls = list(script), []
    async def complete(self, prompt, *, schema):
        self.calls.append(prompt)
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return schema.model_validate(item)
```

With a fake, you can test exactly the behaviours that are hardest to reproduce live: "rate-limited twice, then succeeds", "returns invalid JSON once, then valid", "times out", "returns a claim amount above the sum insured". These are your code's paths, and they must be deterministic.

**What not to do:**
- Don't call the live API in unit tests. They become slow, flaky, costly, and fail when the network does.
- Don't assert on exact model wording in tests. That belongs in evals, with tolerant metrics.
- Don't mix unit tests and evals in one suite. A flaky eval case then blocks a typo fix, and people learn to ignore failures.

**Refactoring inherited code safely.** Before changing someone else's working notebook, write **characterisation tests**: run it on a fixed set of inputs (using recorded LLM responses) and save the outputs. Then refactor and check the outputs haven't changed. You're freezing the current behaviour, right or wrong, so you can change the structure without accidentally changing what it does.

**So what.** A good target for FDE code is that your full unit and contract suite runs in under a minute on a laptop, with no network. If it does, people run it. If it doesn't, they don't.

> **Pause and think (2):** Which of the test layers would catch each of these? (a) The provider renames a field in its response. (b) A prompt change makes answers less accurate. (c) Your retry logic retries a 401 error.

## 8. The toolchain that enforces the craft

**Core idea:** automate every standard you care about, so it's enforced by tools rather than by memory or reviewer energy.

| Concern | Tool (as of Nov 2026) | Notes |
|---|---|---|
| Python version | Python 3.15 is the current release line (3.15.0 released 9 Oct 2026; superseded by 3.15.2 at the time of writing). Use what the customer's platform supports | 3.11+ for `TaskGroup` and `asyncio.timeout` |
| Dependencies and environments | uv (or the customer's standard: poetry, pip-tools) | Commit the lockfile |
| Lint and format | ruff: "an extremely fast Python linter and code formatter, written in Rust" ([ruff docs](https://docs.astral.sh/ruff/)) | One tool replaces several |
| Type checking | mypy or pyright (ty in beta ⚠ Verify) | Run it in CI; tighten it over time |
| Tests | pytest, with pytest-asyncio or anyio for async tests | Keep the unit suite fast |
| Pre-commit | pre-commit hooks for ruff, the type checker and secret scanning | Catch problems before CI |
| CI | GitHub Actions, GitLab CI or Azure DevOps (whatever the customer uses) | Lint → type-check → tests → build (Chapter 08) |

**Fit the customer's standards first.** If the customer's platform team mandates poetry and Azure DevOps, use poetry and Azure DevOps. A slightly older toolchain the customer's team can maintain beats a modern one they can't. Note which tools you'd recommend in your handover.

## 9. Readable code and review etiquette

**Core idea:** in FDE work, code is a communication medium with a customer's team, so optimise for the reader.

- **Name for the domain.** `needs_adjuster_review(claim)` beats `check_flag(c)`. Use the customer's vocabulary (Chapter 03's day-1 glossary) in names.
- **Comment the why, not the what.** `# IRDAI timeline: flag claims pending > 15 days (fictional rule)` is useful; `# loop over claims` isn't.
- **Small functions with typed signatures.** A reader should understand a function from its name and signature.
- **Record significant decisions** in `docs/decisions/` (Chapter 03), especially one-way doors such as data storage and agent permissions.
- **When reviewing a customer engineer's code,** lead with questions, separate "must fix" from "suggestion", and explain the reason. You're building their capability, not winning arguments.
- **When reviewing AI-generated code (yours included),** check error handling, edge cases, security (secrets, injection) and the tests, because generated code often looks complete while missing exactly these. Chapter 04's rule applies: never ship a line you can't explain.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Concurrency model | **asyncio** | Threads / sync | A service with many concurrent I/O calls; async clients available | A simple batch job; sync-only libraries | Async with blocking calls freezes everything; threads at high fan-out waste resources |
| Validation mode | **Lax** (coercion) | **Strict** | Messy upstream inputs where coercion is safe (counts, flags) | Money, IDs, dates, anything where a format change should fail loudly | Lax hides upstream changes; strict over-rejects harmless variation |
| Retry implementation | **Library** (tenacity, stamina) | Hand-written | Most cases: tested, configurable | You need a tiny dependency footprint or special semantics | Hand-written retries often miss jitter, caps or error classification |
| LLM abstraction | **Your own thin interface** | A framework's client directly | You need a provider switch, fallbacks, fakes in tests | A throwaway spike | Direct coupling makes testing and switching providers expensive |
| Toolchain | **The customer's standard** | Your preferred modern tools | The customer's team will maintain it | A greenfield service with no standard, and the customer agrees | Unfamiliar tools are hard to hand over; outdated tools slow you down |
| Inherited notebook | **Characterise, then refactor** | Rewrite from scratch | The notebook works and encodes domain logic | It's small, wrong, or unreadable *and* the logic is documented elsewhere | Rewrites lose hidden business rules; endless refactoring delays the pilot |

## Sahyadri Mutual: the inherited notebook

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 3, the POC starts. Before Anvaya arrived, a previous vendor built a "claims summariser" prototype for Sahyadri. Rajesh's team liked the demo, so IT hands you the artifact: a single Jupyter notebook, 1,400 lines, last run four months ago.

You read it before touching anything:
- An API key pasted in cell 3, and still valid.
- Global variables reused across cells, which have to be run in a particular order nobody wrote down.
- A regular expression that pulls hospital-bill totals, with a hard-coded exception for one hospital chain's format: a hidden business rule.
- `time.sleep(60)` whenever anything fails, retrying everything, including invalid requests.
- `print()` statements as the only logging, some of which print full patient names and diagnoses.
- No tests.

Your plan, in the order you explain it to Sahyadri IT and Arjun (Anvaya's platform engineer):
1. **Contain the risk first (a one-way door):** you ask Sahyadri IT to rotate the exposed key today, and you remove the patient-data prints. Logging PII is a compliance issue (Farah's area), not a style issue.
2. **Characterise:** you run the notebook on 30 anonymised claims, recording the LLM responses, and save its outputs as the expected results.
3. **Extract, layer by layer:** domain models (`Claim`, `BillLineItem`, `ClaimTriage`) and the bill-total rule go into `domain/`, *with a test for the hidden hospital-format exception*, and a decision record noting where the rule came from. The LLM call moves into an adapter with the three-way error classification and jittered retries.
4. **Configure:** model name, thresholds and concurrency become settings. The key comes from Sahyadri's Azure Key Vault (Chapter 08).
5. **Verify:** the characterisation tests pass. Your outputs match the notebook's on all 30 claims, except two where the notebook was *wrong*: it double-counted a discount line. You don't silently fix them. You show them to Sunil, the senior adjuster, who confirms the fix. That becomes your first "they know our claims" moment.

**Why this order:** security problems are one-way doors, so they come first. Behaviour is frozen before structure changes, so nothing is lost. And finding the hidden rule (and the notebook's bug) *with* a domain expert turns a cleanup task into trust.

## Build spec: Production-grade async LLM client

- **Goal:** build the reusable LLM client wrapper that every later build in this book uses.
- **Stack:** Python 3.11+ (3.12+ recommended), uv, pydantic v2, pydantic-settings, httpx (or the provider's async SDK), structlog or stdlib logging with JSON output, pytest with pytest-asyncio, ruff, and a type checker.
- **Inputs:** any LLM provider you have access to, and 20 short test prompts with a simple target schema (for example extracting `{name, date, amount}` from 20 synthetic invoices you write).
- **Requirements:**
  1. `LLMClient` protocol with `complete(prompt, schema) -> BaseModel`; one real adapter; one `FakeLLM`.
  2. Provider errors mapped to `TransientError`, `PermanentError` and `ContentError` in the adapter.
  3. Retries only for transient errors: full-jitter backoff, max attempts, a total time budget, and `Retry-After` honoured.
  4. Content errors: one repair attempt that feeds the validation errors back to the model, then `ContentError` is raised.
  5. Per-call timeout; a bounded-concurrency `run_all` using `TaskGroup` and a semaphore.
  6. Settings from the environment (`SecretStr` for keys), failing fast on missing values.
  7. One structured log record per call, with the fields from §6, and no prompt or output text by default.
  8. A token and cost accumulator per run (put prices in config, labelled with their as-of date; don't hard-code them).
- **Acceptance criteria:**
  - [ ] Unit tests (using `FakeLLM`, no network) cover: success; transient, transient, success; a permanent error with no retry; invalid output, then a valid repair; invalid twice → `ContentError`; timeout; concurrency never exceeding the limit (assert using a counter in the fake)
  - [ ] The unit suite runs in under 30 seconds with networking disabled
  - [ ] ruff and the type checker pass with no errors in CI
  - [ ] Running the 20 prompts live produces a JSON log line per call and a summary: success rate, retries, p50/p95 latency, total tokens. **Report your measured numbers in your README**
  - [ ] No secret appears in logs: write a test that sets a fake key and greps the captured log output
- **Stretch:** add a second provider adapter and a fallback policy (primary → secondary on transient exhaustion), previewing Chapter 32.

**Hand this to your coding agent:**
```text
Create a Python package `llmkit` (src layout, uv, Python 3.12). Components:
1) config.py: pydantic-settings Settings with llm_model, llm_api_key: SecretStr, llm_timeout_s, llm_max_concurrency,
   llm_max_attempts, llm_total_budget_s; fail fast on missing required values.
2) errors.py: TransientError, PermanentError, ContentError(validation_errors).
3) client.py: LLMClient Protocol `async complete(prompt: str, schema: type[BaseModel]) -> BaseModel`;
   an adapter for <PROVIDER> that maps HTTP 429/5xx/timeouts -> TransientError, 400/401/403/404/context-length ->
   PermanentError; validates output with schema.model_validate_json; on ValidationError does ONE repair call that
   includes the errors, then raises ContentError.
4) retry.py: full-jitter backoff `random.uniform(0, min(cap, base*2**attempt))`, honours Retry-After, stops on
   max attempts or total budget; retries ONLY TransientError and TimeoutError (asyncio.timeout per call).
5) batch.py: run_all(prompts, schema) using asyncio.TaskGroup + Semaphore(llm_max_concurrency), results in input order.
6) logging: one JSON record per call with request_id, model, prompt_version, latency_ms, tokens_in, tokens_out,
   retries, outcome, schema_valid. Never log prompt/output text or the API key.
7) fake.py: FakeLLM(script) returning dicts or raising exceptions; records calls; tracks max concurrent calls.
Tests (pytest-asyncio, no network): every acceptance scenario listed in my spec, plus a test that the API key never
appears in captured logs. Configure ruff + mypy (strict on src/) and a GitHub Actions workflow running all three.
```

## Mental game

Production craft is a form of respect: for the customer's engineers who'll inherit your code, for the users whose work depends on it, and for your future self debugging it in a hurry. It can feel slower in the moment. Usually it isn't, because the time you save by skipping tests and structure comes back several times over in debugging. Build the habit now, in your own projects, so that under deadline pressure at a customer site good structure is your default, not an extra.

## Interview corner

1. **"How would you test code that calls an LLM?"**
   *Testing:* the deterministic/probabilistic split.
   *Outline:* inject the LLM behind an interface; use fakes for unit tests of your own logic (retries, parsing, rules, error paths); contract tests against saved real responses; recorded integration tests; a few live smoke tests; evals for quality, run separately. Never assert exact model text in unit tests.

2. **"You need to process 10,000 documents with an LLM. How do you structure the code?"**
   *Testing:* concurrency and failure handling.
   *Outline:* async with bounded concurrency (a semaphore) tuned to rate limits; a timeout per call; classify errors and retry only transient ones, with jitter; make work idempotent and checkpointed so a crash can resume; validate outputs; log per call; record a cost and latency summary. For very large batches, consider a queue and workers, or a provider batch API (Chapters 06 and 31).

3. **"What's wrong with wrapping every LLM call in a retry loop?"**
   *Testing:* error taxonomy.
   *Outline:* permanent errors don't heal (wasted cost and latency); non-idempotent operations can duplicate side effects; without jitter, synchronised retries amplify overload; without a total time budget, users wait forever; retries hide trends unless you measure them.

4. **"How do you handle secrets and configuration in a customer deployment?"**
   *Testing:* security hygiene.
   *Outline:* config in the environment (Twelve-Factor); one typed settings object that fails fast; secrets from the customer's secret manager; `SecretStr` and redaction; never in Git or logs; rotate on any exposure; thresholds and model names as config, not code.

5. **"You inherit a messy notebook prototype that works. What do you do?"**
   *Testing:* judgement and safety.
   *Outline:* contain security risks first; characterise the behaviour with recorded inputs and outputs; extract into layers with tests, preserving hidden business rules and recording decisions; verify against the characterisation tests; review discrepancies with a domain expert instead of silently "fixing" them.

6. **"What would you log for each LLM call, and what would you never log?"**
   *Testing:* observability with privacy.
   *Outline:* request ID, model, prompt version, latency, tokens, retries, outcome class, validation result. Not raw prompts or outputs with personal data, not secrets; samples only in a redacted, access-controlled, retention-limited store.

7. **"When would you *not* use asyncio?"**
   *Testing:* not being dogmatic.
   *Outline:* CPU-bound work (use processes); simple scripts or batch jobs where sync code plus a thread pool is clearer; codebases or teams built on sync stacks, where async would add risk; and wherever sync-only libraries would block the loop.

## Checklist

- [ ] I can sketch the domain / adapters / services / entrypoints layout and explain why each layer exists.
- [ ] Every LLM call in my code returns a typed object or raises a typed error.
- [ ] I know when to use strict validation and when lax coercion is fine.
- [ ] My config comes from the environment, my secrets from a secret manager, and nothing sensitive is logged.
- [ ] I can write a bounded-concurrency `TaskGroup` pattern with per-call timeouts from memory.
- [ ] I classify errors as transient, permanent or content before deciding on retries.
- [ ] My unit tests use a fake LLM and run in under a minute without network.
- [ ] I've completed the build spec and recorded my measured numbers.

## Key takeaways

- FDE code lives on after you leave, so write it for **the customer engineer at 2 a.m.**
- **Layer the code:** pure domain logic, adapters that hide vendors, thin entrypoints, one settings object.
- **Parse at the boundaries:** every LLM output becomes a typed object or a typed error. Choose strict or lax validation deliberately.
- **Config lives in the environment, secrets in a secret manager**, and the codebase should be safe to open-source at any moment.
- **asyncio with TaskGroup, timeouts and semaphores** is the core pattern for LLM I/O. Never block the event loop.
- **Classify errors before retrying:** backoff with jitter for transient errors, fail fast on permanent ones, bounded repair for content errors.
- **Test your logic deterministically with fakes; measure model quality with evals**, and keep the two separate.

## Answers to "Pause and think"

**(1) Boundaries in a RAG service.** (a) The incoming API request (question text, user identity, filters). (b) Documents at ingestion (file type, size, encoding, extracted metadata). (c) Retrieved chunks and their metadata from the vector store (especially permission tags). (d) Configuration at startup. Also outputs to downstream systems, and tool-call arguments in agents.

**(2) Which layer catches what.** (a) A renamed provider field: **contract tests** (saved responses validated against your schema) and the **live smoke test** on deploy. (b) Lower answer quality after a prompt change: **evals**, not unit tests. (c) Retrying a 401: a **unit test** with a fake that raises `PermanentError` and asserts there was exactly one call.

## What's next

Chapter 06 takes this client and puts it behind real services: REST APIs, streaming responses, authentication, background jobs and webhooks, the surfaces through which a customer's systems and users actually reach your AI.

## Sources

- [uv documentation (Astral)](https://docs.astral.sh/uv/): uv's self-description, universal lockfile, Python version management, and the tools it replaces. Read this session (page dated Mar 2026).
- [ruff documentation (Astral)](https://docs.astral.sh/ruff/): "An extremely fast Python linter and code formatter, written in Rust." Read this session.
- [The Twelve-Factor App, "III. Config"](https://12factor.net/config): the definition of config, storing config in environment variables, strict separation, the open-source litmus test. Read this session.
- [Pydantic Settings documentation](https://docs.pydantic.dev/latest/concepts/pydantic_settings/): loading settings from environment variables or secrets files with `BaseSettings`. Read this session (it redirects to pydantic.dev/docs/validation/latest/concepts/pydantic_settings/).
- [Python documentation, "Coroutines and Tasks"](https://docs.python.org/3/library/asyncio-task.html): `asyncio.TaskGroup` semantics (cancelling remaining tasks, ExceptionGroup), `asyncio.timeout`, both added in 3.11. Read this session (docs for 3.15.2).
- [Python 3.15.0 release page](https://www.python.org/downloads/release/python-3150/): release date 9 Oct 2026, headline features, the note that 3.15.2 supersedes it. Read this session.
- [structlog documentation](https://www.structlog.org/en/stable/): structlog's description as a production-ready logging solution. Read this session (release 26.1.0).
- [AWS Architecture Blog, "Exponential Backoff And Jitter"](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/): the argument for adding jitter to backoff, and the "Full Jitter" algorithm. ⚠ unverified link: the article body didn't load this session; claims are from search summaries.
- [tenacity API reference](https://tenacity.readthedocs.io/en/latest/api.html): `wait_random_exponential` as the Full Jitter implementation. ⚠ unverified link: not opened this session; claim from search summaries.
- **Code verification:** the concurrency, retry and timeout snippet was run on Python 3.14.6 with a fake LLM (10 prompts, simulated 429s every third call: all results correct and in order, 14 total calls; a permanent error surfaced with no retry). The validation snippet was run on pydantic 2.14.4 (4 field errors reported; lax mode coerced `"48250.50"` to a float). The `LLMClient` protocol and `FakeLLM` snippet was run on pydantic 2.14.4 (a scripted exception raised, then a scripted response validated; 2 calls recorded). All were run in this session. The `Settings` snippet was not run, because pydantic-settings wasn't installed in the test environment ⚠ Verify.
