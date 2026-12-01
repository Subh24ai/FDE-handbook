# Appendix H: Stack Decision Tables

> Quick reference for the technology choices an FDE makes most often: when to pick each option, with the chapter that explains the trade-off and the evidence. Products and versions change monthly. Everything here is **as of November 2026**, as described in the chapters, so check the current docs before committing. The selection criteria (control, residency, who operates it, how you'll evaluate it) last longer than any product name.

## H1. Models (Chapters 11, 12, 19, 20)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| Most enterprise assistants | A hosted model available in the customer's required region, chosen by a bake-off on their eval set | Quality and speed to value; providers handle serving | Regional availability (Ch 08 found limited Indian regions); deprecation schedules (Ch 12) |
| High-volume, simple, narrow tasks | A small model, or a trained head on embeddings, validated per segment | Cost and latency (Ch 19: a trained head 0.93 vs zero-shot 0.67 on our task) | Weak segments, such as Indian languages; keep a cascade to a stronger model |
| Data can't leave the tenant, air-gapped, or a fallback is needed | Self-hosted open-weight model (licence checked) | Residency and control (Ch 20; Sahyadri's fallback, Ch 32) | You own the GPUs, batching, upgrades and evaluation |
| Format or style consistency after prompting and retrieval fall short | Fine-tuning (LoRA / full) | Consistency for narrow skills | Our small LoRA run underperformed simpler methods (Ch 19); managed fine-tuning availability varies |
| Indian-language heavy workloads | Measure tokens and quality per language first | Tokenizer costs vary widely (1.03–5.86×, Ch 11) | Averages hide weak languages (Ch 27–28) |

## H2. Vector store and search (Chapters 15–17, 35)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| The customer already runs Postgres; moderate scale | **pgvector** in their existing database | Transactions, SQL filters, backups and access control they already operate (Ch 15) | Filtered approximate search returns fewer rows: use iterative scans (4/10 rows → fixed, Ch 15) |
| Very large scale, high QPS, or many tenants | A dedicated vector database (Qdrant, Weaviate, Milvus, Pinecone, …) | Built for ANN at scale; tenant features (Ch 15, 35) | Another system to secure and operate |
| Hybrid keyword + vector with enterprise search features | A search engine with vector support (Elasticsearch, OpenSearch, Azure AI Search, …) | Mature ranking, hybrid search, operations (Ch 15) | Keyword search can't match Devanagari queries to English docs; add a multilingual reranker (Ch 17) |
| Multi-tenant SaaS | Shared index with a mandatory tenant filter for small tenants; partitions or dedicated indexes for large ones | Isolation and noisy neighbours (Ch 35: post-filtering left 91% of small-tenant queries empty) | Enforce the filter in the data layer; key caches by tenant |

## H3. Agent and orchestration framework (Chapters 22–25)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| The path is known | **Plain code / a workflow** | Reliable, testable, cheap (Ch 22: workflow 10/10 vs agent 8/10) | Don't add an agent for show |
| Controlled workflows and agents needing state, checkpoints, approvals | A graph runtime such as LangGraph | Durable execution, human-in-the-loop, persistence (Ch 23, 25) | Sync checkpoints for side-effect steps (Ch 25) |
| A provider-specific harness with built-in tools | The provider's agent SDK (OpenAI Agents SDK, Claude Agent SDK, Google ADK) | Fast start, tracing, built-in tools (Ch 23) | Lock-in; evaluate on your tasks |
| .NET / Microsoft estates | Microsoft Agent Framework | Successor to AutoGen and Semantic Kernel (Ch 23) | **AutoGen was archived on 20 Nov 2026**; migrate (Ch 23) |
| Connecting tools and data across apps | MCP servers with per-user auth, audit and pinned definitions | A standard protocol (Ch 24) | Tool poisoning and "rug pulls"; vet and pin servers (Ch 24, 30) |

## H4. Documents and OCR (Chapter 18, 37)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| Born-digital PDFs | Text-layer extraction (pypdf, pdfium) | Exact and fast (~600–1,000 pages/s per core, Ch 37) | Classify pages first: don't OCR text pages |
| Scans and photos at enterprise scale | A cloud document service (Azure Document Intelligence, Amazon Textract, Google Document AI) or open tools (Docling, Tesseract) | Layout, forms and tables (Ch 18) | Indian-language and form support varies by service and feature (Ch 18); OCR is ~0.6 pages/s per core locally (Ch 37) |
| Variable fields after OCR | Schema extraction with an LLM, validated, low confidence → human | Flexibility with safety (Ch 14, 18) | Fabricated fields (7 → 0 after the fix, Ch 14) |

