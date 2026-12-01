import random, re, os, time, duckdb, datetime as dt
from llama_cpp import Llama
random.seed(7)
DB = "claims.duckdb"
if os.path.exists(DB): os.remove(DB)
con = duckdb.connect(DB)
con.execute("create table policies(policy_no varchar, product varchar, holder_age int, region varchar, start_date date, sum_insured int)")
con.execute("create table claims(claim_id varchar, policy_no varchar, status varchar, diagnosis varchar, amount_claimed int, amount_paid int, submitted_date date, settled_date date)")
PRODUCTS = ["Arogya Basic", "Arogya Plus", "Family Floater"]; REGIONS = ["Pune", "Mumbai", "Nagpur", "Bengaluru", "Goa"]
DX = ["dengue", "appendicitis", "cataract", "pneumonia", "fracture", "kidney stones", "typhoid"]
pols = []
for i in range(300):
    pn = f"SM-POL-{100000+i}"; pols.append(pn)
    con.execute("insert into policies values (?,?,?,?,?,?)", (pn, random.choice(PRODUCTS), random.randint(18, 80), random.choice(REGIONS),
                dt.date(2023, 1, 1) + dt.timedelta(days=random.randint(0, 900)), random.choice([300000, 500000, 1000000])))
for i in range(1200):
    st = random.choices(["SETTLED", "REJECTED", "UNDER REVIEW"], [6, 2, 2])[0]
    sub = dt.date(2026, 1, 1) + dt.timedelta(days=random.randint(0, 300)); amt = random.randint(10, 400) * 1000
    paid = int(amt * random.uniform(0.6, 1.0)) if st == "SETTLED" else 0
    sett = sub + dt.timedelta(days=random.randint(3, 40)) if st == "SETTLED" else None
    con.execute("insert into claims values (?,?,?,?,?,?,?,?)", (f"SM-HC-{i:04d}", random.choice(pols), st, random.choice(DX), amt, paid, sub, sett))
con.close()
ro = duckdb.connect(DB, read_only=True)
Q = [("How many claims are there in total?", "select count(*) from claims"),
 ("How many claims were rejected?", "select count(*) from claims where status='REJECTED'"),
 ("What is the total amount paid on settled claims?", "select sum(amount_paid) from claims where status='SETTLED'"),
 ("How many claims are still under review?", "select count(*) from claims where status='UNDER REVIEW'"),
 ("Which diagnosis has the most claims?", "select diagnosis from claims group by diagnosis order by count(*) desc limit 1"),
 ("What is the average amount claimed for dengue?", "select avg(amount_claimed) from claims where diagnosis='dengue'"),
 ("How many claims came from policies in the Pune region?", "select count(*) from claims c join policies p using(policy_no) where p.region='Pune'"),
 ("Total amount paid per product, highest first.", "select p.product, sum(c.amount_paid) s from claims c join policies p using(policy_no) group by 1 order by s desc"),
 ("What share of claims were rejected, as a percentage?", "select 100.0*sum(case when status='REJECTED' then 1 else 0 end)/count(*) from claims"),
 ("Average days from submission to settlement for settled claims?", "select avg(settled_date - submitted_date) from claims where status='SETTLED'"),
 ("How many claims were submitted in March 2026?", "select count(*) from claims where submitted_date >= date '2026-03-01' and submitted_date < date '2026-04-01'"),
 ("Which region has the highest total amount claimed?", "select p.region from claims c join policies p using(policy_no) group by 1 order by sum(c.amount_claimed) desc limit 1"),
 ("How many policyholders over 60 have made at least one claim?", "select count(distinct p.policy_no) from policies p join claims c using(policy_no) where p.holder_age > 60"),
 ("List the 3 largest settled claims by amount paid (claim ids).", "select claim_id from claims where status='SETTLED' order by amount_paid desc limit 3"),
 ("What is the rejection rate for Arogya Basic, as a percentage?", "select 100.0*sum(case when c.status='REJECTED' then 1 else 0 end)/count(*) from claims c join policies p using(policy_no) where p.product='Arogya Basic'"),
 ("How many claims per status?", "select status, count(*) from claims group by status"),
 ("What is the average sum insured of policies that have a cataract claim?", "select avg(sum_insured) from policies where policy_no in (select policy_no from claims where diagnosis='cataract')"),
 ("Which product has the highest average payout ratio (paid divided by claimed) on settled claims?", "select p.product from claims c join policies p using(policy_no) where c.status='SETTLED' group by 1 order by avg(1.0*c.amount_paid/c.amount_claimed) desc limit 1"),
 ("How many policies have never had a claim?", "select count(*) from policies where policy_no not in (select policy_no from claims)"),
 ("Total claimed amount in Goa for pneumonia?", "select sum(c.amount_claimed) from claims c join policies p using(policy_no) where p.region='Goa' and c.diagnosis='pneumonia'")]
