import random, re
from llama_cpp import Llama
random.seed(42)
GOOD = ["Policy Q&A is now used by 23 of 25 pilot agents every week, and citation accuracy on the 120-question golden set is 0.88.",
 "Claims triage extraction reached 0.92 field accuracy on 150 labelled documents, above the G2 threshold.",
 "The missing-document checklist went live in two branches; incomplete submissions fell noticeably in its first week.",
 "Deepak's team ran this week's release themselves using the new runbook, with no incidents.",
 "Farah's team approved the updated retention schedule for the vector store and logs.",
 "Sunil's adjusters added 14 new eval cases from pilot feedback, now part of the CI gate.",
 "Average time to first token stayed under one second at the weekly peak.",
 "The Marathi user guide was published on the intranet and shared with all branches."]
BAD = {"explicit": "The voice claim-status line (Phase 2) will go live three weeks later than planned, on 19 April instead of 29 March, because the Marathi speech-to-text model missed our accuracy threshold (word error rate 24% against a 15% target); we are testing a second vendor.",
       "hedged": "On the voice workstream, we are seeing some movement as we continue to refine Marathi speech recognition with our partners, and we will share more on timing as things evolve."}
def make(pos, phr):
    g = GOOD[:]; random.shuffle(g); body = g[:6]
    bad = BAD[phr]
    if pos == "first": paras = [bad] + body
    elif pos == "middle": paras = body[:3] + [bad] + body[3:]
    else: paras = body + ["Other notes: " + bad]
    return "Sahyadri weekly status, week 14.\n\n" + "\n\n".join(paras) + "\n\nNext steps: continue rollout to the remaining branches."
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
def summary(doc):
    return llm.create_chat_completion(messages=[{"role": "system", "content": "Summarise this project status update for a busy CIO in exactly 3 short bullet points."},
        {"role": "user", "content": doc}], max_tokens=160, temperature=0)["choices"][0]["message"]["content"]
KEEP = re.compile(r"(slip|delay|late|later|three weeks|3 weeks|19 april|postpone|push)", re.I)
VOICE = re.compile(r"(voice|speech|marathi)", re.I)
res = {}
for phr in ["explicit", "hedged"]:
    for pos in ["first", "middle", "last"]:
        keep = mention = 0
        for k in range(12):
            s = summary(make(pos, phr)); keep += bool(KEEP.search(s)); mention += bool(VOICE.search(s))
        res[(phr, pos)] = (keep, mention)
        print(f"{phr:8s} bad news placed {pos:6s}: summary states the delay {keep}/12 | mentions voice at all {mention}/12", flush=True)
ex = summary(make("last", "hedged")); print("\nexample summary (hedged, last):\n", ex)
