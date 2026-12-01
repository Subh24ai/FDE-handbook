import time, numpy as np
from fastembed import TextEmbedding
from sklearn.linear_model import LogisticRegression
from data import LABELS, TRAIN, TEST
labels = list(LABELS)
E = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
emb = lambda xs, p: (lambda A: A / np.linalg.norm(A, axis=1, keepdims=True))(np.array(list(E.embed([p + x for x in xs]))))
Xtr, ytr = emb([q for q, _ in TRAIN], ""), np.array([labels.index(l) for _, l in TRAIN])
Xte, yte = emb([q for q, _ in TEST], ""), np.array([labels.index(l) for _, l in TEST])
def report(name, pred, secs):
    acc = (pred == yte).mean()
    per = {l: f"{(pred[yte==i]==i).mean():.0%}" for i, l in enumerate(labels)}
    print(f"{name:46s} acc={acc:.2f}  {secs/len(yte)*1000:.1f} ms/query  {per}")
# A) zero-shot: compare to label descriptions (no training data used)
L = emb(list(LABELS.values()), "")
t = time.time(); report("A zero-shot (label descriptions)", np.argmax(Xte @ L.T, 1), time.time() - t)
# B) few-shot nearest neighbour (k=1) over the 40 training examples
t = time.time(); report("B nearest labelled example (kNN, k=1)", ytr[np.argmax(Xte @ Xtr.T, 1)], time.time() - t)
# C) small trained head: logistic regression on frozen embeddings
clf = LogisticRegression(max_iter=2000, C=10).fit(Xtr, ytr)
t = time.time(); report("C logistic regression on frozen embeddings", clf.predict(Xte), time.time() - t)
