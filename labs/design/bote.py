import re, sys, time, numpy as np
sys.path.insert(0, "../rag")
from fastembed import TextEmbedding
from llama_cpp import Llama
from corpus2 import DOCS, QUERIES
chunks = [{"id": f"{d}#{c}", "hdr": f"{ti} {v}, clause {c}: {t}"} for d, (ti, v, s, e, cl) in DOCS.items() for c, t in cl]
E = TextEmbedding("intfloat/multilingual-e5-large"); norm = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True)
D = norm(np.array(list(E.embed(["passage: " + c["hdr"] for c in chunks]))))
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=8192, verbose=False, seed=0)
def run(msgs, n):
    llm.reset(); t0 = time.perf_counter(); ttft = None; k = 0
    for ch in llm.create_chat_completion(messages=msgs, max_tokens=n, temperature=0, stream=True):
        if ch["choices"][0]["delta"].get("content"):
            k += 1
            if ttft is None: ttft = time.perf_counter() - t0
    return ttft, time.perf_counter() - t0, k
# ---- calibrate: prefill rate from a long prompt, decode rate from a long output ----
long_ctx = "\n".join(c["hdr"] for c in chunks) * 2
pin = len(llm.tokenize(long_ctx.encode()))
ttft, tot, k = run([{"role": "user", "content": long_ctx + "\nSay OK."}], 2); prefill_rate = pin / ttft
ttft2, tot2, k2 = run([{"role": "user", "content": "Write a long, detailed essay about monsoon season in Pune."}], 300); decode_rate = (k2 - 1) / (tot2 - ttft2)
print(f"calibration: prefill ~{prefill_rate:.0f} tok/s ({pin} tokens), decode ~{decode_rate:.1f} tok/s ({k2} chunks)")
# ---- predict 22 real requests, then measure ----
SYS = "Answer from the context only, briefly, including any numbers."
qs = [q for q, g, c, p in QUERIES if p is None]; Q = norm(np.array(list(E.embed(["query: " + q for q in qs]))))
pred, meas, tins, ks = [], [], [], []
for i, q in enumerate(qs):
    ctx = "\n".join(chunks[j]["hdr"] for j in np.argsort(-(Q[i] @ D.T))[:3])
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {q}"}]
    tin = len(llm.tokenize(llm.tokenizer_.encode if False else (SYS + ctx + q).encode())) + 25
    ttft, tot, k = run(msgs, 120)
    pred.append(tin / prefill_rate + k / decode_rate); meas.append(tot); tins.append(tin); ks.append(k)
pred, meas = np.array(pred), np.array(meas)
print(f"22 requests: predicted mean {pred.mean():.2f}s vs measured {meas.mean():.2f}s | mean abs % error {np.mean(np.abs(pred-meas)/meas)*100:.0f}% | p95 pred {np.percentile(pred,95):.2f}s vs meas {np.percentile(meas,95):.2f}s")
tins, ks = np.array(tins), np.array(ks)
p_mean = tins / prefill_rate + ks.mean() / decode_rate; p_max = tins / prefill_rate + 120 / decode_rate
print(f"output length known: MAPE {np.mean(np.abs(pred-meas)/meas)*100:.0f}% | using mean output ({ks.mean():.0f} tok): mean {p_mean.mean():.2f}s, MAPE {np.mean(np.abs(p_mean-meas)/meas)*100:.0f}% | worst case max_tokens=120: {p_max.mean():.2f}s (upper bound; measured max {meas.max():.2f}s)")
print(f"output tokens: min {ks.min()} median {np.median(ks):.0f} max {ks.max()} | input tokens mean {tins.mean():.0f}")