## H5. Serving open models (Chapter 20)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| Multi-user production on GPUs | vLLM or SGLang | Continuous batching (80 → 436 tokens/s with batching, Ch 20) | Capacity planning, upgrades |
| Laptops, edge, CPU-only, single user | llama.cpp or Ollama | Minimal setup | Queueing latency under concurrency (0.9 → 14.5 s at 8 users, Ch 20) |
| Legacy TGI deployments | Plan a migration | **TGI was archived on 21 Mar 2026**; its notice recommends vLLM, SGLang, llama.cpp or MLX (Ch 20) | |
| Memory-limited GPUs | Quantisation (8-bit, 4-bit), evaluated per language | 55 → 96 tokens/s at 4-bit with no loss on our 10 questions (Ch 20) | In Sahyadri's (fictional) case, 4-bit lost points on Marathi, so 8-bit was chosen (Ch 20) |

## H6. Evaluation tooling (Chapter 27)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| Any engagement | **Datasets and graders in your own repo** (JSONL + code), versioned with releases | Portability: OpenAI's Evals platform shut down on 30 Nov 2026 (Ch 27) | Keep judge calibration records with the judges |
| Judges for meaning and tone | An LLM judge calibrated against expert labels (kappa + confusion matrix) | Scales review (Ch 27: 3B judge κ 0.95; 0.5B κ 0.00) | Position and verbosity bias; recalibrate after changes |
| Facts with a clear form | Programmatic checks (numbers, IDs, citations, schemas) | Cheap and exact | Strict graders can mark partial answers wrong (Ch 28) |
| A shared platform for many teams | An eval platform with calibrated judges, CIs and CI gates (Ch 37) | Comparable, trusted numbers | Held-out splits; access to test sets logged |

## H7. Observability (Chapter 28)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| Any production system | OpenTelemetry traces with GenAI attributes (`gen_ai.*`) | Portable across backends (Ch 28) | GenAI conventions were at "Development" status: pin versions |
| An LLM-focused backend | Langfuse, Arize Phoenix or LangSmith (all OpenTelemetry-compatible per their docs, Ch 28), or the customer's existing APM | Traces, evals, feedback in one place | Self-hosting and region for content (Ch 08, 33) |
| Content capture | Metadata + redacted text by default; full content only under an approved policy | Privacy (0 leaks in 840 spans with tested redaction, Ch 28) | Test redaction with planted PII in CI |

## H8. Deployment and gateway (Chapters 08, 32, 37)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| Regulated customer | Deploy inside the customer's cloud tenant, private endpoints, managed identity (Ch 08) | Residency and security | Model availability by region |
| Many teams using models | A central LLM gateway (e.g. Azure API Management's AI gateway, LiteLLM) with virtual keys, budgets, fallback | Control, spend attribution, one retry layer (Ch 32, 37) | Run it as tier-1 infrastructure; egress rules to prevent bypass |
| Provider outages and overloads | Timeouts + jittered retries + fallback + circuit breaker | Brownout: p95 5.8 s → 1.0 s with the breaker (Ch 32) | Retries alone can worsen overload (50% → 45% success, Ch 32) |
| Prompt, model and index changes | Release manifest + CI eval gate + shadow/canary (Ch 32) | Safe change | Small-n gate failures are review triggers, not proofs |

## H9. Caching and cost (Chapter 31)

| Situation | Pick | Why | Watch out for |
|---|---|---|---|
| Long shared prompts | Prompt (prefix) caching, with the stable prefix first | TTFT 3.6 s → 90 ms in our test; about half the cost in our model (Ch 31) | Verify cache reads in the usage fields; silent regressions |
| Repeated identical requests | Exact or normalised-key caches with version invalidation | Safe reuse | Semantic answer caches served wrong answers to near-neighbour questions (Ch 31) |
| Offline bulk work | Batch APIs (50% discount at the providers read, Ch 31) | Cost | A 24-hour completion window (OpenAI) |
| Easy vs hard requests | A cascade or router, validated per segment | Latency and cost (Ch 31: matched accuracy at 45% of the latency on n = 22) | Weak segments stay on the stronger model |
