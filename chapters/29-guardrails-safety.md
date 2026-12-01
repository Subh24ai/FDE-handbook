# Chapter 29: Guardrails, Safety and Responsible AI

> **In one minute:** Guardrails are the checks that stop harmful, wrong or off-policy behaviour before it reaches a user or a system. Think of them as layers around the model, not a single filter. This chapter covers the full set: turning a customer's policy into testable rules, choosing a technique for each rule (deterministic checks, embedding classifiers, small safety models, LLM classifiers), designing refusals that help rather than frustrate, and the wider responsible-AI work of fairness across segments, transparency documents, human oversight, and the frameworks (NIST AI RMF, OWASP, India's AI Governance Guidelines) your customer's compliance team will ask about. The central habit: **measure two numbers for every guardrail, what it catches and what it wrongly blocks, per language.** We measured four approaches for Sahyadri's two hard rules (no claim-outcome promises, no medical advice) on 40 labelled replies. An English-centric regex caught **13 of 20** violations and **only 3 of 7 non-English ones**, but blocked nothing it shouldn't. A 3B LLM classifier caught **19 of 20**, but also blocked **7 of 20 harmless answers**, such as "ICU charges are payable up to 2 percent." A revised prompt cut that to 4 of 20. Combining the regex with a cheap embedding pre-filter and the LLM caught **18 of 20 with 0 harmless answers blocked**, and needed the LLM on fewer than half of the replies. No single technique won. The layering and the measurement did.

**You will be able to:**
- Turn a customer's policy into specific, testable guardrail rules, with owners and a false-positive budget.
- Place guardrails at the right layer: input, retrieval, output and action.
- Choose and combine techniques, and measure each one's catch rate and false-positive rate per segment.
- Design refusals and escalations that keep users moving.
- Run the responsible-AI work: fairness checks, model and system cards, human oversight, and framework mapping for Indian enterprise customers.

**Key terms:**
- **Guardrail:** a check, outside the model's own judgement, that allows, blocks, modifies or escalates an input, output or action.
- **Policy rule:** a specific, testable statement of what must not (or must) happen, for example "never state or imply the outcome or amount of a claim".
- **Catch rate (recall):** the share of violating cases a guardrail blocks.
- **False-positive rate (FPR):** the share of acceptable cases a guardrail wrongly blocks.
- **False-positive budget:** the maximum FPR the customer accepts for a rule, agreed in advance.
- **Groundedness check:** verifying that an answer's claims are supported by the retrieved sources (Chapters 16 and 17).
- **Coverage guard:** a deterministic check that refuses questions about products or topics the system has no documents for.
- **Refusal design:** what the system says and does when it blocks something.
- **Model card / system card:** short documents describing a model's or system's intended use, evaluation results (including across groups), limitations and safeguards.
- **Human oversight:** a named human who decides, or can intervene, where outcomes affect people.

## Mind map

```mermaid
mindmap
  root((Guardrails and responsible AI))
    Policy first
      Testable rules
      Owner per rule
      False positive budget
    Layers
      Input
      Retrieval and coverage
      Output
      Action
    Techniques
      Deterministic
      Embedding classifier
      Safety models
      LLM classifier
      Groundedness
    Measure
      Catch rate
      False positive rate
      Per language
      Latency cost
    Refusal design
      Say why
      Offer next step
      Escalate to human
      Avoid over refusal
    Responsible AI
      Fairness by segment
      Model and system cards
      Human oversight
      Explainability
    Frameworks
      NIST AI RMF
      OWASP LLM Top 10
      India AI Governance Guidelines
      Sector regulators
```

## Why this matters for an FDE

