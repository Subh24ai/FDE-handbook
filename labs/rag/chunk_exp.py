import numpy as np
from fastembed import TextEmbedding
from corpus import DOCS, QUERIES
M = TextEmbedding("intfloat/multilingual-e5-large")
emb = lambda texts, pre: (lambda E: E / np.linalg.norm(E, axis=1, keepdims=True))(np.array(list(M.embed([pre + t for t in texts]))))

def chunks_clause(header):
    out = []
    for did, (title, ver, start, end, clauses) in DOCS.items():
        for cid, text in clauses:
            body = f"{title} {ver}, clause {cid}: {text}" if header else text
            out.append({"id": f"{did}#{cid}", "doc": did, "current": end is None, "text": body, "clauses": {f"{did}#{cid}"}})
    return out

def chunks_fixed(words_per_chunk, overlap):
    out = []
    for did, (title, ver, start, end, clauses) in DOCS.items():
        toks = []                                   # (word, clause_id) stream across clause boundaries
        for cid, text in clauses:
            toks += [(w, f"{did}#{cid}") for w in text.split()]
        step = words_per_chunk - overlap
        for s in range(0, len(toks), step):
            win = toks[s:s + words_per_chunk]
            if not win: break
            out.append({"id": f"{did}@{s}", "doc": did, "current": end is None,
                        "text": " ".join(w for w, _ in win), "clauses": {c for _, c in win}})
            if s + words_per_chunk >= len(toks): break
    return out

def evaluate(name, chunks, current_only=False):
    pool = [c for c in chunks if c["current"]] if current_only else chunks
    D = emb([c["text"] for c in pool], "passage: ")
    Qe = emb([q for q, _, _ in QUERIES], "query: ")
    S = Qe @ D.T
    r1 = r3 = stale = 0
    for i, (q, gold, lang) in enumerate(QUERIES):
        order = np.argsort(-S[i])
        top = [pool[j] for j in order[:3]]
        r1 += gold in top[0]["clauses"]; r3 += any(gold in c["clauses"] for c in top)
        stale += not top[0]["current"]
    n = len(QUERIES)
    print(f"{name:44s} chunks={len(pool):3d}  recall@1={r1/n:.2f}  recall@3={r3/n:.2f}  top-1 from superseded v2={stale}")

evaluate("clause chunks + title/version header", chunks_clause(True))
evaluate("clause chunks, no header", chunks_clause(False))
evaluate("fixed 40 words, no overlap", chunks_fixed(40, 0))
evaluate("fixed 40 words, 20-word overlap", chunks_fixed(40, 20))
evaluate("fixed 120 words, no overlap", chunks_fixed(120, 0))
evaluate("clause + header, CURRENT versions only", chunks_clause(True), current_only=True)
