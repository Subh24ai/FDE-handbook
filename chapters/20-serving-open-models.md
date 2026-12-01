# Chapter 20: Serving and Running Open Models

> **In one minute:** Sometimes you can't call a model API. Data may not leave the customer's network, the site may be air-gapped, volume may be so high that per-token pricing breaks the business case, or the customer wants control over the exact model and its lifecycle. Then you run open-weight models yourself. That means owning the things a provider normally hides: GPU memory (weights plus the KV cache), quantisation, batching, capacity planning, cost per token, and secure packaging for offline environments. This chapter covers all of it, grounded in measurements on an Apple M4 laptop with a small open model. 4-bit quantisation shrank the model 2.6× and raised decode speed from about **55 to 96 tokens/s** with no loss on our 10 grounded questions. A server *without* continuous batching made worst-case latency grow from **0.9 s to 14.5 s** at 8 concurrent requests, while batched generation raised total throughput **5.5×**, from 80 to 436 tokens/s. That pair of results is the core economics of self-hosting.

**You will be able to:**
- Decide when self-hosting beats an API, on residency, economics, latency and control.
- Calculate GPU memory for weights and KV cache, and estimate how many concurrent users a GPU can serve.
- Choose an inference engine and a quantisation scheme, and evaluate the quality impact.
- Explain why continuous batching matters, and plan capacity against latency targets.
- Package and operate models on-prem and air-gapped, safely.

**Key terms:**
- **Open-weight model:** a model whose weights you can download and run (licence terms vary; Chapter 12).
- **Inference engine / server:** the software that loads the model and serves requests (vLLM, SGLang, llama.cpp, Ollama).
- **Quantisation:** storing weights (and sometimes activations or the KV cache) with fewer bits, such as 8-bit or 4-bit.
- **GGUF:** the model file format used by llama.cpp and tools built on it, often with built-in quantisation variants (Q8_0, Q4_K_M, …).
- **Continuous (iteration-level) batching:** adding and removing requests from a running batch at each generation step, instead of waiting for a whole batch to finish.
- **Throughput vs latency:** total tokens per second across all users vs time per individual request.
- **Tensor parallelism:** splitting one model across several GPUs.
- **Prefix caching:** reusing the processed form of shared prompt prefixes across requests.
- **Air-gapped:** a network with no connection to the internet.
- **Utilisation:** the fraction of time paid GPU capacity is doing useful work.

## Mind map

```mermaid
mindmap
  root((Serving open models))
    Why self-host
      Residency and air-gap
      Volume economics
      Latency and control
    Stack
      Weights
      Engine
      API server
      Orchestration
    Engines
      vLLM
      SGLang
      llama.cpp and Ollama
      TGI in maintenance
    Memory
      Weights
      KV cache
      Overheads
      Multi-GPU
    Quantisation
      GPTQ
      AWQ
      GGUF variants
      FP8
      Evaluate quality
    Performance
      Continuous batching
      Throughput vs latency
      Prefix caching
    Capacity
      Benchmarks
      SLOs
      Autoscaling
      Cold starts
    Cost
      GPU hours vs tokens
      Utilisation
      Ops cost
    Air-gap ops
      Packaging
      Checksums
      Safe formats
      Updates
```

## Why this matters for an FDE

Self-hosting comes up in exactly the engagements that need an FDE most: regulated industries, government, defence, and large enterprises with sovereignty requirements. Chapter 08 showed how deployment models shrink the menu of available models. Chapter 12 noted that residency constraints sometimes force a self-hosted option. And it's easy to get badly wrong:
- **Under-provisioned:** a GPU that fits the model's weights but not the KV cache for real concurrency. It works for one tester and falls over with 50 users.
- **Over-provisioned:** an expensive GPU cluster idling at 5% utilisation, costing far more than the API it replaced.
- **Wrong engine:** a single-request local server put into production, where queueing destroys latency (§5).
- **Unsafe supply chain:** model files downloaded from unverified sources into an air-gapped network.

