import numpy as np
rng = np.random.default_rng(51); N = 200000
# HYPOTHETICAL units (not market data). 4-year totals. Base is cash per year.
# Offer A: listed company. base 100/yr; RSUs granted at 20/yr at today's price; price drift lognormal (median flat, sigma 0.35 over 4 yrs).
# Offer B: startup. base 85/yr; options with 'paper value' 40/yr at last-round price.
#   Liquidity within the horizon with prob 0.25 (assumed); conditional value multiple lognormal (median 1.0, sigma 1.0); dilution factor 0.6;
#   if no liquidity in the horizon, option value realised = 0 (illiquid).
# Both: probability of leaving before the 1-year cliff 0.15 (then only base earned for that year and no equity).
leave_early = rng.random(N) < 0.15
years_A = np.where(leave_early, 1, 4)
A = 100 * years_A + np.where(leave_early, 0, 4 * 20 * rng.lognormal(0, 0.35, N))
liq = rng.random(N) < 0.25
B_equity = np.where(liq & ~leave_early, 4 * 40 * 0.6 * rng.lognormal(0, 1.0, N), 0)
B = 85 * years_A + B_equity
for name, x in [("A (listed, RSUs)", A), ("B (startup, options)", B)]:
    print(f"{name:22s} mean {x.mean():6.0f} | median {np.median(x):6.0f} | P10 {np.percentile(x,10):6.0f} | P90 {np.percentile(x,90):6.0f}")
print(f"P(B > A) = {(B > A).mean():.2f} | share of runs where B's equity is worth 0: {(B_equity == 0).mean():.2f}")
print(f"B's mean equity per year {B_equity.mean()/4:.1f} vs its 'paper value' 40/yr")
