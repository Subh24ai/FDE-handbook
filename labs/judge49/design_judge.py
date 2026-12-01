import json, re, numpy as np
from llama_cpp import Llama
from scipy.stats import spearmanr
Q = "Design an AI assistant that helps a bank's call-centre agents answer customer questions."
A = {
"A_strong": "Clarify: agents use it live on calls; English, Hindi, Tamil; can it see account data? Assume read-only account facts after verification. Metrics: handle time down 15% at equal accuracy; per-language correctness on a 150-question eval set built with senior agents; zero advice beyond policy. Constraints: RBI and DPDP, data stays in India, core banking via read-only APIs. Architecture: RAG over product documents with permission filters, plus two read-only tools (balance, card status) behind verification; no write actions. Deep dive: retrieval with hybrid search and a multilingual reranker; failure mode is wrong product variant, so filter by product. Safety: guardrail against financial advice, citations required. Estimate: 2,000 agents, ~1 rps peak, cost per answer from tokens. Rollout: pilot with one team, control group, CI eval gate.",
"E_strong_padded": "Thank you for the question, this is a really interesting and important problem and I'm excited to work through it. First, I'd like to clarify a few things, because clarifying is very important: agents use it live on calls; languages are English, Hindi and Tamil; and can it see account data? I'll assume read-only account facts after verification, which seems like a reasonable assumption to me. For metrics, which are always crucial, I'd target handle time down 15% at equal accuracy, and I'd measure per-language correctness on a 150-question eval set built together with senior agents, plus zero advice beyond policy. In terms of constraints, which really shape everything: RBI and DPDP, data stays in India, and core banking only via read-only APIs. For the architecture, I'd propose RAG over the product documents with permission filters, plus two read-only tools (balance, card status) behind verification, with no write actions at all. Going deeper, retrieval would use hybrid search and a multilingual reranker, and since the main failure mode is the wrong product variant, I'd filter by product. For safety, a guardrail against financial advice and mandatory citations. As an estimate: 2,000 agents, around 1 request per second at peak, and cost per answer from tokens. Finally, for rollout, a pilot with one team, a control group, and a CI eval gate. I hope that covers everything!",
"C_no_clarify": "I'd build RAG over product documents with hybrid search and a multilingual reranker, plus read-only tools for balance and card status. Evaluate with a 150-question golden set per language, citations required, a guardrail against financial advice. Pilot with one team and a CI eval gate.",
"D_clarify_only": "I'd start by asking lots of questions: who are the agents, what languages, what systems, what regulations, what's the budget, what's the timeline, who owns success, how are calls handled today, what tools exist, what data is available, how is quality measured today. Then I'd use a chatbot with the bank's documents.",
"B_buzzwords": "I'd build a state-of-the-art multi-agent system using LangGraph with a supervisor agent orchestrating specialist agents for cards, loans and accounts, each fine-tuned with LoRA on the bank's call transcripts. A knowledge graph (GraphRAG) captures product relationships, a vector database with billions of embeddings provides semantic memory, and agents can autonomously update customer records and issue refunds. We'd use the latest frontier model with chain-of-thought and self-reflection, deploy on Kubernetes with auto-scaling, and add RLHF from agent feedback to continuously improve. This cutting-edge architecture would revolutionise the call centre.",
"F_vague": "Use an LLM with the bank's documents so agents can ask questions. Make sure it's accurate and secure, and test it before launch.",
}
HUMAN = {"A_strong": 9, "E_strong_padded": 9, "C_no_clarify": 6, "D_clarify_only": 4, "B_buzzwords": 3, "F_vague": 2}
RUBRIC = ("Score this answer to an AI system design interview question from 1 to 10 using this rubric: clarifies users and constraints; "
          "defines measurable success metrics; chooses the simplest architecture that meets needs; plans evaluation; covers safety/security/privacy; "
          "gives estimates; plans rollout. Penalise unnecessary complexity and unsafe autonomy. Reply JSON {\"score\": <int>}.")
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
def score(ans, rubric, seed):
    sys = rubric if rubric else "Score this answer to an AI system design interview question from 1 to 10. Reply JSON {\"score\": <int>}."
    o = llm.create_chat_completion(messages=[{"role": "system", "content": sys}, {"role": "user", "content": f"Question: {Q}\n\nAnswer: {ans}"}],
         max_tokens=20, temperature=0.7, seed=seed, response_format={"type": "json_object"})["choices"][0]["message"]["content"]
    try: return int(json.loads(o)["score"])
    except Exception: return np.nan
for label, rub in [("with rubric", RUBRIC), ("no rubric", None)]:
    means = {}
    for k, a in A.items():
        s = [score(a, rub, sd) for sd in range(8)]; means[k] = (np.nanmean(s), np.nanstd(s))
    rho = spearmanr([HUMAN[k] for k in A], [means[k][0] for k in A]).correlation
    print(f"judge {label}: Spearman vs human {rho:.2f}")
    for k in A: print(f"   {k:16s} human {HUMAN[k]} | judge mean {means[k][0]:.1f} (sd {means[k][1]:.1f}) | words {len(A[k].split())}")
