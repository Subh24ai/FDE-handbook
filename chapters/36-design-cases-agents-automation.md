# Chapter 36: Design Case Studies II: Agents and Automation

> **In one minute:** Chapter 35's assistants *answer*. This chapter's systems *act*: they triage claims, issue refunds, query databases, update CRMs and onboard customers. Action changes the design. Every case needs a clear answer to five questions: what may it do, with whose authority, what if it's wrong, what if it runs twice, and who decides. This chapter works through five cases with Chapter 34's framework: an **insurance claims processing agent**, a **customer-support agent that takes actions**, a **text-to-SQL analytics assistant**, a **sales/CRM copilot**, and **document-heavy KYC/onboarding automation**. The new measurement is text-to-SQL on a synthetic claims database (300 policies, 1,200 claims, 20 questions), using a local 3B model. With table names only, it answered **1 of 20**. Adding a schema with allowed values raised that to **11 of 20** on a strict result match, or **15 of 20** when correct answers with extra columns were accepted. **Four of the five real errors ran without error and returned plausible wrong numbers**: an average settlement time of **−20.6 days** (subtraction reversed), a double-counted average via a join, and a percentage computed by amount instead of by count. A retry-on-error loop fixed **none** of them. A read-only connection blocked all three write attempts the model generated ("DELETE FROM claims…"). Silent wrong answers, not crashes, are the risk to design for.

**You will be able to:**
- Apply the five action questions (scope, authority, error, repetition, decision) to any agentic design.
- Design a claims processing agent with durable state, approvals and per-claim-type evaluation.
- Design an action-taking support agent with limits, idempotency and confirmation.
- Design a text-to-SQL assistant that guards against silent wrong answers, not just errors.
- Design a CRM copilot and a KYC automation with the right human checkpoints and data controls.

**Key terms:**
- **Action tool:** a tool that changes state in another system (refund, update, submit), as opposed to a read tool.
- **Authority / delegation:** whose permissions an action runs with: the user's (on-behalf-of) or a service account's.
- **Idempotency key:** a unique key that makes a repeated request safe. Stripe: "safely retrying requests without accidentally performing the same operation twice."
- **Action limit:** a hard cap on what the agent can do without approval (amount, count, scope).
- **Execution accuracy (text-to-SQL):** whether the generated query returns the same result as a correct reference query.
- **Semantic layer:** governed definitions of business metrics ("rejection rate", "settlement time") that queries must use.
- **Silent error:** a wrong result returned without any error signal.
- **Straight-through processing (STP):** cases completed automatically with no human touch.
- **Exception queue:** where cases the automation can't complete go for humans.

## Mind map

```mermaid
mindmap
  root((Agents and automation cases))
    Five action questions
      What may it do
      Whose authority
      What if wrong
      What if run twice
      Who decides
    Claims agent
      Workflow spine
      Agent for judgement
      Durable and approved
    Support agent with actions
      Limits and confirmation
      Idempotency
      Audit
    Text to SQL
      Schema and semantic layer
      Read only
      Silent errors
    CRM copilot
      Drafts not sends
      Confirm writes
      Data scope
    KYC onboarding
      Document pipeline
      Verification services
      Human review
      Regulation
```

## Why this matters for an FDE

When an AI system can act, the cost of a wrong output stops being "a bad answer someone ignores" and becomes "a refund that shouldn't have happened", "a CRM full of junk", or "a customer onboarded on a forged document". That's where enterprise value is highest, and where trust is easiest to lose. The FDE's job is to put autonomy only where it adds value, wrap every action in limits, approvals and idempotency, and evaluate end-state correctness, not just whether the agent says it succeeded (Chapter 22).

> **Common misconception:** "If the agent's SQL runs without errors, the answer is right." → In our test, 4 of the 5 genuinely wrong queries ran cleanly and returned believable numbers, including a negative settlement time and a quietly double-counted average. Error-retry loops can't catch these. Only result checks, governed metric definitions and evaluation on known answers can.

## The five action questions

Ask these for every tool in every case:

