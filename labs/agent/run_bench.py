import re, time, json, sys
from llama_cpp import Llama
from agent import run_agent
from workflow import run_workflow
from tools import TASKS
ok = lambda ans, pat: bool(re.search(pat, ans, re.I | re.S))
t = time.perf_counter(); wf = [ok(run_workflow(q), p) for q, p in TASKS]
print(f"workflow (no LLM): success {sum(wf)}/10  ({(time.perf_counter()-t)*1000:.1f} ms total)")
for f in ["qwen2.5-0.5b-instruct-q4_k_m.gguf", "qwen2.5-1.5b-instruct-q4_k_m.gguf", "qwen2.5-3b-instruct-q4_k_m.gguf"]:
    llm = Llama(model_path=f"../models/{f}", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
    res, agg, t0 = [], {"steps": 0, "tool_calls": 0, "bad_json": 0, "tool_errors": 0, "hit_limit": 0}, time.perf_counter()
    fails = []
    for i, (q, p) in enumerate(TASKS):
        ans, st = run_agent(llm, q)
        good = ok(ans, p); res.append(good)
        for k in agg: agg[k] += int(st[k])
        if not good: fails.append((i + 1, ans[:70]))
    print(f"{f:36s} success {sum(res)}/10  steps={agg['steps']} tool_calls={agg['tool_calls']} tool_errors={agg['tool_errors']} "
          f"bad_json={agg['bad_json']} hit_limit={agg['hit_limit']}  {time.perf_counter()-t0:.0f}s")
    for n, a in fails: print(f"    fail task {n}: {a!r}")
    if "3b" in f:     # reliability: 3 runs at temperature 0.7 -> pass^3
        runs = [[ok(run_agent(llm, q, temperature=0.7, seed=100 * r)[0], p) for q, p in TASKS] for r in range(3)]
        per_run = [sum(r) for r in runs]; pass3 = sum(all(r[i] for r in runs) for i in range(10))
        print(f"    3B at temperature 0.7, 3 runs: successes per run {per_run}; pass^3 (all 3 runs succeed) = {pass3}/10")
    del llm
