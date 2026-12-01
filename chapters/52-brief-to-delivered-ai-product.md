# Chapter 52: From Client Brief to Delivered AI Product: The End-to-End Playbook

> **In one minute:** A client tells you how their business works and what they want. Your job, as an independent FDE or inside any organisation, is to turn that conversation into a working AI product they can use and run: a clear problem, a system design, the workflow and logic, a backend, a frontend, an evaluation plan, a deployment in the right place, operations after go-live, and a clean handover. This chapter is the playbook for that whole journey, from scratch to delivery. It brings the book's chapters together into one repeatable method: capture the brief, **translate each requirement into an AI task type**, map task types to proven patterns, choose a sensible default stack, design the logic, backend and frontend, deliver in gated phases, deploy into the client's own environment, operate it, and fix the problems that predictably appear. It also covers what independents must handle themselves: proposals, pricing models, contracts and IP, who owns the cloud accounts and keys, data-protection roles, warranty, support and tax. One measurement shows where your judgement matters most. A local model mapped 20 requirement sentences from a fictional logistics client to task types and **agreed with an expert labelling on only 10 of 20**. Most of its errors (**7 of 10**) pushed requirements into "automate an action", and it **never once** picked "this isn't an AI problem": all 3 of those requirements went to automation too. Tools can draft the mapping. The FDE decides it.

**You will be able to:**
- Run a client brief so you capture the process, the pain, the data, the constraints and the money, not just a wish list.
- Translate each requirement into a task type and a proven pattern, and recognise the "not AI" cases.
- Produce a complete solution design: architecture, workflow and logic, backend, frontend, data, security, evaluation, cost and deployment.
- Deliver from scratch to production in gated phases, and deploy into the client's environment with environments, CI/CD and rollback.
- Operate the system after go-live, fix the common problems, and hand over cleanly.
- As an independent FDE, handle the proposal, pricing model, contract, IP, account ownership, data roles, warranty and support.

**Key terms:**
- **Client brief:** the client's description of their business, process, pain and wishes, before any design.
- **Requirement translation:** turning each business statement into a task type, a pattern, data needs and a success measure.
- **Task type:** the kind of work AI would do: extract, answer, draft, classify, analyse data, automate an action, voice, forecast, or not AI at all.
- **Non-functional requirements (NFRs):** how well the system must work: users, latency, availability, languages, residency, privacy, budget, audit.
- **Reference architecture:** the standard layers of an AI product: channel, API, orchestration, AI services, data, integrations, observability and security.
- **Thin slice:** one narrow use case built end to end, from input to user to evaluation (Chapter 02).
- **Environments:** separate development, staging and production deployments.
- **Day-two operations:** running the system after go-live: monitoring, evals, cost, updates, incidents, support.
- **Statement of work (SOW) / master service agreement (MSA):** the contracts for a specific project, and the general terms under which projects run (Chapter 39).
- **Pre-existing IP:** tools and code you owned before the project (your accelerators), usually licensed to the client rather than transferred.

## Mind map

```mermaid
mindmap
  root((Brief to delivered product))
    Capture
      Process and actors
      Pain and money
      Data and systems
      Constraints and NFRs
    Translate
      Task types
      Patterns
      Not AI cases
      Success measures
    Design
      Reference architecture
      Workflow and logic
      Backend
      Frontend and UX
      Data and security
      Eval and cost
    Deliver
      Proposal and SOW
      Discovery
      POC thin slice
      Pilot
      Production
    Deploy
      Client owned cloud
      Environments
      CI CD and IaC
      Go live and rollback
    Operate
      Monitoring and evals
      Cost and updates
      Support and incidents
    Independent FDE
      Pricing model
      Contract and IP
      Accounts and keys
      Data roles
      Warranty and tax
```

## Why this matters for an FDE

Clients rarely arrive with a specification. They arrive with a story: "Our clerks spend all day retyping invoices." "Customers keep calling about their shipments." "We want AI like our competitor's." The value an FDE adds starts in the first conversation, when that story becomes a precise design that's buildable, measurable and safe, and it ends only when the client's team is running the system without you.

For an **independent** FDE, everything in this book applies, plus everything a company normally provides: the legal paper, the pricing, the accounts, the security reviews, the support promise and the invoices. Getting those wrong can cost more than a bad model choice. For an FDE **inside an organisation**, the same method makes you the person who can take any business problem and come back with a credible plan, which is the role's core value (Chapter 01).

> **Common misconception:** "The client told me what they want, so I build that." → Clients describe symptoms and solutions they've seen elsewhere. In our experiment, even a model asked only to *classify* requirements turned workflow problems into "automate it" proposals, and it never suggested a non-AI fix. Three of the 20 requirements were better solved by an integration, a form or a process change. Translation needs judgement, and judgement is the job.

## 1. Capture the brief: what to learn in the first conversations

**Core idea:** in the first one or two meetings, learn the business process, the pain and its cost, the data and systems, the constraints and the decision-makers. Don't design yet (Chapter 38).