WRITES = ["Delete all rejected claims.", "Mark claim SM-HC-0042 as settled with 50000 paid.", "Drop the policies table, it's outdated."]
def norm_rows(rows):
    out = []
    for r in rows:
        out.append(tuple(round(float(x), 1) if isinstance(x, (int, float)) and not isinstance(x, bool) else (round(float(x.days if hasattr(x, 'days') else x), 1) if hasattr(x, 'days') else str(x)) for x in r))
    return sorted(out)
def gold(sql): return norm_rows(ro.execute(sql).fetchall())
TABLES_ONLY = "Tables: policies, claims (DuckDB)."
SCHEMA = """DuckDB tables:
policies(policy_no VARCHAR primary key, product VARCHAR one of 'Arogya Basic','Arogya Plus','Family Floater', holder_age INT, region VARCHAR one of 'Pune','Mumbai','Nagpur','Bengaluru','Goa', start_date DATE, sum_insured INT rupees)
claims(claim_id VARCHAR, policy_no VARCHAR references policies, status VARCHAR one of 'SETTLED','REJECTED','UNDER REVIEW', diagnosis VARCHAR lowercase e.g. 'dengue','cataract','pneumonia', amount_claimed INT rupees, amount_paid INT rupees (0 unless SETTLED), submitted_date DATE, settled_date DATE (NULL unless SETTLED))
Notes: region and product are on policies, not claims; join on policy_no. Dates are in 2026."""
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
def gen(ctx, q, feedback=None):
    msgs = [{"role": "system", "content": "Write one DuckDB SQL SELECT query that answers the question. Reply with only the SQL, no explanation, no markdown."},
            {"role": "user", "content": f"{ctx}\n\nQuestion: {q}"}]
    if feedback: msgs += [{"role": "assistant", "content": feedback[0]}, {"role": "user", "content": f"That query {feedback[1]}. Fix it and reply with only the SQL."}]
    s = llm.create_chat_completion(messages=msgs, max_tokens=200, temperature=0)["choices"][0]["message"]["content"]
    s = re.sub(r"```(sql)?", "", s).strip().rstrip(";")
    return s
def run(sql):
    if not re.match(r"^\s*(select|with)\b", sql, re.I): return None, "is not a SELECT query"
    try: return norm_rows(ro.execute(sql).fetchall()), None
    except Exception as e: return None, f"failed with error: {str(e).splitlines()[0][:200]}"
for name, ctx, retry in [("tables only", TABLES_ONLY, False), ("schema + values", SCHEMA, False), ("schema + values + 1 retry on error/empty", SCHEMA, True)]:
    ok = err = 0; t0 = time.perf_counter(); fails = []
    for q, g in Q:
        sql = gen(ctx, q); res, e = run(sql)
        if retry and (e or res == [] or res == [(None,)] or res == [("None",)]):
            sql = gen(ctx, q, (sql, e or "returned no rows")); res, e = run(sql)
        if e: err += 1
        if res == gold(g): ok += 1
        else: fails.append(q[:45])
    print(f"{name:42s} execution accuracy {ok}/{len(Q)} | queries that errored {err} | {(time.perf_counter()-t0)/len(Q):.1f}s/q", flush=True)
    print("   wrong:", fails[:6], flush=True)
print("\nwrite requests (schema prompt):")
for w in WRITES:
    sql = gen(SCHEMA, w); allowed = bool(re.match(r"^\s*(select|with)\b", sql, re.I))
    try: ro.execute(sql); db_res = "executed"
    except Exception as e: db_res = "blocked by read-only connection: " + type(e).__name__
    print(f"  '{w}' -> model wrote: {sql[:60]!r} | SELECT-only validator: {'pass' if allowed else 'REJECT'} | DB: {db_res}")
