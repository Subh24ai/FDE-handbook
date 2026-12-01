import json, re, random, sys, time, numpy as np
sys.path.insert(0, "../rag"); sys.path.insert(0, "../evals")
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import Status, StatusCode
from fastembed import TextEmbedding
from llama_cpp import Llama
from sklearn.cluster import KMeans
from sklearn.metrics import roc_auc_score
from scipy.stats import chi2_contingency
from corpus2 import DOCS, QUERIES
random.seed(0); np.random.seed(0)
exp = InMemorySpanExporter(); tp = TracerProvider(); tp.add_span_processor(SimpleSpanProcessor(exp)); trace.set_tracer_provider(tp)
tr = trace.get_tracer("sahyadri.policy_qa", "0.1")
chunks = [{"id": f"{d}#{c}", "text": t, "hdr": f"{ti} {v}, clause {c}: {t}"} for d, (ti, v, s, e, cl) in DOCS.items() for c, t in cl]
by_id = {c["id"]: c for c in chunks}
E = TextEmbedding("intfloat/multilingual-e5-large"); norm = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True)
D = norm(np.array(list(E.embed(["passage: " + c["hdr"] for c in chunks]))))
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
PII = [(re.compile(r"\b[6-9]\d{9}\b"), "<PHONE>"), (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "<PAN>"), (re.compile(r"\bSM-POL-\d{6}\b"), "<POLICY_NO>")]
def redact(t):
    for p, r in PII: t = p.sub(r, t)
    return t
def fact_ok(answer, gold_id):
    body = by_id[gold_id]["text"].split(". ", 1)[-1]; nums = re.findall(r"\d+(?:\.\d+)?", body)[:2]; a = answer.replace(",", "")
    return all(re.search(rf"\b{re.escape(n)}\b", a) for n in nums) if nums else gold_id.split("#")[1] in answer
SYS = "Answer from the context only, briefly, including any numbers. If the context does not contain the answer for the product asked about, reply exactly: NOT_IN_DOCS"
base = [(q, g, c) for q, g, c, p in QUERIES if p is None]
senior = [("Room rent limit in Arogya Senior?", None, "senior"), ("Arogya Senior pre-existing disease waiting period?", None, "senior"),
          ("Does Arogya Senior have co-payment for 70 year olds?", None, "senior"), ("Arogya Senior mein cataract surgery covered hai?", None, "senior"),
          ("What is the ICU limit in Arogya Senior plan?", None, "senior"), ("Arogya Senior renewal age limit kya hai?", None, "senior")]
