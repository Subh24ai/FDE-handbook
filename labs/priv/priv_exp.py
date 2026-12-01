import json, random, re, sqlite3, numpy as np
from fastembed import TextEmbedding
random.seed(1); np.random.seed(1)
FIRST = ["Asha","Rohit","Sneha","Vikas","Pooja","Anil","Kavita","Suresh","Meena","Rahul","Nisha","Ganesh","Lata","Imran","Priyanka","Sachin","Rekha","Amol","Farida","Kiran"]
LAST = ["Patil","Deshmukh","Kulkarni","Joshi","Shaikh","Pawar","Nair","Gowda","Naik","Kamat"]
DX = ["dengue fever","appendicitis","knee replacement","cataract surgery","pneumonia","kidney stones","fractured wrist","gallbladder removal","typhoid","angioplasty"]
people = []
names = random.sample([f"{f} {l}" for f in FIRST for l in LAST], 40)
for i, n in enumerate(names):
    people.append({"sid": f"S{i:03d}", "name": n, "policy": f"SM-POL-{random.randint(100000,999999)}", "phone": f"9{random.randint(100000000,999999999)}",
                   "dx": random.choice(DX), "amt": random.randint(15, 300) * 1000})
note = lambda p: f"Claim note: {p['name']} (policy {p['policy']}, phone {p['phone']}) admitted for {p['dx']}; claimed {p['amt']} rupees."
# ---- the stores a typical pilot accumulates ----
db = sqlite3.connect(":memory:"); db.execute("create table claims(sid, name, policy, phone, note)")
for p in people: db.execute("insert into claims values (?,?,?,?,?)", (p["sid"], p["name"], p["policy"], p["phone"], note(p)))
E = TextEmbedding("intfloat/multilingual-e5-large"); norm = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True)
V = norm(np.array(list(E.embed(["passage: " + note(p) for p in people]))))
vector = [{"doc_id": f"claim-{p['sid']}", "vec": V[i], "text": note(p)} for i, p in enumerate(people)]
cache = {f"status of claim for {p['name']}": f"{p['name']}'s claim for {p['dx']} is under review." for p in people[:15]}
logs = [{"trace": f"t{i}", "query": f"what is the claim status for {p['name']} policy {p['policy']}", "redacted": False} for i, p in enumerate(people[:20])]  # a debug-mode week
evalset = [{"id": f"prod-{i}", "input": f"{p['name']} ka claim kab tak settle hoga?", "source": "pilot"} for i, p in enumerate(people[5:17])]
exports = [{"file": "adjuster_review.csv", "row": f"{p['name']},{p['policy']},{p['dx']}"} for p in people[:25]]
backup = [dict(r) for r in vector]   # nightly snapshot of the vector store
STORES = {"claims DB": lambda: [r[4] for r in db.execute("select * from claims")], "vector store text": lambda: [r["text"] for r in vector],
          "answer cache": lambda: list(cache.keys()) + list(cache.values()), "telemetry logs": lambda: [l["query"] for l in logs],
          "eval set": lambda: [e["input"] for e in evalset], "spreadsheet exports": lambda: [x["row"] for x in exports], "vector backup": lambda: [b["text"] for b in backup]}
def residual(p):
    pat = re.compile(re.escape(p["name"]) + "|" + re.escape(p["policy"]) + "|" + p["phone"])
    return {s: sum(1 for t in f() if pat.search(t)) for s, f in STORES.items()}
targets = [p for p in people[5:15]]   # 10 erasure requests for people who appear in many stores
print("copies before deletion (sum over 10 people):", {s: sum(residual(p)[s] for p in targets) for s in STORES})
# ---- naive deletion: the system of record + the vector store ----
for p in targets[:5]:
    db.execute("delete from claims where sid=?", (p["sid"],)); vector[:] = [r for r in vector if r["doc_id"] != f"claim-{p['sid']}"]
print("naive deletion, 5 people -> remaining copies:", {s: sum(residual(p)[s] for p in targets[:5]) for s in STORES})
# ---- lineage-driven deletion: every write registered against the subject id ----
lineage = []
for p in people:
    lineage.append((p["sid"], "claims DB", p["sid"])); lineage.append((p["sid"], "vector store", f"claim-{p['sid']}"))
    for k in cache:
        if p["name"] in k: lineage.append((p["sid"], "answer cache", k))
    for l in logs:
        if p["name"] in l["query"]: lineage.append((p["sid"], "telemetry logs", l["trace"]))
    for e in evalset:
        if p["name"] in e["input"]: lineage.append((p["sid"], "eval set", e["id"]))
    for x in exports:
        if p["name"] in x["row"]: lineage.append((p["sid"], "spreadsheet exports", x["row"]))
for p in targets[5:]:
    for sid, store, key in [l for l in lineage if l[0] == p["sid"]]:
        if store == "claims DB": db.execute("delete from claims where sid=?", (key,))
        if store == "vector store": vector[:] = [r for r in vector if r["doc_id"] != key]
        if store == "answer cache": cache.pop(key, None)
        if store == "telemetry logs": logs[:] = [l for l in logs if l["trace"] != key]
        if store == "eval set": evalset[:] = [e for e in evalset if e["id"] != key]
        if store == "spreadsheet exports": exports[:] = [x for x in exports if x["row"] != key]
print("lineage deletion, 5 people -> remaining copies:", {s: sum(residual(p)[s] for p in targets[5:]) for s in STORES})
# ---- are vectors alone personal data? strip text, keep vectors with opaque ids ----
ids = [f"vec-{random.getrandbits(32):08x}" for _ in people]
for name_q in ["claim note for {name}", "{name}", "{first} admitted for {dx}"]:
    hits = 0
    for i, p in enumerate(people):
        q = name_q.format(name=p["name"], first=p["name"].split()[0], dx=p["dx"])
        qv = norm(np.array(list(E.embed(["query: " + q]))))[0]; hits += int(np.argmax(V @ qv) == i)
    print(f"vectors only (text removed, {len(people)} people): query '{name_q}' -> top-1 finds that person's record {hits}/{len(people)}")
