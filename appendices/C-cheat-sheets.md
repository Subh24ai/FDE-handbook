# Appendix C: Cheat Sheets

> One page per Part: the decisions that matter, the numbers this book measured (each with its chapter, so you can check the conditions before quoting it), and the checklist to run before you move on. Every number here was measured in this book's experiments on an Apple M4 laptop with small local models and fictional data, or comes from a cited source. Quote them as "in one test", not as general truths.

## Part 0: Orientation (Ch 01–04)

**Decisions**
- Read the job description, not the title: production code + travel + no quota + field feedback = a builder FDE (Ch 01).
- Run engagements through gates with kill criteria: G1 discovery → G2 POC → G3 pilot → G4 handover (Ch 02).
- Nine habits, from ownership to judgement about when to hack (Ch 03); a 24-skill map (T1–T13, C1–C4, B1–B3, M1–M4) and a 26-week plan (Ch 04).

**Checklist:** skill self-audit done with evidence · three portfolio projects chosen (P1–P3) · weekly rhythm in the calendar.

## Part I: Engineering bedrock (Ch 05–10)

**Decisions**
- Typed, tested Python with retries (full jitter), timeouts and a FakeLLM for tests (Ch 05).
- Long tasks as 202 + a job resource, with idempotency keys (Ch 06).
- Data: watermark extracts, upsert keys, quarantine with reasons, PII masked before anything leaves the customer (Ch 07).
- Deploy into the customer's cloud with private endpoints, managed identity, IaC and CI/CD (Ch 08).
- Permissions as group IDs on every chunk, filtered *inside* retrieval; caches keyed by groups (Ch 09).
- AI coding tools: specs and enforcement (permissions, hooks, sandboxes), not instructions alone (Ch 10).

**Numbers:** a non-root container image of 247 MB (Ch 08).

**Checklist:** tests run offline in under a minute · secrets in a vault · least-privilege access · CI on every change.

## Part II: LLM foundations (Ch 11–21)

**Decisions**
- Count tokens per language: Indian languages can cost several times English (Ch 11). Pick models by evals on *your* tasks, and plan for deprecations (Ch 12).
- Prompts: stable prefix first, versioned, regression-tested (Ch 13). Schemas guarantee shape, not truth: allow nulls, validate, escalate (Ch 14).
- Retrieval: filter inside the index search (iterative scans), use multilingual embeddings, structure-aware chunks with headers, version filters (Ch 15–16). Improve one step at a time, per category (Ch 17).
- Documents: classify text-layer pages vs scans; route low-confidence fields to humans (Ch 18).
- Fine-tune last, after prompting, retrieval and small trained heads (Ch 19). Self-host for residency, scale or control, with batching (Ch 20). Voice: stream, and evaluate per language (Ch 21).

**Numbers (measured)**
- Tokenizer ratios vs English: 1.03× to 5.86× across 6 tokenizers and Hindi/Marathi/Hinglish (Ch 11).
- HNSW 95.3% recall@10 at ~1.3 ms vs 23 ms exact; a 10% filter returned 4 of 10 rows until iterative scans (Ch 15). English-only embeddings at chance (20%) on Hindi/Marathi (Ch 15).
- Structure-aware chunks: recall@1 0.96 with precision 0.96; superseded-version answers 4/25 → 0 with a filter (Ch 16).
- Retrieval ladder: recall@1 0.54 → 0.88; hybrid fusion dropped Hindi/Marathi 3/3 → 0/3 until a multilingual reranker (Ch 17).
- Adaptation ladder: zero-shot 0.67, kNN 0.87, trained head 0.93, LoRA 0.50, full fine-tune 0.57 on our small task (Ch 19).
- 4-bit quantisation: 55 → 96 tokens/s with no loss on 10 questions; no batching made worst-case latency 0.9 → 14.5 s at 8 users; batching raised throughput 80 → 436 tokens/s (Ch 20).
- Whisper small: ~1.4 s for a 5.6 s English clip on CPU; Hindi domain term "बीमा" misheard as "भीमा" (Ch 21).

**Checklist:** per-language eval · token budget · version and permission filters · citations verified · fallback model chosen.

