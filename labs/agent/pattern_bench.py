import re
from llama_cpp import Llama
from tools import TASKS
from patterns import run_with_patterns
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
ok = lambda a, p: bool(re.search(p, a, re.I | re.S))
for label, r, e in [("agent only", False, False), ("+ router", True, False), ("+ evaluator", False, True), ("+ router + evaluator", True, True)]:
    res, paths, esc = [], [], 0
    for q, p in TASKS:
        a, path = run_with_patterns(llm, q, r, e); paths.append(path)
        good = ok(a, p) or (a.startswith("ESCALATE") and False); res.append(good); esc += a.startswith("ESCALATE")
    wrong = 10 - sum(res) - esc
    print(f"{label:24s} correct={sum(res)}/10  escalated={esc}  wrong={wrong}  paths={dict((x, paths.count(x)) for x in set(paths))}")
