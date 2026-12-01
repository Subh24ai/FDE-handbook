import re, sys, time, numpy as np
sys.path.insert(0, "../rag")
from fastembed import TextEmbedding
from llama_cpp import Llama
from corpus2 import DOCS, QUERIES
chunks = [{"id": f"{d}#{c}", "text": t, "hdr": f"{ti} {v}, clause {c}: {t}"} for d, (ti, v, s, e, cl) in DOCS.items() for c, t in cl]
by_id = {c["id"]: c for c in chunks}
E = TextEmbedding("intfloat/multilingual-e5-large"); norm = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True)
D = norm(np.array(list(E.embed(["passage: " + c["hdr"] for c in chunks]))))
def fact_ok(answer, gold_id):
    body = by_id[gold_id]["text"].split(". ", 1)[-1]; nums = re.findall(r"\d+(?:\.\d+)?", body)[:2]; a = answer.replace(",", "")
    return all(re.search(rf"\b{re.escape(n)}\b", a) for n in nums) if nums else gold_id.split("#")[1] in answer
SYS = "Answer from the context only, briefly, including any numbers."
qs = [(q, g, c) for q, g, c, p in QUERIES if p is None]
M = {"3B": Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=8192, verbose=False, seed=0),
     "1.5B": Llama(model_path="../models/qwen2.5-1.5b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=8192, verbose=False, seed=0)}
def gen(llm, msgs, n=120):
    t0 = time.perf_counter(); ttft = None; out = ""
    for ch in llm.create_chat_completion(messages=msgs, max_tokens=n, temperature=0, stream=True):
        d = ch["choices"][0]["delta"].get("content")
        if d:
            if ttft is None: ttft = time.perf_counter() - t0
            out += d
    tot = time.perf_counter() - t0
    pt = len(llm.tokenize(llm.metadata.get("x", "").encode()))  # placeholder
    return out, ttft or tot, tot
def ntok(llm, s): return len(llm.tokenize(s.encode(), add_bos=False))
# ---------- E1: per-step latency breakdown + tokens ----------
print("E1 per-step latency (mean over 22 questions)")
rows = {}
for name, llm in M.items():
    te, tr, tt, tg, tin, tout, ok = [], [], [], [], [], [], []
    for q, gold, cat in qs:
        t0 = time.perf_counter(); qv = norm(np.array(list(E.embed(["query: " + q]))))[0]; t1 = time.perf_counter()
        idx = np.argsort(-(qv @ D.T))[:3]; t2 = time.perf_counter()
        ctx = "\n".join(chunks[j]["hdr"] for j in idx); user = f"Context:\n{ctx}\n\nQuestion: {q}"
        a, ttft, tot = gen(llm, [{"role": "system", "content": SYS}, {"role": "user", "content": user}])
        te.append(t1 - t0); tr.append(t2 - t1); tt.append(ttft); tg.append(tot); tin.append(ntok(llm, SYS + user) + 20); tout.append(ntok(llm, a)); ok.append(fact_ok(a, gold))
        rows.setdefault(name, []).append((q, gold, cat, a, ctx, tot))
    print(f"  {name}: embed {np.mean(te)*1000:.0f} ms | retrieve {np.mean(tr)*1000:.2f} ms | TTFT {np.mean(tt)*1000:.0f} ms | generate total {np.mean(tg)*1000:.0f} ms (p95 {np.percentile(tg,95)*1000:.0f}) | "
          f"tokens in {np.mean(tin):.0f} out {np.mean(tout):.0f} | strict acc {np.mean(ok):.2f} (n={len(ok)})", flush=True)
# ---------- E2: prefix (KV) caching ----------
print("\nE2 prefix caching (llama.cpp KV reuse), long shared prefix = all policy clauses")
corpus = "\n".join(c["hdr"] for c in chunks)
llm = M["3B"]; print(f"  shared prefix ~{ntok(llm, SYS + corpus)} tokens")
def ttft_of(msgs):
    a, t, tot = gen(llm, msgs, n=40); return t
good, bad = [], []
for i, (q, g, c) in enumerate(qs[:8]):
    llm.reset()  if i == 0 else None
    good.append(ttft_of([{"role": "system", "content": SYS + "\nPolicy clauses:\n" + corpus}, {"role": "user", "content": q}]))
for i, (q, g, c) in enumerate(qs[:8]):
    bad.append(ttft_of([{"role": "system", "content": f"Question: {q}\n" + SYS + "\nPolicy clauses:\n" + corpus}, {"role": "user", "content": "Answer the question above."}]))
print(f"  stable prefix first (cold) TTFT {good[0]*1000:.0f} ms, then mean of next 7 {np.mean(good[1:])*1000:.0f} ms")
print(f"  question placed BEFORE the shared text: mean TTFT {np.mean(bad[1:])*1000:.0f} ms (no reuse)")
# ---------- E3: cascade 1.5B -> 3B ----------
print("\nE3 cascade: 1.5B answers; escalate to 3B unless the answer has numbers and every number appears in the retrieved context")
def grounded(a, ctx):
    nums = re.findall(r"\d+(?:\.\d+)?", a.replace(",", "")); c = ctx.replace(",", "")
    return bool(nums) and all(re.search(rf"\b{re.escape(n)}\b", c) for n in nums)
small = rows["1.5B"]; big = rows["3B"]; acc = []; lat = []; esc = 0
for (q, gold, cat, a1, ctx, t1), (_, _, _, a3, _, t3) in zip(small, big):
    if grounded(a1, ctx): acc.append(fact_ok(a1, gold)); lat.append(t1)
    else: esc += 1; acc.append(fact_ok(a3, gold)); lat.append(t1 + t3)
for name in ["1.5B", "3B"]:
    print(f"  {name} alone: strict acc {np.mean([fact_ok(r[3], r[1]) for r in rows[name]]):.2f}, mean latency {np.mean([r[5] for r in rows[name]])*1000:.0f} ms")
print(f"  cascade: strict acc {np.mean(acc):.2f}, escalated {esc}/{len(acc)}, mean latency {np.mean(lat)*1000:.0f} ms")
# ---------- E4: semantic cache threshold sweep ----------
print("\nE4 semantic cache (e5 similarity): paraphrase hit rate vs wrong-hit rate on near-neighbour questions")
SETS = [("Room rent limit on Arogya Basic?", ["What's the maximum room rent per day under Arogya Basic?", "Arogya Basic mein room rent kitna milega?"], ["Room rent limit on Arogya Plus?", "ICU charge limit for Arogya Basic?"]),
 ("Pre-existing disease waiting period in Arogya Basic", ["How long before pre-existing conditions are covered in Arogya Basic?", "PED waiting period Arogya Basic"], ["Pre-existing disease waiting period for Arogya Family Floater", "Maternity waiting period in Arogya Basic"]),
 ("Co-payment under Arogya Plus for senior citizens", ["Do seniors pay a co-pay on Arogya Plus?", "Arogya Plus co-payment for people over 60"], ["Co-payment under Arogya Basic", "Co-payment under Arogya Family Floater for senior citizens"]),
 ("Reimbursement document deadline for Arogya Basic", ["Within how many days must I submit reimbursement documents for Arogya Basic?", "Arogya Basic claim documents kitne din mein dene hain?"], ["Reimbursement document deadline for Arogya Plus", "Cashless claim process for Arogya Basic"]),
 ("ICU cap on Arogya Plus", ["What is the ICU charge limit under Arogya Plus?", "Arogya Plus ICU limit per day"], ["ICU cap on Arogya Basic", "Room rent cap on Arogya Plus"])]
C = norm(np.array(list(E.embed(["query: " + s[0] for s in SETS]))))
para = [(i, p) for i, s in enumerate(SETS) for p in s[1]]; near = [(i, p) for i, s in enumerate(SETS) for p in s[2]]
Pv = norm(np.array(list(E.embed(["query: " + p for _, p in para])))); Nv = norm(np.array(list(E.embed(["query: " + p for _, p in near]))))
print(f"  sims: paraphrase-to-own mean {np.mean([(Pv[k] @ C[i]) for k,(i,_) in enumerate(para)]):.3f} | near-neighbour max mean {np.mean((Nv @ C.T).max(1)):.3f}")
for th in [0.85, 0.88, 0.90, 0.92, 0.94, 0.96]:
    ph = sum(1 for k, (i, _) in enumerate(para) if (Pv[k] @ C.T).max() >= th and np.argmax(Pv[k] @ C.T) == i)
    pw = sum(1 for k, (i, _) in enumerate(para) if (Pv[k] @ C.T).max() >= th and np.argmax(Pv[k] @ C.T) != i)
    nw = sum(1 for k in range(len(near)) if (Nv[k] @ C.T).max() >= th)
    print(f"  threshold {th:.2f}: paraphrase correct hits {ph}/{len(para)} | wrong hits: paraphrases {pw}, near-neighbours {nw}/{len(near)}")
