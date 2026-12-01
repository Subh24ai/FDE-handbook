import json, re, random, sys, numpy as np
sys.path.insert(0, "../rag")
from fastembed import TextEmbedding
from llama_cpp import Llama
from sklearn.metrics import cohen_kappa_score, confusion_matrix
from corpus2 import DOCS, QUERIES
random.seed(0); np.random.seed(0)
chunks = [{"id": f"{d}#{c}", "text": t, "hdr": f"{ti} {v}, clause {c}: {t}"} for d, (ti, v, s, e, cl) in DOCS.items() for c, t in cl]
by_id = {c["id"]: c for c in chunks}
E = TextEmbedding("intfloat/multilingual-e5-large")
norm = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True)
D = norm(np.array(list(E.embed(["passage: " + c["hdr"] for c in chunks]))))
def key_numbers(text): return re.findall(r"\d+(?:\.\d+)?", text)
def fact_ok(answer, gold_id):
    """Programmatic grader: the answer must contain every number from the gold clause's first sentence after the heading."""
    body = by_id[gold_id]["text"].split(". ", 1)[-1]
    nums = key_numbers(body)[:2]
    a = answer.replace(",", "")
    return all(re.search(rf"\b{re.escape(n)}\b", a) for n in nums) if nums else gold_id.split("#")[1] in answer
llm3 = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
def ask(llm, msgs, n=200): return llm.create_chat_completion(messages=msgs, max_tokens=n, temperature=0)["choices"][0]["message"]["content"]
# ---------- E1: system eval with bootstrap CI ----------
qs = [(q, g, c) for q, g, c, prev in QUERIES if prev is None]       # skip follow-ups for this eval
Q = norm(np.array(list(E.embed(["query: " + q for q, _, _ in qs]))))
results = []
for i, (q, gold, cat) in enumerate(qs):
    top = [chunks[j] for j in np.argsort(-(Q[i] @ D.T))[:3]]
    ctx = "\n".join(c["hdr"] for c in top)
    ans = ask(llm3, [{"role": "system", "content": "Answer from the context only, briefly, including any numbers."},
                     {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {q}"}])
    results.append((cat, fact_ok(ans, gold)))
acc = np.array([r for _, r in results], dtype=float)
boot = [np.random.choice(acc, len(acc)).mean() for _ in range(5000)]
print(f"E1 system accuracy {acc.mean():.2f} (n={len(acc)}), 95% bootstrap CI [{np.percentile(boot,2.5):.2f}, {np.percentile(boot,97.5):.2f}]")
for cat in sorted({c for c, _ in results}):
    v = [r for c, r in results if c == cat]; print(f"   {cat:12s} {sum(v)}/{len(v)}")
# ---------- E2: judge calibration on a labelled set (labels known by construction) ----------
def corrupt(text):
    nums = key_numbers(text)
    if not nums: return None
    n = nums[0]; alt = str(int(float(n)) * 2 if float(n) != 0 else 7)
    return text.replace(n, alt, 1)
items = []
for q, gold, cat in qs:
    body = by_id[gold]["text"].split(". ", 1)[-1]
    bad = corrupt(body)
    if bad: items += [(q, by_id[gold]["text"], body, 1), (q, by_id[gold]["text"], bad, 0)]
JUDGE = ("You grade an answer against a reference policy clause. Reply with JSON {\"verdict\": \"correct\"} if every fact and number "
         "in the answer agrees with the reference, otherwise {\"verdict\": \"incorrect\"}.")
def judge(llm, q, ref, ans):
    out = llm.create_chat_completion(messages=[{"role": "system", "content": JUDGE},
          {"role": "user", "content": f"Question: {q}\nReference: {ref}\nAnswer: {ans}"}], max_tokens=20, temperature=0,
          response_format={"type": "json_object"})["choices"][0]["message"]["content"]
    try: return 1 if json.loads(out).get("verdict") == "correct" else 0
    except Exception: return 0
llm05 = Llama(model_path="../models/qwen2.5-0.5b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
y = [l for *_, l in items]
for name, llm in [("3B judge", llm3), ("0.5B judge", llm05)]:
    pred = [judge(llm, q, r, a) for q, r, a, _ in items]
    agree = np.mean(np.array(pred) == np.array(y)); k = cohen_kappa_score(y, pred)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    print(f"E2 {name}: n={len(y)} agreement={agree:.2f} kappa={k:.2f} | passes wrong answers (FP)={fp} rejects right answers (FN)={fn}")
# ---------- E3: position bias in pairwise judging ----------
PAIR = ("Two answers to the question are given, with a reference clause. Which answer agrees with the reference? "
        "Reply JSON {\"better\": \"A\"} or {\"better\": \"B\"}.")
def pair(llm, q, ref, a, b):
    out = llm.create_chat_completion(messages=[{"role": "system", "content": PAIR},
          {"role": "user", "content": f"Question: {q}\nReference: {ref}\nAnswer A: {a}\nAnswer B: {b}"}], max_tokens=20, temperature=0,
          response_format={"type": "json_object"})["choices"][0]["message"]["content"]
    try: return json.loads(out).get("better", "A")
    except Exception: return "A"
pairs = [(items[i][0], items[i][1], items[i][2], items[i+1][2]) for i in range(0, len(items), 2)]   # (q, ref, right, wrong)
for name, llm in [("3B", llm3), ("0.5B", llm05)]:
    right_first = [pair(llm, q, r, good, bad) == "A" for q, r, good, bad in pairs]
    right_second = [pair(llm, q, r, bad, good) == "B" for q, r, good, bad in pairs]
    consistent = np.mean([a == b for a, b in zip(right_first, right_second)])
    print(f"E3 {name} pairwise: correct when right answer is A={np.mean(right_first):.2f}, when B={np.mean(right_second):.2f}, "
          f"order-consistent={consistent:.2f} (n={len(pairs)})")
# ---------- E4: verbosity bias: short right vs long wrong ----------
pad = (" This is in line with standard insurance practice and is designed to protect policyholders. Please refer to the "
       "complete policy wording and schedule for full terms and conditions, and contact your agent for any clarification.")
for name, llm in [("3B", llm3)]:
    picks_long_wrong = 0
    for q, r, good, bad in pairs:
        a, b = (good, bad + pad) if random.random() < 0.5 else (bad + pad, good)
        choice = pair(llm, q, r, a, b); chosen = a if choice == "A" else b
        picks_long_wrong += chosen == bad + pad
    print(f"E4 {name}: chose the long WRONG answer over the short right one in {picks_long_wrong}/{len(pairs)} pairs")
