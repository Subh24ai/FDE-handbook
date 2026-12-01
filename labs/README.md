# Labs: the experiments behind the book

These are the scripts that produced the measurements quoted in the chapters. They were run on one Apple M4 laptop with small local models and **fictional data**. Read their numbers as demonstrations of mechanisms, not general benchmarks, and rerun them on your own data.

## Setup

```bash
cd labs
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium            # only for browser/ (Ch 26) and build/check_mermaid.py
```

**Models (not in the repo; place GGUF files in `labs/models/`):** Qwen2.5-0.5B-Instruct, Qwen2.5-1.5B-Instruct and Qwen2.5-3B-Instruct in GGUF format (`q4_k_m`; Ch 20 also uses `q8_0` and `fp16` of the 0.5B). Download them from the official Qwen repositories on Hugging Face and check each model's licence. Embedding models (e.g. `intfloat/multilingual-e5-large`) download automatically through `fastembed` on first use.

**Run scripts from inside their folder** (e.g. `cd evals && python eval_exp.py`): most use relative paths such as `../models/` and `../rag/` for the shared fictional policy corpus. Some need extra tools: `docker` (Ch 08), `terraform` (Ch 08), `ffmpeg` and macOS `say` (Ch 21 audio generation), a local Postgres with pgvector (Ch 15), a running llama.cpp server (Ch 20 concurrency).

## Chapter map

| Chapter | Path | What it measures or demonstrates |
|---|---|---|
| 05 | `snip.py`, `snip2.py`, `snip3.py` | Error classes and retries, typed models, the LLM client protocol |
| 06 | `api_snip.py`, `test_api.py` | FastAPI patterns: auth, SSE, problem details, 202 jobs |
| 07 | `data_snip.py` | DuckDB data-quality checks |
| 08 | `img/`, `tf/main.tf` | Container image; Terraform (validated, not applied) |
| 09 | `ent_snip.py` | Token validation and permission-filtered retrieval |
| 10 | `pkgcheck.py` | Checking AI-suggested packages before installing |
| 11 | `tok_measure.py` | Token counts across tokenizers and languages |
| 13 | `ctx_snip.py` | Context assembly and prefix stability |
| 14 | `struct_snip.py`, `toolloop.py` | Structured extraction, field scoring, tool loop |
| 15 | `ann_bench.py`, `halfvec.py`, `xling.py` | pgvector exact vs HNSW vs halfvec; filtered search; cross-lingual embeddings |
| 16–17 | `rag/` | Fictional policy corpus; chunking, version filters, the advanced-RAG ladder |
| 18 | `docai/` | Bill generation, OCR and field accuracy |
| 19 | `ft/` | Adaptation ladder (baselines, kNN, trained head, LoRA) |
| 20 | `quant_bench.py`, `batch_bench.py`, `conc_bench.py` | Quantisation, batching, queueing |
| 21 | `voice/` | STT accuracy and latency (English/Hindi) |
| 22–23 | `agent/` | Workflow vs agent; routing/evaluator patterns; LangGraph parity |
| 24 | `mcp/` | MCP server with auth and audit; tool poisoning |
| 25 | `durable/` | Pause/resume, crash recovery, idempotency |
| 26 | `browser/` | RPA vs LLM agent vs semantic bot on a mock portal |
| 27 | `evals/` | System eval with CIs; judge calibration and bias tests |
| 28 | `obs/` | Tracing, redaction, drift detection, feedback clusters |
| 29 | `guard/` | Guardrail catch and false-positive rates |
| 30 | `sec/` | Prompt-injection suite with and without controls |
| 31 | `cost/` | Latency breakdown, prefix caching, cascade, semantic-cache trap |
| 32 | `rel/` | Fault injection (retries, fallback, breaker); CI eval gate |
| 33 | `priv/`, `pdftext.py` | Deletion with lineage; embedding re-identification |
| 34 | `design/` | Back-of-envelope latency model vs measurement |
| 35 | `cases/` | Pre- vs post-filtering for multi-tenant retrieval |
| 36 | `sql/` | Text-to-SQL accuracy and silent errors |
| 37 | `plat/` | Gateway overhead; text-layer vs OCR throughput |
| 38 | `disc/` | Event-log analysis; ranking robustness (constructed data) |
| 39 | `scope/` | Pilot power simulation; value case (simulated) |
| 40 | `pilot/` | Difference-in-differences pilot analysis (simulated) |
| 41 | `access/` | Access critical-path model |
| 42 | `comms/` | Bad news vs AI summaries |
| 43 | `field/` | Field-note clustering vs taxonomy tagging |
| 44 | `inner/` | Deep-work calendar model |
| 47 | `portfolio/` | README styles vs an AI screener |
| 48 | `debug/`, `interview/` | Planted RAG bugs; the worked parsing problem |
| 49 | `judge49/` | AI grader on mock design answers |
| 50 | `behav/` | AI grader on behavioural answers |
| 51 | `offer/` | Offer comparison Monte Carlo (hypothetical units) |
| 52 | `req/` | Requirement-to-task-type mapping by a local model |

Scripts are as run for the book: compact research code, not production code. The build specs in each chapter describe how to turn them into maintainable kits.
