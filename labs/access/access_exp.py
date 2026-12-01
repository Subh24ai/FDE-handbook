import numpy as np
rng = np.random.default_rng(41); N = 20000
# item: (low, mode, high) working days lead time once requested; prerequisites
ITEMS = {
 "entra_guest":    ((2, 3, 8),  []),
 "vdi_laptop":     ((2, 4, 7),  []),
 "vpn_mfa":        ((3, 5, 10), ["vdi_laptop", "entra_guest"]),
 "sharepoint_read":((3, 5, 10), ["entra_guest"]),
 "vendor_risk":    ((5, 8, 15), []),                      # Anvaya's security questionnaire for Sahyadri
 "landing_zone":   ((5, 8, 15), ["entra_guest"]),         # Azure subscription/resource group in Sahyadri tenant
 "data_approval":  ((5, 10, 20), ["vendor_risk"]),        # Farah + data owner approve claims extract
 "claims_extract": ((3, 5, 10), ["data_approval", "landing_zone"]),
 "model_endpoint": ((3, 6, 12), ["landing_zone"]),        # regional model deployment approved by Vikram
}
GOAL = ["claims_extract", "model_endpoint", "sharepoint_read", "vpn_mfa"]
ORDER = list(ITEMS)
def run(strategy):
    lead = {k: rng.triangular(*v[0]) for k, v in ITEMS.items()}
    done = {}
    if strategy == "day1":            # every request filed as soon as its prerequisites are met; independent ones on day 1
        for k in ORDER:
            start = max([done[p] for p in ITEMS[k][1]], default=0)
            done[k] = start + lead[k]
    else:                              # discover-as-you-go: each need noticed only after you hit it; +2 days to find owner/form
        t = 0
        for k in ORDER:
            start = max([done[p] for p in ITEMS[k][1]] + [t]) + 2
            done[k] = start + lead[k]; t = done[k] if k in ("vdi_laptop", "entra_guest") else t + 1
    ready = max(done[g] for g in GOAL)
    crit = max(GOAL, key=lambda g: done[g])
    return ready, crit, done
for strat in ["day1", "discover"]:
    res = [run(strat) for _ in range(N)]; r = np.array([x[0] for x in res])
    print(f"{strat:9s}: all POC prerequisites ready in P50 {np.median(r):.0f} | P90 {np.percentile(r,90):.0f} working days")
    if strat == "day1":
        from collections import Counter
        c = Counter(x[1] for x in res); print("   last item to arrive:", {k: f"{v/N:.0%}" for k, v in c.most_common()})
        # what if vendor risk questionnaire is pre-completed in pre-sales (lead 0)?
        ITEMS["vendor_risk"] = ((0, 0.01, 0.02), []); r2 = np.array([run("day1")[0] for _ in range(N)])
        print(f"   with the vendor security questionnaire completed during pre-sales: P50 {np.median(r2):.0f} | P90 {np.percentile(r2,90):.0f}")
        ITEMS["vendor_risk"] = ((5, 8, 15), [])
# pre-sales head start: requests that don't need the FDE on site start 10 working days before kickoff
PRE = {"vendor_risk", "entra_guest", "landing_zone", "data_approval", "vdi_laptop"}
def run_pre():
    lead = {k: rng.triangular(*v[0]) for k, v in ITEMS.items()}; done = {}
    for k in ORDER:
        start = max([done[p] for p in ITEMS[k][1]], default=(-10 if k in PRE else 0))
        done[k] = start + lead[k]
    return max(done[g] for g in GOAL), {g: done[g] for g in GOAL}
r = [run_pre() for _ in range(N)]; rr = np.array([x[0] for x in r])
print(f"pre-sales head start (5 requests filed 10 days before kickoff): P50 {np.median(rr):.0f} | P90 {np.percentile(rr,90):.0f} working days after kickoff")
sp = np.array([x[1]["sharepoint_read"] for x in r]); print(f"   SharePoint (policy Q&A data) ready: P50 {np.median(sp):.0f} | P90 {np.percentile(sp,90):.0f}  -> Q&A POC can start long before claims data")
print(f"   P(claims extract by day 15 = end of week 3): {np.mean([x[1]['claims_extract'] <= 15 for x in r]):.0%}")