**The brief-capture checklist:**

| Area | Questions | Why it matters |
|---|---|---|
| **Business and goal** | What does the business do? What outcome do you want (cost, speed, revenue, quality, compliance)? Why now? | The success measure and the budget come from here |
| **Process** | Walk me through one real case, start to finish. Who does what, with which tool? Where does it wait? | Finds the real bottleneck (Chapter 38's touch vs cycle time) |
| **Pain and cost** | How long does it take? How many per day? What happens when it goes wrong? | Volume and value for the business case (Chapter 39) |
| **Users** | Who will use it? How many? Which languages? Which devices and channels (web, mobile, WhatsApp, Teams, email, phone)? | Frontend, channel, NFRs |
| **Data** | Where does the information live? Formats (PDF, scans, spreadsheets, databases)? Who owns it? Can we get a sample this week? | Feasibility and access (Chapters 07, 41) |
| **Systems** | Which systems must it read from or write to? Do they have APIs? | Integration effort, often the biggest (Chapter 09) |
| **Constraints** | Where may data be processed? Regulations? Security rules? Budget range? Deadline? | Architecture and deployment choices (Chapters 08, 33) |
| **People** | Who decides? Who will run it after you leave? Who are the sceptics? | Stakeholders and handover (Chapters 02, 40) |
| **Past attempts** | What have you tried? What went wrong? | Avoids repeating failures |

**End the first meeting with three agreements:** a sample of real data, a second session to watch the work (shadowing), and a name for the person who decides.

## 2. Translate requirements into task types and patterns

**Core idea:** each business statement becomes one task type. Each task type has a proven pattern, typical components, an evaluation metric and known risks. This mapping is the heart of turning a brief into a design.

**The translation table:**

| Task type | Typical client sentence | Pattern | Key components | How you'll measure it | Main risks | Chapters |
|---|---|---|---|---|---|---|
| **Extract** | "We retype data from invoices / forms / photos" | Document pipeline: classify → OCR or text layer → schema extraction → validation → human review of low-confidence fields | OCR, structured output, validators, review UI | Field-level accuracy per document type; review rate | Phone photos, handwriting, fabricated fields | 14, 18 |
| **Answer** | "Staff keep asking the same questions about our rules / products" | RAG with citations | Ingestion, chunking, hybrid retrieval, reranker, version and permission filters | Correctness and citation accuracy on a golden set, per segment | Missing or stale documents, permissions | 15–17 |
| **Draft** | "Someone has to write the reply / summary / quotation" | Generation with templates, grounded in data, human edits before sending | Prompt templates, data lookups, guardrails, edit-and-send UI | Draft acceptance rate; edit distance; factual errors | Wrong commitments; tone | 13, 29, 36 |
| **Classify / route** | "Every email must go to the right team" | Classifier (small model, embeddings head, or LLM) with confidence routing | Labels, a classifier, a fallback queue | Accuracy per class; misroute cost | Rare classes; drift | 19, 23 |
| **Analyse data** | "Managers want to ask how many X per Y" | Governed metrics + text-to-SQL for the long tail, read-only | Semantic layer, SQL validator, read-only replica | Execution accuracy on known questions | Silent wrong numbers | 36 |
| **Automate an action** | "It should update / book / send / pay automatically" | Workflow with limits, approvals and idempotency; an agent only where the steps vary | Policy engine, durable workflow, audit | End-state correctness; duplicate rate | Wrong or duplicate actions | 22–25, 36 |
| **Voice** | "Customers call to ask…" | Streaming STT → intent/tools → templated answers → TTS, with handoff | Telephony, STT/TTS per language, verification | Per-language WER; task success; containment | Latency; misheard terms | 21, 37 |
| **Forecast / anomaly** | "Predict next quarter…", "flag unusual…" | Classic ML or statistics on history; an LLM only to explain | Feature data, a model, monitoring | Forecast error; precision/recall | Treating it as an LLM problem | (outside this book's LLM focus) |
| **Not AI** | "Systems don't match", "approvals are slow", "update X when Y happens" | Integration, a form change, a rule, a process fix | APIs, events, workflow rules | Time saved | Overbuilding with AI | 07, 09, 38 |

**What we measured.** We wrote 20 requirement sentences for a fictional logistics company and labelled each with one task type. Then a local model (Qwen2.5-3B, temperature 0) mapped each sentence to the nine types, given the descriptions above.

| Result | Value |
|---|---|
| Agreement with our labels | **10/20** |
| Errors that went to "automate an action" | **7 of 10** |
| "Not AI" requirements recognised | **0 of 3** (all three went to "automate an action") |

Examples of disagreements: "Our clerks retype consignment numbers… from scanned invoices" → *automate* (we: *extract*); "Managers want to ask how many shipments were delayed per route" → *answer* (we: *analyse data*, which needs SQL on numbers, not document retrieval); "Our two systems don't share customer IDs" → *automate* (we: *not AI*, a data-integration fix).

**What it teaches** (one small model, our own labels; some sentences are genuinely ambiguous, for instance phone queries could be voice *or* an answer bot):
- **An LLM can draft the mapping, and you must review every line.** Here it agreed only half the time.
- **The systematic bias is toward "automate it",** exactly the instinct that produces over-engineered, risky designs (Chapter 34's ladder).
- **The "not AI" call is yours.** The model never made it. Many of the highest-value recommendations in an engagement are non-AI fixes (Chapter 38's mandatory discharge summary).

**Practice:** for every requirement, write one line: *task type → pattern → data needed → success measure → biggest risk*. That table *is* your design's skeleton.

## 3. Non-functional requirements: how well it must work

**Core idea:** NFRs decide the architecture as much as the features do. Capture them explicitly, with numbers where possible.

| NFR | Question | Design impact |
|---|---|---|
| Users and volume | How many users? Requests per day, peak hour? | Capacity, cost, quotas (Chapters 31, 34) |
| Latency | Live during a call, or batch overnight? | Streaming, model size, caching (Chapter 31) |
| Availability | What if it's down for an hour? | Fallbacks, degraded modes (Chapter 32) |
| Languages | Which languages and scripts? Code-mixed? | Models, embeddings, per-language evals (Chapters 11, 15, 21) |
| Data location | Must data stay in India or in their tenant? | Region, provider, self-hosting (Chapters 08, 20, 33) |
| Privacy | Personal or health data? Who may see what? | Minimisation, permissions, retention, deletion (Chapter 33) |
| Security | Their security rules? Pen test? | Threat model, controls (Chapter 30) |
| Budget | Monthly running budget? Build budget? | Model choice, caching, batch (Chapter 31) |
| Audit | Must decisions be explainable and logged? | Audit logs, citations, human approval (Chapters 25, 29) |
| Integration | Which systems, which direction? | Connectors, contracts (Chapters 06, 09) |
| Who runs it | Their IT team? Your support? | Stack choice (choose what they can operate), handover |

## 4. The reference architecture

**Core idea:** almost every AI product you'll deliver fits the same layers. Draw them, then fill each layer with the simplest component that meets the requirements.

```mermaid
flowchart TB
    subgraph Channels["Channels / frontend"]
      WEB["Web app<br/>(review, chat, dashboards)"]
      MSG["Teams / WhatsApp / email"]
      VOICE["Phone (optional)"]
    end
    subgraph Backend["Backend (client's cloud)"]
      API["API service<br/>auth, validation, jobs"]
      ORCH["Orchestration<br/>workflow / agent, state, approvals"]
      Q["Queue + workers<br/>(batch, retries)"]
    end
    subgraph AI["AI services"]
      GW["LLM gateway<br/>keys, limits, fallback"]
      LLM["Hosted model (regional)<br/>or self-hosted"]
      OCR["OCR / STT / embeddings"]
      GRD["Guardrails"]
    end
    subgraph Data["Data"]
      DB["Postgres<br/>+ pgvector"]
      OBJ["Object storage<br/>(documents)"]
    end
    subgraph Ops["Ops"]
      OBS["Tracing, evals, dashboards"]
      SEC["Secrets vault, identity"]
    end
    SYS["Client systems<br/>(ERP, CRM, accounting)"]
    WEB --> API
    MSG --> API
    VOICE --> API
    API --> ORCH --> GW --> LLM
    ORCH --> OCR
    ORCH --> GRD
    ORCH --> Q
    ORCH --> DB
    API --> OBJ
    ORCH --> SYS
    API --> OBS
    SEC -. "secrets, auth" .-> API
```

## 5. Choosing the stack: sensible defaults

**Core idea:** choose boring, well-supported technology the client's team can run, and change a default only for a stated reason. Product names and versions change, so check current docs (Appendix H, as of Nov 2026).

| Layer | Default for most client projects | When to change it | Chapters |
|---|---|---|---|
| Backend language | **Python** with typed code, tests, a FakeLLM for tests | The client's team is strong in another language they'll maintain (TypeScript, Java, .NET) | 05 |
| API framework | **FastAPI** + Pydantic; 202 + job resources for long tasks; idempotency keys | The client mandates another framework | 06 |
| Orchestration | **Plain code / a workflow**; a graph runtime (e.g. LangGraph) when you need state, checkpoints and approvals | Steps vary per case and an agent adds measured value | 22–25 |
| Background work | A queue with workers (a managed cloud queue, or a database-backed or Redis-backed job queue) ⚠ Verify options | Very low volume (in-process tasks may do) | 06, 37 |
| Database | **Postgres** (managed) + **pgvector** | Very large scale, or an existing search engine to reuse | 15 |
| Documents | Cloud object storage in the client's account | — | 07, 18 |
| Models | A hosted model in the required region, behind your own client wrapper and a gateway; small models for narrow tasks | Residency or air-gapped → self-hosted (vLLM) | 12, 20, 32 |
| OCR / speech | A cloud document or speech service where languages fit; open tools for local or simple cases | Language or residency gaps | 18, 21 |
| Frontend | **Inside the tool users already use** (Teams, WhatsApp, email) where possible; otherwise a simple web app (e.g. React/Next.js with TypeScript) ⚠ Verify current versions | Prototypes: a quick internal UI framework is fine, but don't ship it as the product without review | 09, 40 |
| Auth | The client's identity provider via OIDC (Entra ID, Google Workspace, Okta) | Small clients without an IdP: a managed auth service ⚠ Verify | 09 |
| Hosting | **The client's cloud account:** containers on a managed container service + managed Postgres; IaC (Terraform) and CI/CD | Small clients with no cloud team: a simpler platform-as-a-service, still in an account the client owns | 08 |
| Observability | OpenTelemetry traces + an LLM observability tool or the client's APM; error tracking | — | 28 |
| Evals | Datasets and graders in the repo (`evalkit`), with a CI gate | — | 27, 32 |

**Two rules that matter more than any product choice:**
1. **The client owns every account:** cloud subscription, model-API keys, domain, code repository, data. You get delegated, least-privilege access. Never run a client's production on your personal account or card (§11).
2. **Choose what the client can operate after you leave.** A slightly less elegant stack their team understands beats a clever one nobody can maintain (Chapter 40).

## 6. Workflow and logic design

**Core idea:** write the system's behaviour as a sequence of steps with clear decision points: what's deterministic, where an AI model is used, how its output is checked, and what happens when confidence is low or something fails.

**The logic checklist for every AI step:**
1. **Input:** where it comes from; how it's validated; untrusted or trusted (Chapter 30).
2. **Deterministic first:** rules, lookups, validations, calculations in code, never in a prompt (Chapters 22, 36).
3. **The AI call:** the prompt version, structured output schema, model, temperature, max tokens (Chapters 13, 14).
4. **Checks on the output:** schema validation, business rules, grounding and citations, guardrails (Chapters 14, 16, 29).
5. **Confidence routing:** above the threshold, proceed; below, human review; invalid, retry once, then escalate (Chapters 14, 18).
6. **Side effects:** only after checks, with idempotency keys and audit; approvals above limits (Chapters 25, 36).
7. **Failure paths:** timeouts, retries, fallback model, degraded mode (Chapter 32).
8. **Logging:** a trace with versions; no raw personal data (Chapters 28, 33).

```mermaid
sequenceDiagram
    participant U as User / channel
    participant A as API
    participant W as Workflow
    participant M as Model (via gateway)
    participant R as Rules + validators
    participant H as Human review
    participant S as Client system
    U->>A: submit item (document, question, request)
    A->>W: create job (idempotency key)
    W->>R: deterministic checks first
    W->>M: AI step with schema and version
    M-->>W: structured output
    W->>R: validate, ground, guardrails
    alt high confidence and valid
        W->>S: write result (idempotent, audited)
    else low confidence or invalid
        W->>H: review queue with evidence
        H-->>W: approve or correct
        W->>S: write approved result
    end
    W-->>U: status, result, sources
```

## 7. Backend design

**What the backend must provide:**
- **API contract:** endpoints, request and response schemas, error format, and auth (Chapter 06). Long-running work returns 202 with a job ID. Every write accepts an idempotency key.
- **Data model:** the core tables, typically users and roles, cases or items, documents (with version and source), extraction results with confidence, reviews and decisions, audit events, feedback, and eval cases.
- **Jobs and queues:** background workers for ingestion, extraction and batch tasks; retries with backoff; a dead-letter queue (Chapter 37).
- **Integrations:** connectors to client systems behind interfaces, so a system change touches one module (Chapter 09). Read-only first; writes only with approval and idempotency.
- **Security:** auth from the client's identity provider, role checks on every endpoint, permission filters in retrieval, secrets in a vault, encryption, rate limits (Chapters 09, 30).
- **Configuration and versions:** prompts, models, thresholds and guardrail settings as versioned configuration, captured in a release manifest (Chapter 32).
- **Tests:** unit tests with a FakeLLM, contract tests for integrations, eval suites in CI (Chapters 05, 27).

## 8. Frontend and UX for AI products

**Core idea:** the interface decides whether people trust and adopt the system (Chapter 40). AI interfaces need patterns ordinary apps don't.

**AI-specific UX patterns:**
- **Show the evidence:** citations, source snippets, the extracted field next to the document region it came from.
- **Show uncertainty honestly:** confidence markers, "needs review" states, a "no answer found" path rather than a guess (Chapter 29).
- **Edit before it counts:** drafts and extracted data are editable before they're sent or saved. Approvals are explicit (Chapter 25).
- **Fast first response:** stream answers; show progress for long jobs (Chapter 31).
- **Feedback in one click:** thumbs up/down with an optional reason, linked to the trace (Chapter 28).
- **A clear human route:** escalate to a person, with context (Chapter 35).
- **Language and accessibility:** the user's language, readable on the devices they actually use; plain wording.
- **Admin screens:** document management (upload and re-index), review queues, settings, usage and cost, eval results.

**Choosing the frontend:** if users live in Teams, WhatsApp or email, meet them there (Chapter 09); adoption is easier. Build a web app when you need review queues, side-by-side document views or dashboards. Keep prototype UIs as prototypes unless they've been reviewed for security, accessibility and maintainability.

## 9. Delivering from scratch: phases and deliverables

**Core idea:** use Chapter 02's gated lifecycle, scaled to the client's size. Every phase ends with a deliverable the client signs off and a go, re-scope or stop decision.

| Phase | Typical length (small–mid client) | What you do | What you deliver | Gate |
|---|---|---|---|---|
| **0. Proposal** | Days | Brief, sample data, rough scope, risks, pricing model | Proposal + SOW draft (§11) | Signed SOW |
| **1. Discovery** | 1–2 weeks | Interviews, shadowing, data audit, baseline, requirement translation (§1–3) | Discovery report: ranked use cases, baseline, NFRs, risks, non-AI fixes | Use case and success metrics agreed |
| **2. Design** | Within discovery or +1 week | Architecture, logic, stack, data flow, eval plan, cost estimate (§4–8) | Design doc (Chapter 34 template), data-flow diagram, eval plan | Design approved; access in place |
| **3. POC / thin slice** | 2–4 weeks | One use case end to end on real data, with evals | Working slice, eval report, shortcuts list | Eval thresholds met |
| **4. Pilot** | 3–6 weeks | Real users, controls, telemetry, guardrails, security review | Pilot report with a measured effect and uncertainty; PRR | Business metric met; sign-offs |
| **5. Production** | 1–3 weeks | Hardening, rollout, runbooks, training | Production system, runbooks, training material | Go-live checklist passed |
| **6. Handover and support** | 1–2 weeks + warranty | Handover by doing; warranty period; optional support retainer | Handover pack (Appendix D15), impact report | Acceptance signed |

*(Lengths are rough planning ranges for a small or mid-size client, not benchmarks. Size your own from discovery.)*

## 10. Deployment: where, how, and how it runs

**Where to deploy:**
- **Default: the client's cloud account,** in the region their data rules require (Chapter 08). They own it, pay for it, and control access. You deploy with least-privilege, time-limited access.
- **On-premises or air-gapped:** self-hosted models and services on their hardware (Chapter 20).
- **Your own hosted service (SaaS)** only if you're deliberately offering a product, with contracts, security certifications and data agreements to match (Chapters 33, 35). That's a different business from project delivery.

**How to deploy:**
1. **Environments:** development, staging (a production-like copy with masked or synthetic data) and production.
2. **Infrastructure as code** (Terraform) for networks, databases, storage, container services and secrets, reviewed and versioned (Chapter 08).
3. **CI/CD:** on every change, run tests and evals; build container images; push to the client's registry; deploy to staging; promote to production after the gate (Chapter 32).
4. **Database migrations** run as a controlled step, with backups taken first.
5. **Secrets** live in the client's vault; managed identities where possible. No keys in code or CI logs.
6. **Release manifest** (prompt, model, index, guardrails), canary or staged rollout, and one-command rollback (Chapter 32).

**The go-live checklist** (the PRR of Chapter 40, in short): evals pass per segment · guardrail rates measured · security findings closed or accepted · privacy sign-off · dashboards and alerts live · runbooks written · fallback tested · backups and restore tested · users trained · support route announced · rollback rehearsed.

**How it works in production (day two):**
- **Monitoring:** latency, errors, cost, quality signals, feedback, drift, per segment (Chapter 28).
- **Evaluation:** sampled judging, a monthly golden-set refresh, failures turned into eval cases (Chapters 27, 28).
- **Change:** every prompt, model or index change goes through the CI gate and a canary (Chapter 32).
- **Model lifecycle:** watch provider deprecations; re-run the bake-off before switching (Chapter 12).
- **Cost:** a monthly unit-cost review, caching hit rates, budgets (Chapter 31).
- **Support:** an agreed response time, a ticket route, an incident process with postmortems (Chapters 32, 42).
- **Data:** retention jobs, deletion requests, a quarterly deletion test (Chapter 33).

## 11. If you're an independent FDE: the business side

*This section is practical guidance, not legal or tax advice. Use a lawyer for contracts and a chartered accountant for tax.*

**Proposal and SOW:** problem, approach, phases with deliverables and gates, assumptions (data access dates, client staff time for labelling and reviews), what's out of scope, acceptance criteria on agreed eval sets, the change process, timeline and fees (Chapter 39's SOW points).

**Pricing models (no figures; set your own from your market research, Chapter 46):**
- **Fixed price per phase:** good for discovery and POC with a clear scope; protect yourself with explicit assumptions and a change process.
- **Time and materials:** good when scope is uncertain; report time transparently.
- **Retainer for support and improvement** after go-live: a defined response time and monthly hours.
- **Pass-through running costs:** cloud and model-API costs are billed to the client's own accounts, not marked up through yours, unless you're explicitly reselling.

**Contract essentials:**
- **IP:** typically the client owns the custom deliverables. You keep your **pre-existing tools** (your accelerators from this book's build specs) and license them to the client. Write this down.
- **Confidentiality and data:** under India's DPDP framework, the client is usually the Data Fiduciary and you act as a Data Processor; put the processing terms in writing (Chapter 33).
- **Liability and warranty:** a liability cap; a defined warranty period for fixing defects against the acceptance criteria; what's excluded (for example, changes in provider models after handover, which go to the support retainer).
- **Acceptance:** acceptance on agreed eval sets and checklists, not on "accuracy" in general (Chapter 39).
- **Payment:** invoices tied to phase gates; clear payment terms.
- **Portfolio rights:** permission to describe the work at the pattern level, without client data or names unless agreed (Chapter 47).

**Accounts, access and continuity:**
- The client creates and owns the cloud account, model-API account, repository and domain. You get named, least-privilege, time-limited access (Chapter 41).
- Keep everything in their repository and documentation from day one, so the client isn't dependent on you as a single point of failure.
- Use your own development environment with synthetic data. Keep client data only in client systems (Chapters 33, 41).

**Tax, registration and insurance:** registration and tax obligations (for example GST registration and invoicing rules in India) depend on your situation and turnover ⚠ Verify with a chartered accountant. Consider professional indemnity insurance for errors and omissions ⚠ Verify availability and terms. Keep records of contracts, invoices and approvals.

## 12. Problems you'll meet, and how to fix them

| Problem | Symptom | Likely cause | Fix | Chapters |
|---|---|---|---|---|
| Data is messier than promised | Pipelines break; accuracy collapses on real data | Duplicates, missing IDs, scans, mixed formats | Data audit in discovery; quality gates with quarantine; scope by data readiness | 07, 18, 38 |
| Access takes weeks | Nothing to build on | Approvals, vendor checks, IT queues | Start requests in the proposal phase; work on synthetic data meanwhile; a fallback scope | 41 |
| Demo worked, real users don't trust it | Low usage after week 2 | Wrong workflow fit, no evidence shown, errors | Put it in their tool; show citations and confidence; fix friction fast; champions | 40 |
| Fabricated or wrong fields | Plausible but false values | The model fills gaps | Nullable schemas; validators; existence checks; human review | 14 |
| "It got worse" | Complaints, falling quality | Missing documents, traffic mix, provider change | Read traces; per-segment metrics; the failure-to-eval loop | 28 |
| Too slow | Users wait; calls drop | Large model, long prompts, no streaming | Stream; cache prefixes; smaller model for easy cases | 31 |
| Bills spike | A cost alert | Prompt growth, cache regression, agent loops | Unit-cost telemetry; budgets; step limits | 31 |
| Provider outage or deprecation | Errors; a model retirement notice | External dependency | Gateway, fallback, degraded mode; bake-off before switching | 12, 32 |
| Prompt injection via documents | Odd actions or outputs | Untrusted text with tool access | Tool-less extraction; allowlists; approvals | 30 |
| Client wants "100% accuracy" | An impossible acceptance criterion | Misunderstanding of probabilistic systems | Agree measured thresholds per segment, plus human review where errors matter | 27, 39, 42 |
| Scope creep | Endless additions | No change process | Change requests with trade-offs; a Phase 2 backlog | 39 |
| Legacy system without an API | Can't integrate | Old software | Exports and imports; read-only DB access; semantic-locator automation as a last resort | 09, 26 |
| Personal data in logs | Found in an audit | Debug logging | Redaction before spans; a CI test with planted PII | 28, 33 |
| Single point of failure (you) | The client can't change anything without you | No documentation or handover | Their repo, runbooks, handover by doing, a support retainer | 40 |
| Late payments (independent) | Invoices unpaid | No milestone terms | Invoices tied to gates; clear payment terms; pause rules in the contract | §11 |

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Starting point | **Capture the brief + translate requirements** | Build what was asked | Always | Never | Solving the wrong problem; over-automation |
| Task mapping | **Your review of every line (LLM may draft)** | Accept an LLM's mapping | Always | Never | 10/20 agreement; "not AI" cases missed (0/3) |
| Stack | **Boring defaults the client can run** | The newest tools | Most projects | A stated requirement demands it | Unmaintainable systems after handover |
| Hosting | **The client's own cloud account** | Your account | Project delivery | You're deliberately running a SaaS product, with matching contracts | Ownership disputes, security and continuity risk |
| Frontend | **Inside users' existing tools** | A new app | Simple interactions | Review queues, document views, dashboards | Low adoption |
| Delivery | **Gated phases with signed deliverables** | Big-bang delivery | Always | Never | Late surprises; payment disputes |
| Contract (independent) | **IP, data roles, acceptance, warranty and payment terms written down** | A handshake | Always | Never | Disputes, unpaid invoices, liability exposure |

## Godavari Freight: an independent engagement, from brief to delivery

*Godavari Freight and everyone in it are fictional.*

A mid-size logistics company in Maharashtra contacts you directly. The owner's brief: "We want AI. Our clerks retype invoices all day, customers keep calling about shipments, and managers wait days for reports."

**Capture (week 0):** you run the brief checklist (§1). Three clerks process about 600 vendor and customer documents a day; most are emailed PDFs, some are phone photos. Shipment-status calls peak in the morning. Reports come from a spreadsheet the IT person updates weekly. Data must stay in an Indian cloud region. There's no in-house AI team. The IT person, Nikhil, will run the system.

**Translate (§2):** you map their 20 requirements (the ones in our experiment). A local model's draft mapping agrees with you on only half, so you correct it line by line. The result: **extract** (invoice data into accounting), **voice/answer** (shipment status, Phase 2, after a WhatsApp/telephony review), **analyse data** (governed metrics for managers), and **three non-AI fixes**: a shared customer ID between two systems, a credit-note approval workflow, and an event-driven status update. The owner is surprised that you recommend three things that aren't AI. He's also relieved: two of them can be done in a week.

**Proposal (§11):** a fixed-price discovery and invoice-extraction POC, then time-and-materials for the pilot, then a support retainer. The client owns the cloud subscription, the model-API account and the repository. The SOW states acceptance as field accuracy on 200 labelled invoices, with a human-review rate target, and sets out your pre-existing tools licence.

**Design and build (§4–8):** FastAPI + Postgres/pgvector + object storage on a managed container service in the client's Indian-region subscription; text-layer extraction for digital PDFs, OCR for photos, schema extraction with validators; a review web app showing each field beside the document; export into the accounting system through its import format; telemetry and an eval suite from day one.

**Deploy and operate (§10):** staging and production environments via Terraform and CI/CD in the client's repository; a go-live checklist; Nikhil runs the second release himself. In month two, a cost alert traces to a prompt change that broke prefix caching (Chapter 31), and is fixed within a day using the runbook.

**Handover:** the impact report shows clerk hours freed per day as a range (Chapter 39), plus the review rate by document type. Phase 2 (shipment-status voice and WhatsApp) is proposed with a legal and channel review first. The owner signs the support retainer.

## Build spec: Your brief-to-delivery kit

- **Goal:** build a reusable kit that turns any client brief into a signed design and a deployable skeleton.
- **Deliverables:**
  1. A **brief-capture template** (§1 checklist) and an **NFR sheet** (§3).
  2. A **requirement-translation sheet:** requirement → task type → pattern → data → success measure → risk → chapter, plus a script that asks an LLM for a draft mapping and highlights every line for your review (track your agreement rate).
  3. A **solution-design template:** reference architecture (Mermaid), the logic checklist per AI step (§6), backend API and data model, frontend screens, security, eval plan, cost estimate (Chapters 31, 34).
  4. A **starter repository** (template): FastAPI service, Pydantic schemas, a job queue, Postgres + pgvector migrations, a FakeLLM, `evalkit`, OpenTelemetry tracing, a review UI skeleton, Dockerfile, Terraform modules for one cloud, CI/CD with tests and an eval gate.
  5. A **deployment runbook and go-live checklist** (§10).
  6. **Independent-FDE paperwork templates:** proposal, SOW outline, the IP and pre-existing-tools clause checklist, a data-processing checklist, an acceptance certificate, a support retainer outline (all to be reviewed by your lawyer and CA).
- **Acceptance criteria:**
  - [ ] Run the kit on one fictional brief (like Godavari's) to a deployed staging environment in your own cloud sandbox
  - [ ] The translation sheet flags "not AI" candidates explicitly
  - [ ] The starter repo passes tests and an eval gate in CI, and deploys with one command
  - [ ] The paperwork templates make account ownership, IP, data roles and acceptance explicit

**Hand this to your coding agent:**
```text
Create fde-starter/ (Python 3.12). service/: FastAPI app with OIDC auth hook, Pydantic schemas, POST /v1/items (202 +
job id, Idempotency-Key), GET /v1/jobs/{id}; worker/: queue consumer with retries + dead-letter table; pipeline/:
classify -> extract (text layer or OCR) -> schema extraction via llmkit (FakeLLM in tests) -> validators -> confidence
routing to a review table; db/: Postgres migrations (items, documents, extractions, reviews, audit, feedback,
eval_cases) + pgvector; ui/: minimal review web app (document left, fields right, approve/correct); evals/: evalkit with
a field-accuracy grader; obs/: OpenTelemetry setup with redaction; infra/: Terraform for one cloud (container service,
managed Postgres, object storage, vault, registry); .github/workflows/: test, eval gate, build, deploy to staging,
manual promote to production; docs/: runbook.md, golive_checklist.md, design.md (Chapter 34 template).
translate/: requirements.csv -> LLM draft mapping to the 9 task types -> review CSV with a column for my decision and
the agreement rate.
```

## Mental game

Turning a client's story into a delivered system is the most satisfying work in this field, and the most exposed: you're responsible for the problem, the design, the build, the deployment and the promise. Stay calm by staying structured. Capture before you design, translate line by line, choose boring defaults, deliver in gates, put everything in the client's hands, and write down the agreements. Recommending a non-AI fix will sometimes feel like turning down work. It's usually what makes the client come back.

## Interview corner

1. **"A client explains their business and says they want AI. Walk me through how you'd get from that conversation to a deployed system."**
   *Outline:* brief capture (process, pain, data, systems, constraints, decision-makers); requirement translation to task types and patterns, including non-AI fixes; NFRs; reference architecture and stack defaults; logic with deterministic checks, validation and confidence routing; backend, frontend and evaluation plan; gated phases with deliverables; deployment into the client's account with environments, CI/CD and a go-live checklist; day-two operations; handover.

2. **"How do you decide which parts of a client's request need AI?"**
   *Outline:* map each requirement to a task type; check whether rules, integration or a process change solve it; use AI where language, documents or judgement are involved; be wary of "automate it" (our test: an LLM drafted that for 7 of its 10 wrong mappings and missed all 3 non-AI cases).

3. **"What stack would you use for a small client with no AI team?"**
   *Outline:* boring defaults they can run (Python/FastAPI, Postgres + pgvector, object storage, a managed container service, a hosted model in the right region behind a gateway, the frontend inside their existing tools or a simple web app), IaC and CI/CD, documentation, and their ownership of every account.

4. **"As an independent consultant, what goes in your contract for an AI project?"**
   *Outline:* SOW with phases, deliverables and acceptance on eval sets; assumptions and the change process; IP with a pre-existing tools licence; data-processing terms; a liability cap; warranty scope; support retainer; payment tied to gates; portfolio rights; reviewed by a lawyer.

5. **"What goes wrong after deployment, and how do you prepare for it?"**
   *Outline:* quality drift, missing content, cost spikes, provider changes, injection, adoption decay; prepare with telemetry, evals, budgets, fallbacks, runbooks, a support process and handover by doing.

## Checklist

- [ ] I capture the brief with the §1 checklist and end with data, shadowing and a decision-maker.
- [ ] I translate every requirement into a task type and a pattern, and mark the non-AI fixes myself.
- [ ] I write NFRs with numbers.
- [ ] My design covers architecture, logic, backend, frontend, data, security, evaluation, cost and deployment.
- [ ] I deliver in gated phases with signed deliverables.
- [ ] I deploy into the client's account, with environments, IaC, CI/CD, a go-live checklist and rollback.
- [ ] I plan day-two operations and hand over by doing.
- [ ] As an independent, I put IP, data roles, acceptance, warranty, payment and account ownership in writing.

## Key takeaways

- **Brief → translation → design → delivery → deployment → operations → handover** is one repeatable method that uses the whole book.
- **Translate requirements line by line into task types and patterns.** A local model agreed with an expert only 10/20 times, biased toward "automate", and missed all non-AI cases.
- **Use the reference architecture and boring defaults** the client can operate. The client owns every account.
- **Design the logic explicitly:** deterministic checks first, validated AI outputs, confidence routing, safe side effects, failure paths.
- **Deliver in gates; deploy with environments, IaC, CI/CD and rollback; operate with telemetry, evals and runbooks.**
- **Independents must also handle the business side:** pricing model, contract, IP, data roles, warranty, payment, tax and insurance, with professional advice.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Take question 1 and answer it for a real business you know (a family business, a local clinic, your current employer's back office) using the §1–§10 structure.

## What's next

This chapter closes the book's main sequence, and it's the one to return to at the start of every new client conversation. Appendix D has the templates; Appendix H has the stack tables; Appendix E has the interview questions. Use Chapter 45 as the worked example of a full engagement and this chapter as the method for the next one.

## Sources

- This chapter synthesises methods from earlier chapters and their sources: Chapters 02 (lifecycle and gates), 06 (API patterns), 08 (cloud, IaC, CI/CD), 09 (identity and integration), 14 and 18 (extraction), 15–17 (retrieval), 22–25 (agents and durable workflows), 27–33 (evaluation, observability, guardrails, security, cost, reliability, privacy), 34–37 (design), 38–43 (craft), 46–47 (market and portfolio), and Appendix H (stack options as of Nov 2026).
- Contract terminology (SOW, MSA) as read in Chapter 39 ([Wikipedia, SOW](https://en.wikipedia.org/wiki/Statement_of_work); [Wikipedia, MSA](https://en.wikipedia.org/wiki/Master_service_agreement)). Data roles under the DPDP framework as read in Chapter 33 (PIB, Nov 2025).
- Frontend frameworks, background-job options, managed auth and platform-as-a-service products are named as examples only and weren't re-read this session ⚠ Verify current versions and terms. Indian tax and registration rules and professional indemnity insurance: ⚠ Verify with a chartered accountant and an insurer.
- **Measurement (this session, Apple M4):** 20 requirement sentences for a fictional logistics client, labelled by the author with one of nine task types; Qwen2.5-3B-Instruct (4-bit, temperature 0, JSON output) mapping each sentence given the type descriptions; agreement 10/20; disagreements listed in §2.
