import re, sys, numpy as np
sys.path.insert(0, "../rag")
from fastembed import TextEmbedding
from corpus import DOCS as BASE
from corpus2 import DOCS as CUR, QUERIES
from llama_cpp import Llama
ALL = dict(CUR); ALL["PW-AP-v2"] = BASE["PW-AP-v2"]
def chunks_of(docs, header=True):
    out = []
    for d, (ti, v, s, e, cl) in docs.items():
        for c, t in cl: out.append({"id": f"{d}#{c}", "doc": d, "valid": e is None, "text": t, "emb_text": f"{ti} {v}, clause {c}: {t}" if header else t})
    return out
E = TextEmbedding("intfloat/multilingual-e5-large")
def emb(texts): A = np.array(list(E.embed(texts))); return A / np.linalg.norm(A, axis=1, keepdims=True)
qs = [(q, g, c) for q, g, c, p in QUERIES if p is None]
def run(name, prefix=True, ascending=False, offbyone=False, version_filter=True, header=True):
    ch = chunks_of(ALL, header)
    D = emb([("passage: " if prefix else "") + c["emb_text"] for c in ch]); Q = emb([("query: " if prefix else "") + q for q, _, _ in qs])
    r1 = r5 = stale = 0; tops = []
    for i, (q, g, cat) in enumerate(qs):
        s = Q[i] @ D.T
        idx = np.argsort(s) if ascending else np.argsort(-s)
        if version_filter: idx = [j for j in idx if ch[j]["valid"]]
        idx = list(idx)[1:6] if offbyone else list(idx)[:5]
        ids = [ch[j]["id"] for j in idx]
        r1 += ids[0] == g; r5 += g in ids; stale += ch[idx[0]]["doc"] == "PW-AP-v2"; tops.append(idx)
    print(f"{name:38s} recall@1 {r1/len(qs):.2f} | recall@5 {r5/len(qs):.2f} | rank-1 from superseded v2: {stale}/{len(qs)}", flush=True)
    return ch, tops
ch, tops = run("correct pipeline")
run("bug 1: missing e5 query/passage prefixes", prefix=False)
run("bug 2: sort ascending (no minus sign)", ascending=True)
run("bug 3: off-by-one slice [1:6]", offbyone=True)
run("bug 4: version filter removed", version_filter=False)
run("bug 5: clause text without headers", header=False)
# bug 6: context truncated before the LLM (measured on answers)
by = {c["id"]: c for c in ch}
def fact_ok(answer, gold_id):
    body = by[gold_id]["text"].split(". ", 1)[-1]; nums = re.findall(r"\d+(?:\.\d+)?", body)[:2]; a = answer.replace(",", "")
    return all(re.search(rf"\b{re.escape(n)}\b", a) for n in nums) if nums else gold_id.split("#")[1] in answer
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
for name, limit in [("LLM answers, full context", None), ("bug 6: context truncated to 300 chars", 300)]:
    ok = 0
    for i, (q, g, cat) in enumerate(qs):
        ctx = "\n".join(f"{ch[j]['emb_text']}" for j in tops[i][:3])
        if limit: ctx = ctx[:limit]
        a = llm.create_chat_completion(messages=[{"role": "system", "content": "Answer from the context only, briefly, including any numbers."},
             {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {q}"}], max_tokens=120, temperature=0)["choices"][0]["message"]["content"]
        ok += fact_ok(a, g)
    print(f"{name:38s} strict answer accuracy {ok}/{len(qs)}", flush=True)
# bug 7 (loud, for contrast): query embedded with a different model of a different dimension
try:
    E2 = TextEmbedding("BAAI/bge-small-en-v1.5"); q2 = np.array(list(E2.embed(["query: room rent"])))
    _ = q2 @ emb(["passage: x"]).T
except Exception as e: print(f"bug 7: query embedded with a different model -> {type(e).__name__} (loud failure)")
