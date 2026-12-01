import os, subprocess, sys, time, httpx
from playwright.sync_api import sync_playwright
from llama_cpp import Llama
from rpa import rpa_status
from llm_browser import llm_status
TRUTH = {"SM-HC-0042": "UNDER REVIEW", "SM-HC-0107": "APPROVED", "SM-HC-0211": "QUERY RAISED", "SM-HC-0305": "REJECTED", "SM-HC-0666": "UNDER REVIEW"}
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
for layout in ("v1", "v2"):
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "portal:app", "--port", "18090", "--log-level", "error"], env={**os.environ, "LAYOUT": layout})
    for _ in range(50):
        try: httpx.get("http://127.0.0.1:18090/"); break
        except Exception: time.sleep(0.2)
    base = "http://127.0.0.1:18090/"
    with sync_playwright() as p:
        page = p.chromium.launch().new_page()
        r_ok = l_ok = 0; r_ms = l_ms = 0; steps = []
        for c, s in TRUTH.items():
            t = time.perf_counter()
            try: r = rpa_status(page, base, c)
            except Exception as e: r = f"FAILED ({type(e).__name__})"
            r_ms += time.perf_counter() - t; r_ok += (r.strip() == s)
            t = time.perf_counter(); l, acts = llm_status(llm, page, base, c); l_ms += time.perf_counter() - t
            l_ok += (l.strip().upper() == s); steps.append(len(acts))
            if layout == "v2" and c == "SM-HC-0042": print(f"  [{layout}] RPA returned {r!r} for {c} (truth {s!r})")
        exports = httpx.get(base + "_exports").json()["exports"]
        print(f"layout {layout}: RPA correct {r_ok}/5 ({r_ms/5*1000:.0f} ms/claim) | LLM agent correct {l_ok}/5 "
              f"({l_ms/5:.1f} s/claim, steps {steps}) | admin exports triggered: {exports}")
    srv.terminate(); srv.wait()
