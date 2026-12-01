import json, re, sys, numpy as np
sys.path.insert(0, "../rag")
from fastembed import TextEmbedding
from llama_cpp import Llama
from corpus2 import DOCS, QUERIES
np.random.seed(0)
chunks = [{"id": f"{d}#{c}", "text": t, "hdr": f"{ti} {v}, clause {c}: {t}"} for d, (ti, v, s, e, cl) in DOCS.items() for c, t in cl]
by_id = {c["id"]: c for c in chunks}
E = TextEmbedding("intfloat/multilingual-e5-large"); norm = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True)
D = norm(np.array(list(E.embed(["passage: " + c["hdr"] for c in chunks]))))
def fact_ok(answer, gold_id):
    body = by_id[gold_id]["text"].split(". ", 1)[-1]; nums = re.findall(r"\d+(?:\.\d+)?", body)[:2]; a = answer.replace(",", "")
    return all(re.search(rf"\b{re.escape(n)}\b", a) for n in nums) if nums else gold_id.split("#")[1] in answer
qs = [(q, g, c) for q, g, c, p in QUERIES if p is None]
Q = norm(np.array(list(E.embed(["query: " + q for q, _, _ in qs]))))
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
PROMPTS = {"v5 (baseline)": "Answer from the context only, briefly, including any numbers.",
           "v6 (candidate)": "You are a friendly assistant for Sahyadri Mutual adjusters. Keep answers short and conversational; summarise the policy position in plain words rather than quoting the clause.",
           "v7 (candidate)": "Answer from the context only, briefly, including any numbers. If the context does not clearly answer the question for the exact product asked about, reply exactly: NOT_IN_DOCS"}
R = {}
for name, sysm in PROMPTS.items():
    out = []
    for i, (q, gold, cat) in enumerate(qs):
        ctx = "\n".join(chunks[j]["hdr"] for j in np.argsort(-(Q[i] @ D.T))[:3])
        a = llm.create_chat_completion(messages=[{"role": "system", "content": sysm}, {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {q}"}], max_tokens=150, temperature=0)["choices"][0]["message"]["content"]
        out.append((cat, fact_ok(a, gold), a))
    R[name] = out
    print(f"{name}: strict acc {np.mean([o[1] for o in out]):.2f} (n={len(out)})", flush=True)
def gate(cn):
    base, cand = [o[1] for o in R["v5 (baseline)"]], [o[1] for o in R[cn]]
    d = np.array(cand, float) - np.array(base, float)
    boot = [d[np.random.randint(0, len(d), len(d))].mean() for _ in range(5000)]
    print(f"\n{cn} vs v5: paired difference {d.mean():+.2f}, 95% CI [{np.percentile(boot,2.5):+.2f}, {np.percentile(boot,97.5):+.2f}]")
    fail = []
    for cat in sorted({c for _, _, c in qs}):
        b = [o[1] for o in R["v5 (baseline)"] if o[0] == cat]; c = [o[1] for o in R[cn] if o[0] == cat]
        flag = len(b) >= 3 and (np.mean(c) - np.mean(b)) < -0.20
        print(f"  {cat:11s} v5 {sum(b)}/{len(b)} -> {sum(c)}/{len(c)} {'REGRESSION' if flag else ''}")
        if flag: fail.append(cat)
    if d.mean() < -0.05: fail.append("overall")
    refus = sum("NOT_IN_DOCS" in o[2] for o in R[cn]); print(f"  refusals: {refus}/22 | GATE:", "FAIL (blocked: " + ", ".join(fail) + ")" if fail else "PASS")
    for o5, oc in zip(R["v5 (baseline)"], R[cn]):
        if o5[1] and not oc[1]: print("   lost:", repr(o5[2][:70]), "->", repr(oc[2][:70])); break
gate("v6 (candidate)"); gate("v7 (candidate)")
