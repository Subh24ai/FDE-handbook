import random, time, numpy as np
from fastembed import TextEmbedding
random.seed(3); np.random.seed(3)
TOPICS = [("refund window", "Refunds can be requested within {v} days of purchase.", [7, 14, 21, 30, 45]),
 ("support hours", "Support is available from {v} on working days.", ["8am to 6pm", "9am to 9pm", "24 hours", "10am to 7pm"]),
 ("uptime SLA", "The uptime commitment is {v} percent per month.", [99.5, 99.9, 99.95, 99.0]),
 ("data retention", "Customer data is retained for {v} days after account closure.", [30, 60, 90, 180]),
 ("password policy", "Passwords must be at least {v} characters long.", [8, 10, 12, 14]),
 ("invoice terms", "Invoices are due within {v} days.", [15, 30, 45, 60]),
 ("API rate limit", "The API allows {v} requests per minute per key.", [60, 300, 600, 1200]),
 ("free trial", "The free trial lasts {v} days.", [7, 14, 30]),
 ("seat limit", "The standard plan includes up to {v} user seats.", [5, 10, 25, 50]),
 ("backup frequency", "Backups are taken every {v} hours.", [1, 4, 12, 24]),
 ("escalation", "Critical issues are escalated to the duty manager within {v} minutes.", [15, 30, 60]),
 ("data region", "Customer data is stored in the {v} region.", ["Mumbai", "Hyderabad", "Singapore", "Frankfurt"])]
QUESTIONS = ["How many days do I have to ask for a refund?", "When is support available?", "What uptime do you guarantee?",
 "How long is data kept after I close my account?", "What is the minimum password length?", "When are invoices due?",
 "What is the API rate limit?", "How long is the free trial?", "How many users can the standard plan have?",
 "How often are backups taken?", "How fast are critical issues escalated?", "Where is my data stored?"]
tenants = {f"T{i:02d}": (40 if i == 0 else (8 if i < 3 else 1)) for i in range(20)}   # docs per topic: 1 big, 2 mid, 17 small tenants
docs = []
for t, mult in tenants.items():
    for ti, (name, tmpl, vals) in enumerate(TOPICS):
        for k in range(mult):
            prod = f" for the {random.choice(['Basic','Pro','Team','Enterprise','Starter','Plus'])} edition" if mult > 1 else ""
            docs.append({"tenant": t, "topic": ti, "text": f"{name.capitalize()}{prod}: " + tmpl.format(v=random.choice(vals)), "canon": k == 0})
print(f"corpus: {len(docs)} docs across {len(tenants)} tenants; big tenant T00 = {sum(d['tenant']=='T00' for d in docs)} docs ({sum(d['tenant']=='T00' for d in docs)/len(docs):.0%}); each small tenant = {len(TOPICS)} docs")
E = TextEmbedding("intfloat/multilingual-e5-large"); norm = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True)
t0 = time.perf_counter(); V = norm(np.array(list(E.embed(["passage: " + d["text"] for d in docs])))); print(f"embedded in {time.perf_counter()-t0:.0f}s")
QV = norm(np.array(list(E.embed(["query: " + q for q in QUESTIONS]))))
ten = np.array([d["tenant"] for d in docs]); top = np.array([d["topic"] for d in docs])
small = [t for t, m in tenants.items() if m == 1]
def evaluate(mode, k_global=None, k=5):
    hit = 0; empty = 0; leak = 0; n = 0
    for t in small:
        for qi in range(len(QUESTIONS)):
            s = V @ QV[qi]; n += 1
            if mode == "pre": idx = np.where(ten == t)[0]; ranked = idx[np.argsort(-s[idx])][:k]
            elif mode == "post": g = np.argsort(-s)[:k_global]; ranked = [j for j in g if ten[j] == t][:k]
            else: ranked = np.argsort(-s)[:k]
            if len(ranked) == 0: empty += 1
            hit += any(ten[j] == t and top[j] == qi for j in ranked)
            leak += any(ten[j] != t for j in ranked)
    return hit / n, empty / n, leak / n, n
print("\nsmall-tenant queries (tenant comes from the user's login, not the question):")
r = evaluate("none"); print(f"  no tenant filter          recall@5 {r[0]:.2f} | results containing OTHER tenants' docs {r[2]:.2f} | n={r[3]}")
for kg in [10, 50, 200, 1000]:
    r = evaluate("post", kg); print(f"  post-filter (global top {kg:4d}) recall@5 {r[0]:.2f} | queries with zero results {r[1]:.2f}")
r = evaluate("pre"); print(f"  pre-filter (tenant only)   recall@5 {r[0]:.2f} | zero results {r[1]:.2f} | leaks {r[2]:.2f}")
# share of global top-10 owned by the big tenant
own = np.mean([np.mean(ten[np.argsort(-(V @ QV[qi]))[:10]] == "T00") for qi in range(len(QUESTIONS))])
print(f"\nshare of global top-10 results belonging to the big tenant T00: {own:.2f} (T00 is {sum(ten=='T00')/len(ten):.0%} of the corpus)")