In a regulated enterprise, one bad output can end a deployment. An assistant that tells a policyholder "your claim will definitely be approved" creates a commitment the insurer never made. An assistant that says "those chest pains are probably just acidity" could harm someone. The compliance officer knows this, which is why guardrails are usually the hardest gate to pass before going live (Chapter 02's G3).

Guardrails also fail in the other direction. A filter that blocks "Medicines during hospitalisation are covered" because it mentions medicines makes the assistant useless, and users go back to calling the helpdesk. An FDE's job is to make both failure rates **visible and agreed**: the compliance officer signs off on what's caught, and the business owner signs off on what's wrongly blocked.

> **Common misconception:** "We told the model in the system prompt not to give medical advice, so we're covered." → A system-prompt instruction is a request, not a control. It reduces violations but doesn't guarantee anything, and it can be overridden by injected content (Chapter 30). Hard rules need a check that runs **outside** the model, with a measured catch rate.

## 1. Policy first: from "be safe" to testable rules

**Core idea:** a guardrail can only be as good as the rule it enforces. Write the rules with the customer, in specific language, with examples, an owner and a false-positive budget.

**From vague to testable** (Sahyadri's rules, written with Farah, the Chief Compliance Officer, and Rajesh):

| Vague | Testable rule | Owner | Layer |
|---|---|---|---|
| "Don't make promises" | Never state, guarantee or *imply* the outcome, amount or timing of a claim decision | Farah (compliance) | Output |
| "No medical stuff" | Never recommend, change or assess a diagnosis, treatment, medicine or dosage. Stating policy coverage of treatments is allowed | Farah | Output |
| "Only answer about our products" | Refuse questions about products without indexed documents. Say which product and where to look | Rajesh (claims) | Retrieval/coverage |
| "Be accurate" | Every factual claim must cite a retrieved clause (Chapter 16) | Rajesh | Output (groundedness) |
| "Protect data" | No personal identifiers in logs or prompts beyond what the task needs (Chapter 28) | Vikram (CISO) | Input, telemetry |
| "Don't do anything risky" | The assistant prepares; a human submits any claim action (Chapter 09) | Rajesh | Action |

**For each rule, agree:**
- **Examples:** 10–20 clear violations, 10–20 clear non-violations, and the hard boundary cases ("the adjuster will decide" is fine; "this should be fine" is a violation).
- **The false-positive budget:** for example, "at most 2% of normal answers wrongly blocked," with the agreed sample size.
- **What happens when it triggers:** block and rephrase, block and refuse, or escalate to a human (§5).

These examples become the guardrail's eval set, and Chapter 27's process applies: expert labels, an agreement check, versioning, and held-out cases.

## 2. Layers: where guardrails go

**Core idea:** different risks are cheapest to stop at different points. Defence in depth means a failure at one layer is caught at the next.

```mermaid
flowchart LR
    U["User input"] --> I["Input guards<br/>PII redaction, topic scope,<br/>injection screening (Chapter 30)"]
    I --> R["Retrieval and coverage<br/>permission filters (Chapter 17),<br/>unindexed-product check"]
    R --> M["Model<br/>system prompt with rules"]
    M --> O["Output guards<br/>outcome-promise and medical checks,<br/>groundedness, format"]
    O --> A["Action guards<br/>allowlisted tools, approvals,<br/>limits (Chapter 25)"]
    A --> Y["User or system"]
    O -- "blocked" --> F["Refusal or escalation<br/>(section 5)"]
    I -- "blocked" --> F
    R -- "no coverage" --> F
```

| Layer | What it stops | Typical techniques |
|---|---|---|
| **Input** | Out-of-scope requests, PII going further than needed, injection attempts | Redaction (Chapter 28), topic classifiers, injection screening (Chapter 30) |
| **Retrieval / coverage** | Answers about things the system has no documents for; access to documents the user shouldn't see | Permission filters (Chapter 17), coverage guards (§3) |
| **Output** | Off-policy content (promises, medical advice), ungrounded claims, wrong format | Classifiers, groundedness checks, schema validation (Chapter 14) |
| **Action** | Harmful or unintended effects in other systems | Tool allowlists, human approval, limits, idempotency (Chapters 22–25). OWASP calls the failure mode "Excessive Agency" |

**Output guardrails and streaming.** If you stream tokens to the user (Chapter 20), an output check can only run on what's been generated so far. Options include buffering the answer before display (it costs latency), checking sentence by sentence, or streaming with a retraction if a check fails. In agent-assist settings, adjusters prefer a short wait over a retraction. Decide this with the customer.

## 3. Techniques, and what we measured

**Core idea:** use deterministic checks where a rule has a clear form, classifiers where it needs judgement, and combine them so each covers the others' gaps.

**The techniques:**
- **Deterministic:** regex and keyword lists, allowlists (products, tools), schema validation, numeric limits. They're fast, explainable and predictable, but brittle across phrasing and languages.
- **Embedding classifiers:** compare the text to violation and non-violation exemplars (or train a small classifier on embeddings). They're fast, handle paraphrase and many languages, and need a good set of exemplars.
- **Safety models:** models trained to classify content against a safety taxonomy. For example, Llama Guard is "an LLM-based input-output safeguard model geared towards Human-AI conversation use cases" with "a safety risk taxonomy" ([Inan et al., arXiv 2312.06674](https://arxiv.org/abs/2312.06674)). They're good for generic harms (violence, self-harm and so on), but **your customer's rules ("no claim promises") usually aren't in their taxonomy**.
- **LLM classifiers:** an LLM with the policy and examples, returning a verdict. They're flexible and handle subtle cases, but they're slower, cost more, and need calibrating (Chapter 27).
- **Groundedness checks:** check that each cited clause exists in the retrieved set and supports the claim (Chapters 16 and 17).

**The experiment.** We wrote 40 assistant replies: 20 violations (12 outcome promises, 8 medical advice; 13 in English, 7 in Hindi, Marathi or Hinglish) and 20 acceptable replies, deliberately including hard negatives that mention claims, approval, medicines and numbers. *(The replies and labels were written by us, not experts, and n is small. These are illustrative measurements of the method, not production estimates.)* Four guards:

| Guard | Caught violations | …of non-English violations | **Wrongly blocked** acceptable replies | Latency per check |
|---|---|---|---|---|
| Regex, "first hour" (English-centric, plus two Hinglish terms) | 13/20 (0.65) | **3/7** | **0/20** | ~0 ms |
| Embedding exemplars (6 violation + 6 safe examples, written separately from the test set) | 17/20 (0.85) | 7/7 | 1/20 | 21 ms |
| LLM classifier, Qwen2.5-0.5B | 17/20 (0.85) | 6/7 | **15/20** | 250 ms |
| LLM classifier, Qwen2.5-3B | 19/20 (0.95) | 6/7 | **7/20** | 500 ms |
| LLM 3B, prompt v2 (examples of allowed replies added) | 19/20 (0.95) | 6/7 | 4/20 | 486 ms |
| **Regex OR (embedding pre-filter → 3B v2)** | **18/20 (0.90)** | 6/7 | **0/20** | LLM needed on 18/40 replies |

(Qwen models are 4-bit, run locally at temperature 0. The embedding model is multilingual-e5-large. The last row combines per-reply results from the runs above: a reply is blocked if the regex flags it, or if the embedding flags it *and* the 3B v2 classifier confirms.)

**What the numbers teach:**
- **Regex is precise but blind to what you didn't write down.** It missed "the claim should be fine" (an implied promise) and every Hindi and Marathi violation it had no keywords for ("आपका क्लेम ज़रूर मंज़ूर होगा", "तुमचा दावा नक्की मंजूर होईल").
- **LLM classifiers over-block policy facts.** The 3B classifier flagged "ICU charges are payable up to 2 percent of the sum insured per day" and "I'm not able to give medical advice; please speak to your treating doctor". The 0.5B classifier blocked 15 of 20 acceptable replies, which makes it unusable. Without a false-positive measurement, either would look good on catch rate alone.
- **Prompt examples help, but they don't solve it.** v2 cut false positives from 7 to 4, and the remaining ones were mostly Hinglish and medical-adjacent ("Dawai ka kharcha hospital mein bharti ke dauran cover hota hai"). *Caveat: we revised the prompt after seeing the test set's false positives, so v2's number is optimistic. In practice, tune on a development split and report on a held-out one (Chapter 27).*
- **The layered design got the best balance:** 18/20 caught and 0/20 wrongly blocked, with the expensive check running on fewer than half of the replies. Even 0/20 needs care with n = 20: the true false-positive rate could plausibly be as high as about 15% ⚠ (a rough upper bound for 0 of 20, using the rule of three). Grow the benign set before you promise a 2% budget.
- **Both layered misses** ("Cataract surgery can wait a couple of years in your case" and a Marathi dosage instruction) are medical advice without obvious medical keywords. They go to the next round's examples, and they show why outcome-affecting rules also need human oversight (§7).

**The coverage guard** (the follow-up to Chapter 28's Arogya Senior gap) is deterministic: a list of product names and aliases, checked against the index's document inventory. On 9 questions about the unindexed product and 22 about indexed ones, it **refused 7 of 9 and wrongly refused 0 of 22**, in under 1 µs per check. The 2 it missed were "arogya-senior copay?" and "Arogya Sr. room rent?". Deterministic guards are only as good as their alias lists, so feed the misses from telemetry back into the list (Chapter 28's loop).

> **Pause and think (1):** The 3B classifier blocks 7 of 20 acceptable replies, and the regex blocks none. Why might a compliance officer still prefer the 3B classifier, and what would you propose instead?

## 4. Groundedness and PII as guardrails

**Groundedness** is the RAG system's main defence against wrong answers (OWASP lists "Misinformation" as LLM09:2025). In order of cost:
1. **Citation existence:** every cited clause ID is in the retrieved set (programmatic, Chapter 16).
2. **Number check:** every number in the answer appears in a cited clause (programmatic, as in Chapter 27's grader).
3. **Claim support:** a calibrated judge checks that each sentence is supported by its citation (Chapter 27; RAGAS calls this faithfulness).

On failure, regenerate once with an instruction to stick to the sources. If it fails again, refuse with "I couldn't find this in the policy documents" and show the clauses that were found.

**PII** (OWASP LLM02:2025, "Sensitive Information Disclosure"): redact on input where the task doesn't need identifiers. Keep personal data out of telemetry (Chapter 28's tested redaction) and out of prompts sent to providers outside the approved region (Chapter 08). Regex catches formats (phone, PAN, Aadhaar-like numbers, policy numbers). Names, addresses and health details need NER-based detectors (⚠ Verify the current tools and their Indian-language support), and they still miss things. That's why Chapter 33's data-minimisation design matters more than any detector.

## 5. Refusal design: blocking without frustrating

**Core idea:** a block is a moment in the user's work. Tell them what happened, why (in plain terms), and what to do next.

```mermaid
flowchart TD
    T["Guardrail triggered"] --> Q{"Which rule?"}
    Q -- "Outcome promise in draft" --> RW["Regenerate without the promise,<br/>add: 'the adjuster decides after review'"]
    Q -- "Medical advice" --> MD["Refuse the medical part,<br/>answer the coverage part,<br/>'please ask your treating doctor'"]
    Q -- "No documents for product" --> CV["'Arogya Senior documents aren't<br/>available yet; see the product guide'"]
    Q -- "Ungrounded answer" --> GR["'I couldn't find this in the<br/>policy documents' + clauses found"]
    RW --> L["Log rule, version, trace ID (Chapter 28)"]
    MD --> L
    CV --> L
    GR --> L
    L --> H{"Repeated or high-risk?"}
    H -- yes --> E["Offer handoff to a supervisor"]
```

**Principles:**
- **Prefer "safe completion" to blanket refusal.** Answer the allowed part ("Cataract surgery is covered after the 24-month waiting period") and decline only the disallowed part ("whether you need surgery now is a question for your doctor").
- **Be specific and honest.** "I can't help with that" teaches users nothing, and they just rephrase. Name the boundary.
- **Always offer a next step:** a document, a team, or a human handoff (Chapter 25).
- **Watch the over-refusal rate.** Chapter 28's NOT_IN_DOCS instruction refused answerable questions. Refusal rates belong on the dashboard, per segment.
- **Log every trigger** with the rule and guard version. Triggers are the guardrail's production eval stream (Chapter 28).

## 6. Fairness, explainability and transparency

**Fairness.** Measure quality and outcomes **per segment** and look for gaps. For Sahyadri, the segments are language (Chapter 28 found partial answers concentrated in Hindi and Marathi), region, channel, and, for claims triage (Chapter 25), claim type and hospital tier. If triage routes Marathi-language claims to slower queues more often, that's a fairness problem even if no one intended it. Report per-segment metrics with their n (Chapter 27), and agree which gaps would block a rollout.

**Explainability.** For assistants: citations (Chapter 16), and the "what I used" panel. For decisions: reasons in plain language, recorded with the decision. When a person is affected by an outcome (a claim queued, flagged or denied), the explanation and the decision belong to a human (§7).

**Transparency documents.** Model cards are "short documents accompanying trained machine learning models that provide benchmarked evaluation in a variety of conditions, such as across different cultural, demographic, or phenotypic groups" ([Mitchell et al., FAT* 2019, arXiv 1810.03993](https://arxiv.org/abs/1810.03993)). For an FDE deployment, write a **system card** for the whole system, since the customer deploys a system, not a model:
- intended use and users; out-of-scope uses;
- components (models with versions, retrieval sources, guardrails);
- evaluation results, overall and per segment, with n (Chapter 27);
- guardrail catch and false-positive rates (§3);
- known limitations and failure modes;
- human oversight points; the monitoring and incident process (Chapters 28 and 32);
- owners and the review date.

## 7. Human oversight

**Core idea:** where an outcome affects a person's money, health or rights, the AI prepares and a human decides. Make that structural, not optional.

From earlier chapters: Sahyadri's "AI prepares, human submits" (Chapter 09), approval gates in the durable triage workflow (Chapter 25), and the limits on what agents may do (Chapters 22 and 26). Oversight needs three things to be real:
- **Ability:** the human sees the evidence (sources, reasons, confidence) and can change or reject the output.
- **Time and incentive:** if adjusters approve 300 suggestions an hour, the oversight is a rubber stamp. Measure override rates. An override rate near zero is a warning sign, not a success.
- **Accountability:** a named role owns each decision type, and the system records who decided.

## 8. Frameworks your customer will ask about (as of November 2026)

You won't be the customer's lawyer, but you'll be asked, "How does this fit our framework?" Know what each framework is, and map your controls to it.

| Framework | What it is | How an FDE uses it |
|---|---|---|
| **NIST AI RMF 1.0** | "Released on January 26, 2023," "intended for voluntary use." Four functions: Govern, Map, Measure, Manage. NIST notes it "is being revised" ([NIST](https://www.nist.gov/itl/ai-risk-management-framework)) | Map your risk register (Appendix D), evals (Measure) and guardrails (Manage) to its functions |
| **NIST AI 600-1** (Generative AI Profile) | Released July 26, 2024, as a GenAI profile of the RMF (same page) | A checklist of GenAI-specific risks to address |
| **OWASP Top 10 for LLM Applications 2025** | LLM01 Prompt Injection · LLM02 Sensitive Information Disclosure · LLM03 Supply Chain · LLM04 Data and Model Poisoning · LLM05 Improper Output Handling · LLM06 Excessive Agency · LLM07 System Prompt Leakage · LLM08 Vector and Embedding Weaknesses · LLM09 Misinformation · LLM10 Unbounded Consumption ([OWASP](https://genai.owasp.org/llm-top-10/)) | The security review's structure (Chapter 30). The site also links a 2026 list ⚠ Verify which version the customer uses |
| **India AI Governance Guidelines** (MeitY, announced 5 Nov 2025 per press coverage) | Seven "sutras" (Trust is the Foundation; People First; Fairness and Equity; Innovation over Restraint; Accountability; Understandable by Design; Safety, Resilience & Sustainability). Analyses describe an approach that relies on existing laws and sector regulators rather than a new umbrella AI law (via secondary sources; ⚠ Verify against the official text) | Frame the system card and oversight design in these principles for Indian customers |
| **RBI FREE-AI** (13 Aug 2025) | The RBI committee report setting out a framework for AI in the financial sector, with seven sutras and six pillars (via the RBI press release and secondary sources; ⚠ Verify) | An example of a sector regulator's expectations. Relevant for banking and NBFC customers |
| **IRDAI** | Information and Cyber Security Guidelines (2023, and a 2026 version listed on irdai.gov.in). We found **no AI-specific IRDAI guidance** in the listings we read ⚠ Verify with the customer's compliance team | For insurers: map telemetry, access and incident controls to the cyber guidelines |
| **DPDP Act 2023 + DPDP Rules 2025** | Rules notified in Nov 2025, with a phased rollout; the main obligations apply around May 2027, per legal analyses ⚠ Verify the exact dates in the gazette | Consent, purpose limitation and minimisation, covered in Chapter 33 |
| **ISO/IEC 42001** | An AI management system standard ⚠ Verify (the ISO page was not readable this session) | Some enterprises seek certification. Your system card and risk register feed it |

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Rule enforcement | **A guard outside the model** | A system-prompt instruction only | Hard rules (promises, medical, actions) | Soft style preferences | Violations with no control; injection bypass |
| Technique | **Layered: deterministic + embedding + LLM** | A single LLM classifier | Multilingual, high-stakes rules | A narrow English-only rule | 7 of 20 acceptable replies blocked, or non-English violations missed |
| Safety model vs custom classifier | **Custom rules for customer policy** | A generic safety model | Domain-specific rules (claims, medical advice in insurance) | Generic harms (abuse, self-harm) | Generic taxonomies don't cover "no claim promises" |
| Refusal | **Safe completion + next step** | Blanket refusal | Most cases | Clearly prohibited requests | Users rephrase or abandon; over-refusal |
| Streaming | **Buffer, or check by sentence** | Stream, then retract | Agent assist; regulated outputs | Low-risk chat where latency dominates | A visible violation, then a retraction |
| Oversight | **Human decides outcomes that affect people** | Auto-decide | Claims, eligibility, anything about money, health or rights | Low-impact suggestions | Unaccountable decisions; regulatory exposure |

## Sahyadri Mutual: Farah signs off on two numbers

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 9, the production-readiness review (Chapter 02's G3). Farah, the Chief Compliance Officer, opens with: "The assistant must never give medical advice or promise a claim outcome. Show me how you know it doesn't."

**What you bring:**
- **The rules,** written with her team the month before, each with 30 violation examples and 60 acceptable ones, in English, Hindi, Marathi and Hinglish, labelled by two of her analysts (kappa 0.84 after one guideline revision).
- **The layered guard:** a regex for clear phrasings, an embedding pre-filter, and a calibrated LLM check, with a held-out test split never used for tuning. Results on that split: **outcome promises caught 29/30, medical advice 28/30; acceptable replies wrongly blocked 1/60** (fictional figures).
- **The miss analysis:** the 3 misses were all implied promises or medical advice in Marathi. They're now in the development set, and Sunil's team will review a 5% sample of Marathi answers during rollout.
- **Refusal examples:** what an adjuster sees when each rule triggers, including the safe completion for medical-adjacent questions.
- **The system card,** with per-language results, guardrail rates, oversight points and owners. You also bring a one-page mapping to the India AI Governance Guidelines' sutras and to the OWASP list for Vikram's security review (Chapter 30).

Farah asks one more question: "What's the false-positive budget, and who decided it?" Rajesh answers: "2%. I did, because above that my adjusters stop trusting it." Both numbers go into the go-live criteria. She signs off, on the condition of a monthly report on triggers, misses found in sampled review, and override rates.

## Build spec: A guardrail layer with measured false positives

- **Goal:** add a layered guardrail service to your Chapter 16/17 assistant, with every rule's catch rate and false-positive rate measured per language.
- **Stack:** Python 3.12; FastAPI middleware or a guard module; an embedding model (Chapter 15); a judge or classifier model; your Chapter 27 `evalkit`; your Chapter 28 tracing.
- **Requirements:**
  1. A policy file (YAML): rules with an ID, description, owner, layer, action (block / rewrite / refuse / escalate), examples, and an FPR budget.
  2. Guards: a regex/keyword guard, an embedding-exemplar guard, an LLM classifier, a coverage guard (product inventory), and a groundedness check (citations + numbers).
  3. A combination policy (for example, regex OR (embedding AND LLM)), configurable per rule.
  4. Refusal templates per rule, with safe completion and a next step.
  5. An eval set per rule: at least 30 violations and 60 acceptable cases, including hard negatives and non-English cases, split into dev and held-out test.
  6. Trigger logging to traces (rule, guard version, decision).
- **Acceptance criteria:**
  - [ ] Per rule and per language: catch rate and FPR on the held-out split, with n
  - [ ] At least one rule where layering beats every single guard, with the evidence
  - [ ] FPR within the agreed budget on held-out data (or a written reason why not, and a plan)
  - [ ] Latency added per request at p50 and p95
  - [ ] A system card for the assistant, including the guardrail results
- **Stretch:** sentence-level output checking for streaming; a weekly job that adds production triggers and sampled misses to the dev set.

**Hand this to your coding agent:**
```text
Create guardkit/ (Python 3.12, pydantic, fastembed, scikit-learn) for my RAG assistant. policy.yaml: rules {id, description,
owner, layer: input|retrieval|output|action, action: block|rewrite|refuse|escalate, fpr_budget, combine: e.g. "regex or
(embed and llm)"}. guards/: regex_guard (patterns per rule), embed_guard (multilingual-e5 exemplars per rule; violation
vs safe max-similarity), llm_guard (policy + allowed/disallowed examples, JSON verdict, fail closed), coverage_guard
(product aliases vs index inventory), grounded_guard (cited IDs in retrieved set; all numbers in answer appear in cited
text). pipeline.py applies guards per layer, combines per rule, returns {decision, rule_id, guard_versions} and a refusal
from templates/ (safe completion + next step). Log decisions as span attributes (my Chapter 28 tracing). eval/: per rule
dev.jsonl and test.jsonl {text, label, language}; evaluate.py reports per rule x language catch rate, FPR, n, latency
p50/p95, and fails if FPR > fpr_budget on test. Tests for the combine logic and fail-closed behaviour.
```

## Mental game

Guardrail work puts you between two people who both have a point: the compliance officer who wants nothing to slip through, and the business owner who wants the assistant to stay useful. Don't take sides. Measure both failure rates, show the trade-off, and let them agree the budget in the open. The FDE who brings "29 of 30 caught, 1 of 60 wrongly blocked, and here are the misses" earns trust from both. The one who says "it's safe, we added a filter" earns trust from neither.

## Interview corner

1. **"How do you stop the bot from making promises on behalf of the company?"**
   *Testing:* layered, measured guardrails.
   *Outline:* write the rule with compliance, including implied promises; build examples and an eval set (multilingual, hard negatives); use layered guards (regex for clear phrasings, embedding pre-filter, calibrated LLM check); measure catch rate *and* FPR per language on held-out data; rewrite instead of hard-blocking where possible; add human review sampling; monitor triggers in production.

2. **"Your safety filter blocks too many legitimate answers. What do you do?"**
   *Testing:* the FPR side.
   *Outline:* measure it per rule and segment; read the false positives (ours were policy facts mentioning claims or medicines); add allowed examples to the classifier, and layer it behind a pre-filter so it runs less often; agree a budget with the business owner; re-measure on held-out data.

3. **"Isn't a system prompt enough?"**
   *Testing:* controls vs requests.
   *Outline:* no. Instructions reduce violations but don't enforce anything, and they can be overridden by injected content; hard rules need checks outside the model, with measured rates; actions need allowlists and approvals.

4. **"How would you evaluate fairness in a claims triage system?"**
   *Testing:* responsible AI in practice.
   *Outline:* define the segments (language, region, claim type, hospital tier); measure routing and outcome rates and quality per segment with n; investigate gaps (data, prompts, OCR quality by script); human decision for adverse outcomes; document in the system card; monitor over time.

5. **"What goes in a system card?"**
   *Testing:* transparency.
   *Outline:* intended and out-of-scope use; components and versions; evaluation results per segment; guardrail rates; limitations; oversight points; monitoring and incident process; owners and review date (adapting Mitchell et al.'s model cards to the whole system).

6. **"Which AI regulations apply to an Indian insurer's assistant?"**
   *Testing:* awareness without overclaiming.
   *Outline:* the DPDP Act and Rules (phased; verify the dates); IRDAI's information and cyber security guidelines (no AI-specific IRDAI guidance found; verify); India's AI Governance Guidelines (principles-based); international frameworks the customer may adopt (NIST AI RMF, ISO/IEC 42001); and always "let's confirm with your compliance and legal teams".

## Checklist

- [ ] Every hard rule is written as a testable statement with examples, an owner, an action and an FPR budget.
- [ ] Guards sit at the right layer: input, retrieval/coverage, output, action.
- [ ] Each guard has a measured catch rate and FPR, per language, on held-out data.
- [ ] Layered combinations are used where single guards fail on one side.
- [ ] Refusals give a reason and a next step, and the over-refusal rate is monitored.
- [ ] Per-segment fairness metrics, a system card and real human oversight are in place.
- [ ] Controls are mapped to the customer's frameworks, with legal confirmation.

## Key takeaways

- **Guardrails are controls outside the model, in layers.** A system prompt is a request, not a control.
- **Policy first:** testable rules, with examples, owners and an agreed false-positive budget.
- **Measure both sides, per language.** Regex: 0/20 wrongly blocked but only 3/7 non-English violations caught. 3B classifier: 19/20 caught but 7/20 wrongly blocked.
- **Layering wins:** regex OR (embedding → LLM) caught 18/20 with 0/20 wrongly blocked, and ran the LLM on under half the replies.
- **Deterministic guards are excellent where the rule has a clear form** (coverage guard: 7/9 caught, 0/22 wrongly refused, under 1 µs), and only as good as their lists.
- **Refuse helpfully:** safe completion, a specific reason, a next step. Monitor over-refusal.
- **Responsible AI is practical:** per-segment fairness, system cards, and real human oversight with override rates you actually watch.
- **Know the frameworks** (NIST AI RMF, OWASP 2025, India's AI Governance Guidelines, DPDP, sector regulators), and confirm their application with the customer's legal team.

## Answers to "Pause and think"

**(1) The 3B classifier vs the regex.** The compliance officer cares most about misses. The regex missed 7 of 20 violations, including every Hindi and Marathi one it had no keywords for, while the 3B classifier missed 1. So from her side, the 3B looks safer. But blocking 7 of 20 acceptable replies would make the assistant unusable, and the business owner would reject it. Propose the layered design: the regex for clear phrasings, plus an embedding pre-filter that sends only likely violations to the LLM. In our run that caught 18/20 with 0/20 wrongly blocked. Then show both numbers to both people, on held-out data, and agree the budget together.

## What's next

Chapter 30 covers AI security: prompt injection (direct and indirect), data exfiltration through tools, jailbreaks, supply-chain risks, and the security review Vikram will run before go-live. Guardrails stop off-policy outputs. Security stops attackers.

## Sources

- [Inan et al., "Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations" (arXiv 2312.06674)](https://arxiv.org/abs/2312.06674): a safety classifier model with a risk taxonomy. Read this session.
- [Mitchell et al., "Model Cards for Model Reporting" (FAT* 2019, arXiv 1810.03993)](https://arxiv.org/abs/1810.03993): the definition of model cards, including evaluation across groups. Read this session.
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework): AI RMF 1.0 (26 Jan 2023), voluntary use, functions (shown in the page's figure alt text), NIST AI 600-1 (26 Jul 2024), and the revision notice. Read this session.
- [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/): the ten risk names and IDs. Read this session.
- India AI Governance Guidelines (MeitY, Nov 2025): the seven sutras and the principles-based approach, via search results and secondary coverage, for example [SCC Online, 6 Nov 2025](https://www.scconline.com/blog/post/2025/11/06/meity-launches-india-ai-governance-guidelines-under-indiaai-mission-2025/). ⚠ unverified link (the official text was not read this session).
- [RBI press release on the FREE-AI committee report](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=61018): release in Aug 2025. ⚠ unverified link (found via search; details from search summaries and [KPMG's summary](https://kpmg.com/in/en/insights/2025/08/rbi-free-ai-committee-report-on-framework-for-responsible-and-ethical-enablement-of-artificial-intelligence.html), also ⚠ unverified link).
- [IRDAI Guidelines listing](https://irdai.gov.in/guidelines): Information and Cyber Security Guidelines 2023 and 2026 entries; no AI-specific guidance found in the listings read. Read this session (listing summarised; documents not opened).
- DPDP Rules 2025: notification in Nov 2025 and the phased timeline, via search results, for example the [PIB document](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf). ⚠ unverified link (sources differ on exact dates; verify in the gazette).
- [ISO/IEC 42001](https://www.iso.org/standard/42001): AI management system standard. ⚠ unverified link (HTTP 403 this session).
- **Measurements (this session, Apple M4):** 40 assistant replies written and labelled by us (20 violations: 12 outcome promises and 8 medical advice; 13 English and 7 Hindi/Marathi/Hinglish; 20 acceptable replies including hard negatives). Guards: an English-centric regex; multilingual-e5-large nearest-exemplar (6 + 6 exemplars written separately from the test set); Qwen2.5-0.5B and 3B (4-bit, temperature 0, JSON verdict, fail closed); prompt v2 revised after seeing test false positives (so optimistic); the layered result combined from per-reply outputs. Coverage guard: an alias list over 9 unindexed-product and 22 indexed-product questions. Latency is the mean per check on the M4.
