# Chapter 15: Embeddings, Vector Search and Vector Databases

> **In one minute:** Retrieval is how an AI system finds the right evidence among millions of documents, and most modern retrieval starts with **embeddings**: vectors placed so that texts with similar meaning sit close together. Finding the nearest vectors exactly is slow at scale, so systems use **approximate nearest-neighbour (ANN) indexes** such as HNSW, which trade a little recall for a lot of speed. Those indexes have knobs, and a trap with filters that silently returns fewer results than you asked for. This chapter covers embeddings, similarity metrics, choosing an embedding model (including for Indian languages), how ANN indexes work, and how to choose between pgvector, dedicated vector databases and search engines. Everything rests on measurements we ran: 100,000 vectors in pgvector 0.8.7, where HNSW reached **95.3% recall@10 at about 1.3 ms versus 23 ms for exact search**, and a 10% filter cut results to **4 of 10 rows** until iterative scans fixed it. A cross-lingual test showed an English-only embedding model scoring **at chance (20%) on Hindi and Marathi queries**.

**You will be able to:**
- Explain embeddings and similarity metrics clearly enough to debug retrieval.
- Choose an embedding model for a customer's languages and constraints, and test it on their data.
- Explain how HNSW and IVF indexes work, tune their knobs, and measure recall@k and latency.
- Avoid the filtered-search trap, and design permission-filtered vector queries correctly.
- Choose between pgvector, a dedicated vector database and a search engine, and plan for re-embedding.

**Key terms:**
- **Embedding:** a fixed-length vector representing a text (or image), produced by an embedding model.
- **Cosine similarity / distance:** a similarity measure based on the angle between vectors (distance = 1 − similarity).
- **Normalisation:** scaling vectors to unit length, so that cosine and dot product give the same ranking.
- **Exact (brute-force) search:** comparing the query with every vector. Perfect recall, slow at scale.
- **ANN (approximate nearest neighbour):** an index that finds *most* of the true nearest neighbours, much faster.
- **HNSW:** Hierarchical Navigable Small World, a graph-based ANN index.
- **IVF:** inverted file index: vectors are clustered, and search looks only in the nearest clusters.
- **Quantisation:** storing vectors with fewer bits (half precision, product quantisation, binary) to save memory.
- **recall@k:** the fraction of the true top-k results that the index returns.
- **Pre-filter / post-filter:** applying metadata conditions before or after the vector search.
- **Re-embedding:** regenerating every vector when the embedding model changes.

## Mind map

```mermaid
mindmap
  root((Embeddings and vector search))
    Embeddings
      Meaning as geometry
      Dimensions
      Matryoshka sizes
    Similarity
      Cosine
      Dot product
      L2
      Normalise
    Models
      Multilingual
      Domain fit
      Measure on your data
      MTEB as shortlist
    Indexes
      Exact
      HNSW
      IVF
      Quantisation
    Knobs
      m and ef_construction
      ef_search
      lists and probes
    Filters
      Post-filter trap
      Iterative scans
      Permissions
    Stores
      pgvector
      Vector databases
      Search engines
      Managed cloud services
    Operations
      Re-embedding cost
      Index rebuilds
      recall@k monitoring
```

## Why this matters for an FDE

When a RAG system gives a bad answer, the cause is very often retrieval: the right passage was never found. And the retrieval layer is where many quiet, expensive mistakes are made:
- **The wrong embedding model for the language:** English-only embeddings in a Hindi or Marathi deployment, which we measured failing at chance level (§3).
- **Untuned ANN indexes** that silently miss relevant passages.
- **Filters that return fewer results than requested,** so a permission-filtered user gets 4 results instead of 10, and the answer degrades without any error (§5).
- **A new database the customer doesn't want to run,** when their existing PostgreSQL would have done the job (§6).
- **Re-embedding forgotten in the plan,** until the embedding model is deprecated and a million documents need re-processing (§7).

None of these show up in a demo with 50 documents. All of them show up in a pilot.

