import re
src = open("sql_exp.py").read()
pre = src.split("if os.path.exists(DB)")[0]
mid = "ro = duckdb.connect(DB, read_only=True)" + src.split("ro = duckdb.connect(DB, read_only=True)")[1].split("for name, ctx, retry in")[0]
exec(pre + mid)
def lenient(res, g):
    if res is None: return False
    if res == g: return True
    if len(res) != len(g): return False
    return all(all(v in r for v in gr) for r, gr in zip(sorted(res, key=str), sorted(g, key=str)))
strict = len_ok = 0
for q, gs in Q:
    sql = gen(SCHEMA, q); res, e = run(sql); g = gold(gs)
    s = res == g; l = lenient(res, g); strict += s; len_ok += l
    if not s: print(f"[{'LENIENT-OK' if l else 'WRONG'}] {q}\n   SQL: {sql[:170]}\n   got {str(res)[:90]} | gold {str(g)[:90]} {e or ''}")
print(f"strict {strict}/20, lenient (extra columns allowed) {len_ok}/20")
