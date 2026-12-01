import time, numpy as np, psycopg
exec(open("ann_bench.py").read().split("vec = lambda")[0])   # regenerate identical data + ground truth
vec = lambda v: "[" + ",".join(f"{x:.6f}" for x in v) + "]"
with psycopg.connect("host=127.0.0.1 port=15432 user=postgres password=pw", autocommit=True) as c:
    t = time.time(); c.execute("CREATE INDEX docs_half ON docs USING hnsw ((emb::halfvec(384)) halfvec_cosine_ops)")
    print(f"halfvec HNSW build: {time.time()-t:.1f}s, size:", c.execute("SELECT pg_size_pretty(pg_relation_size('docs_half'))").fetchone()[0])
    c.execute("SET hnsw.ef_search = 40")
    q = "SELECT id FROM docs ORDER BY emb::halfvec(384) <=> %s::halfvec(384) LIMIT 10"
    rec, lat = [], []
    for i in range(Q):
        t = time.perf_counter(); rows = c.execute(q, (vec(Qv[i]),)).fetchall(); lat.append((time.perf_counter()-t)*1000)
        rec.append(len({r[0] for r in rows} & set(truth[i].tolist())) / K)
    print(f"halfvec HNSW ef_search=40: recall@10={np.mean(rec):.3f} p50={np.percentile(lat,50):.1f}ms")
