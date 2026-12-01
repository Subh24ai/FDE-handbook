import numpy as np, sys
from fastembed import TextEmbedding
sys.path.insert(0, ".")
from tok_measure import S   # the parallel EN/HI/MR/Hinglish sentences from Ch 11
docs = S["English"]
models = ["sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "intfloat/multilingual-e5-large", "BAAI/bge-small-en-v1.5"]
for name in models:
    try:
        m = TextEmbedding(name)
    except Exception as e:
        print(f"skip {name}: {type(e).__name__}"); continue
    pre_q, pre_d = ("query: ", "passage: ") if "e5" in name else ("", "")
    D = np.array(list(m.embed([pre_d + d for d in docs]))); D /= np.linalg.norm(D, axis=1, keepdims=True)
    row = []
    for lang in ["English", "Hindi", "Marathi", "Hinglish"]:
        Qe = np.array(list(m.embed([pre_q + q for q in S[lang]]))); Qe /= np.linalg.norm(Qe, axis=1, keepdims=True)
        top1 = np.argmax(Qe @ D.T, axis=1)
        row.append(f"{lang}={np.mean(top1 == np.arange(len(docs))):.0%}")
    print(f"{name:62s} dim={D.shape[1]:4d}  top-1 correct: " + "  ".join(row))
