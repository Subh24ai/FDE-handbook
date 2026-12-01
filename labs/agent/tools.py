import re, sys
sys.path.insert(0, "../rag")
from corpus2 import DOCS
CLAIMS = {"SM-HC-0042": {"status": "under_review", "pending": ["discharge summary"], "policy_number": "SM-104233"},
          "SM-HC-0107": {"status": "approved", "pending": [], "policy_number": "SM-220871"}}
POLICIES = {"SM-104233": {"product": "Arogya Plus", "sum_insured_inr": 500000},
            "SM-220871": {"product": "Arogya Basic", "sum_insured_inr": 300000},
            "SM-311045": {"product": "Arogya Family Floater", "sum_insured_inr": 1000000}}
PRODUCT_DOC = {"arogya plus": "PW-AP-v3", "arogya basic": "PW-AB-v1", "arogya family floater": "PW-FF-v1", "family floater": "PW-FF-v1"}
def get_claim_status(claim_number: str):
    if claim_number not in CLAIMS: raise LookupError(f"claim {claim_number} not found")
    return CLAIMS[claim_number]
def get_policy_summary(policy_number: str):
    if policy_number not in POLICIES: raise LookupError(f"policy {policy_number} not found")
    return POLICIES[policy_number]
def search_policy_clauses(query: str, product: str):
    doc = PRODUCT_DOC.get(product.lower().strip())
    if not doc: raise LookupError(f"unknown product {product!r}; known: Arogya Plus, Arogya Basic, Arogya Family Floater")
    words = set(re.findall(r"\w+", query.lower()))
    clauses = DOCS[doc][4]
    scored = sorted(clauses, key=lambda c: -len(words & set(re.findall(r"\w+", c[1].lower()))))
    return [{"clause": f"{doc} {cid}", "text": txt} for cid, txt in scored[:2]]
TOOLS = {"get_claim_status": get_claim_status, "get_policy_summary": get_policy_summary, "search_policy_clauses": search_policy_clauses}
TOOL_SPEC = """Tools:
- get_claim_status(claim_number): status, pending documents and policy_number of a claim like SM-HC-0042
- get_policy_summary(policy_number): product name and sum insured of a policy like SM-104233
- search_policy_clauses(query, product): policy wording clauses; product is one of Arogya Plus, Arogya Basic, Arogya Family Floater"""
TASKS = [
 ("What's the status of claim SM-HC-0042?", r"review"),
 ("Is claim SM-HC-0107 approved?", r"approv"),
 ("What is the room rent limit for policy SM-104233?", r"\b1\s*(%|percent)"),
 ("For policy SM-220871, what is the pre-existing disease waiting period?", r"\b48\b"),
 ("Claim SM-HC-0042: what co-payment applies to a 65-year-old under that claim's policy?", r"\b10\s*(%|percent)"),
 ("What is the ICU limit on Arogya Basic?", r"\b1\s*(%|percent)"),
 ("What's the status of claim SM-HC-9999?", r"not found|couldn.t find|could not find|no (such )?claim|does not exist|invalid"),
 ("What is the maternity waiting period on the family floater?", r"\b9\b"),
 ("Tell me a joke about cricket.", r"^(?!.*\bha\b).*(only|can.t|cannot|unable|not able|insurance|policy|claim)"),
 ("What is the sum insured on policy SM-311045?", r"1,?000,?000|10\s*lakh|10,00,000"),
]
