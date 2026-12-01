import re, sys, numpy as np
sys.argv=["x"]; src=open("obs_exp.py").read().split("rows = []")[0]
exec(src)
for q,g,c in base:
    _,a,ref,top1=answer(q,0); print(f"{c:10s} ref={ref!s:5s} ok={(not ref and fact_ok(a,g))!s:5s} top1={top1:.3f} gold_in_top3? | {q[:45]} -> {a[:90]!r}")
