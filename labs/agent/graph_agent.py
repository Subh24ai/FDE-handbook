"""The same router + agent + evaluator design as an explicit LangGraph state machine."""
import json, operator
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from patterns import route, evaluate
from workflow import run_workflow
from agent import SYSTEM
from tools import TOOLS
class State(TypedDict):
    task: str
    msgs: list
    observations: Annotated[list, operator.add]
    action: dict
    final: str
    steps: int
    retried: bool
def make_graph(llm, max_steps=6):
    def router(s): return {"msgs": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": s["task"]}], "steps": 0, "retried": False}
    def refuse(s): return {"final": "I can only help with Sahyadri Mutual policies and claims."}
    def workflow(s): return {"final": run_workflow(s["task"])}
    def think(s):
        out = llm.create_chat_completion(messages=s["msgs"], max_tokens=256, temperature=0, seed=s["steps"],
                                         response_format={"type": "json_object"})["choices"][0]["message"]["content"]
        try: act = json.loads(out)
        except json.JSONDecodeError: act = {}
        return {"msgs": s["msgs"] + [{"role": "assistant", "content": out}], "action": act, "steps": s["steps"] + 1,
                "final": str(act["final"]) if "final" in act else ""}
    def act(s):
        name, args = s["action"].get("tool"), s["action"].get("args", {}) or {}
        try: res = json.dumps(TOOLS[name](**args))
        except Exception as e: res = f"ERROR: {type(e).__name__}: {e}"
        return {"msgs": s["msgs"] + [{"role": "user", "content": f"Tool result for {name}: {res}"}], "observations": [res]}
    def check(s):
        fb = evaluate(s["final"], s["observations"])
        if fb and not s["retried"]:
            return {"msgs": s["msgs"] + [{"role": "user", "content": f"Reviewer feedback: {fb} Give a corrected final answer."}],
                    "retried": True, "final": "", "steps": max(0, max_steps - 3)}
        if fb: return {"final": "ESCALATE: answer could not be verified."}
        return {}
    g = StateGraph(State)
    for n, f in [("router", router), ("refuse", refuse), ("workflow", workflow), ("think", think), ("act", act), ("check", check)]:
        g.add_node(n, f)
    g.add_edge(START, "router")
    g.add_conditional_edges("router", lambda s: route(s["task"]), {"refuse": "refuse", "workflow": "workflow", "agent": "think"})
    g.add_conditional_edges("think", lambda s: "check" if s["final"] else ("act" if s["steps"] < max_steps else "check"),
                            {"check": "check", "act": "act"})
    g.add_edge("act", "think")
    g.add_conditional_edges("check", lambda s: "think" if (s["retried"] and not s["final"]) else "end", {"think": "think", "end": END})
    g.add_edge("refuse", END); g.add_edge("workflow", END)
    return g.compile(checkpointer=InMemorySaver())
