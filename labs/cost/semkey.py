import numpy as np, re
src = open("cost_exp.py").read(); exec(src.split("qs = [")[0].split("M = {")[0])
exec("SETS" + src.split("SETS", 1)[1].split("C = norm")[0])
PROD = {"basic": "arogya basic", "plus": "arogya plus", "floater": "family floater"}
def prod(q):
    ql = q.lower(); return next((v for k, v in PROD.items() if k in ql), None)
C = norm(np.array(list(E.embed(["query: " + s[0] for s in SETS]))))
para = [(i, p) for i, s in enumerate(SETS) for p in s[1]]; near = [(i, p) for i, s in enumerate(SETS) for p in s[2]]
Pv = norm(np.array(list(E.embed(["query: " + p for _, p in para])))); Nv = norm(np.array(list(E.embed(["query: " + p for _, p in near]))))
def lookup(v, q, th):
    sims = v @ C.T
    for j in np.argsort(-sims):
        if sims[j] < th: return None
        if prod(SETS[j][0]) == prod(q): return j
    return None
for th in [0.85, 0.90, 0.92]:
    ph = sum(1 for k, (i, p) in enumerate(para) if lookup(Pv[k], p, th) == i); nw = sum(1 for k, (i, p) in enumerate(near) if lookup(Nv[k], p, th) is not None)
    wrong = [p for k, (i, p) in enumerate(near) if lookup(Nv[k], p, th) is not None]
    print(f"product-key guard, threshold {th}: paraphrase correct hits {ph}/10 | near-neighbour wrong hits {nw}/10 {wrong}")
