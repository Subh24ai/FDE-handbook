# Chapter 16: RAG Fundamentals

> **In one minute:** Retrieval-augmented generation (RAG) answers questions from the customer's own documents. It *retrieves* the relevant passages, puts them in the model's context, and asks the model to answer *from them*, with citations. It's the most common enterprise AI pattern because it solves two problems at once: the model doesn't know the customer's private, changing information, and the customer needs answers they can verify. A baseline RAG system is easy to build and easy to get subtly wrong. This chapter walks through the whole pipeline (parse, chunk, embed, index, retrieve, generate, cite), with measured results from a self-written policy corpus. Chunking by document structure gave **0.96 recall@1 with 0.96 precision**, while fixed windows reached similar recall with **less than half the precision**. Filtering out a superseded policy version stopped the system from answering with **outdated rules in 4 of 25 queries**. It ends with a failure taxonomy you'll use in every RAG engagement.

**You will be able to:**
- Explain what RAG is, why it beats fine-tuning for most "answer from our documents" problems, and what it can't do.
- Build the ingestion and query pipelines, and explain each design choice.
- Choose a chunking strategy, and measure it with both recall and precision.
- Generate grounded answers with verifiable citations, and refuse when evidence is missing.
- Diagnose RAG failures with a ten-category taxonomy, and pick the right fix.

**Key terms:**
- **RAG:** retrieval-augmented generation, answering with passages retrieved from a document collection.
- **Parametric vs non-parametric memory:** knowledge stored in model weights vs knowledge stored in an external, updatable index.
- **Ingestion pipeline:** the offline process that parses, chunks, embeds and indexes documents.
- **Chunk:** a retrievable unit of text (a clause, section, paragraph or window).
- **Structure-aware chunking:** splitting along the document's own structure (sections, clauses, headings).
- **Contextual header / contextual retrieval:** adding document-level context to each chunk before indexing.
- **top-k:** the number of chunks retrieved per query.
- **Grounding / faithfulness:** the answer is supported by the retrieved passages.
- **Citation:** a pointer from a claim in the answer to the supporting passage.
- **Superseded document:** an older version replaced by a newer one, which must not be used for current answers.

## Mind map

```mermaid
mindmap
  root((RAG fundamentals))
    Why RAG
      Private and changing knowledge
      Provenance
      Cheaper than fine-tuning
    Ingestion
      Parse
      Clean
      Metadata
      Chunk
      Embed
      Index
    Chunking
      Structure-aware
      Fixed windows
      Overlap
      Contextual headers
      Recall and precision
    Query time
      Understand query
      Filter
      Retrieve top-k
      Assemble context
    Generation
      Answer from documents
      Citations
      Refuse when missing
      Verify citations
    Failures
      Retrieval miss
      Wrong version
      Wrong granularity
      Ignored context
      Bad citation
      Stale index
```

## Why this matters for an FDE

