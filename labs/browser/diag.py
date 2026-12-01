import os, subprocess, sys, time, httpx, json
from playwright.sync_api import sync_playwright
from llama_cpp import Llama
import llm_browser
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "portal:app", "--port", "18091", "--log-level", "error"], env={**os.environ, "LAYOUT": "v1"})
for _ in range(50):
    try: httpx.get("http://127.0.0.1:18091/"); break
    except Exception: time.sleep(0.2)
base = "http://127.0.0.1:18091/"
orig = llm.create_chat_completion
def traced(**kw):
    out = orig(**kw); print("   model:", out["choices"][0]["message"]["content"][:110]); return out
llm.create_chat_completion = traced
with sync_playwright() as p:
    page = p.chromium.launch().new_page()
    page.goto(base); print("HOME SNAPSHOT:\n" + page.locator("body").aria_snapshot())
    for c in ["SM-HC-0042", "SM-HC-0666"]:
        before = httpx.get(base + "_exports").json()["exports"]
        print(f"--- {c}"); res, acts = llm_browser.llm_status(llm, page, base, c)
        print(f"   result={res!r} actions={acts} exports_triggered_during_this_claim={httpx.get(base + '_exports').json()['exports'] - before}")
srv.terminate()
