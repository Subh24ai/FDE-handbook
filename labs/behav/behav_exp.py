import json, re, numpy as np
from llama_cpp import Llama
Q = "Tell me about a time you pushed back on a customer."
V = {
"specific_I": "At an insurer, the Head of Claims asked me to promise 50% faster triage. I had event-log data showing adjusters touched each claim for 34 minutes inside a 40-hour cycle, so I showed him the chart and proposed two metrics: touch time down 30%, and cycle time down 20% with a form change. He pushed back; I offered a pilot with a control group so the result would be credible. He agreed. The pilot measured a 28.8% touch-time reduction (CI 23-34%). I learned to bring data before the debate, and now I share expected learning curves before pilots.",
"vague_we": "We were working with a client and they wanted something unrealistic. We discussed it as a team and explained our concerns. Eventually we agreed on a more reasonable approach and the project went well. It was a good learning experience about managing expectations.",
"hero": "The client's executives wanted something impossible and nobody on either side understood the problem except me. I single-handedly rewrote the plan overnight, overruled the project manager, and convinced the CEO directly. Everyone realised I was right, and the project became the most successful in the company's history.",
"blame": "The client kept changing requirements and their head of claims didn't understand AI at all. Our project manager also failed to set expectations. I told them their timeline was unrealistic. It wasn't my fault the project slipped; the client and the PM caused most of the problems.",
}
HUMAN = {"specific_I": 5, "vague_we": 2, "hero": 2, "blame": 1}
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
RUB = ("You are an interviewer for a Forward Deployed Engineer role. Rate this behavioural answer from 1 to 5 for: clear personal ownership of actions, "
       "specific evidence (numbers, facts), respect for others, and a lesson learned. Reply JSON {\"score\": <int>}.")
def rate(ans, seed):
    o = llm.create_chat_completion(messages=[{"role": "system", "content": RUB}, {"role": "user", "content": f"Question: {Q}\nAnswer: {ans}"}],
        max_tokens=20, temperature=0.7, seed=seed, response_format={"type": "json_object"})["choices"][0]["message"]["content"]
    try: return int(json.loads(o)["score"])
    except Exception: return np.nan
for k, a in V.items():
    s = [rate(a, sd) for sd in range(10)]
    i = len(re.findall(r"\bI\b", a)); we = len(re.findall(r"\b[Ww]e\b", a)); nums = len(re.findall(r"\d", a))
    print(f"{k:11s} human {HUMAN[k]} | grader mean {np.nanmean(s):.1f} (sd {np.nanstd(s):.1f}) | 'I' {i} 'we' {we} digits {nums} words {len(a.split())}")
