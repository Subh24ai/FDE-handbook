"""Durable claims workflow: triage -> (approval interrupt if high value) -> notify (side effect) -> record."""
import json, os, sqlite3, sys
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import interrupt, Command
OUTBOX, AUDIT = "outbox.jsonl", "audit.jsonl"
THRESHOLD = 200_000
def log(path, rec):
    with open(path, "a") as f: f.write(json.dumps(rec) + "\n")
def send_notification(claim_id, text, idem_key=None):
    """The side effect (e.g. an SMS to the customer). With an idempotency key, a repeat is a no-op."""
    if idem_key and os.path.exists(OUTBOX) and any(json.loads(l).get("key") == idem_key for l in open(OUTBOX)):
        return "duplicate-suppressed"
    log(OUTBOX, {"claim": claim_id, "text": text, "key": idem_key}); return "sent"
class S(TypedDict, total=False):
    claim_id: str; amount: int; route: str; decision: dict; notified: str
def build(naive_side_effect_before_interrupt=False, use_idem_key=True):
    def triage(s):
        route = "needs_approval" if s["amount"] > THRESHOLD else "auto"
        log(AUDIT, {"claim": s["claim_id"], "step": "triage", "route": route}); return {"route": route}
    def approval(s):
        if naive_side_effect_before_interrupt:      # ANTI-PATTERN: a side effect before interrupt() re-runs on resume
            send_notification(s["claim_id"], "Your claim is with an adjuster.",
                              idem_key=f"{s['claim_id']}:with-adjuster" if use_idem_key else None)
        decision = interrupt({"claim_id": s["claim_id"], "amount": s["amount"], "question": "Approve this claim?"})
        log(AUDIT, {"claim": s["claim_id"], "step": "approval", "decision": decision}); return {"decision": decision}
    def notify(s):
        approved = s.get("decision", {}).get("approved", True)
        r = send_notification(s["claim_id"], "approved" if approved else "referred", idem_key=f"{s['claim_id']}:outcome")
        return {"notified": r}
    def record(s):
        if os.environ.get("CRASH_IN_RECORD") == "1":
            os._exit(1)                                  # simulate a hard crash AFTER the notification was sent
        log(AUDIT, {"claim": s["claim_id"], "step": "record", "final": s.get("decision", {"approved": True})}); return {}
    g = StateGraph(S)
    for n, f in [("triage", triage), ("approval", approval), ("notify", notify), ("record", record)]: g.add_node(n, f)
    g.add_edge(START, "triage")
    g.add_conditional_edges("triage", lambda s: s["route"], {"needs_approval": "approval", "auto": "notify"})
    g.add_edge("approval", "notify"); g.add_edge("notify", "record"); g.add_edge("record", END)
    return g
def app(**kw):
    return build(**kw).compile(checkpointer=SqliteSaver(sqlite3.connect("checkpoints.db", check_same_thread=False)))
if __name__ == "__main__":
    cmd, thread = sys.argv[1], sys.argv[2]
    kw = {"naive_side_effect_before_interrupt": os.environ.get("NAIVE") == "1", "use_idem_key": os.environ.get("IDEM", "1") == "1"}
    a, cfg = app(**kw), {"configurable": {"thread_id": thread}}
    if cmd == "start":
        out = a.invoke({"claim_id": thread, "amount": int(sys.argv[3])}, cfg, durability=os.environ.get("DUR", "async"))
        print("start ->", "PAUSED for approval" if "__interrupt__" in out else "completed", "| next:", a.get_state(cfg).next)
    elif cmd == "approve":
        out = a.invoke(Command(resume={"approved": True, "by": "sunil"}), cfg); print("resume ->", out.get("notified"), "| next:", a.get_state(cfg).next)
    elif cmd == "continue":
        out = a.invoke(None, cfg, durability=os.environ.get("DUR", "async")); print("continue ->", "| next:", a.get_state(cfg).next)
