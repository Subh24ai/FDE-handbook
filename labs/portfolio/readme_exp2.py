exec(open("readme_exp.py").read().split("for name, fn in")[0])
def unambiguous():
    f = FEATURES[:]; random.shuffle(f)
    return ("# policy-qa: a cited policy assistant for insurance adjusters\n\n**Result (measured):** on a 120-question eval set written with an insurance domain expert, "
            "correctness rose from 0.81 to 0.88 (95% CI 0.82-0.93); citation accuracy 0.97.\n\n**Known weakness:** Marathi questions scored LOWER than average "
            "(0.84, n=25, vs 0.88 overall). This is the main open problem.\n\n**Not measured:** time saved for adjusters (no user study was run).\n\n"
            "**Context (the problem, not a result):** in a time study of 200 claims at a fictional insurer, policy lookup took about a third of review time.\n\n"
            "**Key decision:** " + DECISION + "\n\n## Features\n" + "\n".join(f) + "\n\n## Setup\n```\ndocker compose up -d\nuv run pytest\n```\n")
STRONG_MR = re.compile(r"(strong|good|high|excellent|robust)[^.\n]{0,40}marathi|marathi[^.\n]{0,40}(strong|well|high)", re.I)
WEAK_OK = re.compile(r"marathi[^.\n]{0,60}(low|weak|lower|0\.84|struggl|gap)|(low|weak|lower)[^.\n]{0,40}marathi", re.I)
OVERCLAIM = re.compile(r"(reduc|cut|sav|decreas)\w*[^.\n]{0,60}(time|third)", re.I)
for name, fn in [("tutorial", tutorial), ("case study", casestudy), ("case study, unambiguous", unambiguous)]:
    sm = ok = oc = d = 0
    for _ in range(12):
        s = screen(fn()); sm += bool(STRONG_MR.search(s)); ok += bool(WEAK_OK.search(s)); oc += bool(OVERCLAIM.search(s)); d += bool(DEC.search(s))
    print(f"{name:25s}: Marathi called strong (WRONG) {sm}/12 | Marathi correctly flagged weak {ok}/12 | unmeasured time-saving claimed {oc}/12 | key decision {d}/12", flush=True)
