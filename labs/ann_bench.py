import time, io, numpy as np, psycopg
rng = np.random.default_rng(7)
N, D, Q, K = 100_000, 384, 200, 10
centers = rng.normal(size=(200, D))
labels = rng.integers(0, 200, N)
X = centers[labels] + 0.6 * rng.normal(size=(N, D))
X = (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float32)
cat = rng.integers(0, 10, N)                         # 10 categories -> each ~10% of rows
qi = rng.integers(0, 200, Q)
Qv = centers[qi] + 0.6 * rng.normal(size=(Q, D)); Qv = (Qv / np.linalg.norm(Qv, axis=1, keepdims=True)).astype(np.float32)
truth = np.argsort(-(Qv @ X.T), axis=1)[:, :K]       # exact cosine top-10 (ground truth)
qcat = rng.integers(0, 10, Q)
truth_f = []
for i in range(Q):
    m = np.where(cat == qcat[i])[0]; truth_f.append(m[np.argsort(-(Qv[i] @ X[m].T))[:K]])

vec = lambda v: "[" + ",".join(f"{x:.6f}" for x in v) + "]"
with psycopg.connect("host=127.0.0.1 port=15432 user=postgres password=pw", autocommit=True) as c:
    c.execute("DROP TABLE IF EXISTS docs; CREATE TABLE docs (id int primary key, cat int, emb vector(384))")
    t = time.time()
    with c.cursor().copy("COPY docs (id, cat, emb) FROM STDIN") as cp:
        for i in range(N): cp.write_row((i, int(cat[i]), vec(X[i])))
    print(f"loaded {N} rows in {time.time()-t:.1f}s")
    def run(sql, params_fn, label, truth_sets):
        lat, rec = [], []
        for i in range(Q):
            t = time.perf_counter(); rows = c.execute(sql, params_fn(i)).fetchall(); lat.append((time.perf_counter() - t) * 1000)
            got = {r[0] for r in rows}; rec.append(len(got & set(truth_sets[i].tolist())) / K); 
        print(f"{label:46s} recall@10={np.mean(rec):.3f}  p50={np.percentile(lat,50):.1f}ms  p95={np.percentile(lat,95):.1f}ms  avg_rows={np.mean([0]) if False else ''}")
        return rec
    q = "SELECT id FROM docs ORDER BY emb <=> %s::vector LIMIT 10"
    c.execute("SET max_parallel_workers_per_gather = 0")
    run(q, lambda i: (vec(Qv[i]),), "exact (no index, seq scan)", truth)
    t = time.time(); c.execute("CREATE INDEX ON docs USING hnsw (emb vector_cosine_ops)"); print(f"HNSW build (m=16, ef_construction=64): {time.time()-t:.1f}s")
    print("table size:", c.execute("SELECT pg_size_pretty(pg_table_size('docs'))").fetchone()[0], "| index size:", c.execute("SELECT pg_size_pretty(pg_relation_size(indexrelid)) FROM pg_index WHERE indrelid='docs'::regclass AND NOT indisprimary").fetchone()[0])
    for ef in (40, 100, 200):
        c.execute(f"SET hnsw.ef_search = {ef}")
        run(q, lambda i: (vec(Qv[i]),), f"HNSW ef_search={ef}", truth)
    # filtered queries: category matches ~10% of rows
    fq = "SELECT id FROM docs WHERE cat = %s ORDER BY emb <=> %s::vector LIMIT 10"
    c.execute("SET hnsw.ef_search = 40")
    counts = [len(c.execute(fq, (int(qcat[i]), vec(Qv[i]))).fetchall()) for i in range(Q)]
    print(f"filtered, ef_search=40, no iterative scan: avg rows returned {np.mean(counts):.1f} of 10")
    run(fq, lambda i: (int(qcat[i]), vec(Qv[i])), "  -> recall@10", truth_f)
    c.execute("SET hnsw.iterative_scan = relaxed_order")
    counts = [len(c.execute(fq, (int(qcat[i]), vec(Qv[i]))).fetchall()) for i in range(Q)]
    print(f"filtered, ef_search=40, iterative_scan=relaxed_order: avg rows returned {np.mean(counts):.1f} of 10")
    run(fq, lambda i: (int(qcat[i]), vec(Qv[i])), "  -> recall@10", truth_f)
