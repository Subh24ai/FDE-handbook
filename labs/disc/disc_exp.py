import random, datetime as dt, numpy as np, duckdb
random.seed(11); rng = np.random.default_rng(11)
# ---------- (1) event log for 200 recent claims (constructed for illustration) ----------
rows = []
t0 = dt.datetime(2026, 9, 1, 9)
for i in range(200):
    cid = f"SM-HC-{9000+i}"; t = t0 + dt.timedelta(hours=random.uniform(0, 24*30))
    rows.append((cid, "received", t))
    if random.random() < 0.55:                              # incomplete at submission
        t += dt.timedelta(hours=random.uniform(2, 6)); rows.append((cid, "docs_requested", t))
        t += dt.timedelta(hours=random.lognormvariate(math_log := 3.6, 0.6)); rows.append((cid, "docs_received", t))
    t += dt.timedelta(hours=random.lognormvariate(2.3, 0.7)); rows.append((cid, "review_start", t))
    look = random.lognormvariate(2.4, 0.5); read = random.lognormvariate(2.6, 0.4); entry = random.lognormvariate(1.9, 0.4)
    t += dt.timedelta(minutes=read); rows.append((cid, "docs_read", t))
    t += dt.timedelta(minutes=look); rows.append((cid, "policy_checked", t))
    t += dt.timedelta(minutes=entry); rows.append((cid, "review_end", t))
    t += dt.timedelta(hours=random.lognormvariate(1.5, 0.8)); rows.append((cid, "decision", t))
con = duckdb.connect(); con.execute("create table ev(claim varchar, activity varchar, ts timestamp)")
con.executemany("insert into ev values (?,?,?)", rows)
q = """with s as (select claim, activity, ts, lead(ts) over (partition by claim order by ts) nxt, lead(activity) over (partition by claim order by ts) nact from ev)
select activity || ' -> ' || nact as step, count(*) n, median(epoch(nxt-ts))/3600.0 med_h, sum(epoch(nxt-ts))/3600.0 tot_h from s where nxt is not null group by 1 order by tot_h desc"""
res = con.execute(q).fetchall(); total = sum(r[3] for r in res)
print("step | claims | median hours | share of total elapsed time")
for r in res: print(f"  {r[0]:32s} {r[1]:4d}  {r[2]:7.2f}  {r[3]/total:6.1%}")
touch = con.execute("""select median(epoch(e.ts - s.ts))/60 from ev s join ev e on s.claim=e.claim and s.activity='review_start' and e.activity='review_end'""").fetchone()[0]
cyc = con.execute("""select median(epoch(d.ts - r.ts))/3600 from ev r join ev d on r.claim=d.claim and r.activity='received' and d.activity='decision'""").fetchone()[0]
print(f"median adjuster touch time {touch:.0f} min | median cycle time {cyc:.1f} h | touch share of cycle {touch/60/cyc:.1%}")
look = con.execute("""select median(epoch(p.ts - d.ts))/60 from ev d join ev p on d.claim=p.claim and d.activity='docs_read' and p.activity='policy_checked'""").fetchone()[0]
print(f"median policy-lookup time within touch {look:.0f} min ({look/touch:.0%} of touch time)")
inc = con.execute("select count(distinct claim) from ev where activity='docs_requested'").fetchone()[0]; print(f"claims incomplete at submission: {inc}/200")
# ---------- (2) use-case ranking stability ----------
UC = {"A Agent-assist policy Q&A": (4,5,4,2), "B Claims intake & triage": (5,3,3,3), "C Voice claim-status line": (4,2,3,4),
      "D Public customer chatbot": (3,3,4,5), "E Fraud pattern detection": (5,2,2,4), "F Underwriting summaries": (3,3,2,3),
      "G Service email auto-reply": (3,4,3,4), "H Renewal reminders": (2,4,4,2)}
names = list(UC); S0 = np.array([UC[n] for n in names], float)
def score(S, w): return S[:,0]*w[0] + S[:,1]*w[1] + S[:,2]*w[2] + (6 - S[:,3])*w[3]
base = score(S0, np.array([.4,.3,.15,.15])); order = np.argsort(-base)
print("\nfixed weights (value .4, feasibility .3, data .15, low-risk .15) ranking:", [names[i][0] for i in order])
N = 20000; first = np.zeros(len(names)); top3 = np.zeros(len(names)); ranks = np.zeros((N, len(names)))
for k in range(N):
    w = rng.dirichlet([8, 6, 3, 3]); noise = rng.choice([-1, 0, 1], size=S0.shape, p=[.2, .6, .2]); S = np.clip(S0 + noise, 1, 5)
    o = np.argsort(-score(S, w)); first[o[0]] += 1; top3[o[:3]] += 1; ranks[k, o] = np.arange(1, len(names)+1)
print("with uncertain weights and +/-1 scoring noise (20,000 draws):")
for i in order: print(f"  {names[i]:28s} fixed score {base[i]:.2f} | P(rank 1) {first[i]/N:5.1%} | P(top 3) {top3[i]/N:5.1%} | median rank {np.median(ranks[:,i]):.0f}")
