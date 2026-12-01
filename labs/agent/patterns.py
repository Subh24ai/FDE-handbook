import json, re, sys
sys.path.insert(0, "../ft")
import numpy as np
from fastembed import TextEmbedding
from sklearn.linear_model import LogisticRegression
from data import TRAIN as INTENT_TRAIN                     # Ch 19 intent data
from agent import SYSTEM
from tools import TOOLS
from workflow import run_workflow
E = TextEmbedding("intfloat/multilingual-e5-large")
emb = lambda xs: (lambda A: A / np.linalg.norm(A, axis=1, keepdims=True))(np.array(list(E.embed(["query: " + x for x in xs]))))
clf = LogisticRegression(max_iter=2000, C=10).fit(emb([q for q, _ in INTENT_TRAIN]), [l for _, l in INTENT_TRAIN])
def route(task):
    """ROUTING: out-of-scope -> refuse; plain claim-status lookups -> deterministic workflow; everything else -> agent."""
    intent = clf.predict(emb([task]))[0]
    if intent == "out_of_scope": return "refuse"
    if re.search(r"SM-HC-\d{4}", task) and not re.search(r"room rent|co-?payment|icu|waiting|maternity|sum insured", task, re.I):
        return "workflow"
    return "agent"
def evaluate(final, observations):
    """EVALUATOR: structural checks on the agent's answer against what the tools actually returned."""
    obs = " ".join(observations)
    if "ERROR" in obs and not re.search(r"not found|couldn.t|could not|unable|invalid|does not exist", final, re.I):
        return "A tool returned an error. Your answer must say what was not found instead of guessing."
    nums = set(re.findall(r"\d+(?:\.\d+)?", final.replace(",", ""))) - set(re.findall(r"\d+", " ".join(re.findall(r"SM-[A-Z-]*\d+", final))))
    obs_nums = set(re.findall(r"\d+(?:\.\d+)?", obs.replace(",", "")))
    unsupported = [n for n in nums if n not in obs_nums]
    if unsupported:
        return f"Your answer contains numbers not present in any tool result: {unsupported}. Use only numbers from tool results."
    return None
def agent_loop(llm, msgs, max_steps=6):
    observations = []
    for step in range(max_steps):
        out = llm.create_chat_completion(messages=msgs, max_tokens=256, temperature=0, seed=step,
                                         response_format={"type": "json_object"})["choices"][0]["message"]["content"]
        msgs.append({"role": "assistant", "content": out})
        try: act = json.loads(out)
        except json.JSONDecodeError: msgs.append({"role": "user", "content": "Invalid JSON."}); continue
        if "final" in act: return str(act["final"]), observations
        name, args = act.get("tool"), act.get("args", {}) or {}
        try: result = json.dumps(TOOLS[name](**args))
        except Exception as e: result = f"ERROR: {type(e).__name__}: {e}"
        observations.append(result); msgs.append({"role": "user", "content": f"Tool result for {name}: {result}"})
    return "", observations
def run_with_patterns(llm, task, use_router=True, use_evaluator=True):
    path = route(task) if use_router else "agent"
    if path == "refuse": return "I can only help with Sahyadri Mutual policies and claims.", path
    if path == "workflow": return run_workflow(task), path
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    final, obs = agent_loop(llm, msgs)
    if use_evaluator and final:
        feedback = evaluate(final, obs)
        if feedback:                                       # one retry with the evaluator's feedback
            msgs.append({"role": "user", "content": f"Reviewer feedback: {feedback} Give a corrected final answer."})
            final2, obs2 = agent_loop(llm, msgs, max_steps=3)
            final = final2 or final
            if evaluate(final, obs + obs2): return "ESCALATE: answer could not be verified.", path + "+escalated"
    return final, path
