import hashlib, tiktoken
enc = tiktoken.get_encoding("o200k_base")          # stand-in tokenizer; use the deployed model's counter in production
ntok = lambda s: len(enc.encode(s))

SYSTEM_V6 = """<role>You help Sahyadri Mutual agents answer policy questions.</role>
<rules>
- Answer only from the <documents>. If the answer is not there, say "Not found in policy documents" and suggest escalation.
- Never promise a claim outcome or give medical advice: agents relay your answer to customers.
- Cite clause IDs like [PW-v3 4.2].
- Answer first in one or two sentences, in the language of the question; then the cited clause.
</rules>"""

def assemble(system, docs, history, question, budget):
    """Fixed parts first (cache-friendly), then as many docs as fit, then the newest history that fits."""
    used = ntok(system) + ntok(question)
    kept_docs = []
    for d in docs:                                   # docs arrive ranked by relevance
        if used + ntok(d) > budget * 0.7: break
        kept_docs.append(d); used += ntok(d)
    kept_hist = []
    for turn in reversed(history):                   # newest first
        if used + ntok(turn) > budget: break
        kept_hist.insert(0, turn); used += ntok(turn)
    prompt = (system + "\n<documents>\n" + "\n".join(kept_docs) + "\n</documents>\n"
              + "\n".join(kept_hist) + f"\n<question>{question}</question>")
    return prompt, {"tokens": used, "docs_kept": len(kept_docs), "history_kept": len(kept_hist)}

docs = [f"[PW-v3 4.{i}] Room rent is covered up to 1% of sum insured per day for rider R{i}. " * 8 for i in range(1, 9)]
history = [f"Agent: earlier question {i}? Assistant: earlier answer {i}." for i in range(1, 30)]
p, stats = assemble(SYSTEM_V6, docs, history, "Room rent limit for rider R2?", budget=1500)
print("budget 1500 ->", stats, "| prompt tokens:", ntok(p))

# Prefix stability: the cacheable prefix must be byte-identical across requests
def prefix_hash(system): return hashlib.sha256(system.encode()).hexdigest()[:12]
import datetime
bad = lambda: SYSTEM_V6 + f"\nToday is {datetime.datetime.now().isoformat()}"
print("stable prefix, two requests:", prefix_hash(SYSTEM_V6) == prefix_hash(SYSTEM_V6))
print("timestamp in system prompt, two requests:", prefix_hash(bad()) == prefix_hash(bad()))
print("system prompt tokens:", ntok(SYSTEM_V6))
