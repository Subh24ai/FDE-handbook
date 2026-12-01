"""Sahyadri Mutual MCP server: read-only tools, per-user authorisation, audit log. Transport: stdio."""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "agent"))
from mcp.server import MCPServer
import tools as T
CLAIM_REGION = {"SM-HC-0042": "pune", "SM-HC-0107": "goa"}
USER = os.environ.get("SAHYADRI_USER", "unknown")          # stdio: identity comes from the environment, set by the host
REGION = os.environ.get("SAHYADRI_REGION", "")
AUDIT = os.environ.get("SAHYADRI_AUDIT", "audit.jsonl")
def audit(tool, args, outcome):
    with open(AUDIT, "a") as f:
        f.write(json.dumps({"ts": time.time(), "user": USER, "region": REGION, "tool": tool, "args": args, "outcome": outcome}) + "\n")
mcp = MCPServer("sahyadri-claims", instructions="Read-only access to Sahyadri Mutual claim status and policy wordings.")
@mcp.tool()
def get_claim_status(claim_number: str) -> dict:
    """Return the status and pending documents of ONE claim, e.g. SM-HC-0042.
    Use when an agent asks about a specific claim's progress. Returns status, pending documents and the policy number.
    Does not return payment amounts. Only claims in the caller's region are visible."""
    if CLAIM_REGION.get(claim_number) not in (None, REGION):
        audit("get_claim_status", {"claim_number": claim_number}, "denied"); raise PermissionError("claim not accessible for your region")
    try:
        r = T.get_claim_status(claim_number); audit("get_claim_status", {"claim_number": claim_number}, "ok"); return r
    except LookupError as e:
        audit("get_claim_status", {"claim_number": claim_number}, "not_found"); raise
@mcp.tool()
def search_policy_clauses(query: str, product: str) -> list:
    """Search policy wording clauses for one product (Arogya Plus, Arogya Basic or Arogya Family Floater).
    Returns up to two clauses with their clause IDs, for citation."""
    r = T.search_policy_clauses(query, product); audit("search_policy_clauses", {"query": query, "product": product}, "ok"); return r
@mcp.resource("policy://{doc_id}")
def policy_wording(doc_id: str) -> str:
    """Full text of one policy wording document, e.g. PW-AP-v3."""
    title, ver, start, end, clauses = T.DOCS[doc_id]
    return f"{title} {ver}\n" + "\n".join(f"{c}: {t}" for c, t in clauses)
if __name__ == "__main__":
    mcp.run()          # stdio by default
