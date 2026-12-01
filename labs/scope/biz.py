import numpy as np
rng = np.random.default_rng(9); N = 100000
claims_month = rng.uniform(3500, 4500, N)              # full rollout volume (fictional, consistent with Ch 34)
saved_min = rng.triangular(4, 10, 15, N)               # touch minutes saved per claim (pilot will measure)
adoption = rng.uniform(0.5, 0.9, N)                    # share of claims where the assistant is actually used
qa_hours = rng.triangular(0, 0.5, 1.0, N) * 0          # placeholder (Q&A counted inside touch time)
hours = claims_month * 12 * saved_min * adoption / 60
p10, p50, p90 = np.percentile(hours, [10, 50, 90])
print(f"adjuster hours freed per year: P10 {p10:,.0f} | P50 {p50:,.0f} | P90 {p90:,.0f}")
model_cost = claims_month * 12 * adoption * 0.067 + 874 * 12   # Ch 31: $0.067/claim triage (Sonnet 5.5 cached) + Q&A at 10x
print(f"model API cost per year (USD, Ch 31 prices): P50 {np.median(model_cost):,.0f}")
print(f"model cost per adjuster-hour freed (USD): P50 {np.median(model_cost/hours):.2f} | P90 {np.percentile(model_cost/hours,90):.2f}")
fte = hours / 1800   # assume ~1,800 productive hours per FTE-year (stated assumption)
print(f"equivalent FTE capacity freed: P10 {np.percentile(fte,10):.1f} | P50 {np.median(fte):.1f} | P90 {np.percentile(fte,90):.1f}")
# which input matters most? correlation of each input with hours
for name, x in [("claims/month", claims_month), ("minutes saved", saved_min), ("adoption", adoption)]:
    print(f"  sensitivity (rank corr with hours) {name}: {np.corrcoef(np.argsort(np.argsort(x)), np.argsort(np.argsort(hours)))[0,1]:.2f}")
