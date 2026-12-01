import json
exec(open("field_exp.py").read().split("cust = [")[0])
from llama_cpp import Llama
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=2048, verbose=False, seed=0)
TAX = {"perm": "permissions / access control in retrieval or search", "lang": "Indian-language or multilingual quality, evaluation or speech",
       "ocr": "scanned documents, OCR, image extraction, low-confidence routing", "cost": "AI spend, budgets, cost attribution by team",
       "cite": "citations and verifying sources in long outputs", "one": "a one-off customer-specific request that doesn't fit the categories above"}
SYS = "Tag a field note from a customer deployment with exactly one category. Categories:\n" + "\n".join(f"- {k}: {v}" for k, v in TAX.items()) + '\nReply JSON {"tag": "<category key>"}.'
ok = 0; conf = []
for c, t, text in N:
    o = llm.create_chat_completion(messages=[{"role": "system", "content": SYS}, {"role": "user", "content": text}], max_tokens=20, temperature=0, response_format={"type": "json_object"})["choices"][0]["message"]["content"]
    try: p = json.loads(o).get("tag")
    except Exception: p = "?"
    ok += p == t
    if p != t: conf.append((t, p, text[:60]))
print(f"LLM tagging with a fixed taxonomy: {ok}/{len(N)} correct")
for x in conf: print("  ", x)
