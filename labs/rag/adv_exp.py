import re, numpy as np
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder
from rank_bm25 import BM25Okapi
from corpus2 import DOCS, QUERIES
chunks = [{"id": f"{d}#{c}", "raw": t, "hdr": f"{ti} {v}, clause {c}: {t}"} for d, (ti, v, s, e, cl) in DOCS.items() for c, t in cl]
E = TextEmbedding("intfloat/multilingual-e5-large")
R = TextCrossEncoder("jinaai/jina-reranker-v2-base-multilingual")
norm = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True)
tok = lambda s: re.findall(r"\w+(?:\.\d+)?", s.lower())
def rank_vec(field, queries):
    D = norm(np.array(list(E.embed(["passage: " + c[field] for c in chunks]))))
    Q = norm(np.array(list(E.embed(["query: " + q for q in queries]))))
    return [list(np.argsort(-row)) for row in Q @ D.T]
def rank_bm25(field, queries):
    bm = BM25Okapi([tok(c[field]) for c in chunks])
    return [list(np.argsort(-bm.get_scores(tok(q)))) for q in queries]
def rrf(*rankings, k=60):
    out = []
    for per_q in zip(*rankings):
        score = {}
        for r in per_q:
            for pos, idx in enumerate(r): score[idx] = score.get(idx, 0) + 1 / (k + pos + 1)
        out.append(sorted(score, key=lambda i: -score[i]))
    return out
def rerank(queries, rankings, field="hdr", top=20):
    out = []
    for q, r in zip(queries, rankings):
        cand = r[:top]; s = list(R.rerank(q, [chunks[i][field] for i in cand]))
        out.append([cand[j] for j in np.argsort(-np.array(s))] + r[top:])
    return out
def report(name, rankings):
    cats = sorted({c for _, _, c, _ in QUERIES}); res = {c: [0, 0, 0] for c in cats}
    r1 = r3 = 0
    for (q, gold, cat, _), r in zip(QUERIES, rankings):
        h1 = chunks[r[0]]["id"] == gold; h3 = gold in [chunks[i]["id"] for i in r[:3]]
        r1 += h1; r3 += h3; res[cat][0] += h1; res[cat][1] += 1
    n = len(QUERIES)
    print(f"{name:40s} R@1={r1/n:.2f} R@3={r3/n:.2f} | " + " ".join(f"{c}={res[c][0]}/{res[c][1]}" for c in cats))
raw_q = [q for q, _, _, _ in QUERIES]
rew_q = [f"{prev} {q}" if prev else q for q, _, _, prev in QUERIES]   # stand-in for LLM rewrite: add the previous turn
print(f"{len(chunks)} chunks, {len(QUERIES)} queries")
v0 = rank_vec("raw", raw_q);  report("1 vector, raw chunks", v0)
v1 = rank_vec("hdr", raw_q);  report("2 vector + contextual header", v1)
b1 = rank_bm25("hdr", raw_q); report("3 BM25 (+header) alone", b1)
h1 = rrf(v1, b1);             report("4 hybrid RRF (vector+BM25)", h1)
h2 = rerank(raw_q, h1);       report("5 hybrid + reranker (top-20)", h2)
v2 = rank_vec("hdr", rew_q); b2 = rank_bm25("hdr", rew_q)
h3 = rerank(rew_q, rrf(v2, b2)); report("6 + follow-up rewrite (context added)", h3)
