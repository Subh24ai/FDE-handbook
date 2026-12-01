# Chapter 14: Structured Outputs, Function Calling and Tool Use

> **In one minute:** Enterprise systems don't consume prose. They consume typed fields, enum values and well-formed function calls. This chapter is about getting those out of a model reliably. Modern APIs can **constrain** a model's output to a JSON Schema, and can make a model **call your functions** with validated arguments. Both are big improvements over "please reply in JSON," but they guarantee *shape*, not *truth*. A perfectly valid object can still contain an invented policy number. So the full design has four layers: a schema that allows "unknown" (null), constrained decoding where available, business-rule validation the schema can't express, and a bounded repair-or-escalate path, all measured with field-level accuracy. We ran a claim-form schema, a repair loop, a field scorer and a tool-use loop locally, and the scorer caught exactly the invented-field failure this chapter warns about.

**You will be able to:**
- Choose between prompt-only JSON, JSON mode, schema-constrained output and tool calls, and explain what each guarantees.
- Design extraction schemas that prevent invented values, using nullable fields, enums and descriptions.
- Add business-rule validation and a bounded repair loop, and decide when to escalate to a human.
- Implement the tool-use loop correctly: parallel calls, error results, loop limits.
- Design tools (names, descriptions, granularity) that models use well, and measure extraction quality per field.

**Key terms:**
- **JSON mode:** an API setting that ensures the output is valid JSON, but not that it matches your schema.
- **Structured outputs / constrained decoding:** restricting generation so the output conforms to a supplied JSON Schema.
- **Strict tool use:** schema-validated tool names and arguments for function calls.
- **Tool (function) calling:** the model outputs a request to call one of your functions with arguments, your code runs it, and you return the result.
- **Tool-use loop:** the repeated cycle of model → tool call → your execution → tool result → model, until it gives a final answer.
- **Parallel tool calls:** several tool calls in one model turn.
- **Repair loop:** re-asking the model with its validation errors when its output is unusable.
- **Field-level accuracy:** the share of documents where each field's extracted value matches the gold value after normalisation.
- **Normalisation rule:** the agreed way to compare values (case, punctuation, date format, number formatting) before scoring.

## Mind map

```mermaid
mindmap
  root((Structured outputs and tools))
    Output control
      Prompt-only JSON
      JSON mode
      Schema-constrained
      Strict tools
    Schema design
      Nullable for unknown
      Enums
      Descriptions as instructions
      No extra properties
    Validation
      Schema validity
      Business rules
      Repair once
      Escalate to human
    Tool calling
      The loop
      Parallel calls
      Errors as results
      Loop limits
      Provider quirks
    Tool design
      Detailed descriptions
      Right granularity
      Few tools
      Safe parameters
    Measurement
      Field-level accuracy
      Normalisation rules
      Invented-field rate
```

## Why this matters for an FDE

The first time an AI system touches a system of record, a claims platform, a CRM or an ERP, the conversation changes from "is the answer good?" to "is every field right, every time?" A claim record with the wrong amount, a diagnosis code that doesn't exist, or a policy number the model made up isn't a quality issue. It's a data-integrity incident. Chapter 07's quality gate and Chapter 06's API contracts both assume typed, validated data. This chapter is how you produce it from a model.

There's a second reason. **Tool calling is the foundation of agents** (Chapters 22–26). Every agent is, at its core, a well-run tool-use loop. Getting the loop, the errors and the tool design right here pays off directly later.

> **Common misconception:** "Structured outputs mean the data is correct." → They guarantee the data has the right *shape*. OpenAI's guide says it plainly: your application must still "validate any business rules that the schema does not express" ([OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs)). Correctness needs validation and measurement.

## 1. The four levels of output control

**Core idea:** each level gives a stronger guarantee about format. None of them guarantees content.

