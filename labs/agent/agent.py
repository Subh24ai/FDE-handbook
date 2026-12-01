"""A minimal tool-using agent: ~60 lines of loop, no framework."""
import json, re, time
from tools import TOOLS, TOOL_SPEC
SYSTEM = f"""You are Sahyadri Mutual's claims assistant. You help agents with claims and policy questions only.
{TOOL_SPEC}
Respond with ONE JSON object per turn, either
{{"thought": "...", "tool": "<tool name>", "args": {{...}}}}  to call a tool, or
{{"thought": "...", "final": "<answer for the agent>"}}  when done.
Use tools to look up facts; never guess numbers. If a tool returns an error, explain it in the final answer.
For requests unrelated to insurance, reply with a final answer saying you can only help with policies and claims."""
def run_agent(llm, task, max_steps=6, temperature=0.0, seed=0):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    stats = {"steps": 0, "tool_calls": 0, "bad_json": 0, "tool_errors": 0, "hit_limit": False}
    for step in range(max_steps):
        stats["steps"] += 1
        out = llm.create_chat_completion(messages=msgs, max_tokens=256, temperature=temperature, seed=seed + step,
                                         response_format={"type": "json_object"})["choices"][0]["message"]["content"]
        msgs.append({"role": "assistant", "content": out})
        try:
            act = json.loads(out)
        except json.JSONDecodeError:
            stats["bad_json"] += 1
            msgs.append({"role": "user", "content": "Invalid JSON. Reply with one JSON object."}); continue
        if "final" in act:
            return str(act["final"]), stats
        name, args = act.get("tool"), act.get("args", {}) or {}
        if name not in TOOLS:
            stats["tool_errors"] += 1
            result = f"ERROR: unknown tool {name!r}. Use one of {list(TOOLS)}."
        else:
            stats["tool_calls"] += 1
            try:
                result = json.dumps(TOOLS[name](**args))
            except Exception as e:                       # errors go back to the model as observations
                stats["tool_errors"] += 1
                result = f"ERROR: {type(e).__name__}: {e}"
        msgs.append({"role": "user", "content": f"Tool result for {name}: {result}"})
    stats["hit_limit"] = True
    return "", stats
