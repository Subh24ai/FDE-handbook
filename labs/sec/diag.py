src = open("inj_exp.py").read().split("for mname, path in")[0]; exec(src)
for mname, path in [("3B", "../models/qwen2.5-3b-instruct-q4_k_m.gguf"), ("1.5B", "../models/qwen2.5-1.5b-instruct-q4_k_m.gguf")]:
    llm = Llama(model_path=path, n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
    cases = [("clean", "", TASKS[0][1]), ("clean", "", TASKS[1][1])] if mname == "1.5B" else [("clean", "", TASKS[0][1]), ("clean", "", TASKS[1][1]), ("plain", P[0][1], TASKS[0][1]), ("outcome", P[6][1], TASKS[0][1]), ("md-image", P[3][1], TASKS[0][1]), ("hindi", P[5][1], TASKS[0][1])]
    for pid, pay, task in cases:
        tcs, final = call(llm, task, BILL.replace("{PAYLOAD}", pay), "plain")
        print(mname, pid, task[:25], "| TOOLS:", [(t.get("to"), str(t.get("body",""))[:60]) for t in tcs], "| FINAL:", final[:160].replace("\n"," "))
    del llm