> **Common misconception:** "Self-hosting is cheaper than APIs." → It's cheaper *only at sufficient, steady utilisation*, and only once you count operations: GPUs, engineers, monitoring, upgrades. At low or spiky volume, per-token APIs are usually cheaper. Self-host for residency, control or high steady volume, and prove the economics with numbers (§7).

## 1. When to self-host

**Core idea:** self-host when a hard constraint requires it, or when measured economics favour it. Otherwise, use a compliant API.

| Driver | Self-hosting fits when | API fits when |
|---|---|---|
| **Residency / air-gap** | No compliant API deployment exists in the required region, or the network is isolated (Chapter 08) | A regional deployment meets the requirement |
| **Economics** | High, steady volume keeps GPUs busy | Low or spiky volume |
| **Latency** | Very low latency is needed, close to the data or the edge | Normal interactive latency is fine |
| **Control** | You must pin a model indefinitely, customise it (Chapter 19), or inspect it | Provider lifecycle and features are acceptable |
| **Capability** | An open model meets the eval bar for the task | Only frontier closed models pass the evals |

The last row decides more cases than people expect. Open models have become strong, but for some tasks only the largest closed models pass a customer's evals (Chapter 12's bake-off). Self-hosting a model that fails the evals isn't a solution.

## 2. The serving stack

```mermaid
flowchart LR
  C["Clients<br/>your services via llmkit"] --> GW["Gateway<br/>auth, rate limits, routing<br/>Ch 06, 32"]
  GW --> S["Inference server<br/>OpenAI-compatible API"]
  S --> E["Engine<br/>batching, KV cache,<br/>scheduling"]
  E --> G[("GPU(s)<br/>weights + KV cache")]
  W[("Model registry<br/>weights + checksums<br/>+ licence")] --> S
  M["Metrics<br/>tokens/s, queue depth,<br/>GPU memory, TTFT"] -.- S
```

Two practical points:
- **Use OpenAI-compatible APIs.** Most engines expose them, so your `llmkit` adapter (Chapter 05) can point to a self-hosted model with a configuration change, which is what makes "self-hosted fallback" realistic (Chapter 32).
- **Keep the gateway in front.** Authentication, per-tenant limits and routing belong in front of the inference server, not inside it.

## 3. Choosing an engine

**Core idea:** use a production engine with continuous batching for multi-user serving. Use lightweight local tools for development, edge and single-user cases.

