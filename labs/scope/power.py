import numpy as np
from scipy import stats
rng = np.random.default_rng(5)
# touch time per claim ~ lognormal (median 34 min, as in Chapter 38's constructed log; sigma on log scale 0.45 within adjuster)
MED, SIG_W = 34.0, 0.45
def sim(n_adj, claims_per_adj, effect, sig_adj, design, reps=2000):
    """effect = fractional reduction in touch time. design: 'claim' (treat claims as independent) | 'cluster' (adjuster-level means) | 'prepost' (same adjusters before/after)"""
    hits = 0; false_pos = 0
    for r in range(reps):
        a = rng.normal(0, sig_adj, n_adj)                        # adjuster speed differences (log scale)
        if design == "prepost":
            pre = np.log(MED) + a[:, None] + rng.normal(0, SIG_W, (n_adj, claims_per_adj))
            post = np.log(MED * (1 - effect)) + a[:, None] + rng.normal(0, SIG_W, (n_adj, claims_per_adj))
            d = post.mean(1) - pre.mean(1); p = stats.ttest_1samp(d, 0).pvalue
        else:
            half = n_adj // 2
            ctrl = np.log(MED) + a[:half, None] + rng.normal(0, SIG_W, (half, claims_per_adj))
            trt = np.log(MED * (1 - effect)) + a[half:, None] + rng.normal(0, SIG_W, (n_adj - half, claims_per_adj))
            if design == "claim": p = stats.ttest_ind(trt.ravel(), ctrl.ravel()).pvalue
            else: p = stats.ttest_ind(trt.mean(1), ctrl.mean(1)).pvalue
        hits += p < 0.05
    return hits / reps
print("Power to detect a touch-time reduction (alpha 0.05), adjuster speed spread sigma_adj=0.35 on log scale\n")
for eff in [0.30, 0.15]:
    print(f"true reduction {eff:.0%}:")
    for n_adj, cpa in [(10, 20), (10, 60), (20, 20), (6, 40)]:
        print(f"  {n_adj:2d} adjusters x {cpa:3d} claims | split groups, per-adjuster analysis: {sim(n_adj,cpa,eff,0.35,'cluster'):.2f} | same adjusters before/after: {sim(n_adj,cpa,eff,0.35,'prepost'):.2f}")
# false positive rate when there's NO effect but claims are (wrongly) treated as independent
fp_claim = sim(10, 60, 0.0, 0.35, "claim", 3000); fp_cluster = sim(10, 60, 0.0, 0.35, "cluster", 3000)
print(f"\nNO real effect, 10 adjusters x 60 claims split into two groups: 'significant' result rate if claims treated as independent {fp_claim:.2f} vs per-adjuster analysis {fp_cluster:.2f} (should be 0.05)")
