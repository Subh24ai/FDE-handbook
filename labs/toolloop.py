import json
from concurrent.futures import ThreadPoolExecutor

def get_policy(policy_number: str) -> dict:
    db = {"SM-104233": {"product": "Arogya Plus", "sum_insured_inr": 500000, "room_rent_cap_pct": 1.0}}
    if policy_number not in db:
        raise LookupError(f"policy {policy_number} not found")
    return db[policy_number]

def get_claim_status(claim_number: str) -> dict:
    return {"claim_number": claim_number, "status": "under_review", "pending": ["discharge summary"]}

TOOLS = {"get_policy": get_policy, "get_claim_status": get_claim_status}

def run_tool(call):
    try:
        return {"tool_use_id": call["id"], "content": json.dumps(TOOLS[call["name"]](**call["input"]))}
    except Exception as e:                       # report errors to the model; don't crash the loop
        return {"tool_use_id": call["id"], "content": f"{type(e).__name__}: {e}", "is_error": True}

# scripted model turns: first asks for two tools in parallel, then answers
turns = iter([
    {"stop_reason": "tool_use", "tool_calls": [
        {"id": "t1", "name": "get_policy", "input": {"policy_number": "SM-999999"}},
        {"id": "t2", "name": "get_claim_status", "input": {"claim_number": "SM-HC-0042"}}]},
    {"stop_reason": "end_turn", "text": "Claim SM-HC-0042 is under review; the discharge summary is pending. "
                                         "I could not find policy SM-999999 - please check the number."},
])
messages, steps = [{"role": "user", "content": "Status of SM-HC-0042 and room-rent cap on SM-999999?"}], 0
while True:
    steps += 1
    if steps > 8: raise RuntimeError("loop limit")          # always bound agent loops
    resp = next(turns)
    if resp["stop_reason"] != "tool_use":
        print("final:", resp["text"]); break
    with ThreadPoolExecutor() as ex:                          # parallel calls -> run concurrently
        results = list(ex.map(run_tool, resp["tool_calls"]))
    messages.append({"role": "user", "content": results})    # ALL results in ONE message
    print("tool results:", [(r["tool_use_id"], r.get("is_error", False)) for r in results])
print("model turns:", steps)
