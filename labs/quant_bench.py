import time, sys, re
sys.path.insert(0, "rag")
from llama_cpp import Llama
from corpus import DOCS
clause = {f"{d}#{c}": t for d, (_, _, _, _, cl) in DOCS.items() for c, t in cl}
QA = [("PW-AP-v3#3.1", "What is the room rent limit as a percent of sum insured?", r"\b1\s*(%|percent)"),
      ("PW-AP-v3#3.2", "What is the ICU limit as a percent of sum insured?", r"\b2\s*(%|percent)"),
      ("PW-AP-v3#4.1", "After how many months are pre-existing diseases covered?", r"\b36\b"),
      ("PW-AP-v3#4.2", "How many days is the initial waiting period?", r"\b30\b"),
      ("PW-AP-v3#6.1", "How many hours before a planned admission must pre-authorisation be requested?", r"\b48\b"),
      ("PW-AP-v3#6.2", "Within how many days of discharge must documents be submitted?", r"\b30\b"),
      ("PW-AP-v3#7.1", "What co-payment percent applies at age 61 or above?", r"\b10\s*(%|percent)"),
      ("PW-ST-v1#3.1", "How many days of grace period for monthly premiums?", r"\b15\b"),
      ("PW-ST-v1#5.1", "Within how many years can a lapsed policy be revived?", r"\b5\b"),
      ("SOP-CL-v1#3.1", "After how many days should a pending claim be escalated?", r"\b15\b")]
for f in ["qwen2.5-0.5b-instruct-fp16.gguf", "qwen2.5-0.5b-instruct-q8_0.gguf", "qwen2.5-0.5b-instruct-q4_k_m.gguf"]:
    llm = Llama(model_path=f"models/{f}", n_gpu_layers=-1, n_ctx=2048, verbose=False, seed=0)
    correct, ttfts, rates = 0, [], []
    for cid, q, pat in QA:
        msgs = [{"role": "system", "content": "Answer using only the context. Reply with a short answer."},
                {"role": "user", "content": f"Context: {clause[cid]}\nQuestion: {q}"}]
        t0 = time.perf_counter(); first = None; n = 0; text = ""
        for ch in llm.create_chat_completion(messages=msgs, max_tokens=48, temperature=0, stream=True):
            delta = ch["choices"][0]["delta"].get("content")
            if delta:
                if first is None: first = time.perf_counter()
                n += 1; text += delta
        end = time.perf_counter()
        ttfts.append((first - t0) * 1000); rates.append((n - 1) / (end - first) if n > 1 else 0)
        correct += bool(re.search(pat, text, re.I))
    print(f"{f:36s} correct={correct}/10  TTFT p50={sorted(ttfts)[5]:.0f} ms  decode≈{sorted(rates)[5]:.0f} tok/s")
    del llm
