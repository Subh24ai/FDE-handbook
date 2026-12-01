import numpy as np
exec(open("chunk_exp.py").read().split("def evaluate")[0])
from corpus import DOCS
clause_words = {f"{d}#{c}": t.split() for d, (_, _, _, _, cl) in DOCS.items() for c, t in cl}
def wordclauses(chunk):          # per-word clause label for the chunk text (clause chunks: single clause)
    return chunk.get("wordlabels")
def fixed_with_labels(n, ov):
    out = []
    for did, (title, ver, s0, end, clauses) in DOCS.items():
        toks = [(w, f"{did}#{cid}") for cid, t in clauses for w in t.split()]
        for s in range(0, len(toks), n - ov):
            win = toks[s:s+n]
            out.append({"doc": did, "current": end is None, "text": " ".join(w for w,_ in win), "clauses": {c for _,c in win}, "labels": [c for _,c in win]})
            if s + n >= len(toks): break
    return out
def clause_with_labels():
    return [{"doc": d, "current": e is None, "text": f"{ti} {v}, clause {c}: {t}", "clauses": {f"{d}#{c}"}, "labels": [f"{d}#{c}"]*len(t.split())}
            for d, (ti, v, s, e, cl) in DOCS.items() for c, t in cl]
def run(name, chunks):
    pool = [c for c in chunks if c["current"]]
    D = emb([c["text"] for c in pool], "passage: "); Qe = emb([q for q,_,_ in QUERIES], "query: ")
    S = Qe @ D.T; hits = prec = 0; words = []
    for i, (_, gold, _) in enumerate(QUERIES):
        top = pool[int(np.argmax(S[i]))]
        if gold in top["clauses"]:
            hits += 1
        prec += top["labels"].count(gold) / len(top["labels"]); words.append(len(top["labels"]))
    n = len(QUERIES)
    print(f"{name:32s} recall@1={hits/n:.2f}  precision of top chunk={prec/n:.2f}  avg words/top chunk={np.mean(words):.0f}")
run("clause chunks (+header)", clause_with_labels())
run("fixed 40 words", fixed_with_labels(40, 0))
run("fixed 120 words", fixed_with_labels(120, 0))
