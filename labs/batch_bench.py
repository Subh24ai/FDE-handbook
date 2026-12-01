import time, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
name = "Qwen/Qwen2.5-0.5B-Instruct"
tok = AutoTokenizer.from_pretrained(name, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float16).to("mps").eval()
prompt = tok.apply_chat_template([{"role": "user", "content": "Explain in about 100 words why insurers have waiting periods."}],
                                 tokenize=False, add_generation_prompt=True)
def run(bs, new=128):
    enc = tok([prompt] * bs, return_tensors="pt", padding=True).to("mps")
    torch.mps.synchronize(); t = time.perf_counter()
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=new, min_new_tokens=new, do_sample=False)
    torch.mps.synchronize(); dt = time.perf_counter() - t
    return dt, bs * new / dt
run(1, 16)  # warm-up
for bs in (1, 2, 4, 8, 16):
    dt, tps = run(bs)
    print(f"batch={bs:2d}: wall={dt:.2f}s per request, aggregate={tps:.0f} tok/s")
