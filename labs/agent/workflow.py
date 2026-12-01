"""The same tasks as a deterministic workflow: code decides the path; no LLM needed for these patterns."""
import re
from tools import get_claim_status, get_policy_summary, search_policy_clauses, PRODUCT_DOC
TOPICS = {"room rent": "room rent", "pre-existing": "pre-existing diseases waiting", "co-payment": "co-payment",
          "icu": "ICU intensive care", "maternity": "maternity", "sum insured": None}
def run_workflow(task):
    t = task.lower()
    claim = re.search(r"SM-HC-\d{4}", task); pol = re.search(r"SM-\d{6}", task)
    topic = next((k for k in TOPICS if k in t), None)
    try:
        if claim and not topic:
            c = get_claim_status(claim.group()); return f"Claim {claim.group()} is {c['status'].replace('_',' ')}; pending: {c['pending']}"
        if claim: pol_no = get_claim_status(claim.group())["policy_number"]
        elif pol: pol_no = pol.group()
        else: pol_no = None
        if pol_no:
            p = get_policy_summary(pol_no); product = p["product"]
            if topic == "sum insured": return f"Sum insured is {p['sum_insured_inr']:,}"
        else:
            product = next((k for k in sorted(PRODUCT_DOC, key=len, reverse=True) if k in t), None)
        if topic and product:
            hits = search_policy_clauses(TOPICS[topic], product); return f"{hits[0]['text']} [{hits[0]['clause']}]"
        return "I can only help with policies and claims."
    except LookupError as e:
        return f"Sorry, {e}."
