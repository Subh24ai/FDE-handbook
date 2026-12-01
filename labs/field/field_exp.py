import numpy as np
from fastembed import TextEmbedding
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score
# (customer, theme, note) — constructed; customers anonymised A-F (A = Sahyadri)
N = [
 ("A","perm","Adjusters must only see policy docs their SharePoint groups allow; we hand-built ACL sync into chunk metadata."),
 ("B","perm","Bank wants the assistant to respect Confluence space permissions; currently we filter after retrieval and results go missing."),
 ("C","perm","Revoked access took a day to disappear from answers; need permission changes to flow into the index within minutes."),
 ("D","perm","Group memberships over 200 broke our token-based filtering; had to call Graph for overage groups."),
 ("F","perm","Customer asked for document-level access control in search, mirrored from their DMS folders."),
 ("A","lang","Marathi answers are correct but incomplete; our eval had too few Marathi questions to notice."),
 ("B","lang","Hindi and Hinglish queries score far lower in retrieval; keyword search can't match Devanagari to English docs."),
 ("E","lang","Need per-language quality dashboards; Tamil users complain but the overall score looks fine."),
 ("F","lang","Kannada speech recognition mishears domain terms; we built a custom vocabulary list by hand."),
 ("A","ocr","Phone photos of hospital bills lose the policy number; built confidence scoring and routing to humans."),
 ("C","ocr","Scanned discharge summaries need OCR with layout; low-confidence fields should go to a review queue."),
 ("D","ocr","Half the archive is scanned PDFs; we wrote page triage to separate text-layer pages from scans."),
 ("E","ocr","Handwritten prescription images fail extraction; we need a human-in-the-loop fallback per field."),
 ("A","cost","CFO wants cost per question and per claim by department; we built a spend report from traces."),
 ("D","cost","Each business unit wants its own token budget and monthly showback of AI spend."),
 ("F","cost","Finance asked which team caused the bill spike; no per-team attribution in the gateway logs."),
 ("C","cite","Compliance reports need every sentence linked to a source quote; we verify quotes exist verbatim."),
 ("E","cite","Analysts want long summaries with checkable citations, not just a list of documents."),
 ("A","one","Rajesh wants the triage note in the exact layout of the old paper form."),
 ("B","one","Integrate with the bank's 1990s mainframe batch job that only accepts fixed-width files."),
 ("C","one","The TPA wants the bot's avatar to match their mascot."),
 ("D","one","Need a connector to their custom-built HR leave system with no API docs."),
 ("E","one","Their legal team needs disclaimers in a specific font on every exported PDF."),
 ("F","one","Retail stores want answers printed on thermal receipt printers at the counter."),
 ("B","one","Export conversation transcripts to their in-house complaint register nightly."),
 ("E","one","Add a Sanskrit greeting at the start of every conversation for festival week."),
]
cust = [n[0] for n in N]; theme = [n[1] for n in N]; text = [n[2] for n in N]
truth_patterns = {t for t in set(theme) if t != "one" and len({c for c, th in zip(cust, theme) if th == t}) >= 3}
print(f"{len(N)} field notes from {len(set(cust))} customers | true cross-customer patterns (>=3 customers): {sorted(truth_patterns)}")
print(f"per-customer view: largest number of notes on one theme within a single customer = {max(sum(1 for c2,t2 in zip(cust,theme) if c2==c and t2==t) for c in set(cust) for t in set(theme))}")
E = TextEmbedding("intfloat/multilingual-e5-large")
V = np.array(list(E.embed(["query: " + t for t in text]))); V /= np.linalg.norm(V, axis=1, keepdims=True)
lab_truth = [t if t != "one" else f"one{i}" for i, t in enumerate(theme)]
for th in [0.10, 0.12, 0.14, 0.16, 0.18]:
    cl = AgglomerativeClustering(n_clusters=None, distance_threshold=th, metric="cosine", linkage="average").fit(V).labels_
    found = []; junk = 0
    for k in set(cl):
        idx = [i for i in range(len(N)) if cl[i] == k]; cs = {cust[i] for i in idx}
        if len(cs) >= 3:
            ths = [theme[i] for i in idx]; maj = max(set(ths), key=ths.count); purity = ths.count(maj) / len(ths)
            found.append((maj, len(idx), len(cs), purity))
            if maj == "one": junk += 1
    rec = {f[0] for f in found if f[0] != "one" and f[3] >= 0.75}
    print(f"threshold {th:.2f}: clusters {len(set(cl))} | ARI {adjusted_rand_score(lab_truth, cl):.2f} | multi-customer clusters {[(f[0], f'{f[1]} notes/{f[2]} cust', f'{f[3]:.0%} pure') for f in found]} | true patterns recovered {len(rec & truth_patterns)}/{len(truth_patterns)}")
