import numpy as np
rng = np.random.default_rng(21)
# weeks 4-9; pilot group A starts wk6, group B wk7; control C never; 5 adjusters each; 15 claims/adjuster/week
WEEKS = range(4, 10); START = {"A": 6, "B": 7, "C": 99}
TRUE = 0.30          # steady-state touch-time reduction
SEASON = {4: 0, 5: 0, 6: 0, 7: 0.02, 8: 0.10, 9: 0.12}   # settlement-month slowdown hits everyone (log-scale increase)
def ramp(w_since):    # learning: 40% of effect in first week, 80% second, full after
    return 0 if w_since < 0 else (0.4 if w_since == 0 else (0.8 if w_since == 1 else 1.0))
def simulate():
    rows = []
    for g in "ABC":
        for a in range(5):
            u = rng.normal(0, 0.35)
            for w in WEEKS:
                eff = np.log(1 - TRUE * ramp(w - START[g]))
                lt = np.log(34) + u + SEASON[w] + eff + rng.normal(0, 0.45, 15)
                rows.append((g, f"{g}{a}", w, np.mean(lt)))
    return rows
def analyse(rows):
    import collections
    d = collections.defaultdict(dict)
    for g, adj, w, m in rows: d[adj][w] = (g, m)
    # naive: pilot adjusters, mean of their 'on' weeks (from start) vs their baseline weeks 4-5
    naive = []; did = []
    ctrl = {w: np.mean([d[a][w][1] for a in d if d[a][w][0] == "C"]) for w in WEEKS}
    for a, ws in d.items():
        g = ws[4][0]
        if g == "C": continue
        on = [w for w in WEEKS if w >= START[g] + 2]                       # steady-state weeks only
        pre = np.mean([ws[4][1], ws[5][1]]); post = np.mean([ws[w][1] for w in on])
        naive.append(post - pre)
        did.append((post - pre) - (np.mean([ctrl[w] for w in on]) - np.mean([ctrl[4], ctrl[5]])))
    return 1 - np.exp(np.mean(naive)), 1 - np.exp(np.mean(did)), naive, did
rows = simulate(); n_est, d_est, naive, did = analyse(rows)
# bootstrap CI over adjusters for DiD
did = np.array(did); naive = np.array(naive)
bs = [1 - np.exp(np.mean(rng.choice(did, len(did)))) for _ in range(5000)]
bn = [1 - np.exp(np.mean(rng.choice(naive, len(naive)))) for _ in range(5000)]
print(f"true steady-state reduction: {TRUE:.0%} | settlement-month slowdown: +{(np.exp(0.10)-1):.0%} in week 8, +{(np.exp(0.12)-1):.0%} in week 9")
print(f"naive before/after (pilot adjusters only): {n_est:.1%} reduction, 95% CI [{np.percentile(bn,2.5):.1%}, {np.percentile(bn,97.5):.1%}]")
print(f"difference-in-differences vs control:      {d_est:.1%} reduction, 95% CI [{np.percentile(bs,2.5):.1%}, {np.percentile(bs,97.5):.1%}]")
# repeat many pilots to show bias
N = 2000; nv = []; dv = []
for _ in range(N):
    n, d, *_ = analyse(simulate()); nv.append(n); dv.append(d)
print(f"over {N} simulated pilots: naive mean estimate {np.mean(nv):.1%} (P(<30% target) {np.mean(np.array(nv)<0.30):.0%}) | DiD mean {np.mean(dv):.1%} (P(<30%) {np.mean(np.array(dv)<0.30):.0%}) | DiD 90% range [{np.percentile(dv,5):.1%}, {np.percentile(dv,95):.1%}]")
# what if measured in first week (ramp ignored)
