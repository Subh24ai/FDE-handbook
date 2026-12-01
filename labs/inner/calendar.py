import numpy as np
rng = np.random.default_rng(44)
DAY = (9*60, 18*60); LUNCH = (13*60, 13*60+45)
FIXED = {0: [(10*60, 11*60)], 3: [(14*60, 16*60)], 4: [(16*60, 17*60), (17*60, 17*60+30)]}   # Mon sync; Thu IT session; Fri steering (alt weeks, assume on) + status
def free_blocks(busy, minlen=90):
    busy = sorted(busy + [LUNCH]); t = DAY[0]; blocks = 0; deep = 0
    for s, e in busy:
        if s - t >= minlen: blocks += (s - t) // minlen; deep += s - t
        t = max(t, e)
    if DAY[1] - t >= minlen: blocks += (DAY[1] - t) // minlen; deep += DAY[1] - t
    return blocks, deep
def week(n_adhoc, strategy):
    days = {d: list(FIXED.get(d, [])) for d in range(5)}
    for _ in range(n_adhoc):
        if strategy == "scattered":
            d = rng.integers(0, 5); s = rng.integers(9*60, 17*60+30) // 15 * 15
        else:  # batched: ad-hoc meetings go to Mon/Thu afternoons + Fri, back to back
            d = rng.choice([0, 3, 4]); slots = [14*60 + 30*k for k in range(8)] if d != 3 else [16*60 + 30*k for k in range(4)] + [11*60 + 30*k for k in range(4)]
            taken = {s for s, e in days[d]}; free = [s for s in slots if s not in taken and all(not (s < e and s + 30 > s2) for s2, e in days[d])]
            s = free[0] if free else rng.integers(9*60, 17*60+30) // 15 * 15
        days[d].append((s, s + 30))
    res = [free_blocks(days[d]) for d in range(5)]
    return sum(b for b, _ in res), sum(dp for _, dp in res) / 60
print("90-minute deep-work blocks per week (fixed rhythm from Ch 02 + ad-hoc 30-min meetings), 2,000 simulated weeks")
for n in [6, 10, 16]:
    for strat in ["scattered", "batched"]:
        r = np.array([week(n, strat) for _ in range(2000)])
        print(f"  {n:2d} ad-hoc meetings, {strat:9s}: deep blocks median {np.median(r[:,0]):.0f} (P10 {np.percentile(r[:,0],10):.0f}) | hours in uninterrupted stretches ≥90 min: {np.median(r[:,1]):.1f}")
