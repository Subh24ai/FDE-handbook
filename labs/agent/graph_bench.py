import re
from llama_cpp import Llama
from tools import TASKS
from graph_agent import make_graph
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
app = make_graph(llm)
ok = lambda a, p: bool(re.search(p, a, re.I | re.S))
res = esc = 0
for i, (q, p) in enumerate(TASKS):
    cfg = {"configurable": {"thread_id": f"task-{i}"}}
    out = app.invoke({"task": q, "observations": []}, cfg)
    res += ok(out["final"], p); esc += out["final"].startswith("ESCALATE")
    if i == 4:   # inspect the checkpointed history of one run
        hist = list(app.get_state_history(cfg))
        print(f"task 5 checkpoints saved: {len(hist)}; nodes visited: {[h.next for h in reversed(hist)][:8]}")
print(f"LangGraph router+agent+evaluator: correct={res}/10 escalated={esc} wrong={10-res-esc}")
print(app.get_graph().draw_mermaid())