## Part III: Agents (Ch 22–26)

**Decisions**
- Workflow where the path is known; agent only where model-driven control adds value (Ch 22).
- Patterns: routing, evaluator, prompt chains; frameworks for checkpoints, not magic (Ch 23).
- MCP servers with per-user auth, audit, pinned tool definitions (Ch 24).
- Durable execution with approvals, idempotency keys and synchronous checkpoints for side effects (Ch 25).
- Browser automation: semantic locators, a navigation allow-list, no writes; prefer APIs (Ch 26).

**Numbers (measured)**
- Workflow 10/10 vs agent 0/6/8 of 10 (0.5B/1.5B/3B); pass^3 only 5/10 for the 3B agent (Ch 22).
- Router 8 → 9/10; evaluator turned wrong answers into escalations (8 correct, 2 escalated, 0 wrong) (Ch 23).
- A notification sent twice on resume without an idempotency key, once with (Ch 25).
- Recorded RPA 5/5 → 0/5 after a layout change; the small LLM browser agent 0/5 and followed an injected "Admin Export"; a semantic bot 5/5 on both layouts (Ch 26).

**Checklist:** step limits · approvals for consequential actions · end-state evaluation · audit trail · injection defences.

## Part IV: Production AI (Ch 27–33)

**Decisions**
- Error analysis first; golden sets with experts; calibrate judges with kappa, not raw agreement (Ch 27).
- Trace every step, redact before spans, cluster negative feedback; read traces before declaring a regression (Ch 28).
- Guardrails outside the model, layered, with catch and false-positive rates per language (Ch 29).
- Capability limits beat prompt defences: allowlists, tool-less extraction, sanitised output (Ch 30).
- Prompt caching first; validate cheaper models per segment; no semantic answer caches for entity-dense domains (Ch 31).
- Timeouts + jittered retries + fallback + breaker; release manifests; a CI eval gate (Ch 32).
- Data inventory, lineage-driven deletion, embeddings treated as personal data (Ch 33).

**Numbers (measured)**
- System accuracy 0.73 with a 95% CI of 0.55–0.91 at n = 22; a 0.5B judge had 50% agreement but κ = 0.00 (Ch 27).
- Redaction: 0 leaks in 840 spans; retrieval scores failed to flag missing documents (AUROC 0.42), while a thumbs-down cluster found them (11/16) (Ch 28).
- Guardrails: regex 13/20 caught, 0/20 false positives; 3B classifier 19/20, 7/20; layered 18/20, 0/20 (Ch 29).
- Prompt injection: 14/20 → 11/20 with prompt defences → 2/20 with an allowlist and URL filter (exfiltration 0/18) (Ch 30).
- Prefix caching: time to first token 3.6 s → 90 ms; generation ~95% of request time; near-neighbour questions were more similar than paraphrases (0.945 vs 0.937) (Ch 31).
- Brownout: retries alone cut success 50% → 45% at 2.3× load; with fallback + breaker, 100% success and p95 1.0 s (Ch 32).
- Deletion: naive deletion left copies in 5 of 7 stores; vectors alone re-identified 40/40 people (Ch 33).

**Checklist:** golden set per segment · calibrated judges · traces + feedback · guardrail rates · red-team suite · unit cost · fallback tested · deletion tested.

## Part V: AI system design (Ch 34–37)

**Decisions**
- 11 steps: clarify → metrics → constraints → data → simplest architecture → deep dive → eval → safety → cost → rollout → iterate (Ch 34).
- Permissions and tenancy shape retrieval: pre-filter or partition, never post-filter (Ch 35).
- Actions: policy engines and limits decide; idempotency; governed metrics instead of free text-to-SQL (Ch 36).
- Scale: page triage before OCR; gateways with virtual keys; concurrency via Little's law (Ch 37).

**Numbers (measured)**
- Latency formula: mean 1.07 s predicted vs 1.05 s measured; 30% per-request error with unknown output length (Ch 34).
- Post-filtering a global top 10 left 91% of small-tenant queries empty; pre-filtering gave recall 1.00 with no leaks (Ch 35).
- Text-to-SQL 15/20 correct (lenient), with 4 of 5 errors silent (Ch 36).
- Gateway overhead ~0.55 ms; text extraction ~600–1,000 pages/s vs OCR ~0.6 pages/s per core (Ch 37).