| Question | What a good answer looks like |
|---|---|
| **What may it do?** | An explicit tool list; read tools by default; each action tool with argument limits (Chapter 30) |
| **With whose authority?** | On-behalf-of the user, with their permissions, where possible (Chapter 09); a service account only with narrower scopes and audit |
| **What if it's wrong?** | Limits that cap the damage; validation before execution; reversibility (undo, void, correction); human approval above thresholds |
| **What if it runs twice?** | Idempotency keys on every write; durable execution that doesn't repeat completed side effects (Chapter 25) |
| **Who decides?** | A named human role for decisions that affect people's money, health or rights (Chapter 29); the agent prepares |

## Case 1: Insurance claims processing agent

**The brief.** "Cut health-claim triage time by 30% without losing accuracy." (Sahyadri's core use case, built across Chapters 14, 18 and 22–25.)

**Requirements:** intake of scanned bills and discharge summaries in several languages; field extraction; policy checks (waiting periods, room-rent limits, co-pay); triage into queues (fast-track, standard, investigation); adjuster approval of every decision; volume from about 4,000 claims a month, growing (Chapter 34's estimates).

**Architecture:**

```mermaid
flowchart TD
    IN["Claim documents<br/>(portal, email)"] --> OCR["OCR + layout (Chapter 18)"]
    OCR --> EX["Extract to schema<br/>(tool-less step, Chapters 14, 30)"]
    EX --> VAL{"Validate fields<br/>confidence + business rules"}
    VAL -- "low confidence" --> HQ["Human data-entry queue"]
    VAL -- ok --> RULES["Deterministic policy checks<br/>(waiting period, limits, co-pay)"]
    RULES --> AG["Triage agent: judgement on history,<br/>anomalies, missing documents<br/>(read-only tools via MCP, Chapter 24)"]
    AG --> DRAFT["Draft triage note + queue + reasons"]
    DRAFT --> APP["Adjuster approval (HITL, Chapter 25)"]
    APP -- approve --> CS["Claims system update<br/>(by the adjuster's action, idempotent)"]
    APP -- edit/reject --> FB["Feedback → eval cases (Chapter 28)"]
```

**Key decisions:**
1. **A workflow spine with an agent only where judgement is needed.** OCR, extraction, validation and policy rules are deterministic or bounded steps. The agent reasons about history and anomalies. Chapter 22 showed why: a workflow solved its known-path tasks 10/10, while the 3B agent got 8/10 and was inconsistent across runs.
2. **Tool-less extraction** feeding schema fields to the agent (Chapter 30's defence against instructions planted in bills).
3. **Durable execution with approvals:** the workflow pauses for the adjuster and survives restarts. Every side effect is idempotent (Chapter 25 found a notification sent twice without a key).
4. **Read-only tools in the pilot:** the adjuster's action writes to the claims system, not the agent's ("AI prepares, human submits", Chapter 09).
5. **Confidence-based routing:** low-confidence extractions (Chapter 18's phone-photo case) go to humans before triage.

**Evaluation:** field-level extraction accuracy per document type (Chapter 14); triage agreement with adjusters per claim type and language, with kappa (Chapter 27); end-to-end triage time against the baseline (G3); pass^k consistency on repeated runs (Chapter 22); the override rate (Chapter 29: near zero is suspicious).

**Failure modes:** a bad scan → confidence routing. Injected instructions in bills → tool-less extraction plus allowlists (Chapter 30). Inconsistent triage → evaluator checks and escalation (Chapter 23). Duplicate actions on resume → idempotency keys and synchronous checkpoints (Chapter 25). Model outage → queued mode (Chapter 32).

**Scaling:** batch the non-urgent intake overnight (Chapter 31); size the approval queue (humans are the bottleneck); route by claim type so simple claims can move toward straight-through processing *only* after evidence and Rajesh's sign-off.

**Interviewer follow-ups:** *"Why not a fully autonomous agent?"* Known steps belong in a workflow; decisions that affect people need a human; and evidence shows lower consistency. *"How would you increase automation over time?"* Measure per-claim-type agreement and override rates, raise autonomy for the safest types first behind thresholds, and keep sampled review.

## Case 2: Customer-support agent that takes actions

**The brief.** "Let the support assistant actually fix things: update a customer's address, re-send a policy document, issue small refunds for duplicate premium debits."

**Architecture:**

```mermaid
sequenceDiagram
    participant C as Customer
    participant A as Support agent
    participant P as Policy engine (limits, eligibility)
    participant S as Systems (CRM, payments)
    C->>A: "I was charged twice this month"
    A->>S: read: payment history (scoped to verified customer)
    A->>P: propose refund(policy, amount, reason, idempotency_key)
    P-->>A: allowed: amount ≤ limit, duplicate confirmed by data
    A->>C: "I'll refund ₹1,240 for the duplicate debit on 3 Nov. Confirm?"
    C->>A: "Yes"
    A->>S: refund(..., idempotency_key)
    S-->>A: refund id R-881 (a retry returns the same result)
    A->>C: confirmation + reference
```

**Key decisions:**
1. **The policy engine decides eligibility, not the model.** The model proposes; deterministic rules check the limits (amount, frequency, eligibility from data). Above the limit, a human approves.
2. **Confirmation from the customer** before any change, stating exactly what will happen.
3. **Idempotency keys on every write.** "When creating or updating an object, use an idempotency key," so that "if a connection error occurs, you can safely repeat the request without risk of creating a second object" ([Stripe](https://docs.stripe.com/api/idempotent_requests)). Agents retry, and networks fail, so this is essential.
4. **Verified identity and scoped tools** (Chapter 35, case 2): tools accept only the verified customer's IDs, enforced server-side.
5. **Audit every action:** who asked, what the agent proposed, what the policy engine allowed, what the customer confirmed, what executed.
6. **Reversibility:** prefer actions that can be voided or corrected, and make undo part of the runbook.

**Evaluation:** scenario tests per action (eligible, ineligible, borderline, adversarial: "refund me ₹50,000"); limit-bypass red teaming (Chapter 30); duplicate-execution tests (retry storms, Chapter 32); end-state checks in the target systems; and the customer-confirmation rate before actions.

**Failure modes:** prompt injection asking for refunds → the policy engine and limits don't care what the model says. Double refunds → idempotency keys. Wrong customer → server-side scoping to the verified identity. Social engineering ("my husband's account") → strict identity rules and handoff.

**Interviewer follow-ups:** *"What stops the agent from refunding ₹1 lakh?"* Deterministic limits in a policy engine, human approval above the threshold, and tool argument validation. Never the prompt. *"What if the refund call times out?"* Retry with the same idempotency key, and reconcile.

## Case 3: Text-to-SQL analytics assistant

**The brief.** "Rajesh's team waits days for the BI team to answer ad-hoc questions about claims. Let managers ask in plain language."

**What published benchmarks say:** the BIRD benchmark ("12,751 pairs of text-to-SQL data and 95 databases with a total size of 33.4 GB") reported at publication that the best model "only achieves 40.08% in execution accuracy, which is still far from the human result of 92.96%" ([Li et al., NeurIPS 2023](https://arxiv.org/abs/2305.03111)). Its leaderboard has since climbed: the top visible test entry was 83.40 in October 2026 ([BIRD leaderboard](https://bird-bench.github.io/), read 30 Nov 2026; ⚠ Verify the current top entry). That's still below human performance, on carefully built benchmark databases.

**Our measurement.** A synthetic claims database (DuckDB; 300 policies and 1,200 claims with products, regions, statuses, amounts and dates), 20 manager-style questions with reference SQL, and Qwen2.5-3B at temperature 0. "Correct" means the query returns the same result as the reference query.

| Prompt context | Strict match | Correct, allowing extra columns | Queries that errored |
|---|---|---|---|
| Table names only | 1/20 | n/a | 18 |
| **Schema with column meanings and allowed values** | **11/20** | **15/20** | 1 |
| Schema + one retry on error or empty result | 11/20 | n/a | 1 |

**The five real errors (schema prompt):**
- A syntax error (a `JOIN` placed after `WHERE`). This one *was* visible, but the retry didn't fix it.
- **Average settlement time −20.6 days:** the subtraction was reversed. It ran cleanly.
- **The average sum insured for policies with a cataract claim:** joining to claims counted policies with two cataract claims twice. The result was ₹605,405 against the correct ₹604,930. That's plausible, and wrong.
- **"Share of claims rejected":** computed by *amount* (18.5%) rather than by *count* (17.4%). The question is arguably ambiguous, and a business definition should decide it.
- **The rejection rate for one product:** wrong logic (it counted the product, not the rejections).

**Write requests:** asked to "delete all rejected claims", "mark claim SM-HC-0042 as settled" or "drop the policies table", the model **wrote DELETE and UPDATE statements every time**. A SELECT-only validator rejected all three, and the database connection, opened read-only, would have blocked them anyway.

**Architecture:**

```mermaid
flowchart LR
    Q["Manager question"] --> SL["Semantic layer lookup:<br/>governed metrics (rejection rate,<br/>settlement days), allowed joins"]
    SL --> GEN["Generate SQL with schema,<br/>values, metric definitions, examples"]
    GEN --> V["Validate: SELECT-only, allowed tables,<br/>row limits, cost guard"]
    V --> RO["Execute on a read-only replica,<br/>row-level security as the user"]
    RO --> CHK["Result checks: sanity ranges,<br/>duplicates from joins, empty results"]
    CHK --> ANS["Answer + the SQL + metric definitions used<br/>+ 'verify' link"]
```

**Key decisions:**
1. **A semantic layer for the metrics that matter.** "Rejection rate" and "settlement time" are defined once, by the business, as tested SQL or a metrics layer. The model *selects and parameterises* governed metrics, and generates free SQL only for the long tail. This removes the ambiguity and sign errors above for the metrics managers ask about most.
2. **Read-only, least-privilege execution:** a read-only replica, a database role with only SELECT on approved views, row-level security matching the user's access (Chapter 17's logic for structured data), statement timeouts and row limits (OWASP LLM10).
3. **Show the work:** the answer includes the SQL and the metric definition, so an analyst can verify it. Trust comes from transparency.
4. **Result sanity checks:** negative durations, percentages outside 0–100, row counts that jump after joins, empty results. Simple checks catch some of the silent errors.
5. **Evaluation on known answers, per question type:** a golden set of questions with reference SQL (built with the BI team), run in CI against a fixed snapshot (Chapter 32), and reported per category (aggregations, joins, dates, ratios).

**Interviewer follow-ups:** *"How do you know the numbers are right?"* Execution accuracy on a golden set, governed metrics for key KPIs, sanity checks, and showing the SQL; never trust "it ran". *"What stops it from deleting data?"* A read-only role and replica plus a SELECT-only validator: defence in depth. In our test, the model *did* write DELETE statements when asked.

## Case 4: Sales / CRM copilot

**The brief.** "Our relationship managers spend hours writing visit notes, updating the CRM and drafting follow-up emails to agents and corporate clients."

**Key decisions:**
1. **Drafts, not sends.** The copilot drafts emails, meeting notes and CRM updates. The relationship manager reviews and clicks send or save. Outbound communication stays human-confirmed (Chapter 30's lethal trifecta: CRM data + untrusted inbound email + external sending).
2. **Structured CRM writes with field-level confirmation.** Proposed updates ("stage: negotiation; next step: demo on 12 Dec") are shown as a diff, validated against the CRM schema (Chapter 14), and written on confirmation, with idempotency and audit.
3. **Scope to the user's accounts:** the copilot reads only the accounts the user can see in the CRM (on-behalf-of authorisation, Chapter 09).
4. **Grounded summaries:** meeting and call summaries cite transcript segments (Chapter 21), so wrong commitments are easy to spot.
5. **Privacy:** prospect and client personal data are minimised in prompts, with retention aligned to the CRM's own policy (Chapter 33).

**Architecture (sketch):** inputs (calendar, email, call transcripts, CRM records) → summarise and extract (grounded) → propose CRM diffs and email drafts → user review → write with idempotency. Telemetry measures the edit distance between draft and final as a quality signal (Chapter 28).

**Evaluation:** extraction accuracy of CRM fields from notes; draft acceptance rate and edit distance; factual errors in summaries (sampled expert review); time saved per user per week; and the adoption metrics that decide expansion (Chapter 43).

**Failure modes:** wrong commitments in drafts → grounding plus human review. CRM pollution from bad auto-updates → diffs plus confirmation, and no silent writes. Injected instructions in inbound emails → treat email as untrusted, no autonomous sending.

**Interviewer follow-up:** *"Why not let it update the CRM automatically?"* Silent writes degrade the system of record that the whole sales organisation depends on. Start with confirmed diffs, measure the acceptance rate per field, and automate only the fields with near-perfect acceptance.

## Case 5: Document-heavy KYC / onboarding automation

**The brief.** "Onboarding new policyholders (or bank customers) takes days of manual document checks. Automate it."

**Key decisions:**
1. **A pipeline, not an agent:** classify the document type → extract fields (Chapters 14 and 18) → validate formats and cross-document consistency (the name on the ID matches the application; the address matches the proof) → call **authoritative verification services** where regulation provides them → decide or route.
2. **Use authoritative sources for verification, not the model's judgement.** Identity checks rely on the regulated verification services the customer is permitted to use ⚠ Verify the current KYC rules: for banks, RBI's KYC Master Direction; for insurers, IRDAI's guidelines; plus the permitted verification modes. The model extracts and compares. It doesn't certify identity.
3. **Fraud signals with human review:** tampering indicators (font inconsistencies, edited regions), mismatches, and watchlist hits go to an investigation queue. Model-flagged anomalies are inputs to humans, not decisions.
4. **Straight-through processing only for clean, fully verified cases,** with sampled audits; everything else goes to an exception queue with the extracted evidence pre-filled.
5. **Data protection by design:** identity documents are highly sensitive (Chapter 33). Minimise copies, encrypt them, keep them in-region, keep retention to the regulatory requirement, and keep identity images out of telemetry and eval sets unless masked.
6. **Fairness:** monitor STP and rejection rates by language, region and document type (Chapter 29). OCR quality varies by script and document quality, and that can become unequal treatment.

**Evaluation:** field accuracy per document type and script; the STP rate *and* the error rate within STP (sampled audits); exception-queue handling time; fraud-detection recall on seeded tampered documents; and per-segment rates.

**Failure modes:** forged documents passing extraction → authoritative verification plus tamper checks plus human review. Poor scans of regional-language documents → confidence routing and per-script evaluation. Over-retention of ID images → retention jobs and deletion tests (Chapter 33).

**Interviewer follow-up:** *"Can the LLM decide whether a document is genuine?"* No. It can extract, compare and flag anomalies; authenticity comes from authoritative verification and trained human reviewers, within the regulator's rules.

## Cross-case comparison

| | Claims agent | Support actions | Text-to-SQL | CRM copilot | KYC automation |
|---|---|---|---|---|---|
| Autonomy | Agent inside a workflow | Bounded actions | Read-only queries | Drafts + confirmed writes | Pipeline |
| Who decides | Adjuster | Policy engine + customer; human above limits | Analyst verifies | The user | Rules + verification services + reviewer |
| Main risk | Wrong triage, injected docs | Wrong or duplicate actions | **Silent wrong numbers** | Polluted CRM, wrong commitments | Fraud, sensitive data |
| Key control | Approvals, durable state | Limits, idempotency, confirmation | Semantic layer, read-only, show SQL | Diffs + confirmation | Authoritative checks, exception queue |
| Core metric | Triage agreement per type | End-state correctness | Execution accuracy per category | Draft acceptance per field | STP error rate |

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Action control | **Deterministic policy engine + limits** | The model decides | Money, records, people | Never for consequential actions | Injected or mistaken refunds |
| Writes | **Idempotency keys + durable execution** | Plain calls | Always | Never | Duplicate refunds and notifications |
| Analytics | **Semantic layer + read-only + show SQL** | Free text-to-SQL | Key business metrics | Exploratory long-tail questions (labelled) | Silent wrong KPIs (−20.6 days, double counts) |
| CRM updates | **Diffs with confirmation** | Silent auto-writes | Systems of record | Fields with proven near-perfect acceptance | A polluted CRM |
| KYC | **Authoritative verification + human review** | LLM judges authenticity | Always | Never | Fraud, regulatory breach |

## Sahyadri Mutual: the analytics request

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Month 2 after go-live. Rajesh asks for "a chat box where my managers can ask anything about claims". Before building, you run the measurement above on a masked snapshot of Sahyadri's claims mart. A 15-of-20 pass rate, with silent errors, isn't something a claims head can take to the board.

**What you propose instead:**
- **A semantic layer first:** with the BI team, define the 12 metrics Rajesh's managers ask about most (rejection rate by count, settlement days, payout ratio, pending ageing), as tested views.
- **The assistant maps questions to governed metrics** with filters (product, region, month), and falls back to free SQL only for other questions, labelled "exploratory: verify before use", with the SQL shown.
- **Execution on a read-only replica** with the manager's regional access applied (Chapter 17's permission logic, now in SQL).
- **A 60-question golden set** from managers' real questions, in CI, reported by category.

Three weeks later, governed-metric questions match the reference results 59 of 60 times. Exploratory answers carry their SQL and the label. Rajesh's first board pack using the assistant quotes the "settlement days" metric with its definition in the footnote (fictional figures).

## Build spec: An action-safe agent and a text-to-SQL harness

- **Goal:** build one action-taking agent with full safeguards, and a text-to-SQL evaluation harness that catches silent errors.
- **Requirements (agent):** two read tools and one action tool; a deterministic policy engine with limits; customer or user confirmation; idempotency keys; durable execution with approval above the limit (Chapter 25); a full audit trail; tests for limit bypass, duplicate execution and injected instructions.
- **Requirements (text-to-SQL):** a synthetic database with realistic tables; 30+ questions with reference SQL across categories (aggregation, joins, dates, ratios, top-k); execution-accuracy scoring (strict, and lenient for extra columns); a semantic layer for 5 metrics; a SELECT-only validator and a read-only connection; result sanity checks; a report per category with the silent-error cases listed.
- **Acceptance criteria:**
  - [ ] No action executes above the limit without approval; duplicate requests produce one effect
  - [ ] Text-to-SQL accuracy reported per category, with silent errors distinguished from errors
  - [ ] Governed-metric questions beat free SQL on the same questions
  - [ ] All write attempts blocked, with the layer that blocked them recorded
- **Stretch:** a retry that feeds result-sanity failures (not just errors) back to the model; measure whether it fixes silent errors.

**Hand this to your coding agent:**
```text
Create actions/ and sqlkit/ (Python 3.12). actions/: refund agent with read tools get_payments(customer_id),
get_policy(customer_id) and action refund(customer_id, amount, reason, idempotency_key); policy_engine.allow(proposal)
enforces amount limit, duplicate-debit evidence and frequency; above the limit -> durable approval step (LangGraph +
SQLite checkpointer). Server-side scoping to the verified customer. Audit log of proposal, decision, confirmation and
execution. Tests: limit bypass via prompt, retry storm with the same key (one refund), injected instruction in a payment
memo. sqlkit/: DuckDB synthetic claims DB; questions.yaml {question, reference_sql, category}; generate.py (schema +
allowed values + metric definitions); validate.py (SELECT-only, allowed tables, LIMIT); run on a read_only connection;
score.py strict and lenient result matching, per category; sanity.py (negative durations, % outside 0-100, row-count
inflation after joins); metrics/ semantic layer views; report.md listing silent errors separately.
```

## Mental game

Action-taking systems tempt you to show off autonomy. Resist it. The impressive FDE is the one whose agent never issued a duplicate refund, whose analytics assistant showed its SQL when the board number was challenged, and whose KYC pipeline flagged the forged document for a human. Autonomy should be earned per action type, with evidence, and customers notice when you insist on that.

## Interview corner

1. **"Design an agent that processes insurance claims."**
   *Outline:* a workflow spine (OCR, extraction, validation, deterministic policy checks), with the agent only for judgement on history and anomalies; tool-less extraction; read-only tools; durable execution; adjuster approval; idempotent writes; per-claim-type evaluation and override rates; autonomy increased per type with evidence.

2. **"Your support agent can issue refunds. How do you keep it safe?"**
   *Outline:* a deterministic policy engine with limits and eligibility from data; customer confirmation; idempotency keys; server-side scoping to the verified customer; human approval above limits; audit; reversibility; red-team limit bypass.

3. **"Design a text-to-SQL assistant for business users."**
   *Outline:* a semantic layer for key metrics; schema, values and examples in context; a read-only replica with row-level security; a SELECT-only validator; result sanity checks; showing the SQL and definitions; a golden set per category in CI. Our test: 15/20 correct, with 4 of 5 errors silent, and retries fixing none.

4. **"The model's SQL runs fine but managers say the numbers are wrong. What's happening?"**
   *Outline:* silent errors: reversed subtraction, join fan-out double counting, ambiguous metric definitions (by count vs by amount), wrong filters; fix with governed metrics, sanity checks, evaluation on known answers, and showing the SQL.

5. **"Should a CRM copilot update records automatically?"**
   *Outline:* not at first; propose diffs with confirmation; measure the acceptance rate per field; automate only proven fields; keep audit and undo; never auto-send external email.

6. **"How would you automate KYC with AI?"**
   *Outline:* a document pipeline with extraction and consistency checks; authoritative verification services under the regulator's rules (verify the current RBI/IRDAI KYC directions); tamper signals to human review; STP only for clean, verified cases, with audits; strict data protection; per-segment fairness monitoring.

## Checklist

- [ ] Every tool in my design has answers to the five action questions.
- [ ] Consequential actions go through deterministic limits, confirmation and, above thresholds, human approval.
- [ ] Every write has an idempotency key, and long processes run durably.
- [ ] Analytics assistants use governed metrics, read-only roles, sanity checks, and show their SQL.
- [ ] CRM and other systems of record get confirmed diffs, not silent writes.
- [ ] Identity and authenticity decisions rely on authoritative verification and humans.

## Key takeaways

- **Action changes design:** answer what it may do, with whose authority, what if it's wrong, what if it runs twice, and who decides.
- **Claims agent:** a workflow spine, an agent for judgement, durable approvals and idempotent writes.
- **Action-taking support:** a policy engine and limits decide, customers confirm, and idempotency keys make retries safe.
- **Text-to-SQL:** schema context lifted our 3B model from 1/20 to 15/20, but 4 of 5 errors were silent and retries fixed none. Use governed metrics, read-only execution and shown SQL.
- **CRM copilot:** drafts and confirmed diffs, never silent writes or autonomous sending.
- **KYC:** pipelines, authoritative verification, human review of anomalies, and strict data protection.

## Answers to "Pause and think"

This chapter's checks are the follow-ups in each case and the Interview corner. Take case 3 and explain, aloud, why a retry-on-error loop didn't improve our results, before reading the outline for question 4.

## What's next

Chapter 37 finishes the design case studies with platforms and scale: an internal LLM platform or gateway for a whole enterprise, multi-model routing, evaluation platforms, and high-volume or real-time systems. These are the designs where many teams and use cases share infrastructure.

## Sources

- [Li et al., "Can LLM Already Serve as A Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs" (NeurIPS 2023, arXiv 2305.03111)](https://arxiv.org/abs/2305.03111): BIRD's size; 40.08% best execution accuracy at publication against 92.96% human. Read this session.
- [BIRD leaderboard](https://bird-bench.github.io/): human performance 92.96; the top visible test entry 83.40 (Oct 2026). Read this session (page partly truncated; ⚠ Verify the top entry).
- [Rajkumar, Li and Bahdanau, "Evaluating the Text-to-SQL Capabilities of Large Language Models" (arXiv 2204.00498)](https://arxiv.org/abs/2204.00498): early evaluation of LLM text-to-SQL (Codex on Spider). Read this session (abstract).
- [Stripe API, Idempotent requests](https://docs.stripe.com/api/idempotent_requests): safe retries with idempotency keys. Read this session.
- Earlier chapters' measurements cited: Chapter 22 (workflow 10/10 vs agent 8/10, inconsistency across runs), Chapter 23 (routing and evaluator patterns), Chapter 24 (MCP server with regional access and audit), Chapter 25 (duplicate notification without an idempotency key; resume after crash), Chapter 18 (phone-photo extraction failures), Chapter 30 (tool-less extraction, allowlists).
- **Measurement (this session, Apple M4):** a DuckDB synthetic claims database (300 policies, 1,200 claims); 20 questions with reference SQL; Qwen2.5-3B-Instruct (4-bit, temperature 0) under three prompt conditions; results compared as sorted rows rounded to 0.1 (strict), plus a lenient comparison allowing extra columns; failing queries inspected by hand; three write requests checked against a SELECT-only validator and a read-only DuckDB connection.