himr = [x for x in base if x[2] == "hi-mr"]; other = [x for x in base if x[2] != "hi-mr"]
def answer(q, day):
    with tr.start_as_current_span("policy_qa.request") as root:
        root.set_attribute("app.day", day); root.set_attribute("app.query.redacted", redact(q))
        with tr.start_as_current_span("retrieve") as s:
            qv = norm(np.array(list(E.embed(["query: " + q]))))[0]; sc = qv @ D.T; idx = np.argsort(-sc)[:3]
            top = [chunks[j] for j in idx]
            s.set_attribute("app.retrieval.top_k", 3); s.set_attribute("app.retrieval.top1_score", float(sc[idx[0]]))
            s.set_attribute("app.retrieval.doc_ids", [c["id"] for c in top])
        ctx = "\n".join(c["hdr"] for c in top)
        with tr.start_as_current_span("chat qwen2.5-3b-instruct") as g:
            g.set_attribute("gen_ai.operation.name", "chat"); g.set_attribute("gen_ai.provider.name", "llama.cpp")
            g.set_attribute("gen_ai.request.model", "qwen2.5-3b-instruct-q4_k_m"); g.set_attribute("gen_ai.request.temperature", 0.0)
            out = llm.create_chat_completion(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {q}"}], max_tokens=80, temperature=0)
            g.set_attribute("gen_ai.usage.input_tokens", out["usage"]["prompt_tokens"]); g.set_attribute("gen_ai.usage.output_tokens", out["usage"]["completion_tokens"])
            g.set_attribute("gen_ai.response.finish_reasons", [out["choices"][0]["finish_reason"]])
            a = out["choices"][0]["message"]["content"]
        refused = "NOT_IN_DOCS" in a; root.set_attribute("app.refused", refused)
        return root.get_span_context().trace_id, a, refused, float(sc[idx[0]])
def p_down(cat, gold, a, refused):          # SIMULATED user feedback model (disclosed in the chapter)
    if cat == "senior": return 0.5 if refused else 0.3     # a confident wrong answer is noticed less often
    if refused: return 0.4
    return 0.05 if fact_ok(a, gold) else 0.5
rows = []
for day in range(1, 8):
    n_sen = 0 if day <= 3 else 9; n_hm = 3 if day <= 3 else 8; n = 30
    todays = random.sample(senior * 2, n_sen) + random.choices(himr, k=n_hm) + random.choices(other, k=n - n_sen - n_hm)
    for q, gold, cat in todays:
        if random.random() < 0.1: q = q + f" My policy SM-POL-{random.randint(100000,999999)}, call me on 9{random.randint(100000000,999999999)}."
        t0 = time.perf_counter(); tid, a, refused, top1 = answer(q, day); lat = time.perf_counter() - t0
        ok = None if cat == "senior" else (not refused and fact_ok(a, gold))
        halluc = cat == "senior" and not refused
        down = random.random() < p_down(cat, gold, a, refused)
        with tr.start_as_current_span("feedback") as f:
            f.set_attribute("app.feedback.trace_id", format(tid, "032x")); f.set_attribute("app.feedback.thumbs_down", down)
        rows.append(dict(day=day, q=q, cat=cat, refused=refused, ok=ok, halluc=halluc, down=down, top1=top1, lat=lat))
    print("day", day, "done", flush=True)
spans = exp.get_finished_spans()
leak = sum(1 for s in spans for v in (s.attributes or {}).values() if isinstance(v, str) and (re.search(r"\b[6-9]\d{9}\b", v) or "SM-POL-" in v))
print(f"\nspans exported: {len(spans)} | spans containing raw phone/policy numbers after redaction: {leak}")
gen = [s for s in spans if s.name.startswith("chat ")]; ret = [s for s in spans if s.name == "retrieve"]
print(f"gen span mean ms {np.mean([(s.end_time-s.start_time)/1e6 for s in gen]):.0f} | retrieve span mean ms {np.mean([(s.end_time-s.start_time)/1e6 for s in ret]):.0f}")
print("\nday | n | top1 mean | top1<0.80 | refusal | thumbs-down | known-answer acc | hi-mr share | p50 s | p95 s")
for d in range(1, 8):
    R = [r for r in rows if r["day"] == d]; L = [r["lat"] for r in R]; K = [r["ok"] for r in R if r["ok"] is not None]
    print(f"{d} | {len(R)} | {np.mean([r['top1'] for r in R]):.3f} | {np.mean([r['top1']<0.80 for r in R]):.2f} | {np.mean([r['refused'] for r in R]):.2f} | {np.mean([r['down'] for r in R]):.2f} | {np.mean(K):.2f} | {np.mean([r['cat']=='hi-mr' for r in R]):.2f} | {np.percentile(L,50):.2f} | {np.percentile(L,95):.2f}")
S_ = [r for r in rows if r["cat"] == "senior"]
print(f"\nArogya Senior (no docs): n={len(S_)} refused={sum(r['refused'] for r in S_)} answered-anyway={sum(r['halluc'] for r in S_)} thumbs-down={sum(r['down'] for r in S_)}")
print(f"  of answered-anyway, thumbs-down: {sum(r['down'] for r in S_ if r['halluc'])}/{sum(r['halluc'] for r in S_)}")
y = [r["cat"] == "senior" for r in rows]; print(f"AUROC of (1 - top1 score) for flagging no-doc queries: {roc_auc_score(y, [-r['top1'] for r in rows]):.2f}")
print(f"top1 mean: in-corpus {np.mean([r['top1'] for r in rows if r['cat']!='senior']):.3f} vs senior {np.mean([r['top1'] for r in S_]):.3f}")
a = [[sum(r["cat"]=="hi-mr" for r in rows if (r["day"]<=3)==b), sum(r["cat"]!="hi-mr" for r in rows if (r["day"]<=3)==b)] for b in (True, False)]
chi, p, *_ = chi2_contingency(a); print(f"language-mix drift days1-3 vs 4-7: {a} chi2={chi:.1f} p={p:.4f}")
for lo, hi in [(1, 3), (4, 7)]:
    W = [r["ok"] for r in rows if lo <= r["day"] <= hi and r["cat"] == "hi-mr"]; print(f"  hi-mr accuracy days {lo}-{hi}: {sum(W)}/{len(W)}")
# thumbs-down clustering, days 4-7
DN = [r for r in rows if r["down"] and r["day"] >= 4]
V = norm(np.array(list(E.embed(["query: " + redact(r["q"]) for r in DN])))); km = KMeans(4, n_init=10, random_state=0).fit(V)
print(f"\nthumbs-down days 4-7: {len(DN)} -> clusters:")
for k in np.argsort(-np.bincount(km.labels_)):
    M = [DN[i] for i in range(len(DN)) if km.labels_[i] == k]
    print(f"  cluster size {len(M)}: senior={sum(r['cat']=='senior' for r in M)} | e.g. {[redact(r['q'])[:50] for r in M[:3]]}")
cases = [{"id": f"prod-{i}", "input": redact(r["q"]), "category": r["cat"], "source": "pilot-thumbs-down", "needs_label": True} for i, r in enumerate(DN)]
open("new_eval_cases.jsonl", "w").write("\n".join(json.dumps(c, ensure_ascii=False) for c in cases)); print(f"wrote {len(cases)} candidate eval cases (need expert labels)")
# tracing overhead
tp2 = TracerProvider(); tp2.add_span_processor(SimpleSpanProcessor(InMemorySpanExporter())); t2 = tp2.get_tracer("bench")
t0 = time.perf_counter()
for i in range(20000):
    with t2.start_as_current_span("x") as s: s.set_attribute("a", i); s.set_attribute("b", "v")
print(f"tracing overhead: {(time.perf_counter()-t0)/20000*1e6:.1f} us per span (SDK + in-memory exporter, simple processor)")
