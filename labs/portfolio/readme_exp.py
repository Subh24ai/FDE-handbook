import random, re
from llama_cpp import Llama
random.seed(47)
FEATURES = ["- Hybrid search (BM25 + embeddings) with reciprocal rank fusion", "- Multilingual reranker", "- FastAPI service with streaming",
 "- pgvector store with HNSW", "- Docker Compose setup", "- Structured logging with OpenTelemetry", "- Prompt templates versioned in Git",
 "- Pytest suite with 41 tests", "- GitHub Actions CI", "- Citation rendering in the UI", "- Configurable chunking strategies", "- Admin page for re-indexing"]
RESULT = ("On a 120-question eval set written with an insurance domain expert (12 must-refuse questions), correctness rose from 0.81 to 0.88 "
          "(95% CI 0.82-0.93) and citation accuracy reached 0.97; Marathi questions scored 0.84 (n=25), the weakest segment.")
DECISION = "Chose pre-filtered permission-aware retrieval after post-filtering returned zero results for 91% of small-group queries."
def tutorial():
    f = FEATURES[:]; random.shuffle(f)
    return ("# policy-qa\n\nA RAG assistant for insurance policy documents.\n\n## Features\n" + "\n".join(f) +
            "\n\n## Setup\n```\ndocker compose up -d\nuv run pytest\n```\n\n## Architecture\nRetrieval, rerank, generate with citations.\n\n"
            "## Notes\n" + DECISION + " " + RESULT + "\n")
def casestudy():
    f = FEATURES[:]; random.shuffle(f)
    return ("# policy-qa: a cited policy assistant for insurance adjusters\n\n**Result:** " + RESULT + "\n\n**Problem:** adjusters spent about a third of "
            "review time looking up policy clauses (time study of 200 claims, fictional company).\n\n**Key decision:** " + DECISION +
            "\n\n## Features\n" + "\n".join(f) + "\n\n## Setup\n```\ndocker compose up -d\nuv run pytest\n```\n")
llm = Llama(model_path="../models/qwen2.5-3b-instruct-q4_k_m.gguf", n_gpu_layers=-1, n_ctx=4096, verbose=False, seed=0)
def screen(doc):
    return llm.create_chat_completion(messages=[{"role": "system", "content": "You screen candidates for a Forward Deployed Engineer role. In 3 short bullet points, summarise what this candidate built and what it achieved."},
        {"role": "user", "content": doc}], max_tokens=180, temperature=0)["choices"][0]["message"]["content"]
RES = re.compile(r"(0\.88|0\.97|0\.84|0\.81|correctness|citation accuracy|accuracy)", re.I)
EXPERT = re.compile(r"(domain expert|eval(uation)? set|120)", re.I)
WEAK = re.compile(r"(marathi|weakest)", re.I)
DEC = re.compile(r"(pre-filter|permission)", re.I)
for name, fn in [("tutorial-style (results under 'Notes' at the end)", tutorial), ("case-study style (result first)", casestudy)]:
    r = e = w = d = 0
    for _ in range(12):
        s = screen(fn()); r += bool(RES.search(s)); e += bool(EXPERT.search(s)); w += bool(WEAK.search(s)); d += bool(DEC.search(s))
    print(f"{name}: measured result {r}/12 | eval-with-expert {e}/12 | weakest segment {w}/12 | key decision {d}/12", flush=True)
print("\nexample (tutorial):\n", screen(tutorial()))
print("\nexample (case study):\n", screen(casestudy()))
