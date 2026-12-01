import numpy as np
rng = np.random.default_rng(52); N = 200000
def sim(p_liq, med_mult):
    leave = rng.random(N) < 0.15; yrs = np.where(leave, 1, 4)
    A = 100 * yrs + np.where(leave, 0, 80 * rng.lognormal(0, 0.35, N))
    eq = np.where((rng.random(N) < p_liq) & ~leave, 160 * 0.6 * med_mult * rng.lognormal(0, 1.0, N), 0)
    B = 85 * yrs + eq
    return B.mean(), np.median(B), (B > A).mean(), eq.mean() / 4
for p, m in [(0.25, 1), (0.5, 1), (0.25, 3), (0.5, 3)]:
    bm, bmed, pb, eqy = sim(p, m)
    print(f"P(liquidity) {p:.2f}, median exit multiple {m}: B mean {bm:5.0f} median {bmed:5.0f} | equity/yr expected {eqy:5.1f} | P(B > A) {pb:.2f}")
