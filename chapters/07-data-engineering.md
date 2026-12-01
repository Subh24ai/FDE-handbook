# Chapter 07: Data Engineering for AI Engineers

> **In one minute:** Every AI engagement is a data engagement in disguise. The model is the same for every customer; the customer's data is what makes the system useful, and it's also what makes it hard. Enterprise data is spread across old databases, file shares, inboxes and scanned paper. It's duplicated, incomplete, inconsistent, out of date and full of personal information. This chapter gives you the data skills an FDE needs: assessing data readiness, writing SQL that answers real questions (including window functions), modelling data at the right grain, loading it incrementally and idempotently, checking its quality before anything downstream trusts it, detecting and masking personal data (including Indian identifiers such as Aadhaar and PAN), connecting safely to enterprise systems, and writing data contracts with the people who own the sources. All code was run on DuckDB 2.0.1 and Polars 2.2.0.

**You will be able to:**
- Assess a customer's data readiness with five questions before promising anything.
- Write SQL with CTEs and window functions to get the latest state, deduplicate and measure durations.
- Design incremental, idempotent loads, and know when change data capture is worth it.
- Put automated quality checks at the ingestion gate, and decide between quarantining and failing.
- Detect and mask personal data, knowing the limits of each technique.

**Key terms:**
- **Data readiness:** whether the data for a use case exists, is accessible, is good enough, is fresh enough, and may legally be used.
- **Grain:** what one row represents (one claim, one claim event, one bill line).
- **ETL / ELT:** Extract-Transform-Load (transform before storing) vs Extract-Load-Transform (store raw, then transform).
- **Incremental load / watermark:** loading only records changed since the last run, tracked by a stored high-water mark (a timestamp or ID).
- **Change data capture (CDC):** streaming row-level changes from a database's change log.
- **Window function:** a calculation across a set of rows related to the current row, without collapsing them into one.
- **Data quality dimensions:** completeness, validity, uniqueness, consistency, timeliness, accuracy.
- **PII:** personally identifiable information, any data that identifies, or can be linked to, a person.
- **Pseudonymisation / tokenisation:** replacing an identifier with a stand-in that can be reversed only with a separately protected key or vault.
- **Data contract:** an agreement between a data producer and its consumers on schema, meaning, quality, freshness and ownership.

## Mind map

```mermaid
mindmap
  root((Data engineering for AI))
    Readiness
      Exists
      Accessible
      Good enough
      Fresh enough
      Allowed
    SQL
      Joins and fan-out
      CTEs
      Window functions
      Latest state pattern
    Modelling
      Grain
      Events vs state
      Document metadata for RAG
    Movement
      ETL vs ELT
      Batch vs streaming
      Incremental with watermarks
      CDC
      Idempotent upserts
    Quality
      Six dimensions
      Checks at the gate
      Quarantine vs fail
    Personal data
      Detect regex NER LLM
      Mask redact tokenise
      Before index logs and LLM
    Connectors
      Read-only least privilege
      Respect source load
    Contracts
      Schema and meaning
      SLAs and owners
```

## Why this matters for an FDE

Chapter 02 quoted Gartner's prediction that at least 30% of GenAI projects would be abandoned after proof of concept, and *poor data quality* was the first reason on its list. In the field, data problems surface in a predictable order:

1. **Week 1:** "We have all the data." (They have *some* of it, in several places.)
2. **Week 2:** "Access is being arranged." (Chapter 41.)
3. **Week 3:** The first extract arrives: duplicate rows, missing keys, three date formats, free-text fields holding structured data, and personal data everywhere.
4. **Week 4:** Someone discovers that the "policy wording" documents include superseded versions with no marker (Chapter 03's worked example).

An FDE who can handle this quickly, and explain it clearly to the data owner, is worth more than one who knows ten more model tricks. And for AI specifically, data problems are *amplified*. A RAG system confidently quotes the stale document. An extraction model learns from mislabelled examples. A chatbot leaks the Aadhaar number someone pasted into a claim note.

> **Common misconception:** "LLMs handle messy data, so we don't need data engineering." → LLMs tolerate messy *text*. They don't fix duplicate records, wrong versions, missing joins or permission errors, and they can't refuse to use data they should never have seen. Data engineering decides what the model is allowed to see and whether it's correct.

## 1. Data readiness: five questions before you promise anything

**Core idea:** for each use case, answer five questions about its data before committing to a timeline.

| # | Question | What you're looking for | Typical red flag |
|---|---|---|---|
| 1 | **Does it exist?** | The data actually records what the use case needs | "Adjusters decide that in their heads", or on paper only |
| 2 | **Can we get it?** | A technical path (API, extract, replica) and an approval path | No API; extracts need a 6-week change request |
| 3 | **Is it good enough?** | Completeness, validity and duplicates measured on a real sample | 20% of records missing the join key |
| 4 | **Is it fresh enough?** | Update frequency vs what the use case needs | Nightly batch for a use case that needs minutes |
| 5 | **Are we allowed to use it?** | A legal basis, consent and purpose; data residency; who must approve (Chapter 33) | Health data, no approval yet from compliance |

**Worked example.** "Triage claims automatically" needs: claim records (exist, in the core system), documents (exist, on a file server), policy wordings (exist, in SharePoint, versioning unclear), and past adjuster decisions as ground truth (they exist only as free-text notes). Question 3 for the decisions is the risk: if past decisions aren't recorded in a usable form, you can't build an evaluation set (Chapter 27) without labelling work by experts. That's a scoping item, not a surprise in week 6.

**So what.** Put the readiness table in your discovery summary (Chapter 38), one row per data source, with an owner for each red flag. It's the most concrete way to turn "data quality risk" into tasks.

## 2. SQL: still the FDE's most-used language

**Core idea:** most enterprise data questions are answered in SQL, often against a system you've never seen before, so fluency with joins, CTEs and window functions pays off every week.

**Intuition.** SQL is the common language of enterprise data. Even when the customer's data lives in five systems, the fastest way to understand any one of them is usually a SQL client and an hour of careful queries.

**Precision. Three patterns come up constantly:**

**(a) Joins and the fan-out trap.** Joining a claims table to a bill-lines table multiplies claim rows by the number of lines. Summing the claim amount after that join double-counts. Before trusting any aggregate, check the row counts before and after each join, and aggregate at the right grain *first*.

**(b) CTEs (`WITH` clauses)** name intermediate steps, so complex queries become readable and testable piece by piece. That matters when you hand them to the customer's analysts.

**(c) Window functions.** PostgreSQL's documentation defines a window function as one that "performs a calculation across a set of table rows that are somehow related to the current row" ([PostgreSQL docs](https://www.postgresql.org/docs/current/tutorial-window.html)). Unlike `GROUP BY`, it keeps every row. That makes it ideal for "latest version", "rank within group" and "time since first event."

Here's the **latest-state pattern**, which we ran on DuckDB 2.0.1 over a small claim-events table that included a duplicate row from a retried extract:

```sql
WITH ranked AS (
  SELECT *,
         ROW_NUMBER() OVER (PARTITION BY claim_no ORDER BY event_ts DESC) AS rn,
         MIN(event_ts) OVER (PARTITION BY claim_no)                       AS first_ts
  FROM claim_events
)
SELECT claim_no, event_type AS latest_event, amount_inr,
       date_diff('day', first_ts, event_ts) AS days_open
FROM ranked
WHERE rn = 1;
```

The result had one row per claim: claim `SM-HC-0042` → latest event `amount_revised`, amount 45,100.00, 6 days after its first event; claim `SM-HC-0043` → `registered`, 0 days. A separate count found **1 exact duplicate** row. Note that `ROW_NUMBER` quietly picks one of two tied duplicates. That's acceptable here because they're identical, but with non-identical ties it would hide a data problem, so add a tie-breaker column, or check for ties explicitly.

**Local analysis tip.** DuckDB describes itself as "an analytical SQL database that can run in-process" ([DuckDB](https://duckdb.org/)). It can query CSV and Parquet extracts directly on your laptop, which makes it excellent for the first look at a customer extract, provided the data is allowed on your laptop at all (often it isn't; see §7). **Version note:** in DuckDB 2.0 our first draft failed because relation objects no longer support `fetchone()` (the error suggests `limit(1).fetchall()`, or you can execute the query on the connection instead). Libraries change; pin versions (Chapter 05).

**So what.** Keep a personal file of SQL patterns (latest state, dedup, gaps and islands, running totals, percentiles). In an FDE interview's SQL round, these patterns are most of what you'll be asked.

## 3. Data modelling: get the grain right

**Core idea:** decide what one row means before designing a table, a feature or a retrieval index. Most data bugs are grain bugs.

**Precision.**
- **Entities and keys.** Identify the business entities (policy, member, claim, document, bill line) and their *real* keys. Enterprise "keys" are often not unique: claim numbers reused across years, policy numbers with and without prefixes. Test uniqueness; don't assume it.
- **Events vs state.** An *event table* records what happened (`claim registered`, `documents received`, `amount revised`). A *state table* records the current situation (`claim status = under review`). Events let you reconstruct history and measure durations (turnaround time is an event calculation). State is what applications usually read. You often need both.
- **Model documents for AI explicitly.** For RAG, the "data model" is document metadata, and it's what makes retrieval correct:

| Field | Why it matters |
|---|---|
| `doc_id`, `source_system`, `source_uri` | Traceability and citations |
| `doc_type` (policy wording, SOP, circular) | Routing and filtering |
| `version`, `effective_from`, `effective_to`, `superseded_by` | Stops the model quoting outdated rules |
| `product_code`, `rider_codes` | Filters retrieval to the user's policy |
| `access_groups` | Permission-aware retrieval (Chapter 09) |
| `language` | Multilingual retrieval (Chapter 17) |
| `contains_pii`, `classification` | Masking and handling rules (§7, Chapter 33) |
| `content_hash`, `ingested_at` | Change detection and freshness |

**So what.** In the Sahyadri case from Chapter 03, the root cause of wrong answers was a missing `policy_number → wording_version` mapping. That's a data-modelling problem, not a prompt problem, and no prompt can fix it.

## 4. Moving data: ETL, ELT, incremental loads and CDC

**Core idea:** land raw data first, transform it in clear stages, load only what changed, and make every load safe to re-run.

```mermaid
flowchart LR
  S1[("Core claims DB")] -->|nightly incremental extract| L["Raw landing<br/>immutable, as received"]
  S2["TPA emails and attachments"] --> L
  S3["Scanned PDFs on file share"] --> L
  L --> Q{"Quality gate<br/>schema, validity, PII scan"}
  Q -->|pass| C["Clean layer<br/>typed, deduplicated, masked"]
  Q -->|fail| X["Quarantine<br/>with reasons"]
  C --> V["Serving layer<br/>tables for apps, chunks and metadata for RAG"]
  V --> AI["AI services"]
```

**Precision.**
- **ETL vs ELT.** Modern practice usually favours ELT: land the raw data unchanged, then transform it inside a warehouse or lakehouse. Keeping the raw copy lets you reprocess when you find a bug. For AI, there's one important exception: **personal data that must not be stored in clear text** may need masking *before* it lands in shared storage (§7). Agree this with compliance.
- **Batch vs streaming.** Most AI enterprise use cases are well served by batch (hourly or nightly). Streaming adds operational complexity, and is justified only when freshness genuinely changes the outcome (for example, fraud signals during a live claim).
- **Incremental loads with watermarks.** Store the highest `updated_at` (or ID) you've loaded. The next run extracts everything after it, with a small overlap window to catch late-arriving records. That works only if the source has a reliable update timestamp. Check whether it's actually updated on every change.
- **Change data capture.** Debezium describes itself as "an open source distributed platform for change data capture" that lets you "stream changes from your database" ([Debezium](https://debezium.io/), as of Nov 2026). CDC reads the database's change log, so it catches updates and deletes that timestamp-based extracts miss. But it needs database-level permissions and operational ownership that legacy-system owners often won't grant during a pilot.
- **Idempotent loads.** Every load must be safe to run twice (Chapter 06's principle again): **upsert by business key** rather than appending, and record load batches, so a re-run replaces a batch instead of duplicating it.
- **Deletes and right-to-erasure.** If a source record is deleted, or a person exercises a data-protection right (Chapter 33), your copies, including embeddings in a vector index, must be deleted too. Design for deletion from the start; retrofitting it into a vector store is painful.

**So what.** For a pilot, a nightly incremental extract with a watermark, a raw landing zone and idempotent upserts is usually right. Propose CDC only when freshness or delete-capture requirements justify the extra permissions.

> **Pause and think (1):** Your incremental extract filters on `updated_at > last_watermark`. Name two ways this can silently miss records.

## 5. DataFrames: pandas, Polars or SQL?

**Core idea:** choose the tool by data size and by who maintains the code, not by fashion.

| Tool | Strengths | Choose when |
|---|---|---|
| **SQL (warehouse or DuckDB)** | Declarative, scales, readable by analysts | Most joins, aggregations and window logic, especially if the customer's team knows SQL |
| **pandas** | Ubiquitous, huge ecosystem, everyone knows it | Small to medium data; quick exploration; the team's existing code |
| **Polars** | Polars calls itself "a blazingly fast DataFrame library… The core is written in Rust," and it uses "its query optimizer" to execute lazy queries efficiently, including an out-of-core streaming API ([Polars docs](https://docs.pola.rs/)) | Larger data on one machine; performance-sensitive pipelines; new code |
| **Spark / a lakehouse** | Distributed processing | Data that truly doesn't fit on one machine, or that is already in a lakehouse |

**So what.** For FDE work, "the customer's team can maintain it" beats "it's 3× faster" unless performance actually blocks the use case. When in doubt, push work into SQL in the customer's warehouse.

## 6. Data quality: check at the gate

**Core idea:** define quality rules explicitly, run them automatically at ingestion, and decide in advance what happens to bad records.

**Precision. Six dimensions**, each with an AI-relevant example:

| Dimension | Question | AI-relevant example check |
|---|---|---|
| **Completeness** | Is required data present? | Every claim has a policy number |
| **Validity** | Does it match the expected format and range? | Amount > 0; dates parse; PAN matches the official format |
| **Uniqueness** | Are there duplicates? | One row per `(claim_no, event_ts, event_type)` |
| **Consistency** | Does it agree across sources? | The claim amount in the core system matches the bill total extracted from documents |
| **Timeliness** | Is it fresh enough? | The latest extract is less than 26 hours old |
| **Accuracy** | Does it reflect reality? | A sample checked by an adjuster (needs humans, so it's measured periodically) |

Quality checks we ran in Polars 2.2.0 on a four-row sample with three deliberately bad rows:

```python
checks = df.select(
    pl.col("claim_no").is_null().sum().alias("null_claim_no"),
    (pl.col("amount_inr") <= 0).sum().alias("non_positive_amount"),
    pl.col("admit_date").str.to_date("%Y-%m-%d", strict=False).is_null().sum().alias("bad_dates"),
)
# -> {'null_claim_no': 1, 'non_positive_amount': 1, 'bad_dates': 1}
```

Each check caught its bad row, including the impossible date `2027-13-01`, which `strict=False` turned into a null instead of crashing.

**Quarantine or fail?**
- **Quarantine** bad records (store them, with the reasons, and continue with the good ones) when individual records are independent and partial data is still useful, as with most document ingestion.
- **Fail the whole load** when bad data signals a *systemic* problem: a schema change, more than an agreed share of records failing, or a missing file. Loading half a broken extract is worse than loading nothing.
- **Alert** in both cases, and report quality metrics over time. A rising null rate is often the first sign of an upstream change.

Validation libraries help you declare rules once: pandera (for DataFrames; [pandera docs](https://pandera.readthedocs.io/en/stable/), self-description not verified this session ⚠), Great Expectations, Soda, or dbt tests in SQL pipelines. The library matters less than having rules that are written down, run automatically and owned by someone.

**So what.** Share a weekly data-quality summary with the data owner, not just with your team. It turns "your data is bad" (an accusation) into "here are three fixable patterns, with counts" (a collaboration).

## 7. Personal data: detect, mask, minimise

**Core idea:** decide where personal data may flow, mask it before it reaches places it shouldn't (indexes, logs, prompts to external models), and remember that every detection method misses things.

**Intuition.** Treat personal data like cash in a bank. It moves only along approved routes, it's counted at every handover, and staff carry only what they need for the job.

**Precision.**

**What counts.** Beyond names, phone numbers and addresses, Indian enterprise data commonly contains:
- **Aadhaar**, which UIDAI describes as a 12-digit unique identification number. UIDAI's **masked Aadhaar** replaces the first 8 digits with "xxxx-xxxx", leaving only the last 4 visible ([UIDAI FAQ](https://uidai.gov.in/en/283-english-uk/faqs/aadhaar-online-services/e-aadhaar/1887-what-is-masked-aadhaar.html)).
- **PAN**, which the Income Tax Department describes as a ten-character alphanumeric number. Its fourth character represents the holder's status, for example "P" for an individual and "C" for a company, and the tenth is an alphabetic check character ([Income Tax India](https://wm.incometaxindia.gov.in/w/how-pan-is-formed-and-how-it-gets-its-unique-identity-)).
- **Health information** (diagnoses, treatments, hospital bills) in claims, which is especially sensitive.
- Bank account numbers, vehicle registrations, voter IDs and passport numbers.

How Indian law treats this data, under the Digital Personal Data Protection Act 2023 and its rules and the sector regulators, is the subject of Chapter 33. Here we deal with the engineering.

**Detection methods, and their limits:**

| Method | Good at | Misses |
|---|---|---|
| **Patterns (regex) plus checksums** | Structured IDs: PAN, Aadhaar, phone numbers, emails | Variants, OCR errors, IDs split across lines; false positives on look-alike numbers |
| **Named-entity recognition (NER) tools** | Names, locations, organisations in free text | Domain-specific or code-mixed text (Hinglish, Marathi in Latin script) |
| **LLM-based detection** | Context ("my father's number is…"), unusual formats | Cost, latency, non-determinism; it means sending the data to a model, which must itself be allowed |

Microsoft Presidio, now documented at presidio.dataprivacystack.org, combines patterns, context and checksums, and lists Indian recognisers including `IN_AADHAAR` and `IN_PAN`. Its documentation is admirably honest: "there is no guarantee that Presidio will find all sensitive information" ([Presidio docs](https://presidio.dataprivacystack.org/supported_entities/)). One more lesson from checking it: as of this session, Presidio's entity table describes PAN as a "12 character" identifier, which conflicts with the Income Tax Department's ten-character definition. **Verify identifier formats against the official issuer, not a library's description.**

**A masking pattern we ran** (on fake identifiers):

```python
PAN = re.compile(r"\b[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]\b")   # 4th char = holder status
AADHAAR = re.compile(r"\b(\d{4})[ -]?(\d{4})[ -]?(\d{4})\b")

def mask(text: str) -> str:
    text = PAN.sub("[PAN]", text)
    return AADHAAR.sub(lambda m: f"XXXX-XXXX-{m.group(3)}", text)   # keep last 4, UIDAI-style

mask("Insured PAN ABCPE1234F, Aadhaar 2345 6789 0123, policy 1234 refund.")
# -> 'Insured PAN [PAN], Aadhaar XXXX-XXXX-0123, policy 1234 refund.'
```

**Be honest about this pattern's limits.** The Aadhaar regex will also mask *any* 12-digit number (an account number, a long reference ID). That's a false positive, which is usually acceptable for masking but not for counting. And it will miss an Aadhaar number broken across a line by OCR. Production detection adds checksum validation (Presidio's Aadhaar recogniser uses a checksum), context words ("Aadhaar", "UID"), and measured precision and recall on a labelled sample from the customer's own documents.

**Masking strategies:**

| Strategy | Reversible? | Keeps usefulness | Use for |
|---|---|---|---|
| **Redaction** (`[PAN]`) | No | Low | Text going to external models, logs, analytics |
| **Partial masking** (`XXXX-XXXX-0123`) | No | Medium (enough to confirm with a customer) | Display to staff; matches the UIDAI masked format |
| **Tokenisation / pseudonymisation** (`TKN_8f3a…` → vault) | Yes, with vault access | High (joins still work) | Pipelines that need to link records without exposing IDs |
| **Salted hashing** | No (but guessable for small ID spaces without a secret) | Joins only | Deduplication and matching |
| **Synthetic data** | No | Varies | Development, demos, test fixtures |

**Where to mask (the flow matters most):**
1. Before data goes into a **vector index** that many users can query.
2. Before **logs** (Chapter 05) and traces (Chapter 28).
3. Before **prompts to any model** that isn't approved for that data class.
4. Before data leaves the **customer's environment**, including onto your laptop.
5. Keep the reversible vault (if any) under the customer's control, with audited access.

**So what.** Measure your PII detection like any model: build a small labelled sample from real (approved) documents and report precision and recall. "We mask PII" is a claim; "our masking catches X of Y labelled Aadhaar numbers on a 200-document sample" is evidence. Security and compliance reviewers (Chapters 30 and 33) will ask for exactly that.

> **Common misconception:** "We'll mask PII, so we're compliant." → Masking is one control. Compliance also covers purpose, consent, retention, access, residency and deletion (Chapter 33). And masking that misses some PII is a leak. Measure it.

## 8. Connecting to enterprise sources safely

**Core idea:** connect as a polite guest: read-only, least privilege, gentle on the source system, and fully auditable.

- **Databases:** ask for a **read replica** or a scheduled extract, not access to the production primary. Use a dedicated read-only account scoped to the tables you need. Agree query windows, because a heavy analytical query at 11 a.m. on the claims database will make you unpopular quickly.
- **File shares and object storage:** read through a service identity with access to specific folders. Record file hashes so re-runs are idempotent.
- **SharePoint / Microsoft 365:** use the official APIs (for example Microsoft Graph), through an app registration the customer approves. Respect throttling. Capture document permissions alongside content, for permission-aware retrieval (Chapter 09).
- **Email:** use a dedicated mailbox, rather than access to people's inboxes. Parse attachments (PDFs, images, `.msg` files); treat every attachment as untrusted input (Chapter 30).
- **CRMs and SaaS tools:** official APIs with scoped tokens; mind rate limits and API quotas.
- **Everywhere:** log what you accessed, when, and why. Never copy data outside the approved environment. Treat credentials per Chapter 05.

## 9. Data contracts: agree before you depend

**Core idea:** write down what you expect from each data source, and get the owner to agree, so changes are negotiated rather than discovered.

**Precision.** The Open Data Contract Standard (ODCS, from the Bitol project) defines "the keys and values expected in a YAML data contract," and says a contract "should be **platform agnostic**" ([ODCS](https://bitol-io.github.io/open-data-contract-standard/latest/)). You don't need a formal standard to get the value. A one-page contract per source covers:

| Section | Contents |
|---|---|
| Ownership | The producer team and named owner; the consumer (your service) |
| Schema | Fields, types, keys, allowed values |
| Semantics | What each important field *means* ("amount = claimed amount before deductions") |
| Quality | The rules from §6, with thresholds |
| Freshness | Delivery schedule; the maximum acceptable delay |
| Classification | Which fields are personal or sensitive; the masking rules |
| Change process | How schema changes are announced (for example 2 weeks' notice) |

**So what.** A data contract is also a stakeholder tool. It names an owner for every data dependency, which is exactly what you need when the extract silently changes at 2 a.m. in week 7.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Transform order | **ELT** (land raw, transform later) | ETL (transform before storing) | Raw data may be stored in the target environment | Sensitive fields must be masked before any storage | ETL loses reprocessing ability; ELT may store PII where it shouldn't be |
| Change capture | **Watermark incremental** | CDC | Reliable update timestamps; a pilot; no log access | Deletes matter, freshness is critical, the owner approves log access | Missed updates and deletes vs heavy permissions and operations |
| Processing tool | **SQL in the customer's warehouse** | Python DataFrames | Joins and aggregations; analysts will maintain it | Complex parsing, ML features, documents | Logic stuck where the customer can't maintain it |
| Bad records | **Quarantine** | Fail the load | Independent records; partial data is useful | A systemic issue, such as a schema change or a high failure rate | Silent partial loads, or blocked pipelines over one bad row |
| PII handling | **Redact** | Tokenise | Data leaves the trust boundary; no need to re-identify | Records must be linked or re-identified by authorised staff | Lost utility, or a vault becoming a new high-value target |
| PII detection | **Patterns + checksums + context** | LLM-based | Structured IDs at volume | Free text with contextual PII, and the model is approved for the data | Missed PII; or cost and latency, plus a new data flow to approve |

## Sahyadri Mutual: three sources, one claim

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 2 of discovery. To triage a health claim, the system needs to bring together three sources:

1. **Core claims system:** an on-prem database behind the green-screen application. No API. Deepak (Sahyadri IT) offers a nightly CSV extract of claim headers and events from a read replica. CDC isn't allowed: the database team won't grant log access during a pilot.
2. **TPA emails:** third-party administrators email claim documents to a shared mailbox. Some send PDFs, some send phone photos of bills, and one sends ZIP files.
3. **File server:** scanned discharge summaries and KYC copies, in folders named by claim number. Mostly.

You run the readiness check, and the first extract gives you numbers to work with (fictional):
- **Uniqueness:** 2.1% of event rows are exact duplicates. Deepak recognises the cause: the extract job reruns after a failure and appends.
- **Completeness:** 3.4% of claims have no policy number in the header. They're findable only from documents.
- **Consistency:** in a sample of 200 claims, the claimed amount in the header differs from the hospital bill total in 9 cases. Sunil explains that 6 of them are legitimate revisions, recorded only in adjuster notes.
- **Personal data:** Aadhaar numbers appear in free-text claim notes, which is not where anyone expected them, alongside diagnoses in discharge summaries.

Your design, agreed with Deepak and Farah (compliance):
- A **landing zone in Sahyadri's Azure tenant** (India region), so raw data never leaves their environment, and nothing goes to your laptop.
- A **nightly watermark extract with a 2-day overlap**, loaded by **upsert on (claim_no, event_ts, event_type)**, so reruns can't create duplicates any more.
- A **quality gate**: any record with a missing key or an invalid amount or date is quarantined with its reasons. If more than 5% of records fail, or the schema changes, the whole load fails (fictional thresholds).
- **PII masking before indexing and logging**: Aadhaar is partially masked UIDAI-style for adjuster display, and redacted entirely in anything sent to the model. The masking has a measured recall on 300 labelled notes, which Farah asked for.
- A **one-page data contract** for the claims extract, with Deepak as owner and two weeks' notice for schema changes.

When you present the quality numbers at the weekly sync, Rajesh is surprised by the duplicates, then relieved: they explain a reporting discrepancy his team had argued about for months. **Data work done well earns trust beyond your own project.**

## Build spec: Ingestion pipeline with quality gate and PII masking

- **Goal:** build a small but production-shaped ingestion pipeline that later chapters' RAG and extraction builds will read from.
- **Stack:** Python 3.12, DuckDB (or Postgres), Polars or pandas, Presidio (or your own recognisers), pydantic for configuration, pytest. Optionally dbt for SQL transforms.
- **Inputs (real or synthetic, never real personal data):** (a) a synthetic "claims events" CSV you generate, with planted duplicates, missing keys and bad dates; (b) 30 synthetic notes containing fake PAN and Aadhaar-format numbers, phone numbers and names, including tricky cases (numbers split across lines, 12-digit account numbers, Hinglish text); (c) 10 public-domain documents.
- **Requirements:**
  1. A raw landing area (immutable files, with a load-batch ID).
  2. Incremental load with a watermark and an overlap window; idempotent upsert by business key.
  3. A quality gate with at least 8 rules across the six dimensions; quarantine with reasons; fail the whole load past a configurable threshold.
  4. PII detection and masking with three strategies (redact, partial mask, tokenise with a local vault table).
  5. A document metadata table with the fields from §3.
  6. A run report: rows in / loaded / quarantined by reason; PII found by type; duration.
- **Acceptance criteria:**
  - [ ] Running the pipeline twice on the same input produces identical tables, with no duplicates (a test)
  - [ ] Each planted defect is caught by a named rule (a test per rule)
  - [ ] A schema change (a renamed column) fails the load with a clear error, instead of loading nulls
  - [ ] **PII evaluation:** hand-label the 30 notes, then report the precision and recall of your masking per entity type in the README, including at least one false positive and one false negative you found, and why they happened
  - [ ] No unmasked identifier appears in logs (a test that scans the log output)
- **Stretch:** add a deletion workflow. Given a member ID, remove their records from every table, including a toy vector index, and prove it with a test.

**Hand this to your coding agent:**
```text
Build `ingest/` (Python 3.12, DuckDB, polars, pydantic, pytest). 1) generate_synthetic.py: claims_events.csv with
planted defects (2% exact dups, 3% null claim_no, invalid dates like 2027-13-01, negative amounts) and notes.txt
files containing FAKE PAN/Aadhaar-format numbers, phones, names, plus tricky cases (split numbers, 12-digit account
numbers, Hinglish). 2) land.py: copy inputs into raw/<batch_id>/ unchanged and record the batch. 3) load.py: incremental
load using a watermark (max event_ts) with an overlap of N days; upsert into claim_events on (claim_no, event_ts,
event_type). 4) quality.py: declarative rules (completeness, validity, uniqueness, consistency, timeliness) ->
quarantine table with rule_id + reason; fail the whole batch if failure rate > threshold or schema differs from
the expected schema. 5) pii.py: recognisers for PAN (regex [A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]), Aadhaar-format
(12 digits with optional separators + context words; optional checksum validation), phone, email; strategies
redact | partial (XXXX-XXXX-last4) | tokenise (vault table with random tokens). 6) report.py: run summary JSON.
Tests: idempotency (run twice -> identical), one test per quality rule, schema-change failure, no PII in captured
logs, and an eval script computing precision/recall per entity against labels.csv.
```

## Mental game

Data work is unglamorous and decisive. You'll spend hours on duplicates and date formats while others talk about agents. Remember Chapter 03's habit: "no task is beneath them." The FDE who finds the duplicate-row bug, explains it kindly to the data owner, and fixes it for good builds more trust in a week than a dazzling demo builds in a month, and the system that follows is the one that actually works.

## Interview corner

1. **"The customer's data is dirty and incomplete. What do you do?"**
   *Testing:* a structured, pragmatic approach.
   *Outline:* measure first, with the six dimensions on a real sample; classify issues as fixable at the source, fixable in the pipeline, or needing a change in scope; quarantine vs fail rules; share the numbers with the data owner; agree a data contract; adjust the use case if the data can't support it (readiness question 3).

2. **"Write a query that returns the latest status of each claim and how many days it has been open."** (A typical SQL round.)
   *Testing:* window functions.
   *Outline:* a CTE with `ROW_NUMBER() OVER (PARTITION BY claim_no ORDER BY event_ts DESC)` and `MIN(event_ts) OVER (PARTITION BY claim_no)`; filter `rn = 1`; compute the day difference; mention tie-breakers and duplicates.

3. **"How would you keep a RAG index in sync with a document store that changes daily?"**
   *Testing:* incremental thinking.
   *Outline:* detect changes with content hashes and modified timestamps (or the source's change API); re-embed only changed documents; handle deletes and supersession (version metadata, `effective_to`); keep loads idempotent; track freshness lag as a metric; plan for right-to-erasure deletes.

4. **"How do you handle PII when building an LLM application for an Indian bank or insurer?"**
   *Testing:* privacy engineering.
   *Outline:* map the data flows; mask before indexes, logs and external prompts; choose a strategy (redact / partial / tokenise) per flow; detect with patterns, checksums and context, plus NER where needed; measure precision and recall on a labelled sample; keep the data in the customer's environment and region; point to Chapter 33 for legal requirements.

5. **"Watermark-based incremental loads or CDC?"**
   *Testing:* trade-off judgement.
   *Outline:* watermarks are simple and need few permissions, but miss deletes and depend on reliable timestamps. CDC captures every change, including deletes, but needs log access and has operational overhead. For a pilot, use watermarks with an overlap window; move to CDC when freshness or deletes demand it and the owner agrees.

6. **"What is a data contract, and why would an FDE care?"**
   *Testing:* stakeholder-aware engineering.
   *Outline:* an agreement on schema, meaning, quality, freshness, classification and change process, with named owners. FDEs depend on sources they don't own. Contracts turn silent breakage into negotiated change, and they put an owner's name on every dependency.

## Checklist

- [ ] I can run the five-question readiness check on a use case's data sources.
- [ ] I can write the latest-state, dedup and duration patterns in SQL from memory.
- [ ] I can state the grain of every table I build, and spot fan-out in joins.
- [ ] My loads are incremental, overlap-safe and idempotent.
- [ ] I can design quality rules across the six dimensions, and choose quarantine or fail.
- [ ] I can explain three PII masking strategies and where in the flow to apply each.
- [ ] I've measured the precision and recall of my PII detection on labelled data.
- [ ] I've written a one-page data contract for a source.

## Key takeaways

- **Every AI engagement is a data engagement.** Poor data quality is among the top reasons analysts give for abandoned AI projects.
- Run the **five readiness questions** (exists, accessible, good enough, fresh enough, allowed) before promising timelines.
- **SQL with CTEs and window functions** answers most enterprise data questions. Watch for fan-out and ties.
- **Get the grain right**, and model document metadata (versions, effective dates, permissions) explicitly for RAG.
- **Land raw, load incrementally, upsert idempotently, design for deletes.** Use CDC only when it's justified.
- **Check quality at the gate**, and decide between quarantine and fail in advance. Share the numbers with the data owner.
- **Mask personal data before indexes, logs and external prompts.** Verify identifier formats against the official issuer, and measure detection, because every method misses something.

## Answers to "Pause and think"

**(1) How a watermark extract can miss records.** (a) **Late-arriving or back-dated records:** a row committed after your extract ran, but with an `updated_at` earlier than your stored watermark, is skipped forever. The overlap window exists to catch these. (b) **Updates that don't touch `updated_at`:** some applications or bulk fixes modify rows without updating the timestamp. (c) **Hard deletes:** a deleted row simply disappears, with nothing for the filter to find. (d) **Clock and time-zone mismatches** between the source and the extract job.

## What's next

Chapter 08 takes your services and pipelines into the customer's cloud: containers, infrastructure as code, CI/CD, networking with private endpoints, and the deployment models (SaaS, VPC, on-prem, air-gapped) that decide where an AI system is allowed to run.

## Sources

- [PostgreSQL documentation, "Window Functions" tutorial](https://www.postgresql.org/docs/current/tutorial-window.html): the definition of a window function. Read this session (PostgreSQL 19 docs).
- [DuckDB](https://duckdb.org/): "An analytical SQL database that can run in-process"; DuckDB 2.0.1 LTS current. Read this session.
- [Polars documentation](https://docs.pola.rs/): self-description, query optimiser, out-of-core streaming API. Read this session.
- [Debezium](https://debezium.io/): "an open source distributed platform for change data capture"; latest stable 3.7.1.Final. Read this session.
- [Open Data Contract Standard (Bitol)](https://bitol-io.github.io/open-data-contract-standard/latest/): YAML data contract keys; platform-agnostic principle. Read this session.
- [pandera documentation](https://pandera.readthedocs.io/en/stable/): DataFrame validation library. ⚠ Its self-description wasn't captured verbatim this session; only the banner (v0.36.0) was read.
- [UIDAI FAQ, "What is Masked Aadhaar?"](https://uidai.gov.in/en/283-english-uk/faqs/aadhaar-online-services/e-aadhaar/1887-what-is-masked-aadhaar.html): masked Aadhaar replaces the first 8 digits with "xxxx-xxxx", showing the last 4; Aadhaar as a 12-digit number. Confirmed via search of uidai.gov.in this session (page content from search results) ⚠ Verify by opening the page.
- [Income Tax Department, "How PAN is formed and how it gets its unique identity"](https://wm.incometaxindia.gov.in/w/how-pan-is-formed-and-how-it-gets-its-unique-identity-): the ten-character PAN, the 4th character as holder status (P, C, H, A, B, G, J, L, F, T), the 10th as an alphabetic check character. Confirmed via search of incometaxindia.gov.in this session (page content from search results) ⚠ Verify by opening the page.
- [Presidio documentation, "Supported entities"](https://presidio.dataprivacystack.org/supported_entities/): Indian recognisers (IN_AADHAAR with pattern, context and checksum; IN_PAN; others), the "no guarantee" disclaimer, and the "12 character" PAN description that conflicts with the official definition. Read this session (the docs moved from microsoft.github.io/presidio).
- [Gartner prediction via THE Journal (Aug 2024)](https://thejournal.com/articles/2024/08/06/gartner-30-of-gen-ai-projects-will-be-abandoned.aspx): poor data quality as a leading reason for abandoned GenAI projects. Read this session (for Ch 02).
- **Code verification:** the SQL latest-state and duplicate-count queries ran on DuckDB 2.0.1; the quality checks ran on Polars 2.2.0; the PII masking regex ran on fake identifiers; all on Python 3.14.6 in this session, with outputs as shown. A first draft failed on DuckDB 2.0's removal of `fetchone()` on relations, and the fix is noted in §2.