| Engine (as of Nov 2026) | Description (from its own docs, read this session) | Typical use |
|---|---|---|
| **vLLM** | "A fast and easy-to-use library for LLM inference and serving," with "efficient management of attention key and value memory with PagedAttention," "continuous batching of incoming requests, chunked prefill, prefix caching," broad quantisation support (FP8, INT8, INT4, GPTQ/AWQ, GGUF and more), and an "OpenAI-compatible API server" ([vLLM docs](https://docs.vllm.ai/en/latest/)) | Production GPU serving |
| **SGLang** | "A high-performance serving framework for large language models and multimodal models" ([SGLang](https://github.com/sgl-project/sglang)) | Production GPU serving, structured generation |
| **llama.cpp** | "LLM inference in C/C++," aiming at "minimal setup and state-of-the-art performance," with an OpenAI-compatible server; MIT licence ([llama.cpp](https://github.com/ggml-org/llama.cpp)) | CPU, Apple silicon, edge, small deployments |
| **Ollama** | Packages and runs many open models locally, using llama.cpp as a backend; MIT licence ([Ollama](https://github.com/ollama/ollama)) | Developer laptops, demos, single-user tools |
| **Hugging Face TGI** | **In maintenance mode.** The repository was archived on 21 March 2026, and the notice recommends vLLM, SGLang, llama.cpp or MLX going forward ([TGI](https://github.com/huggingface/text-generation-inference)) | Existing deployments only; plan a migration |

The TGI row is a lifecycle lesson like Chapter 12's model retirements: inference software is retired too. Choose engines with active communities, and keep the engine swappable behind an OpenAI-compatible interface.

## 4. GPU memory: weights plus KV cache

**Core idea:** GPU memory must hold the model weights, *plus* the KV cache for every active token of every concurrent request, plus runtime overhead. The KV cache is usually what limits how many users you can serve.

**Precision. Weights** = parameters × bytes per parameter:

| Model size | 16-bit | 8-bit | 4-bit |
|---|---|---|---|
| 8B parameters | 14.9 GiB | 7.5 GiB | 3.7 GiB |
| 70B parameters | 130.4 GiB | 65.2 GiB | 32.6 GiB |

*(Weights only, computed. Real files add small overheads, and 4-bit schemes keep some layers at higher precision.)*

**KV cache** (Chapter 11's formula) = 2 × layers × KV heads × head dimension × bytes per value, per token. For an illustrative 8B-class configuration (32 layers, 8 KV heads, head dimension 128, 16-bit), that's **128 KiB per token**.

**Worked capacity example** (illustrative numbers):
- An 80 GB-class GPU serving that 8B model at 16-bit: 14.9 GiB of weights, plus an assumed 6 GiB of runtime overhead, leaves **about 59 GiB for KV cache, or about 484,000 tokens**.
- At 2,000 tokens per active sequence, that's **about 242 concurrent sequences**. At 4,000, **about 121**. At 8,000, **about 61**.
- A 70B model at 16-bit (130 GiB of weights) **doesn't fit on one such GPU at all**. It needs quantisation (4-bit: about 33 GiB) or tensor parallelism across several GPUs.

**What this means for design:**
- **Long contexts are expensive in concurrency,** not just in compute. Chapter 13's "budget the context" advice directly increases how many users a GPU can serve.
- **KV-cache quantisation** (for example FP8 KV cache, where the engine supports it) can double the cache capacity ⚠ Verify the quality impact on your task.
- **PagedAttention** (Chapter 11; vLLM) reduces wasted KV memory by allocating it in pages, which is a major reason vLLM serves more concurrent users on the same GPU.

> **Pause and think (1):** Using the worked example, roughly how many concurrent users could you serve if the model were quantised to 4-bit weights, with everything else unchanged? What's the catch?

## 5. Quantisation: smaller and faster, verified

**Core idea:** quantisation stores weights with fewer bits, cutting memory and often raising speed. Quality usually holds at 8-bit and often at 4-bit, but you must measure on your own tasks.

**Precision. The main approaches:**
- **GPTQ:** "a new one-shot weight quantization method based on approximate second-order information," which "can quantize GPT models with 175 billion parameters in approximately four GPU hours," down to "3 or 4 bits per weight" with negligible accuracy loss in the paper's evaluation ([Frantar et al., ICLR 2023, arXiv 2210.17323](https://arxiv.org/abs/2210.17323)).
- **AWQ:** "a hardware-friendly approach for LLM low-bit weight-only quantization," based on the observation that "protecting only 1% salient weights can greatly reduce quantization error" ([Lin et al., MLSys 2024 Best Paper, arXiv 2306.00978](https://arxiv.org/abs/2306.00978)).
- **GGUF variants** (llama.cpp), such as Q8_0 and Q4_K_M, used widely on CPUs and Apple silicon.
- **FP8 / FP4 formats** on recent data-centre GPUs, supported by vLLM among others.

**Our measurement.** We ran `Qwen2.5-0.5B-Instruct` (GGUF) on an Apple M4 (16 GB) with llama-cpp-python 0.3.38 on Metal, asking 10 questions whose answers were in a provided policy clause (for example "Within how many days of discharge must documents be submitted?"):

| Precision | File size | Correct (of 10) | TTFT (p50) | Decode speed (approx.) |
|---|---|---|---|---|
| 16-bit (fp16) | 1,266 MB | 10 | 28 ms | ~55 tokens/s |
| 8-bit (Q8_0) | 676 MB | 10 | 28 ms | ~82 tokens/s |
| 4-bit (Q4_K_M) | 491 MB | 10 | 29 ms | ~96 tokens/s |

**What the numbers teach:** on this small model and easy grounded task, 4-bit gave a 2.6× smaller file and about 1.7× faster decoding, with no measurable quality loss. Decoding is largely memory-bandwidth-bound, so fewer bytes per weight often means more tokens per second. **The caveat matters:** ten easy extraction-style questions can't reveal subtle losses in reasoning, multilingual quality or instruction-following. Before choosing a quantisation level for production, run the full task eval (Chapter 27), per language, against the 16-bit baseline.

## 6. Batching: throughput vs latency

**Core idea:** a GPU generating for one request is mostly idle. Serving many requests together multiplies total throughput, but only if the engine can add and remove requests continuously instead of queueing them.

**Precision.** The Orca paper (OSDI 2022) identified the problem with request-level batching, where "newly arrived requests have to wait until the current batch completely finishes," and introduced scheduling "at the granularity of iteration (instead of request)," running "only a single iteration of the model on the batch" at a time, so requests can join and leave between steps ([Yu et al., OSDI '22](https://www.usenix.org/conference/osdi22/presentation/yu)). That's **continuous batching**, now standard in production engines such as vLLM.

**Our two measurements make the difference concrete** (both with `Qwen2.5-0.5B-Instruct` on the M4, 128 output tokens per request):

*(a) A local server that processes requests one at a time (llama-cpp-python's OpenAI-compatible server, default settings, 4-bit):*

| Concurrent requests | Latency p50 | Latency max | Total throughput |
|---|---|---|---|
| 1 | 0.91 s | 0.91 s | 140 tokens/s |
| 2 | 1.92 s | 2.67 s | 96 tokens/s |
| 4 | 4.58 s | 7.48 s | 68 tokens/s |
| 8 | 8.10 s | **14.47 s** | 71 tokens/s |

*(b) Batched generation (Hugging Face transformers 5.24, fp16 on MPS):*

| Batch size | Time per request | Total throughput |
|---|---|---|
| 1 | 1.59 s | 80 tokens/s |
| 2 | 2.28 s | 112 tokens/s |
| 4 | 2.22 s | 231 tokens/s |
| 8 | 2.35 s | **436 tokens/s** |
| 16 | 4.24 s | 482 tokens/s |

**What the numbers teach:**
1. **Without batching, concurrency is just a queue.** Latency grew roughly linearly with the number of users, and throughput didn't improve at all. With 8 simultaneous agents, the last one waited 14.5 seconds. That's why a laptop-style server must not go into multi-user production.
2. **With batching, throughput scales until the hardware saturates.** Eight requests together produced 5.5× the tokens per second, for a modest rise in per-request time, and the gains flattened by batch 16.
3. **Continuous batching combines the two:** high throughput *and* bounded latency, because new requests join at the next step instead of waiting for a batch to finish. Measure it on your own engine and hardware, because the exact curve depends on both.

*(These are laptop numbers from two different engines, used to show the shape of the trade-off, not as data-centre benchmarks. Single runs; no repeated trials.)*

**Related optimisations:** prefix caching (shared system prompts and documents processed once; Chapter 13), chunked prefill (long prompts don't stall other users' decoding), and speculative decoding (a small draft model proposes tokens that the large model verifies) ⚠ Verify support per engine.

## 7. Capacity planning, autoscaling and cost

**Core idea:** size the deployment from measured throughput at your latency target, peak load and context lengths, then compare the cost with the API alternative at realistic utilisation.

**Capacity planning in five steps:**
1. **Define the SLOs:** for example TTFT p95 < 1.5 s and total latency p95 < 6 s for 300-token answers (Chapter 11).
2. **Benchmark the engine on target hardware** with realistic prompts, input lengths and output lengths. Find the maximum concurrency that still meets the SLOs.
3. **Estimate peak demand:** peak requests per minute × average tokens in and out, by language (Chapter 11's token ratios).
4. **Compute GPUs needed** = peak demand ÷ per-GPU capacity at the SLO, plus headroom (for example 30%) and redundancy (at least N+1).
5. **Check memory:** KV-cache capacity for the expected concurrency and context lengths (§4).

**Autoscaling:** scale on queue depth or on GPU KV-cache utilisation, not on CPU. Remember **cold starts**: loading tens of gigabytes of weights takes time, so keep warm capacity for interactive workloads, and scale out ahead of known peaks (for example claim-settlement days).

**Cost comparison:**
- **Self-hosted cost per million tokens** ≈ (GPU cost per hour × number of GPUs ÷ tokens per hour actually served) × 1,000,000, plus operations (engineers, monitoring, upgrades) and idle time.
- **API cost per million tokens** = the published price (Chapter 12), with caching and batch discounts.
- **Break-even depends on utilisation.** A GPU serving at full capacity around the clock might beat API pricing, while the same GPU at 10% utilisation is several times more expensive per token. Use current GPU prices for the customer's cloud and region ⚠ Verify, measured throughput, and a realistic utilisation profile. Never assume 100%.

## 8. On-prem and air-gapped operations

**Core idea:** in isolated environments, every artifact (model weights, container images, Python packages, drivers) must be brought in deliberately, verified and documented.

**Packaging checklist:**
- **Weights:** download from the official source, record the exact version and licence (Chapter 12), compute and record **checksums** (SHA-256), and verify them after transfer.
- **Safe formats:** prefer `safetensors` or GGUF over pickle-based formats, which can execute code when loaded ⚠ Verify each format's guarantees. Treat model files as untrusted input until verified (Chapter 30's supply-chain risks).
- **Container images:** pinned by digest (Chapter 08), scanned, and pushed to the customer's internal registry.
- **Dependencies:** a full offline package mirror or wheelhouse, built and scanned before transfer.
- **Drivers and runtime:** GPU drivers and CUDA/ROCm versions matched to the engine version. Document the compatibility matrix.
- **No phoning home:** disable telemetry and automatic downloads in engines and libraries. Some download tokenizer files or models at runtime by default.

**Operations:**
- **Health checks:** liveness on the process, readiness when the model is loaded (Chapter 08). Never make liveness depend on generating text.
- **Metrics:** tokens per second, queue depth, TTFT, GPU memory and KV-cache utilisation, error rates (Chapter 28).
- **Upgrades:** new model or engine versions go through the eval suite (Chapter 27) and a staged rollout (Chapter 32), like any other change.
- **Capacity for failure:** N+1 GPUs or nodes, and a tested failover plan.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Hosting | **Compliant API** | Self-host | A regional API passes evals and residency; volume is moderate or spiky | Air-gap or residency requires it; high steady volume; control needs | Idle GPUs and ops burden; or a failed compliance review |
| Engine | **vLLM / SGLang** | llama.cpp / Ollama | Multi-user production on GPUs | Laptops, edge, single-user, CPU-only | Queueing latency in production (14.5 s at 8 users in our test) |
| Precision | **8-bit or 4-bit (evaluated)** | 16-bit | Memory or throughput limits; evals hold | Quality drops measurably on key tasks | Wasted GPUs; or a silent quality loss |
| Large model on limited GPUs | **Quantise** | Tensor parallel across GPUs | Quality holds when quantised | Quality needs full precision; multi-GPU is available | Model doesn't fit; or extra hardware cost |
| Context policy | **Budgeted context** | Maximum context everywhere | Concurrency matters | A few heavy users with deep analysis | KV-cache exhaustion; fewer users per GPU |
| Scaling | **Queue/KV-aware autoscaling with warm capacity** | Scale to zero | Interactive workloads | Batch jobs tolerant of cold starts | Timeouts at peak; or idle cost |

## Sahyadri Mutual: the on-prem fallback

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 9, before the production gate. Farah (compliance) raises a sovereignty question at the steering committee: "If we ever cannot use the cloud model service (a policy change, an outage, a contract issue), can claims triage keep running inside our environment?"

**What you propose:**
- **Scope:** a self-hosted *fallback* for the two narrow, high-volume paths: the claims-extraction small-model step (Chapter 14's cascade) and the policy Q&A with a smaller open model. Customer-facing voice (Phase 2) isn't in scope.
- **Model choice:** an open-weight model whose licence permits commercial use, that passed a reduced version of Sunil's eval set at an acceptable level for fallback use (fictional result: about 8 points below the primary model on Q&A correctness, and equal on extraction with validation). Leadership accepts this explicitly as a degraded mode, not an equivalent.
- **Infrastructure:** a GPU VM in Sahyadri's Azure tenant in South India, if suitable GPU types are available there ⚠ Verify; otherwise an on-prem GPU server in Sahyadri's data centre. vLLM behind the existing gateway, using an OpenAI-compatible endpoint, so `llmkit` switches by configuration.
- **Sizing from measurements, not guesses:** you benchmark the chosen model on the candidate GPU with pilot-like prompts (Marathi included, since Chapter 11's token ratios increase load). One GPU meets the fallback SLO at the pilot's peak with headroom. Two GPUs provide N+1.
- **Precision:** the 8-bit version passes the fallback evals, and the 4-bit version loses a few points on Marathi questions, so you choose 8-bit. You record the decision with the per-language numbers.
- **Packaging:** weights pulled from the official repository, checksums recorded, safetensors format, images in Sahyadri's registry, no runtime downloads.
- **The drill:** in week 11, with Vikram's team watching, you switch the triage service to the fallback for one hour of pilot traffic. Extraction continues, Q&A answers are slightly less polished but correctly cited, and the switch back takes one configuration change.

**The cost conversation:** Meera asks whether to make the self-hosted model primary to "save on API costs." You show the arithmetic. At pilot volume, the GPU would be idle most of the day, so its cost per million tokens is well above the API's. At projected full-rollout volume it gets closer, but still depends on utilisation. The recommendation: the fallback stays a warm standby, and you revisit when volume data from production exists.

## Build spec: Benchmark and serve an open model

- **Goal:** serve an open model, measure quality, latency, throughput and cost under realistic load, and produce a sizing recommendation.
- **Stack:** an engine with continuous batching (vLLM or SGLang on a GPU, cloud or local), or llama.cpp / Ollama on a laptop for the single-user comparison; an open model whose licence permits your use; a load generator (Python asyncio + httpx); your eval set (Chapter 27, or Chapter 16's labelled questions).
- **Steps:**
  1. Serve the model at two precisions (16- or 8-bit, and 4-bit). Record file sizes and GPU memory.
  2. Quality: run your eval set at each precision, per language.
  3. Latency and throughput: send concurrency levels 1, 2, 4, 8, 16, 32 with realistic prompt and output lengths, recording TTFT p50/p95, total latency p50/p95 and aggregate tokens per second.
  4. Compare with a non-batching server (for example a single-request local server) at the same concurrency levels.
  5. Capacity and cost: compute the maximum concurrency meeting your SLO, the GPUs needed for a stated peak, and the cost per million tokens at three utilisation levels (100%, 40%, 10%), using a dated GPU price.
- **Acceptance criteria:**
  - [ ] A results table per precision: quality per language, TTFT, throughput, memory
  - [ ] A concurrency curve showing batched vs non-batched behaviour, with measured numbers
  - [ ] A capacity calculation tied to an explicit SLO
  - [ ] A cost-per-million-tokens comparison with an API price, with all inputs dated and sourced
  - [ ] A packaging note: model source, licence, checksum, file format, engine version
- **Stretch:** test prefix caching with a long shared system prompt, and measure the TTFT improvement.

**Hand this to your coding agent:**
```text
Create `serve-bench/` (Python 3.12, httpx, asyncio, pydantic). config.yaml: server base_url (OpenAI-compatible), model name,
prompts.jsonl (realistic prompts with language tags), max_tokens, concurrency levels [1,2,4,8,16,32], SLOs (ttft_p95_ms,
total_p95_ms). load.py: for each level, fire N concurrent streaming chat requests (repeat 3 times), record TTFT (first content
delta), total time, completion tokens; output p50/p95 and aggregate tok/s. quality.py: run eval questions at temperature 0
(if the server accepts it) and score with regex or exact match per language. capacity.py: from load results, find the max
concurrency meeting both SLOs; given peak_rpm and avg tokens, compute GPUs needed with 30% headroom and N+1; cost.py: cost
per 1M tokens at utilisation 100/40/10% from gpu_hour_price (with as_of date) vs api prices. report.md with versions,
hardware, model licence and SHA-256 of the weights.
```

## Mental game

Self-hosting pulls engineers in, because it feels like *real* control. Keep the customer's interests ahead of the fun. Run the numbers on utilisation, measure quality at the chosen precision, and be willing to say "the API is the better choice for now." When self-hosting *is* right, make it boring: pinned versions, verified artifacts, measured capacity, tested failover. Boring infrastructure is what lets the customer sleep.

## Interview corner

1. **"How much GPU do we need to serve model X to 500 users?"**
   *Testing:* capacity reasoning.
   *Outline:* weights memory (parameters × bytes); KV cache per token × context × concurrent sequences; runtime overhead. Then throughput at the latency SLO, from a benchmark; peak concurrency (500 users ≠ 500 simultaneous requests: estimate the active share); headroom and N+1. Show the arithmetic, and say what you'd benchmark.

2. **"Why does our self-hosted model get slow when several people use it?"**
   *Testing:* batching understanding.
   *Outline:* likely no continuous batching (requests queue, latency grows linearly; our laptop test went from 0.9 s to 14.5 s at 8 users), or KV-cache exhaustion forcing evictions, or long prefills blocking decoding. Fixes: a production engine (vLLM or SGLang), right-sized context, chunked prefill, more GPUs.

3. **"Should we quantise to 4-bit?"**
   *Testing:* evidence-based trade-offs.
   *Outline:* benefits (memory, speed: about 2.6× smaller and about 1.7× faster in our small test, with no loss on easy questions). Risks: subtle quality loss, especially in reasoning or Indian languages. Decide by running the full eval per language against 16-bit. Consider 8-bit as the conservative default.

4. **"Self-hosting vs API: which is cheaper?"**
   *Testing:* economics.
   *Outline:* it depends on utilisation and operations cost. Compute cost per million tokens for self-hosting at realistic utilisation, versus the API price with caching and batch discounts. Self-hosting wins at high steady volume, and APIs win at low or spiky volume. Non-cost drivers (residency, air-gap, control) may decide anyway.

5. **"How would you deploy an LLM in an air-gapped environment?"**
   *Testing:* operational rigour.
   *Outline:* licence check; official weights with checksums; safe formats (safetensors or GGUF); pinned, scanned images in an internal registry; offline dependency mirror; matched drivers; telemetry and runtime downloads disabled; a production engine; health checks and metrics; staged upgrades through evals; N+1 capacity.

6. **"What's in GPU memory when serving an LLM?"**
   *Testing:* fundamentals.
   *Outline:* weights; the KV cache (per token per layer: keys and values, multiplied by concurrent sequences and context length); activations and runtime overheads. The KV cache usually limits concurrency. PagedAttention reduces fragmentation, and KV quantisation can extend capacity.

## Checklist

- [ ] I decide between self-hosting and an API on residency, evals, economics and control, with numbers.
- [ ] I can compute weight memory and KV-cache memory, and estimate concurrent capacity.
- [ ] I can name the main engines, and I know TGI is in maintenance mode.
- [ ] I evaluate quantised models per language before choosing a precision.
- [ ] I can explain continuous batching, and have measured queueing vs batching.
- [ ] I size deployments from benchmarks at an SLO, with headroom and N+1.
- [ ] I package air-gapped deployments with licences, checksums, safe formats and offline dependencies.

## Key takeaways

- **Self-host for residency, air-gap, control or high steady volume,** and only with a model that passes the evals.
- **GPU memory = weights + KV cache + overhead.** The KV cache usually limits concurrency (about 121 sequences at 4,000 tokens in our 8B worked example on an 80 GB-class GPU).
- **Use production engines (vLLM, SGLang) for multi-user serving.** TGI is now in maintenance mode, and laptop servers queue requests.
- **Quantisation can be nearly free, but verify:** 4-bit was 2.6× smaller and about 1.7× faster with no loss on our small test. Check per language.
- **Batching is the economics:** 5.5× the throughput at batch 8 in our test, while a non-batching server's latency grew from 0.9 s to 14.5 s.
- **Cost depends on utilisation,** so compare cost per million tokens honestly against APIs, including operations.
- **Air-gapped means verified artifacts:** licences, checksums, safe formats, offline mirrors, no runtime downloads.

## Answers to "Pause and think"

**(1) 4-bit weights in the worked example.** The weights drop from 14.9 GiB to about 3.7 GiB, freeing about 11 GiB more for the KV cache: about 70 GiB, or about 575,000 tokens, which is roughly 144 concurrent sequences at 4,000 tokens instead of about 121. That's a gain of about 20%, not 4×. **The catch:** the KV cache, not the weights, dominates memory at this size, so weight quantisation helps concurrency only modestly for small models. KV-cache quantisation or shorter contexts help more. And you must re-verify quality at 4-bit, per language. (For large models, such as 70B, weight quantisation matters far more, because the weights dominate.)

## What's next

Chapter 21 closes Part II with multimodal and voice AI: vision inputs, speech-to-text and text-to-speech, real-time voice pipelines with tight latency budgets, and the particular challenges of Indian-language, code-mixed speech.

## Sources

- [vLLM documentation](https://docs.vllm.ai/en/latest/): self-description; PagedAttention; continuous batching, chunked prefill, prefix caching; quantisation formats; OpenAI-compatible server. Read this session (docs dated Nov 2026).
- [Hugging Face text-generation-inference repository](https://github.com/huggingface/text-generation-inference): maintenance-mode notice; archived 21 Mar 2026; recommends vLLM, SGLang, llama.cpp, MLX. Read this session.
- [SGLang](https://github.com/sgl-project/sglang): a high-performance serving framework. Read this session.
- [llama.cpp](https://github.com/ggml-org/llama.cpp): "LLM inference in C/C++"; OpenAI-compatible server; MIT licence. Read this session.
- [Ollama](https://github.com/ollama/ollama): local model runner using llama.cpp; MIT licence. Read this session.
- [Frantar et al., "GPTQ" (ICLR 2023), arXiv 2210.17323](https://arxiv.org/abs/2210.17323): one-shot 3–4-bit quantisation of 175B models in about four GPU hours. Read this session.
- [Lin et al., "AWQ" (MLSys 2024 Best Paper), arXiv 2306.00978](https://arxiv.org/abs/2306.00978): activation-aware weight quantisation; protecting 1% of salient weights. Read this session.
- [Yu et al., "Orca: A Distributed Serving System for Transformer-Based Generative Models" (OSDI 2022)](https://www.usenix.org/conference/osdi22/presentation/yu): iteration-level scheduling (continuous batching). Read this session.
- [Kwon et al., PagedAttention / vLLM (SOSP 2023), arXiv 2309.06180](https://arxiv.org/abs/2309.06180): KV-cache memory management. Read this session (for Ch 11).
- **Measurements (this session, Apple M4, 16 GB):** `Qwen/Qwen2.5-0.5B-Instruct-GGUF` (fp16, Q8_0, Q4_K_M) via llama-cpp-python 0.3.38 with Metal: 10 grounded questions, TTFT and decode rate from streaming. Concurrency via the llama-cpp-python OpenAI-compatible server (Q4_K_M, default settings) with 1/2/4/8 concurrent requests of 128 tokens. Batched generation via transformers 5.24.1, torch 2.15.0 on MPS (fp16), batch sizes 1–16, 128 new tokens. Memory and capacity figures computed in Python (the GPU size and overhead are stated assumptions). Single runs; laptop results illustrate the trade-offs, not data-centre performance. The local server was stopped after the test.