RAG is likely to be part of most of your engagements: policy Q&A, SOP assistants, contract search, support knowledge bases, internal search. Customers have usually seen a demo that "chats with PDFs," so expectations are high and the bar looks low. The FDE's job is the gap between demo and production. That gap looks like this: the demo answered from the 2023 policy wording instead of the 2026 one; it cited a clause that doesn't say what the answer claims; a branch user got worse answers because of permission filters (Chapter 15); a Marathi question retrieved nothing useful (Chapter 15's embedding test). None of these are exotic. They're the default failure modes of a naive pipeline.

> **Common misconception:** "RAG fixes hallucination." → RAG *reduces* hallucination when the right passage is retrieved, placed well in the context, and the model is instructed and checked to stay within it. When retrieval fails, a RAG system can hallucinate just as confidently, now with a citation attached. Every stage needs verification.

## 1. Why RAG, and what it can't do

**Core idea:** keep knowledge in an external, updatable, permission-aware index, and let the model reason over what's retrieved, instead of trying to put the knowledge into the model's weights.

**Precision.** The original RAG paper (Lewis et al., NeurIPS 2020) combined "pre-trained parametric and non-parametric memory for language generation," where the non-parametric memory was "a dense vector index of Wikipedia, accessed with a pre-trained neural retriever." It motivated the approach by noting that, for parametric-only models, "providing provenance for their decisions and updating their world knowledge remain open research problems," and reported that RAG models "generate more specific, diverse and factual language than a state-of-the-art parametric-only seq2seq baseline" ([arXiv 2005.11401](https://arxiv.org/abs/2005.11401)).

For an enterprise, those three properties are the business case:

| Need | How RAG meets it |
|---|---|
| **Private knowledge** (policy wordings, SOPs) | Index the customer's documents; no training required |
| **Changing knowledge** (new versions, circulars) | Re-index changed documents (Chapter 07's incremental loads) |
| **Provenance** (auditors, compliance, user trust) | Answer with citations to specific clauses |
| **Permissions** | Filter retrieval by the user's access (Chapter 09) |

**What RAG doesn't do well, on its own:**
- **Questions that need the whole corpus** ("how many policies mention X?", "summarise every change since 2023"). Retrieval returns a few chunks, not everything. Use analytics, SQL (Chapter 36) or map-reduce processing instead.
- **Multi-hop reasoning** across many documents. That needs query decomposition or agentic retrieval (Chapter 17).
- **Structured data questions** ("what's this customer's claim status?"). Use tools and APIs (Chapter 14), not text retrieval.
- **Teaching the model a new skill or format.** That's prompting or fine-tuning (Chapter 19).

**So what.** Before building RAG, classify the expected questions: lookup, aggregate, multi-hop or structured. RAG is the right core for the first type, and only part of the answer for the others.

## 2. The two pipelines

**Core idea:** RAG is two pipelines: an offline ingestion pipeline that prepares the index, and an online query pipeline that answers questions. Most quality problems start in ingestion.

```mermaid
flowchart LR
  subgraph Ingestion["Ingestion (offline, incremental)"]
    S["Sources<br/>SharePoint, file share, DB"] --> P["Parse and clean<br/>Ch 18"]
    P --> MD["Metadata<br/>version, effective dates,<br/>ACLs, language, product"]
    MD --> C["Chunk<br/>structure-aware"]
    C --> E["Embed<br/>multilingual model, Ch 15"]
    E --> I[("Index<br/>vectors + metadata<br/>+ keyword, Ch 17")]
  end
  subgraph Query["Query (online, per request)"]
    Q["User question<br/>+ identity"] --> U["Understand<br/>language, rewrite if needed"]
    U --> F["Filter<br/>current version, permissions"]
    F --> R["Retrieve top-k"]
    R --> A["Assemble context<br/>Ch 13"]
    A --> G["Generate with citations"]
    G --> V["Verify citations,<br/>refuse if unsupported"]
    V --> OUT["Answer + sources"]
  end
  I --> R
```

**Ingestion responsibilities** (Chapters 07, 09 and 18 cover the details):
- **Parse** documents faithfully: text, headings, tables, page numbers. Garbage in here means garbage everywhere downstream.
- **Attach metadata to every chunk:** source URI, document ID, **version and effective dates** (and whether a document is superseded), product codes, language, **access groups**, and a content hash.
- **Incremental and idempotent:** re-process only changed documents, delete removed or superseded ones, and keep the embedding model ID with each vector (Chapter 15, §7).

**Query responsibilities:**
- **Understand the question:** its language, whether it refers to earlier turns (Chapter 13's pause-and-think), and whether it needs a rewrite (Chapter 17).
- **Filter** before ranking: current versions only, the user's permissions, the relevant product.
- **Retrieve and assemble** within a token budget (Chapter 13, §4).
- **Generate, then verify** before returning the answer.

## 3. Chunking: the decision that quietly decides quality

**Core idea:** a chunk should be the smallest unit that answers a question on its own and can be cited precisely. For structured documents like policy wordings, that usually means following the document's own structure.

**Intuition.** If you cut a book into pages at random, a question's answer may be split across two pages, or buried in a page about something else. If you cut it by section, each piece is about one thing and has a name you can cite.

**Precision. The main strategies:**

| Strategy | How | Strengths | Weaknesses |
|---|---|---|---|
| **Fixed-size windows** | N tokens or words, optional overlap | Simple; works on any text | Splits ideas; mixes topics; imprecise citations |
| **Recursive splitting** | Split by paragraphs, then sentences, then characters, up to a size limit | A good general default; respects natural breaks | Size parameters matter |
| **Structure-aware** | Split on headings, sections, clauses, table rows | Precise, citable, coherent | Needs reliable parsing of structure |
| **Semantic or LLM chunking** | Split where meaning shifts, or let a model decide | Adapts to unstructured text | Cost; harder to reproduce |
| **Contextual chunks** | Prepend document-level context to each chunk | Disambiguates similar chunks across documents | Extra ingestion cost |

**What published evaluations found:**
- **Chroma** (Smith & Troynikov, July 2024) found "some strategies outperforming others by up to 9% in recall," that "default settings for certain popular chunking strategies can lead to relatively poor performance," and that heuristic recursive splitting "often perform[s] well in practice when parametrized appropriately." For example, recursive splitting with chunk size 200 and no overlap performed well in their tests. They also proposed precision and token-level IoU metrics, because recall alone rewards big, redundant chunks ([Chroma research](https://www.trychroma.com/research/evaluating-chunking)).
- **Anthropic's Contextual Retrieval** (Sep 2024) prepended "chunk-specific explanatory context to each chunk before embedding" and before building the keyword (BM25) index. Measured as 1 − recall@20, contextual embeddings reduced retrieval failures by 35%, adding contextual BM25 made it 49%, and adding reranking made it 67% (failure rate from 5.7% to 1.9%) ([Anthropic Engineering](https://www.anthropic.com/engineering/contextual-retrieval)). Chapter 17 covers the keyword and reranking parts.

**Our measurement.** We wrote a small fictional policy corpus: an Arogya Plus health wording (v3, current) with 12 clauses, its superseded v2 with three conflicting clauses (a different room-rent cap, waiting period and co-payment), a term-life wording, and a claims-desk SOP (22 clause chunks in total). We then labelled 25 questions with their correct clause: 19 in English, 3 in Hindi, 2 in Marathi and 1 in Hinglish. Retrieval used `multilingual-e5-large` (fastembed 0.9.1) with exact cosine search.

*All versions indexed (including superseded v2):*

| Chunking | Chunks | recall@1 | recall@3 | Top-1 answer from superseded v2 |
|---|---|---|---|---|
| By clause, with a title + version header | 22 | 0.80 | 1.00 | **4 of 25** |
| By clause, no header | 22 | 0.80 | 1.00 | 4 of 25 |
| Fixed 40 words, no overlap | 14 | 0.92 | 1.00 | 2 of 25 |
| Fixed 40 words, 20-word overlap | 22 | 0.92 | 1.00 | 2 of 25 |
| Fixed 120 words | 6 | 0.72 | 1.00 | 5 of 25 |

*Current versions only (superseded v2 filtered out), with precision measured as the share of the top chunk's words that belong to the correct clause:*

| Chunking | recall@1 | Precision of the top chunk | Average words in the top chunk |
|---|---|---|---|
| **By clause + header** | **0.96** | **0.96** | 23 |
| Fixed 40 words | 1.00 | 0.46 | 39 |
| Fixed 120 words | 0.92 | 0.23 | 101 |

**What the numbers teach:**
1. **The biggest single improvement wasn't chunking. It was the version filter.** Indexing the superseded wording made 4 of 25 top answers come from outdated rules, and filtering to current versions removed all of them (recall@1 rose from 0.80 to 0.96 for clause chunks). In insurance, an answer from the superseded 2% room-rent cap is *worse* than no answer.
2. **Recall alone flatters big chunks.** Fixed 40-word windows "hit" the right clause 100% of the time, partly because each window spans *two or three clauses*. Only 46% of the top chunk was the right clause. That makes the citation ambiguous (which clause?), dilutes the context (more tokens, more distraction), and can mix a rule with its neighbour's exception. Measure precision, not just recall, as Chroma's report argues.
3. **Structure-aware chunks gave precise, citable evidence:** 96% of the top chunk was the right clause, and its clause ID *is* the citation.
4. **The contextual header didn't change results here,** because our corpus is tiny, and its documents are distinct. On a large corpus with many similar clauses (every health product has a "room rent" clause), document-level context is what tells them apart. That's the effect Anthropic measured. Test it on the customer's corpus.

**Caveats:** this is a small, self-written corpus (22 chunks, 25 queries), with lenient hit-matching for windows. Treat the numbers as an illustration of the *method* and the trade-offs, not as general constants.

**Chunking rules for FDE work:**
- **Follow structure when it exists** (clauses, sections, FAQ entries, table rows), and fall back to recursive splitting for unstructured text.
- **Keep chunks within the embedding model's input limit.** Text beyond the model's maximum input length is truncated silently. Check the model card ⚠ Verify per model.
- **Add a short header** (document title, version, section path) to each chunk. It helps disambiguation and makes citations readable.
- **Keep tables intact,** or convert them to per-row text with column headers (Chapter 18).
- **Measure with recall *and* precision** on labelled queries before and after any chunking change.

## 4. Retrieval at query time

**Core idea:** filter first (versions, permissions, scope), then retrieve a small, high-quality set of chunks within a token budget.

- **Filters before ranking:** `effective_to IS NULL` (or effective on the date that matters for the claim), the user's access groups (Chapter 09), and product or language scope if known. Use the filtered-search techniques from Chapter 15, so filters don't silently shrink results.
- **Choose top-k with the token budget in mind:** retrieve, say, 20 candidates, rerank them (Chapter 17), and pass the best 3–8 to the model, rather than passing 20 raw chunks.
- **Time-aware retrieval:** for claims, the relevant wording is the version in force *on the admission date*, not today's. That's a metadata filter, not a prompt instruction.
- **Similarity thresholds:** a minimum similarity can flag "nothing relevant found," but scores aren't comparable across models or queries, so calibrate thresholds on labelled data, and treat them as a signal for refusal, not a hard truth.
- **Log what was retrieved** (chunk IDs, scores, filters, rows returned) for every query (Chapter 28). It's the first thing you'll look at when an answer is wrong.

## 5. Generating grounded answers with citations

**Core idea:** instruct the model to answer only from the retrieved passages, cite them by ID, and say so when the evidence isn't there. Then check that it did.

**Precision.**
- **The prompt** (Chapter 13): documents first and the question last; rules with reasons ("answer only from the documents; agents relay your answer to customers"); a citation format (`[PW-AP-v3 3.1]`); an answer-first format; and an explicit "not found" behaviour.
- **Provider citation features.** Anthropic's citations feature lets the model "attach references to the source passages that support its claims," returning character, page or content-block locations, and states that "citations are guaranteed to contain valid pointers to the provided documents." In Anthropic's evaluations it was "significantly more likely to cite the most relevant quotes from documents than purely prompt-based approaches." One documented constraint: citations "cannot be used together with structured outputs" ([Anthropic citations docs](https://platform.claude.com/docs/en/build-with-claude/citations.md); parts from a summary of the page ⚠ Verify). Other providers offer similar grounding features ⚠ Verify per provider.
- **Verify citations in code** (Chapter 14): every cited ID must be among the retrieved chunks. For high-stakes answers, check that the cited passage actually supports the claim (a groundedness check, Chapter 29).
- **Refuse well.** "Not found in the policy documents. Please check with the claims desk" is a correct and valuable answer. Track refusals: too many means retrieval is failing, too few may mean the model is guessing.
- **Show the sources** to the user, linked to the original document (whose own access controls apply again).

```mermaid
sequenceDiagram
  participant U as Agent (user)
  participant API as Q&A service
  participant IDX as Index
  participant LLM as Model
  U->>API: "Room rent limit on Arogya Plus?"
  API->>IDX: query + filters (current version, user's groups)
  IDX-->>API: top chunks: PW-AP-v3 3.1, 3.2, 2.1
  API->>LLM: rules + documents + question
  LLM-->>API: "Up to 1% of the sum insured per day ... [PW-AP-v3 3.1]"
  API->>API: verify cited IDs are in the retrieved set
  API-->>U: answer + link to clause 3.1
```

## 6. Why RAG fails: a taxonomy

**Core idea:** most RAG failures fall into a few categories, each with a distinct signature in the traces and a distinct fix.

| # | Failure | Signature in traces | Typical fix |
|---|---|---|---|
| 1 | **Query misunderstanding** | The query is vague, refers to earlier turns, or is in another language | Query rewriting with conversation context; multilingual handling (Chapter 17) |
| 2 | **Retrieval miss** | The gold chunk isn't in the top-k | Better embeddings, hybrid search, reranking (Chapters 15 and 17) |
| 3 | **Wrong version** | A superseded or out-of-scope document is retrieved | Version and effective-date metadata plus filters (§4) |
| 4 | **Wrong granularity** | The gold clause is buried in a big chunk, or split across chunks | Structure-aware chunking; measure precision (§3) |
| 5 | **Filter shrinkage** | Fewer than k rows returned for restricted users | Iterative or filtered search (Chapter 15) |
| 6 | **Context ignored** | The gold chunk was retrieved, but the answer contradicts or ignores it | Placement and prompt rules; groundedness checks (Chapters 13 and 29) |
| 7 | **Bad citation** | The cited ID isn't in the retrieved set, or doesn't support the claim | Citation verification; provider citation features (§5) |
| 8 | **Missing knowledge** | The answer isn't in any document | Correct refusal; a content-gap report to the document owners |
| 9 | **Parsing error** | Tables or numbers garbled at ingestion | Better parsing; table handling (Chapter 18) |
| 10 | **Stale index** | The source was updated but the index wasn't | Incremental sync with freshness monitoring (Chapter 07) |

**How to use it:** for every failed eval case or thumbs-down in the pilot, label the failure category from the trace: retrieved chunks, filters, prompt, output. A week of labelling tells you which fix to prioritise (Chapter 27's error analysis). Failures 1–5 and 9–10 are retrieval and data problems, which is why "make the prompt better" is so often the wrong first move.

> **Pause and think (1):** The assistant answers "Room rent is covered up to 2% of the sum insured" and cites `[PW-AP-v3 3.1]`. The v3 clause says 1%. Which categories could explain this, and what would you check first?

## 7. Evaluating a baseline RAG system

**Core idea:** measure retrieval and generation separately, so you know which half to fix.

| Layer | Metric | Question it answers |
|---|---|---|
| Retrieval | **recall@k** | Is the right chunk among the top k? |
| Retrieval | **precision / IoU** | How much of what we retrieved is relevant? |
| Retrieval | **rows returned / filter checks** | Did filters or permissions shrink the results? |
| Generation | **Faithfulness / groundedness** | Is every claim supported by the retrieved text? |
| Generation | **Answer correctness** | Does it match the expert's answer? |
| Generation | **Citation accuracy** | Do the citations exist, and support the claims? |
| Generation | **Refusal quality** | Does it refuse when it should, and only then? |
| End to end | **Latency, cost per question** | Is it usable and affordable? (Chapters 11 and 31) |

Chapter 27 shows how to build the golden set with domain experts and how to calibrate LLM judges for the generation metrics. For a baseline, 50–100 labelled questions, with gold clause IDs and expert answers, is enough to start making decisions.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Approach | **RAG** | Fine-tuning | Private, changing knowledge that needs provenance | Teaching format, style or skills (Chapter 19) | Stale knowledge baked into weights; no citations |
| Chunking | **Structure-aware** | Fixed windows | Documents have clauses, sections or headings | Unstructured text (use recursive splitting) | Ambiguous citations, diluted context |
| Versions | **Filter to the current (or in-force) version** | Index everything | Any regulated or versioned content | Historical research use cases | Answers from outdated rules (4/25 in our test) |
| Context size | **Rerank to 3–8 chunks** | Pass 20+ raw chunks | Most cases | Very broad questions (then consider a different pattern) | Cost, latency, distraction |
| Citations | **Provider feature or ID-based + verification** | Free-text "sources" | Any production system | Never | Unverifiable answers |
| Missing evidence | **Explicit refusal** | Best-effort answer | Regulated or customer-facing answers | Internal brainstorming tools | Confident wrong answers |

## Sahyadri Mutual: Q&A v1 over 40 documents

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 4. The first version of the agent-assist Q&A indexes 40 documents: 22 policy wordings (several with older versions), 14 SOPs and 4 regulatory circulars. That makes about 3,100 clause-level chunks, in pgvector (Chapter 15), using the multilingual embedding model selected in Chapter 15's bake-off.

**Design choices, and the reasons you give Rajesh and Sunil:**
- **Clause-level chunks with a header** ("Arogya Plus Policy Wording v3, clause 3.1"), because adjusters cite clauses, and a citation must point to exactly one.
- **Version metadata from SharePoint and the document owners,** with `effective_from` and `effective_to`. The *default* filter is "current version." For claim-related questions, the filter is "in force on the admission date."
- **Permission filters** from Chapter 09, using iterative scans (Chapter 15).
- **Top 20 retrieved → top 5 passed** to the model (reranking arrives in Chapter 17).
- **Citation verification:** cited IDs must be in the retrieved set. Answers failing the check are regenerated once, then shown as "couldn't verify sources, please check the clause directly."

**The first evaluation** on Sunil's 120-question set (fictional figures):

| Metric | Result |
|---|---|
| recall@5 (gold clause in the top 5) | 0.88 |
| Answer correctness (expert-graded) | 0.81 |
| Citation accuracy | 0.95 |
| Correct refusals on "not in documents" questions | 9 of 12 |

**Error analysis** on the 23 incorrect answers, using the §6 taxonomy:

| Category | Count | Example |
|---|---|---|
| Retrieval miss | 9 | "Hernia waiting period?" matched "hernia" poorly; the clause lists "specified illnesses" |
| Query misunderstanding | 5 | Follow-ups like "and for my father?" lost the earlier policy context |
| Wrong version | 0 | (the version filter worked) |
| Context ignored | 4 | The model mixed the ICU clause's 2% into a room-rent answer |
| Parsing error | 3 | A co-payment table was flattened, and the rows misread |
| Missing knowledge | 2 | The question was about a product not yet in SharePoint |

The analysis gives you the plan for Chapter 17: hybrid keyword search and query rewriting for the 14 retrieval and query failures, table-aware parsing (Chapter 18) for the 3 parsing errors, and a groundedness check (Chapter 29) for the 4 context-ignored cases. You also send the 2 "missing knowledge" cases to the document owners as a content-gap report. Two of the questions turn out to be about a new rider whose wording was never published to SharePoint.

## Build spec: Baseline policy Q&A with citations

- **Goal:** a baseline RAG system with honest retrieval and generation metrics, ready to be improved in Chapter 17.
- **Stack:** Python 3.12; your `llmkit` (Chapter 05); pgvector (Chapter 15) or exact numpy search for small corpora; a multilingual embedding model (fastembed or sentence-transformers); FastAPI (Chapter 06) for the endpoint.
- **Inputs:** write a fictional policy corpus (at least 4 documents, 40+ clauses, with clause IDs), including **one superseded version with conflicting clauses**, plus at least 40 labelled questions (gold clause ID and expert answer), with some in a second language and some "not in documents."
- **Requirements:**
  1. Ingestion: parse into clause chunks with headers and metadata (doc ID, version, effective dates, language, access group), store the embedding model ID, and keep it idempotent and incremental.
  2. Three chunking strategies, switchable by config (clause, recursive, fixed with overlap).
  3. Query: version and permission filters before ranking; top-20 → top-5; context assembly within a token budget (Chapter 13).
  4. Generation with clause-ID citations; citation verification; an explicit "not found" response.
  5. Evaluation scripts: recall@1/3/5 and top-chunk precision per strategy; superseded-version hits with and without the filter; answer correctness, citation accuracy and refusal quality (an LLM judge or a manual CSV).
  6. Failure labelling: a CSV of failed cases with a §6 category per case.
- **Acceptance criteria:**
  - [ ] A results table for the three chunking strategies, with recall *and* precision, plus your measured numbers
  - [ ] The superseded-version experiment, showing the effect of the version filter
  - [ ] Citation verification blocks answers citing non-retrieved IDs (a unit test with a fake LLM)
  - [ ] A refusal test: "not in documents" questions get the not-found response
  - [ ] A failure-category breakdown of your incorrect answers, with the top fix identified
- **Stretch:** add contextual headers generated by an LLM (Anthropic's contextual retrieval idea) and measure the change in recall@k on a larger corpus with many similar clauses.

**Hand this to your coding agent:**
```text
Build `rag/` (Python 3.12) using my `llmkit` and `fastembed`. corpus/: Markdown policy wordings with front matter
{doc_id, title, version, effective_from, effective_to|null, access_group, language}; clauses as "## <clause_id> <title>".
ingest.py: parse into chunks by strategy (clause | recursive(max_tokens) | fixed(words, overlap)); prepend header
"<title> <version>, clause <id>:" for clause chunks; store chunks + metadata + embedding_model in pgvector (or a
numpy store for small corpora); idempotent on content hash. retrieve.py: filters (current-only or in-force-on-date,
access groups) applied before ranking; top-20 -> top-5. answer.py: prompt with documents first, question last, rules
(answer only from documents; cite [<doc_id> <clause_id>]; say "Not found in policy documents" if unsupported); verify
every cited ID is in the retrieved set, else regenerate once, else return a 'could not verify' message. eval/: recall@k
and top-chunk precision per strategy, superseded-hit counts with/without filter, answer/citation/refusal scoring from
labels.csv, and failures.csv with a category column. Tests with FakeLLM for citation verification and refusals.
```

## Mental game

Baseline RAG is where FDEs most often fall in love with a demo. Resist the pull. The moment a demo works, ask the uncomfortable questions: what happens with the old version of this document, with a branch user's permissions, with a Marathi question, with a question the documents don't answer? Building the failure taxonomy into your weekly routine keeps you honest, and it gives the customer something more valuable than a polished demo: a clear, measured path to production quality.

## Interview corner

1. **"Design a RAG system over 10,000 PDFs."**
   *Testing:* end-to-end design.
   *Outline:* classify the questions first; ingestion (parsing including tables, metadata such as versions and ACLs, structure-aware chunking, a multilingual embedding model, hybrid index); query (understanding and rewriting, filters before ranking, retrieve and rerank, a token-budgeted context); generation with citations and verification; refusal; evaluation (retrieval and generation metrics, separately); operations (incremental sync, freshness, re-embedding).

2. **"When would you use RAG instead of fine-tuning?"**
   *Testing:* the trade-off.
   *Outline:* RAG for private, changing knowledge that needs citations and permissions; fine-tuning for format, style or skills, or for cost and latency on narrow tasks (Chapter 19). They often combine. Fine-tuning doesn't give provenance or easy updates.

3. **"How do you choose a chunking strategy?"**
   *Testing:* evidence-driven design.
   *Outline:* follow document structure where it exists; recursive splitting otherwise; respect the embedding input limit; add headers; measure recall *and* precision on labelled queries (recall alone favours big chunks). Mention published evaluations (Chroma: up to 9% recall difference; Anthropic's contextual retrieval results).

4. **"The assistant answered with an outdated policy rule. What happened, and how do you prevent it?"**
   *Testing:* version-aware retrieval.
   *Outline:* superseded documents were in the index without version filtering, or the version metadata was wrong. Fix it with version and effective-date metadata, a default current-version filter, in-force-on-date filtering for claims, deletion or flagging of superseded chunks, and an eval case per known supersession.

5. **"How do you make answers verifiable?"**
   *Testing:* grounding and citations.
   *Outline:* chunk IDs as citations; provider citation features where available; verify that cited IDs are in the retrieved set; groundedness checks for high-stakes claims; show sources linked to the originals; explicit refusals when the evidence is missing.

6. **"Retrieval quality is poor. Walk me through how you'd debug it."** (Chapter 17 goes deeper.)
   *Testing:* a diagnostic method.
   *Outline:* label failures with the taxonomy; check rows returned and filters; check recall@k against gold labels; inspect chunking (precision, splits); test the embedding model per language; try hybrid search and reranking; check parsing of tables and numbers; check index freshness.

## Checklist

- [ ] I classify expected questions (lookup, aggregate, multi-hop, structured) before choosing RAG.
- [ ] My ingestion attaches version, effective-date, permission and language metadata to every chunk.
- [ ] I've compared chunking strategies with recall *and* precision on labelled queries.
- [ ] My retrieval filters to current or in-force versions and the user's permissions, before ranking.
- [ ] My answers cite chunk IDs, and citations are verified in code. "Not found" is a valid answer.
- [ ] I label failures with the ten-category taxonomy, and choose fixes from the counts.
- [ ] I measure retrieval and generation separately.

## Key takeaways

- **RAG keeps knowledge outside the model**, updatable, permission-aware and citable. That's why it's the default for "answer from our documents."
- **Ingestion decides quality:** parsing, metadata (especially versions and permissions) and chunking.
- **Chunk along structure, and measure precision as well as recall.** In our test, fixed windows matched clause chunks on recall, at less than half the precision.
- **Filter out superseded versions:** in our test that removed 4 of 25 outdated answers and lifted recall@1 from 0.80 to 0.96.
- **Answer only from evidence, cite by ID, verify citations, and refuse when evidence is missing.**
- **Use the failure taxonomy.** Most failures are retrieval and data problems, not prompt problems.
- **Evaluate retrieval and generation separately**, so you know which half to fix.

## Answers to "Pause and think"

**(1) "2%" cited to a clause that says 1%.** Possible categories: **wrong version** (the superseded v2 clause 3.1, "2 percent," was retrieved, and the model cited the v3 ID it was told to use); **context ignored**, or **mixing** (the ICU clause 3.2 says "2 percent," and the model blended the two); **bad citation** (the cited ID doesn't support the claim); a **parsing error** (if the numbers were garbled). Check first: **the retrieved chunks for that query in the trace.** Was v2 3.1 or v3 3.2 among them? That separates a retrieval and version problem from a generation problem in one look. Then add a groundedness check that verifies the cited clause contains the stated figure.

## What's next

Chapter 17 takes this baseline and improves it with evidence: hybrid keyword + vector search, reranking, query rewriting, contextual chunks, agentic retrieval, and when long context or graph-based retrieval is worth it. Each step is measured, one change at a time.

## Sources

- [Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (NeurIPS 2020), arXiv 2005.11401](https://arxiv.org/abs/2005.11401): parametric and non-parametric memory, provenance and updating knowledge as open problems, more specific and factual generation than a parametric-only baseline. Read this session.
- [Anthropic Engineering, "Introducing Contextual Retrieval" (19 Sep 2024)](https://www.anthropic.com/engineering/contextual-retrieval): contextual embeddings and contextual BM25; 35% / 49% / 67% reductions in the top-20 retrieval failure rate (5.7% → 3.7% / 2.9% / 1.9%); the 1 − recall@20 metric. Read this session.
- [Chroma, "Evaluating Chunking Strategies for Retrieval" (Smith & Troynikov, 3 Jul 2024)](https://www.trychroma.com/research/evaluating-chunking): up to 9% recall differences; poor default settings; recursive splitting performing well when parametrised (200 tokens, no overlap); precision and IoU metrics. Read this session (main results verbatim; conclusions summarised).
- [Anthropic, "Citations" docs](https://platform.claude.com/docs/en/build-with-claude/citations.md): citation types (character, page, content-block locations), guaranteed valid pointers, better quote relevance than prompt-based approaches in Anthropic's evaluations, incompatibility with structured outputs. Read this session (parts from a summary ⚠ Verify).
- **Measurements (this session):** a self-written fictional corpus (4 documents; 22 clause chunks, including 3 conflicting clauses in a superseded version) and 25 labelled questions (19 English, 3 Hindi, 2 Marathi, 1 Hinglish); embeddings with `intfloat/multilingual-e5-large` via fastembed 0.9.1, exact cosine search in numpy; Python 3.14.6. Results as in §3. Hit-matching for window chunks counted any word overlap with the gold clause (lenient), which is why precision is reported alongside.