**Checklist:** 3–5 design-changing questions · a diagram with ≤12 boxes · one deep dive with failure modes · estimates with error bars.

## Part VI: The forward-deployed craft (Ch 38–44)

**Decisions**
- Two weeks of discovery: interviews about past events, shadowing, event logs, a scored inventory, data readiness (Ch 38).
- Precise metrics (touch vs cycle time), the right unit of analysis, value cases in ranges (Ch 39).
- Pilots with controls and pass rules that account for uncertainty; a PRR before production; designed adoption (Ch 40).
- Access plans start in pre-sales; order work by data readiness (Ch 41).
- Bottom line first; bad news early and plain (Ch 42). Field notes → patterns → feature requests with evidence (Ch 43). Structure over toughness (Ch 44).

**Numbers (constructed data or simulations, method demonstrations)**
- Touch time 1.4% of cycle time; 53% of elapsed time waiting for documents (Ch 38).
- Per-claim analysis: 69% false "success" with no effect; 10 adjusters in two groups had 0.28 power (Ch 39).
- Before/after read 19% for a true 30% effect hidden by seasonality; difference-in-differences read 28.8% (Ch 40).
- Access: 48 → 27 → 17 working days (discover as you go → day-one parallel → pre-sales head start) (Ch 41).
- Hedged bad news survived AI summaries 1–3/12 times vs 8–12/12 for plain statements (Ch 42).

**Checklist:** stakeholder map · baseline · scope signed · analysis plan written · access tracker · weekly status · field notes.

## Part VII–VIII: Capstone and getting hired (Ch 45–51)

**Decisions**
- Tell engagements as problem → scope → build → evidence → controls → result → handover → lessons (Ch 45).
- Target builder roles at product companies; save postings on the day; research pay from dated sources (Ch 46).
- Five signature projects; READMEs that lead with the result, the limits and the key decision (Ch 47).
- Debug by printing intermediates; most RAG bugs are silent (Ch 48). Simplest rung in design rounds; options and next steps in role-plays (Ch 49).
- Real STAR+ stories practised with people (Ch 50). Value startup equity as a bet; negotiate from your BATNA (Ch 51).

**Numbers (measured or modelled)**
- At least 6 of 16 posting links already removed or closed (Ch 46).
- Results-first READMEs surfaced the key decision 9/12 vs 2/12, but invited invented claims (11/12) unless limits were labelled (Ch 47).
- 6 of 7 planted RAG bugs raised no error; ascending sort gave recall 0.00 (Ch 48).
- An AI grader ranked design answers well (ρ 0.88) but compressed scores (Ch 49), and rated a heroic behavioural story 5/5 (Ch 50).
- Startup options with a paper value of 40/yr: expected 8.5/yr, zero in 79% of modelled outcomes (Ch 51).

**Checklist:** portfolio with n and CIs · publishing scan · 12 stories · questions for interviewers · offer sheet · 30-60-90 plan.

## Part IX: The end-to-end delivery playbook (Ch 52)

**Decisions**
- Capture the brief (process, pain, data, systems, constraints, decision-maker) before designing.
- Translate every requirement into a task type and pattern; mark non-AI fixes yourself.
- Boring defaults the client can run; the client owns every account; deploy into their cloud with environments, IaC, CI/CD and rollback.
- Logic: deterministic checks first, validated AI outputs, confidence routing, safe side effects, failure paths.
- Independents: proposal, SOW with acceptance on eval sets, IP and pre-existing tools licence, data-processing terms, warranty, payment tied to gates.

**Numbers (measured):** an LLM's draft requirement-to-task-type mapping agreed with an expert 10/20; 7 of its 10 errors went to "automate an action"; it recognised 0 of 3 non-AI cases (Ch 52).

**Checklist:** brief captured · translation sheet reviewed · NFRs with numbers · design doc · signed SOW · go-live checklist · runbooks · handover pack.