> **Common misconception:** "Vector search finds the most relevant document." → It finds the vectors *closest in embedding space*, which is related to relevance but isn't the same thing. And with an approximate index, it finds *most* of them. The pgvector README warns that "unlike typical indexes, you will see different results for queries after adding an approximate index" ([pgvector](https://github.com/pgvector/pgvector)). Retrieval quality must be measured, not assumed.

## 1. Embeddings: meaning as geometry

**Core idea:** an embedding model maps each text to a point in a high-dimensional space, trained so that texts with similar meaning land near each other.

**Intuition.** Imagine plotting every sentence in a library on a giant map, where nearness means "about the same thing." "Room rent is capped at 1% of the sum insured" and "कमरे का किराया बीमा राशि के एक प्रतिशत तक" (Hindi for the same idea) should be neighbours. A question about room rent should land in that neighbourhood too.

**Precision.**
- An **embedding model** (separate from the chat LLM) turns a passage into a vector of typically several hundred to a few thousand numbers. The models in our test produced 384 and 1,024 dimensions.
- **Dimensions trade quality for cost.** More dimensions can capture more, but cost more memory, storage and compute per comparison. **Matryoshka Representation Learning** trains embeddings so their leading dimensions carry the most information, letting one embedding "adapt to the computational constraints of downstream tasks." The paper reports up to 14× smaller embedding size at the same accuracy on an image classification benchmark ([Kusupati et al., arXiv 2205.13147](https://arxiv.org/abs/2205.13147)). Some embedding models support truncating vectors this way ⚠ Verify per model.
- **Asymmetric models** expect different prefixes for queries and documents. The e5 family we tested uses `query:` and `passage:`. Using them wrongly quietly degrades retrieval, so read the model card.
- Embeddings capture **topical and semantic similarity**, not truth, recency or authority. Two near-identical clauses from different policy *versions* embed almost identically, which is why version metadata and filters matter (Chapter 07, §3).

## 2. Similarity metrics

**Core idea:** use the metric the embedding model was trained for, usually cosine. Normalise vectors so that cosine and dot product agree.

| Metric | What it measures | pgvector operator |
|---|---|---|
| **Cosine distance** | The angle between vectors (ignores length) | `<=>` |
| **Negative inner product** | Dot product (depends on length) | `<#>` |
| **L2 (Euclidean) distance** | Straight-line distance | `<->` |
| L1 distance | Sum of absolute differences | `<+>` |

*(Operators from the [pgvector README](https://github.com/pgvector/pgvector), v0.8.7.)*

**Practical rules:**
- **Normalise to unit length** at ingestion and at query time. Then cosine, dot product and L2 produce the same ranking, and dot product is the cheapest to compute.
- **Use the same metric in the index as in the query.** An index built with `vector_cosine_ops` won't accelerate an L2 query.
- **Don't compare raw scores across models.** A cosine similarity of 0.8 means different things for different models. Calibrate thresholds per model on your own data.

## 3. Choosing an embedding model

**Core idea:** choose the embedding model the way you choose an LLM (Chapter 12): hard constraints first (language, deployment, licence), then measured retrieval quality on the customer's own queries.

**Precision.**
- **Benchmarks shortlist.** MTEB (the Massive Text Embedding Benchmark) evaluates embeddings "across languages and modalities," and its leaderboard is a common starting point ([MTEB](https://github.com/embeddings-benchmark/mteb)). Chapter 12's caveats apply: domain mismatch, possible contamination, and differences that may not survive on your data.
- **Language is a hard constraint.** Here's our cross-lingual test. We embedded the five English insurance sentences from Chapter 11 as "documents," queried them with the parallel Hindi, Marathi and Hinglish sentences, and checked whether the correct document ranked first (fastembed 0.9.1):

| Embedding model | Dim | English | Hindi | Marathi | Hinglish |
|---|---|---|---|---|---|
| `paraphrase-multilingual-MiniLM-L12-v2` | 384 | 100% | 100% | 80% | 100% |
| `multilingual-e5-large` | 1,024 | 100% | 100% | 100% | 100% |
| `bge-small-en-v1.5` (English-only) | 384 | 100% | **20%** | **20%** | 100% |

With five documents, random guessing scores 20%, so **the English-only model is at chance for Devanagari queries**. It still handled romanised Hinglish, which shares English vocabulary ("claim," "hospital," "cover"). The multilingual models handled cross-lingual matching, the larger one perfectly on this tiny set.

**Caveats, stated plainly:** five self-written parallel sentences is a smoke test, not an evaluation. Exact translations are an easy case (real user queries are shorter, noisier and code-mixed), and larger models cost more to embed and store. But the direction of the result (an English-only embedding model failing in Indian languages) is exactly the mistake to catch in week one.

**A selection checklist:**
1. **Languages and scripts** of both the documents *and* the queries (including romanised and code-mixed text).
2. **Deployment:** an API embedding model, which must meet residency rules (Chapter 08), or a self-hosted one (Chapter 20).
3. **Licence** for open models.
4. **Dimensions and cost:** storage = vectors × dimensions × bytes. Embedding cost covers ingestion plus every query.
5. **Max input length** (it constrains chunk size; Chapter 16) and any query or passage prefixes.
6. **Measured recall@k on 50–200 real queries** with labelled relevant passages (Chapter 27).
7. **Lifecycle:** if this model is deprecated, you'll re-embed everything (§7).

**So what.** Run a 1-day embedding bake-off on the customer's queries in every language they use, before building the index. It's the cheapest retrieval-quality decision you'll make.

## 4. How vector indexes work

**Core idea:** exact search compares the query with every vector. ANN indexes avoid that by navigating a graph (HNSW) or searching only the most promising clusters (IVF), accepting a small loss of recall for a large gain in speed.

**Intuition.**
- **HNSW** is like finding an address using motorways, then main roads, then lanes. The top layers have a few long-range links for fast navigation, and the lower layers have many short links for precision. Search greedily moves towards the query, keeping a list of candidates.
- **IVF** is like a library sorted into sections. You decide which few sections are most likely to hold your book and search only those.

**Precision.**
- **HNSW** was introduced by Malkov and Yashunin as "a new approach for the approximate K-nearest neighbor search based on navigable small world graphs with controllable hierarchy" ([arXiv 1603.09320](https://arxiv.org/abs/1603.09320)). In pgvector, its knobs are `m`, "the max number of connections per layer (16 by default)"; `ef_construction`, "the size of the dynamic candidate list for constructing the graph (64 by default)"; and `hnsw.ef_search`, the candidate list size at query time ("40 by default").
- **IVFFlat** (pgvector's IVF index) uses `lists` (number of clusters; the README suggests starting at `rows / 1000` for up to 1M rows and `sqrt(rows)` beyond) and `ivfflat.probes` (clusters searched per query; default 1, start around `sqrt(lists)`). IVF needs training data at build time, and can degrade as data drifts from the original clusters.
- **Quantisation** shrinks memory: half-precision vectors (`halfvec` in pgvector), binary quantisation with re-ranking (`bit`), or product quantisation in libraries like FAISS, which describes itself as "a library for efficient similarity search and clustering of dense vectors" ([FAISS](https://github.com/facebookresearch/faiss)).
- **Dimension limits for indexing in pgvector:** `vector` up to 2,000 dimensions, `halfvec` up to 4,000, `bit` up to 64,000 (README, v0.8.7). That matters if you choose a very high-dimensional model.

**Our measurement** (pgvector 0.8.7 on PostgreSQL 17.12 in Docker on a laptop; 100,000 synthetic, clustered, normalised 384-dimension vectors; 200 queries; cosine distance; ground truth from exact numpy search):

| Configuration | recall@10 | p50 latency | p95 latency |
|---|---|---|---|
| Exact (sequential scan, no index) | 1.000 | 22.9 ms | 24.0 ms |
| HNSW, `ef_search = 40` (default) | 0.953 | 1.3 ms | 2.3 ms |
| HNSW, `ef_search = 100` | 0.986 | 1.4 ms | 2.4 ms |
| HNSW, `ef_search = 200` | 0.991 | 1.4 ms | 2.0 ms |
| HNSW on `halfvec` (half precision), `ef_search = 40` | 0.953 | 0.9 ms | n/a |

The build and storage numbers: the table held **157 MB**; the HNSW index (m=16, ef_construction=64) took **30.6 s** to build and occupied **195 MB**, more than the data itself. The half-precision index built in **16.0 s** at **112 MB**, with the same recall on this data.

**What the numbers teach:**
1. **HNSW gave about a 17× latency reduction at 95% recall** on this setup. Raising `ef_search` bought most of the missing recall (to 99%) at almost no latency cost here. At larger scales the trade-off is steeper, so measure yours.
2. **The index can be bigger than the data.** Plan memory and storage for the index, not just the vectors. In PostgreSQL, HNSW performs best when the index fits in memory.
3. **Half precision is often a free win:** a much smaller index, faster build, same recall *on this data*. Verify on yours.
4. **Synthetic data flatters indexes.** Real embeddings have messier structure. Treat these numbers as a method to repeat on the customer's data, not as constants.

**So what.** Always report retrieval as **recall@k and latency together**, measured against exact search on a sample of real queries. "We use HNSW" isn't a quality claim; "recall@10 = 0.97 at p95 = 4 ms on 500 sampled queries" is.

## 5. Filters: the trap that silently shrinks results

**Core idea:** combining a metadata filter (branch, permission group, product, language) with an ANN index can return *fewer results than you asked for*, without any error, because the filter is applied after the index has already chosen its candidates.

**Precision.** The pgvector README states that "with approximate indexes, filtering is applied *after* the index is scanned," and gives an example: with HNSW's default `ef_search` of 40 and a condition matching 10% of rows, "only 4 rows will match on average" ([pgvector](https://github.com/pgvector/pgvector)).

**We reproduced it exactly.** On our 100,000 vectors, with a category filter matching about 10% of rows and `LIMIT 10`:

| Setting | Rows returned (average, of 10) | recall@10 within the filtered set |
|---|---|---|
| HNSW, `ef_search = 40`, no iterative scan | **4.0** | **0.390** |
| HNSW, `ef_search = 40`, `hnsw.iterative_scan = relaxed_order` | **10.0** | **0.973** |

Iterative index scans, available "starting with 0.8.0," keep scanning the index until enough rows pass the filter (bounded by `hnsw.max_scan_tuples`, default 20,000). With `relaxed_order`, results may be slightly out of distance order, so re-sort if exact ordering matters. `strict_order` preserves it.

**Why this matters so much in enterprise AI:** permission filters (Chapter 09) are exactly this kind of filter. A Pune-branch agent's query carries `WHERE group_ids && :user_groups`. If that matches 10% of chunks, a naive ANN query returns about 4 passages instead of 10. The assistant answers from less evidence, quality drops for *restricted users specifically*, and nothing in the logs says why.

**Fixes, in order of preference:**
1. **Iterative scans** (pgvector 0.8+) or the equivalent "filtered search" support in your vector store. Check that the engine applies filters *during* traversal.
2. **Raise `ef_search`** for filtered queries (more candidates before filtering).
3. **Partition** by a high-cardinality, frequently filtered key (a separate index per tenant or large branch).
4. **Exact search on the filtered subset** when it's small (below a few thousand rows, a sequential scan of just those rows can be fast and perfectly accurate).
5. **Log the returned row count** for every query (Chapter 28), and alert when it falls below k.

> **Pause and think (1):** A tenant filter matches 0.5% of a 10-million-chunk index. Which of the fixes above would you try first, and why?

## 6. Where to store vectors: pgvector, vector databases or search engines

**Core idea:** choose the store the customer can operate, that meets the scale and filtering needs, and that supports hybrid search if you'll need it (Chapter 17). For many enterprise pilots, that's the PostgreSQL they already run.

| Option | Examples (as of Nov 2026) | Strengths | Watch out for | Pick when |
|---|---|---|---|---|
| **Vector search in an existing relational database** | PostgreSQL + **pgvector** | Transactions, joins, SQL filters, backups and access control the customer already runs; one less system | Scaling very large indexes; HNSW memory; tuning knowledge | The customer runs Postgres; up to millions of vectors; rich metadata and permission filters |
| **Dedicated vector database** | Qdrant, Weaviate, Milvus, Pinecone (managed), Chroma, LanceDB | Built for ANN at scale; filtered search; quantisation; horizontal scaling | Another system to secure, back up and operate; data synchronisation | Very large or fast-growing corpora; high query volume; a team that will run it |
| **Search engine with vector support** | Elasticsearch, OpenSearch, Azure AI Search, Vertex AI Search / Vector Search | Hybrid keyword + vector search; ranking features; mature operations; enterprise security integrations (Chapter 09) | Cost; configuration complexity; vector features vary by version | Hybrid search is central; the customer already runs the engine; document-heavy use cases |
| **Library (in-process)** | FAISS, hnswlib | Fastest for offline or batch work; no server | No persistence, filtering or access control on its own | Research, batch jobs, embedded components |

*(Product capabilities change quickly, so check each one's current filtered-search, hybrid-search, quantisation and security features against its docs ⚠ Verify.)*

**Questions that decide it:**
1. **What does the customer already run and support?** (Chapter 08's operating rule.)
2. **How many vectors, how many queries per second, how fast is it growing?**
3. **How selective and how frequent are the filters**, especially permissions?
4. **Is hybrid keyword + vector search needed?** For policy wordings with exact clause numbers and product codes, it usually is (Chapter 17).
5. **Where must the data live?** A managed vector service must meet residency and private-networking requirements like everything else (Chapter 08).
6. **Who will operate it** after you leave?

**So what.** Don't introduce a new database into a regulated enterprise without a measured reason. "pgvector met recall and latency targets on 2 million chunks, using the Postgres team's existing backups and access controls" is often the winning argument.

## 7. Operations: re-embedding, rebuilds and drift

**Core idea:** an embedding index is a derived dataset tied to one embedding model. Plan for changes to documents, metadata and the model itself.

- **Re-embedding cost.** Changing the embedding model (an upgrade, a deprecation, a better multilingual model) means re-embedding *every* chunk, and old and new vectors aren't comparable. Estimate it upfront: chunks × average tokens × embedding price (or GPU time), plus index rebuild time. Run old and new indexes side by side during a switch.
- **Incremental updates.** Insert, update and delete vectors as documents change (Chapter 07's incremental loads). Remember deletions for right-to-erasure (Chapter 33), and remove superseded versions or mark them with `effective_to`.
- **Index maintenance.** HNSW in pgvector handles inserts but builds slower as it grows. Bulk-load first, then build the index. Watch for index bloat after heavy updates. IVF indexes may need rebuilding as data drifts.
- **Store the model ID with every vector** (`embedding_model`, `embedding_version`), so mixed indexes are detectable.
- **Monitor recall over time:** periodically sample queries, compute exact results on a sample, and compare. Recall can drift as the corpus grows.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Embedding model | **Multilingual** | English-only | Any Indian-language documents or queries | Strictly English corpora and users | Chance-level retrieval in Hindi and Marathi (measured) |
| Index | **HNSW** | IVF | Most interactive workloads; incremental inserts | Very large, static corpora; memory-constrained builds | Lower recall or slower queries; rebuild burden |
| Precision | **halfvec / quantised** | Full float32 | Memory or storage matters; recall holds on your data | Recall drops measurably | Wasted memory; or lost recall |
| Filtered queries | **Iterative / filtered-traversal search** | Plain post-filter | Any permission or tenant filter | Never as the only approach for selective filters | Silent result shrinkage for restricted users |
| Store | **The customer's existing Postgres (pgvector)** | A new vector database | Scale and filters fit; the Postgres team will operate it | Very large scale, high QPS, or a team ready to run it | A new system to secure and run; or scaling pain |
| Hybrid search | **A search engine with vectors** | Vector-only | Exact terms matter (clause IDs, codes) | Purely semantic queries | Missing exact-match results (Chapter 17) |

## Sahyadri Mutual: choosing the vector store

*Everything about Sahyadri Mutual, its people and its numbers is fictional. The benchmark numbers in this chapter are real measurements on synthetic data.*

Week 3. Sahyadri IT already runs PostgreSQL (version 16+) with a DBA team, backups, monitoring and Entra ID integration. Vikram (CISO) asks the obvious question: "Do we need a new database?"

**Your evaluation:**
- **Scale:** about 180,000 chunks from policy wordings, SOPs and circulars, growing about 10% a year (fictional). That's well within pgvector's comfortable range.
- **Filters:** every query carries permission groups (Chapter 09). Branch SOP groups match about 3–8% of chunks, and product filters match 5–15%. You run the filter test from §5 on a copy of the real chunk distribution, and see the result-shrinkage problem immediately at default settings. Enabling iterative scans (`relaxed_order`, with a re-sort) restores full result counts. You add a "rows returned < k" alert anyway.
- **Embedding model:** a one-day bake-off on 150 real queries (English, Hindi, Marathi, Hinglish) labelled by Sunil's team. The English-only model the previous vendor used fails on Devanagari queries, consistent with §3. A multilingual model available as a regional deployment, or self-hostable inside the tenant, meets the target recall@10 in all four language groups (Chapter 27 has the details).
- **Hybrid search:** policy wordings are full of exact references ("clause 4.2", "rider R2", product codes) that pure vectors handle poorly. You plan hybrid retrieval (Chapter 17), using PostgreSQL full-text search alongside pgvector to start, and you document that a search engine would be the next step if keyword quality proves insufficient.
- **Storage:** `halfvec` HNSW indexes, after checking that recall on Sahyadri's queries matches full precision.

**Decision (recorded as a decision record):** pgvector on Sahyadri's existing PostgreSQL, inside the private network (Chapter 08), with the DBA team as operators. The documented revisit triggers: more than 5 million chunks, p95 latency above target, or hybrid keyword quality below target. Re-embedding is costed and scheduled in the model-lifecycle runbook (Chapter 12).

Vikram's reaction: "So no new database, and the permission filter has a test and an alert. Good."

## Build spec: Vector store benchmark

- **Goal:** reproduce this chapter's measurements on your own data, and produce a store-and-index recommendation with evidence.
- **Stack:** Docker; PostgreSQL + pgvector (0.8+); optionally one dedicated vector database (Qdrant, Weaviate or Milvus) in Docker; Python with numpy, psycopg and an embedding library (fastembed or sentence-transformers).
- **Inputs:** a public corpus of at least 20,000 passages whose licence allows it (or synthetic vectors, as in §4, for the index experiments), plus 100 queries with labelled relevant passages, ideally in two or more languages.
- **Steps:**
  1. **Embedding bake-off:** 2–3 models (at least one multilingual) → recall@10 per language on the labelled queries.
  2. **Index benchmark:** load the vectors; measure exact vs HNSW (`ef_search` 40/100/200) vs halfvec HNSW. Report recall@10 against exact ground truth, p50/p95 latency, build time, and table and index sizes.
  3. **Filter experiment:** add a category column with about 10% and about 1% selectivity; measure rows returned and recall@10 with and without iterative scans.
  4. **Second store (optional):** repeat steps 2–3 in a dedicated vector database with comparable settings.
  5. **Re-embedding estimate:** compute the time and cost to re-embed the corpus with your chosen model.
- **Acceptance criteria:**
  - [ ] A results table with recall@10, p50/p95, build time and sizes, plus hardware and versions stated
  - [ ] A filter-shrinkage demonstration (rows returned < k) and its fix, with numbers
  - [ ] An embedding model comparison per language, with the chance level stated
  - [ ] A one-page recommendation (store, index, precision, settings) with revisit triggers
  - [ ] All containers stopped or removed after the run (`docker ps` shows them gone)
- **Stretch:** add binary quantisation with re-ranking (pgvector `bit` plus re-rank on the full vectors), and compare recall, latency and size.

**Hand this to your coding agent:**
```text
Create `vecbench/` (Python 3.12, numpy, psycopg[binary], fastembed). docker-compose.yml with pgvector/pgvector:pg17
(shm_size 1g). gen.py: N clustered normalised vectors (configurable N, D) + categories with configurable selectivity;
save ground truth (exact cosine top-k via numpy) for Q queries, both unfiltered and filtered. load.py: COPY into
docs(id int pk, cat int, emb vector(D)). bench.py: for configs [exact, hnsw ef=40/100/200, halfvec hnsw ef=40], measure
recall@k vs ground truth and p50/p95 latency (single-threaded, max_parallel_workers_per_gather=0), index build time,
pg_table_size and index size; filtered runs with and without SET hnsw.iterative_scan = relaxed_order, reporting avg rows
returned and recall within the filtered set. embed_bakeoff.py: embed labelled passages and queries per language with 2-3
fastembed models (respect query:/passage: prefixes for e5), report recall@10 per language and the chance level. Write
results.md with versions (SELECT extversion, version()) and hardware notes. Include `make clean` to stop containers.
```

## Mental game

Retrieval is unglamorous plumbing that decides whether the clever model ever sees the right evidence. Treat it with an engineer's scepticism: measure recall against exact search, test with real filters and real languages, and distrust any result that looks perfect on a small demo. The habit of asking "what did the index *not* return?" will save more pilots than any prompt trick.

## Interview corner

1. **"How does HNSW work, and what are its knobs?"**
   *Testing:* index fundamentals.
   *Outline:* a multi-layer proximity graph (long links on top, dense links below) searched greedily with a candidate list. Knobs: `m` (connections per node; memory and recall), `ef_construction` (build quality and time), `ef_search` (query-time recall vs latency). Mention measuring recall against exact search; in our test, default settings gave 0.95 recall@10 at about 1.3 ms, versus 23 ms for exact search.

2. **"Our permission-filtered queries return fewer results than requested. Why?"**
   *Testing:* the filtered-ANN trap.
   *Outline:* ANN post-filtering. The index picks candidates, then the filter removes most of them (pgvector documents about 4 of 10 rows at 10% selectivity with default `ef_search`). Fixes: iterative or filtered scans, a higher `ef_search`, partitioning, exact search on small subsets, and monitoring the returned-row count.

3. **"pgvector or a dedicated vector database?"**
   *Testing:* pragmatic architecture.
   *Outline:* start from what the customer runs and the scale, filter and hybrid needs. pgvector suits millions of vectors with rich SQL filters, and reuses existing operations. A dedicated vector database suits very large scale and high QPS, with a team to run it. A search engine suits hybrid-heavy use cases. Decide with a benchmark on their data, and record revisit triggers.

4. **"How do you choose an embedding model for an Indian insurer?"**
   *Testing:* multilingual awareness.
   *Outline:* hard constraints (languages including code-mixed text, residency, licence); shortlist from MTEB; measure recall@k per language on labelled real queries; check query and passage prefixes, max input length and dimensions; plan the re-embedding cost. Mention that English-only models can fail at chance level on Devanagari.

5. **"What's the cost of changing embedding models?"**
   *Testing:* operational thinking.
   *Outline:* re-embedding every chunk (old and new vectors aren't comparable), rebuilding indexes, running both side by side, re-running retrieval evals, and possibly re-tuning chunking and thresholds. Store the model ID with every vector, and budget for it in the lifecycle plan.

6. **"Cosine, dot product or L2?"**
   *Testing:* fundamentals.
   *Outline:* use the metric the model was trained for (usually cosine); normalise vectors, so cosine, dot and L2 rank identically; match the index operator class to the query metric; don't compare scores across models.

## Checklist

- [ ] I can explain embeddings, normalisation and the three main similarity metrics.
- [ ] I've compared embedding models per language, with the chance level stated.
- [ ] I can explain HNSW and IVF, and tune `ef_search` with measured recall@k and latency.
- [ ] I've reproduced the filtered-search shrinkage and its fix.
- [ ] I can justify pgvector vs a vector database vs a search engine for a given customer.
- [ ] I store the embedding model ID with vectors, and have a re-embedding plan.
- [ ] I report retrieval as recall@k *and* latency, against exact search.

## Key takeaways

- **Embeddings turn meaning into geometry.** Similar meaning means nearby vectors, not truth or recency. Use metadata for those.
- **Language decides the embedding model.** An English-only model scored at chance on Hindi and Marathi queries in our test, while multilingual models handled them.
- **ANN indexes trade a little recall for a lot of speed:** in our test, HNSW gave 0.95 recall@10 at about 1.3 ms against 23 ms for exact search. Raising `ef_search` bought back recall cheaply.
- **Indexes can be bigger than the data,** and half precision roughly halved our index at equal recall.
- **Filtered ANN can silently return fewer results:** 4 of 10 at 10% selectivity, until iterative scans fixed it. Permission filters make this critical.
- **Choose the store the customer can operate.** pgvector in their existing Postgres is often the right first choice. Move to a dedicated vector database or search engine with evidence.
- **Plan for re-embedding,** and measure recall against exact search, continuously.

## Answers to "Pause and think"

**(1) A 0.5% tenant filter on 10 million chunks.** That's about 50,000 matching chunks. At this selectivity, a plain post-filtered ANN query would return almost nothing. First choice: **partition by tenant** (a separate index or partition per large tenant, or a partitioned table), because the filter is high-cardinality, always present and very selective, and partitioning makes each search operate only over that tenant's vectors. Alternatively, with filtered-traversal or iterative-scan support, test the latency and `max_scan_tuples` limits at 0.5% selectivity. Exact search over 50,000 rows may also be acceptable (measure it; our 100,000-row exact scan took about 23 ms on a laptop). Always alert on returned-row count < k.

## What's next

Chapter 16 builds the full baseline RAG pipeline on top of this retrieval layer: ingestion, chunking, embedding, indexing, retrieval, generation with citations, and a taxonomy of how RAG fails.

## Sources

- [pgvector README (v0.8.7)](https://github.com/pgvector/pgvector): distance operators; HNSW parameters and defaults (m=16, ef_construction=64, ef_search=40); IVFFlat lists and probes guidance; "different results… after adding an approximate index"; filtering applied after the index scan, with the 4-of-10 example; iterative index scans since 0.8.0 and `max_scan_tuples`; halfvec and binary quantisation; indexing dimension limits. Read this session.
- [Malkov & Yashunin, "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs" (arXiv 1603.09320)](https://arxiv.org/abs/1603.09320): the HNSW method. Read this session.
- [Kusupati et al., "Matryoshka Representation Learning" (arXiv 2205.13147)](https://arxiv.org/abs/2205.13147): embeddings with flexible granularity; up to 14× smaller at the same accuracy on ImageNet-1K. Read this session.
- [MTEB (Massive Text Embedding Benchmark)](https://github.com/embeddings-benchmark/mteb): an embedding evaluation benchmark and leaderboard. Read this session.
- [FAISS](https://github.com/facebookresearch/faiss): "a library for efficient similarity search and clustering of dense vectors"; compressed-code and graph-based (HNSW, NSG) methods. Read this session.
- Vector database and search engine products in §6: capabilities not verified product by product this session ⚠ Verify against each vendor's current docs.
- **Measurements (this session):** pgvector 0.8.7 on PostgreSQL 17.12 (Docker, `pgvector/pgvector:pg17`, Apple-silicon laptop), 100,000 synthetic clustered normalised 384-dimension vectors, 200 queries, single-threaded; ground truth by exact numpy cosine search. Results as in §4 and §5. Embedding comparison with fastembed 0.9.1 using `paraphrase-multilingual-MiniLM-L12-v2`, `multilingual-e5-large` and `bge-small-en-v1.5`, on the five parallel sentences from Chapter 11. The container was stopped after the run.