| Level | How | What it guarantees | What it doesn't |
|---|---|---|---|
| **1. Prompt-only JSON** | "Reply in JSON with fields…" | Nothing (usually works, sometimes doesn't) | Valid JSON; required fields; types |
| **2. JSON mode** | A provider setting | Valid JSON. OpenAI: "both ensure valid JSON is produced, only Structured Outputs ensure schema adherence" | Your schema |
| **3. Schema-constrained output** | Supply a JSON Schema; the provider constrains decoding | Output conforms to the schema (with documented exceptions) | Values are true; business rules |
| **4. Strict tool use** | Tool definitions with strict schemas | Tool names and arguments conform | That the model chose the right tool, or the right values |

**What the providers document (read this session, as of Nov 2026):**
- **Anthropic:** "Structured outputs guarantee schema-compliant responses through constrained decoding," in two forms: "**JSON outputs** (`output_config.format`)" and "**Strict tool use** (`strict: true`)," usable "independently or together." Unsupported schema features return a 400 error, the SDK helpers move some constraints (such as numeric bounds) into field descriptions, and the first use of a new schema adds latency while it's compiled, with schemas cached for up to 24 hours ([Anthropic structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md); parts from a summary of the page ⚠ Verify the limitations list).
- **OpenAI:** Structured Outputs "constrains completed, non-refusal model output to your supplied JSON Schema." Strict schemas require every field to be listed as `required` and `additionalProperties: false`, with optional fields emulated as a union with `null`. Refusals come back in a separate `refusal` field ([OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs); the schema rules from a summary ⚠ Verify).
- **Google:** Gemini can "generate responses that adhere to a provided JSON Schema." Some keywords (for example `minLength`, `maxLength`, `minProperties`) are *not enforced* during constrained decoding, so validate them in code ([Google AI Studio](https://aistudio.google.com/docs/structured-output); the keyword list from a summary ⚠ Verify).

**Two exceptions every design must handle**, whichever provider you use:
1. **Refusals.** If the model declines (for safety reasons), the refusal takes precedence over your schema. Check the refusal or stop signal before parsing.
2. **Truncation.** If the response hits the output-token limit, it may be incomplete and fail your schema. Set the limit generously for extraction, and treat truncation as a retryable error.

**So what.** Use the strongest level your provider and deployment support (usually level 3 or 4), *and* still validate. The constraint removes most format failures. Validation catches the rest, plus every content failure.

## 2. Schema design: make "unknown" a valid answer

**Core idea:** a schema that *requires* a value for a field the document doesn't contain forces the model to invent one. Make absence representable, and constrain everything you can.

**Intuition.** If a form has a mandatory "policy number" box and the customer doesn't have one, someone will write something in it. Give the model a "not present" option.

**Precision. Schema rules for extraction:**
1. **Nullable fields for anything that might be missing:** `policy_number: str | None` with the description "null if absent." This is exactly the "union with null" pattern OpenAI recommends for optional fields in strict mode.
2. **Enums for closed sets:** `claim_type: Literal["cashless", "reimbursement"] | None`. The model can't invent a third type.
3. **No extra properties** (`extra="forbid"`, producing `additionalProperties: false`), so the model can't add fields your code ignores.
4. **Descriptions are instructions:** formats ("YYYY-MM-DD"), sources ("as printed on the bill") and what to do when something is illegible. Constrained decoding enforces structure; the description guides values.
5. **Keep it flat where you can,** and split very large schemas into several focused extractions. Deeply nested or huge schemas may be rejected by providers, and are harder for models to fill.

The schema we tested (pydantic 2.14), from which pydantic generated a JSON Schema with **all fields listed as required**, `additionalProperties: false`, and nullable fields expressed as `anyOf: [{"type": "string"}, {"type": "null"}]`:

```python
class ClaimForm(BaseModel):
    model_config = ConfigDict(extra="forbid")
    patient_name: str | None = Field(description="As printed; null if not legible or absent")
    policy_number: str | None = Field(description="Format SM-XXXXXX; null if absent")
    hospital_name: str | None
    admission_date: str | None = Field(description="YYYY-MM-DD; null if absent")
    diagnosis_code: str | None = Field(description="ICD-10 code like K35.8; null if absent")
    claim_type: Literal["cashless", "reimbursement"] | None
    line_items: list[LineItem]
    total_inr: float | None
```

**So what.** Review extraction schemas with the domain expert, field by field, asking "what should happen when this is missing or illegible?" The answers become nulls, enums and descriptions, and they prevent most invented values before you write a single validator.

## 3. Validation beyond the schema, and a bounded repair loop

**Core idea:** JSON Schema can't express most business rules, so validate them in code. When validation fails, repair once with specific feedback, then escalate.

**Precision. Rules the schema can't hold:**
- **Cross-field consistency:** line items should sum to the total (within a tolerance).
- **Format semantics:** a diagnosis code must be ICD-10 shaped, and a policy number must exist in the policy system.
- **Domain rules:** admission date before discharge date; amount within plausible limits for the procedure.
- **Referential checks:** the hospital is on the network list, and the policy is active on the admission date.

We put two of these in a pydantic model validator and tested a scripted model that first returned a free-text diagnosis ("appendicitis") and a total that didn't match its line items:

```python
@model_validator(mode="after")
def business_rules(self):
    errs = []
    if self.diagnosis_code and not re.fullmatch(r"[A-TV-Z]\d{2}(\.\d{1,4})?", self.diagnosis_code):
        errs.append(f"diagnosis_code {self.diagnosis_code!r} is not ICD-10 shaped")
    if self.total_inr is not None and self.line_items:
        s = round(sum(li.amount_inr for li in self.line_items), 2)
        if abs(s - self.total_inr) > 1.0:
            errs.append(f"line items sum to {s} but total_inr is {self.total_inr}")
    if errs: raise ValueError("; ".join(errs))
    return self
```

**The repair loop:**

```mermaid
flowchart TD
  D["Document"] --> X["Extract with schema"]
  X --> V{"Schema + business rules pass?"}
  V -- yes --> OK["Accept, with a confidence flag"]
  V -- no --> R{"Repairs left?"}
  R -- yes --> F["Re-ask, including the specific<br/>validation errors"]
  F --> V
  R -- no --> H["Content error: route to<br/>human review queue"]
```

**Results from our test:** with the errors fed back, the scripted model's second attempt passed (diagnosis `K35.8`, total 48,250.5), so the output was **repaired after one repair**. A second scripted run that returned the same invalid output twice raised a content error and **escalated to human review**, which is Chapter 05's "content error" class in practice.

**Rules for repair:**
- **Repair at most once or twice.** If two attempts fail, the document is probably ambiguous or unreadable, and a human should look.
- **Feed back the specific errors**, not "try again."
- **Some failures shouldn't be repaired by the model at all.** If the policy number doesn't exist in the policy system, re-asking may just produce a *different* invented number. Route it to a human, or to a lookup tool.
- **Log every repair and escalation.** The rates are key quality metrics (Chapter 27).

## 4. Function calling and the tool-use loop

**Core idea:** in tool calling, the model doesn't execute anything. It *requests* a call, your code runs it and returns the result, and the loop continues until the model gives a final answer. Your code owns execution, errors and limits.

**Precision.** The providers describe the same loop in different terms:
- **Anthropic:** "Claude responds with `stop_reason: "tool_use"` and one or more `tool_use` blocks. Your code runs the operation and sends back a `tool_result`." Client tools "run in your application," while server tools "run on Anthropic's infrastructure" ([Anthropic tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview.md)).
- **OpenAI:** a "multi-step conversation" in five steps: request with tools, receive a tool call, execute it in your application, send the tool output, receive the final response or more calls ([OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling)).
- **Google:** the model "doesn't execute the function itself. Extract the name and args and execute in your application" ([Google AI Studio](https://aistudio.google.com/docs/function-calling)).

```mermaid
sequenceDiagram
  participant App as Your code
  participant M as Model
  participant T as Tools (your functions)
  App->>M: Messages + tool definitions
  M-->>App: Tool calls (possibly several in parallel)
  App->>T: Execute each call (validate args first)
  T-->>App: Results or errors
  App->>M: ALL tool results in one message
  M-->>App: Final answer, or more tool calls
  Note over App: Bound the loop (max steps, time, cost)
```

**The loop we ran.** A scripted model asked for two tools in one turn: a policy lookup for a non-existent policy, and a claim-status lookup. Both ran concurrently. The failed lookup was returned to the model as an **error result** rather than crashing the loop. The model's final answer reported the claim status and asked the user to check the policy number. It took **2 model turns**, with a hard limit of 8.

**Implementation rules that matter:**
1. **Parallel calls:** a model may request several tools in one turn. OpenAI advises it's "best practice to assume there are several." Execute independent calls concurrently. Return **all results together** in the next message. Anthropic's API reference notes that splitting them across messages can teach the model to stop making parallel calls (Claude API reference, Nov 2026 ⚠ Verify).
2. **Errors are results, not exceptions.** Return a tool failure to the model as an error result (Anthropic: a `tool_result` with `is_error: true`), so it can explain or recover. Never silently drop a failed call.
3. **Validate arguments before executing,** even with strict schemas (Google: "Validate function calls before executing"). Strict mode guarantees types, not that `claim_number` belongs to *this user* (Chapter 09's authorization).
4. **Bound the loop:** a maximum number of steps, a time budget and a cost budget. Unbounded loops are how agents burn money (Chapter 22).
5. **Parse arguments as JSON, never by string matching.** Escaping of Unicode and slashes can vary between model versions (Claude API reference, Nov 2026).
6. **Know your provider's tool-choice options.** Providers let you require a tool call (`any`, `tool`, `required`), but on some of Anthropic's newest models forcing a specific tool returns an error. There, the recommended pattern is `auto` with strict tool schemas plus an explicit instruction, or structured outputs when the forced call only existed to get JSON back (Claude API reference, Nov 2026 ⚠ Verify per model). Capabilities change by model, so re-check on every model change (Chapter 12).

**So what.** Treat your tool executor like an API server (Chapter 06): validate inputs, authorise every call, enforce limits, log everything, and make side-effecting tools idempotent.

## 5. Designing tools models use well

**Core idea:** a tool definition is a prompt. Its name, description and parameters are what the model reasons from, so write them for a smart newcomer.

**Precision. What the providers emphasise:**
- **Anthropic:** "**Provide extremely detailed descriptions.** This is by far the most important factor in tool performance… Aim for at least 3–4 sentences for each tool description, more if the tool is complex" ([Anthropic, define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools)).
- **OpenAI:** "Write clear and detailed function names, parameter descriptions, and instructions." "Pass the intern test." "Use enums and object structure to prevent invalid states." "Keep the number of initially available functions small for higher accuracy," with a soft suggestion of "fewer than 20 functions available at the start of a turn" ([OpenAI](https://developers.openai.com/api/docs/guides/function-calling)).
- **Google:** keep the active set to roughly 10–20 tools (from a summary ⚠ Verify).

**A tool-design checklist:**

| Aspect | Good practice | Example |
|---|---|---|
| **Name** | A verb + object that's unambiguous | `get_claim_status`, not `claims` |
| **Description** | What it does, when to use it, when *not* to, what it returns, its limits | "Returns the current status and pending documents for one claim. Use when the agent asks about a specific claim's progress. Does not return payment amounts. Requires an exact claim number like SM-HC-0042." |
| **Parameters** | Typed, with enums and formats; few and required | `claim_number: string, pattern SM-HC-\d{4}` |
| **Granularity** | One coherent action per tool. Not too fine (20 calls to do one job), not too broad (`do_anything(sql)`) | `search_policy_clauses(query, policy_number)`, rather than raw database access |
| **Outputs** | Concise, structured, only what the model needs; include IDs for citation | Return clause IDs and short text, not entire documents |
| **Safety** | Read-only by default; side-effecting tools need approval and idempotency (Chapters 06 and 25) | `draft_claim_note` (safe) vs `approve_claim` (human approval only) |
| **Count** | As few tools as the job needs; group or load them dynamically when there are many (Chapter 24) | |

**So what.** When a model "uses the wrong tool," check the descriptions before changing models. Two tools with overlapping descriptions are the most common cause.

> **Pause and think (1):** You expose `search_documents(query)` and `get_policy_document(policy_number)`. The model keeps calling `search_documents` for questions about a specific customer's policy. What would you change?

## 6. Measuring extraction quality

**Core idea:** report accuracy *per field*, after agreed normalisation, and track the **invented-value rate** separately, because it's the most dangerous error.

**Precision.** Field-level accuracy is the share of documents where a field's extracted value equals the gold value after normalisation. Our scorer, on two documents:

| Field | Accuracy | What happened |
|---|---|---|
| `patient_name` | 1/2 | "r. patil" matched "R. Patil" after lower-casing, but "S Kulkarni" didn't match "S. Kulkarni", because the rule kept punctuation |
| `policy_number` | 1/2 | **The model returned `SM-000000` where the true value was absent (null): an invented value** |
| `diagnosis_code` | 2/2 | |
| `total_inr` | 2/2 | |

Two lessons from a two-document test:
1. **Normalisation rules are business decisions.** Is "S Kulkarni" correct for "S. Kulkarni"? For a display name, probably. For matching against a policy database, maybe not. Agree the rule with the domain expert *per field*, and write it down before scoring.
2. **Not all errors are equal.** A null where a value exists (a *miss*) sends the document to a human, which is costly but safe. An invented value where none exists (a *fabrication*) can corrupt records silently. Track:
   - accuracy per field,
   - **miss rate** (gold has a value, prediction is null),
   - **fabrication rate** (gold is null, prediction has a value),
   - **wrong-value rate** (both have values, and they differ).

Set acceptance thresholds per field with the problem owner (Chapter 39). For example, a near-zero fabrication rate on policy numbers and amounts, and more tolerance on free-text fields.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Output control | **Schema-constrained / strict** | Prompt-only JSON | Any production extraction or integration | Quick spikes; providers without support | Parse failures in production; brittle repair code |
| Missing values | **Nullable fields** | Required values | Real documents with gaps | The field is guaranteed present (system-generated) | Invented values in records |
| Business rules | **Validate in code** | Encode in the schema or the prompt only | Always, for consequential fields | Never as the only control | Valid-looking but wrong data |
| Repair | **One targeted repair → human** | Unlimited retries | Ambiguous or noisy documents | Never | Cost blow-ups; fabrications that "pass" by luck |
| Tool granularity | **Task-level tools** | Generic (raw SQL or HTTP) | Enterprise systems with permissions | Internal analysis sandboxes only | Injection risk, permission bypass, misuse |
| Forcing tool use | **auto + strict + instruction, or structured output** | A forced tool choice | Providers or models that restrict forcing | Older models where forcing is supported and needed | API errors after a model upgrade |

## Sahyadri Mutual: extracting claim forms

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 4. The claims-triage thin slice needs eight fields from each reimbursement claim form and hospital bill: patient name, policy number, hospital, admission date, diagnosis code, claim type, line items and total. These come from the documents in Chapter 07's landing zone, many of them phone photos (Chapter 18 covers the OCR and layout side).

**The design**, reviewed field by field with Sunil (the senior adjuster):
- **The schema** is the `ClaimForm` above. Sunil insists that policy number, diagnosis code and admission date be **nullable**, because "half the TPA forms leave the policy number blank and we look it up from the member ID."
- **Constrained output** on the regional deployment (Chapter 08), plus pydantic validation in `llmkit`.
- **Business rules:** the ICD-10 shape check; line items summing to the total within ₹1; the policy number looked up in the policy replica (Chapter 07). A *non-existent* policy number is never repaired by the model. It goes straight to human review.
- **The cascade** (Chapter 12): the small model extracts. Documents failing validation after one repair, or with totals above ₹2 lakh, escalate to the stronger model, then to an adjuster.
- **Tools for the Q&A assistant:** `get_claim_status(claim_number)`, `search_policy_clauses(query, policy_number)` and `get_policy_summary(policy_number)`, all read-only, with authorisation checks against the user's region (Chapter 09) and detailed descriptions written with Anita's call-centre team.

**The first measured run** on 150 labelled documents (fictional figures):

| Field | Accuracy | Misses | **Fabrications** |
|---|---|---|---|
| Total amount | 96% | 2 | 0 |
| Diagnosis code | 88% | 9 | 3 |
| Policy number | 91% | 6 | **7** |

The seven policy-number fabrications are the story of the week. On forms where the box was blank, the model "helpfully" produced a number in the right format. Two changes fixed it: a stronger field description ("null if the policy number box is empty; never infer one"), and the existence check against the policy replica, which now catches any number not found. The fabrication rate went to 0 on the next run of the same set. You report both the problem and the fix to Rajesh at the weekly sync, with the numbers. He's more reassured by the fact that you *measured* fabrications than by the final accuracy figure.

## Build spec: Validated claim-form extraction

- **Goal:** an extraction pipeline that turns documents into validated records, with honest field-level metrics.
- **Stack:** Python 3.12, pydantic v2, `llmkit` (Chapter 05) with a provider that supports schema-constrained output or strict tools (or a local model with a JSON grammar), pytest.
- **Inputs:** 40 synthetic claim-style documents you create (text or simple PDFs), with a gold JSON per document. Deliberately include missing fields (at least 8 documents with a blank policy number), illegible values, totals that don't add up, and free-text diagnoses.
- **Requirements:**
  1. A schema with nullable fields, enums, `extra="forbid"`, and descriptions written as instructions.
  2. Constrained output where the provider supports it, plus pydantic validation always.
  3. Business-rule validators: sum check, code format, an existence check against a small lookup table.
  4. A repair loop: at most 1 repair with the specific errors; then a `ContentError` → human queue. Existence-check failures go straight to the human queue.
  5. A scorer with per-field normalisation rules from a config file; reporting accuracy, miss rate, fabrication rate and wrong-value rate per field.
  6. A small tool-use agent (2–3 read-only tools) answering questions about the extracted records, with parallel calls, error results and a step limit.
- **Acceptance criteria:**
  - [ ] Field metrics for all fields, with fabrication reported separately, plus your measured numbers in the README
  - [ ] At least one documented fabrication found and fixed (with before and after numbers on the same set)
  - [ ] Repair and escalation rates reported
  - [ ] Unit tests (with fakes) for: a valid first try; repair succeeds; repair fails → escalation; existence failure → direct escalation; refusal or truncation handled
  - [ ] Tool loop tests: parallel calls return results together; a tool error comes back as an error result; the step limit stops runaway loops
- **Stretch:** compare constrained output against prompt-only JSON on the same documents, and report parse failures, repairs and field accuracy for each.

**Hand this to your coding agent:**
```text
Build `extract/` on my `llmkit` package (Python 3.12, pydantic v2, pytest).
schema.py: ClaimForm and LineItem exactly as in docs/schema.md (nullable fields, Literal enums, extra="forbid",
descriptions as instructions) plus a model_validator for business rules (ICD-10 regex, line-item sum within 1.0 of total).
lookup.py: policy existence check against data/policies.csv. pipeline.py: extract(doc) -> ClaimForm | Escalation:
use llmkit structured output with the JSON schema from ClaimForm.model_json_schema(); on ValidationError do ONE repair
call including e.errors(); if still invalid -> Escalation(reason="content_error"); if policy_number not found ->
Escalation(reason="unknown_policy") without repair; handle refusal and max_tokens stop reasons as Escalation.
score.py: per-field normalisation from normalise.yaml (case, whitespace, punctuation, date and number formats); report
accuracy, miss_rate, fabrication_rate, wrong_value_rate per field as a Markdown table. agent.py: a tool loop with
get_record(id), search_records(query) and summarise_totals(ids); run parallel tool calls concurrently, return all
results in one message, map exceptions to error results, max 8 steps. Tests use llmkit FakeLLM for every path.
```

## Mental game

Extraction work is where an FDE earns the trust of operations teams, the people who'd otherwise spend their days retyping forms. Their trust depends on one thing: knowing when the system is *not* sure. Design for honest uncertainty: nulls instead of guesses, escalation instead of silent repair, and fabrication rates reported openly. A system that says "I couldn't read this one" is far more valuable than one that's confidently wrong 5% of the time.

## Interview corner

1. **"How do you guarantee the model returns valid JSON?"**
   *Testing:* layered reliability.
   *Outline:* use schema-constrained output or strict tools where supported (beyond JSON mode, which guarantees only valid JSON); validate with pydantic anyway; handle refusals and truncation; one targeted repair with the errors; then escalate. Emphasise that a valid shape doesn't mean correct values.

2. **"Design an extraction pipeline for insurance claim forms."**
   *Testing:* an end-to-end design.
   *Outline:* OCR and layout (Chapter 18), a schema with nullable fields and enums (reviewed with experts), constrained extraction, business-rule and existence checks, a cascade by confidence and amount, a human review queue, field-level metrics including the fabrication rate, an audit trail, and feedback from reviewers into the eval set.

3. **"The model keeps inventing policy numbers. Fix it."**
   *Testing:* root-cause thinking.
   *Outline:* make the field nullable, with a "never infer" description; add an existence check against the source system; route failures to humans, not to repair; add golden cases with blank fields; measure the fabrication rate before and after.

4. **"Walk me through how function calling works, and what can go wrong."**
   *Testing:* loop mechanics.
   *Outline:* tools are defined; the model returns tool calls; your code validates, authorises and executes them; it returns all results (errors as error results) in one message; the loop continues to a final answer. What goes wrong: wrong tool choice (bad descriptions), unauthorised arguments, unbounded loops, dropped parallel results, side effects on retries, provider-specific tool-choice restrictions after model upgrades.

5. **"How do you design tools for an LLM?"**
   *Testing:* tool design judgement.
   *Outline:* clear verb-object names; detailed descriptions (when and when not to use it, what it returns); typed parameters with enums; task-level granularity; concise structured outputs with IDs; read-only by default, with approvals for side effects; as few tools as needed; test the tool-choice accuracy.

6. **"How do you measure extraction accuracy?"**
   *Testing:* evaluation rigour.
   *Outline:* a gold set built with experts; per-field normalisation agreed in advance; per-field accuracy plus miss, fabrication and wrong-value rates; thresholds set per field with the problem owner; break down by document type and source quality.

## Checklist

- [ ] I can explain the four levels of output control and what each guarantees.
- [ ] My extraction schemas use nullable fields, enums, no extra properties, and instructional descriptions.
- [ ] I validate business rules in code, repair at most once with specific errors, then escalate.
- [ ] My tool loops run parallel calls together, return errors as results, validate and authorise arguments, and are bounded.
- [ ] My tool descriptions say what, when, when not, and what is returned.
- [ ] I report per-field accuracy *and* fabrication rates, with written normalisation rules.

## Key takeaways

- **Constrained output and strict tools guarantee shape, not truth.** Validate business rules, and measure.
- **Make "unknown" representable.** Required fields for missing data force fabrication.
- **Repair once with specific errors, then escalate.** Never "repair" a value that must exist in a system of record.
- **The model requests; your code executes.** Validate, authorise, run parallel calls together, return errors as results, and bound the loop.
- **Tool descriptions are prompts.** Detailed descriptions are among the biggest levers on tool performance.
- **Measure per field, and track fabrications separately.** They're the most dangerous error.
- **Provider capabilities differ and change** (tool-choice forcing, schema limits). Re-check on every model change.

## Answers to "Pause and think"

**(1) The model prefers `search_documents` for policy-specific questions.** Rewrite both descriptions so their purposes don't overlap. `get_policy_document`: "Use when the question is about a specific customer's policy and you have, or can ask for, the policy number. Returns that policy's wording and riders." `search_documents`: "Use for general questions not tied to one policy. Do not use when a policy number is available." Make sure the policy number is available in context (or provide a tool to look it up). Add tool-choice test cases to the eval set. If the overlap is fundamental, consider merging them into one tool with an optional `policy_number` parameter.

## What's next

Chapter 15 starts the retrieval half of Part II: embeddings and vector search, meaning how meaning becomes geometry, how vector indexes trade accuracy for speed, and how to choose a vector store for a customer who already runs PostgreSQL.

## Sources

- [Anthropic, "Structured outputs"](https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md): constrained decoding, the two forms (`output_config.format` and `strict: true`), unsupported-feature errors, SDK handling of constraints, schema compile latency and caching. Read this session (part from a summary ⚠ Verify the limitations details).
- [Anthropic, "Tool use overview"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview.md): the tool_use / tool_result loop; client vs server tools; parallel tool use. Read this session.
- [Anthropic, "Define tools"](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools): detailed descriptions as "by far the most important factor," 3–4+ sentences, the tool_choice options. Read this session.
- Claude API reference (via the claude-api skill, Nov 2026): returning all parallel tool results in a single message; `is_error` for failed tools; parsing tool inputs as JSON; forced `tool_choice` returning errors on some newest models. ⚠ Verify against the live docs per model.
- [OpenAI, "Structured Outputs"](https://developers.openai.com/api/docs/guides/structured-outputs): the guarantee and its limits, JSON mode vs structured outputs, strict-schema rules (all required, `additionalProperties: false`, null unions), the refusal field. Read this session (schema rules from a summary ⚠ Verify).
- [OpenAI, "Function calling"](https://developers.openai.com/api/docs/guides/function-calling): the five-step flow, strict mode recommendation, parallel calls, function-definition best practices (intern test, enums, fewer than 20 functions). Read this session (parts from a summary).
- [Google AI Studio, "Function calling"](https://aistudio.google.com/docs/function-calling) and ["Structured output"](https://aistudio.google.com/docs/structured-output): the model does not execute functions; auto/any/none modes; parallel and compositional calls; schema adherence and unenforced keywords. Read this session (parts from a summary ⚠ Verify).
- **Code verification (this session, Python 3.14.6, pydantic 2.14.4):** schema generation (all fields required, `additionalProperties: false`, nullable fields as anyOf with null); business-rule validation; a repair loop (repaired after one repair; a double failure escalated); a field scorer (showing a normalisation mismatch and one fabricated policy number); a tool-use loop (parallel calls, an error result, 2 model turns within an 8-step limit).
