# Chapter 48: Interview Loop I: Coding, Debugging and Practical Builds

> **In one minute:** FDE interview loops test whether you can build working software under realistic conditions, not only whether you can solve puzzles. This chapter covers the technical rounds you're likely to meet: practical coding (APIs, messy data, clients with retries), debugging rounds (often on a broken system), take-home projects, and live "build an LLM feature in 60 minutes" sessions. It also covers how to think aloud, manage time, and follow each company's rules on AI tools, which differ by format. OpenAI's guide says some formats "intentionally allow" AI tools while "others are designed to assess your independent problem-solving without AI tools," and Anthropic asks candidates to complete take-homes "without Claude unless we indicate otherwise." The centrepiece is a debugging drill with real numbers. We planted bugs one at a time in a working retrieval pipeline. **Sorting similarity scores in the wrong direction** dropped recall@5 from **1.00 to 0.00**; an **off-by-one slice** dropped it to **0.18**; **removing the version filter** put a superseded policy clause at rank 1 for **4 of 22** questions; **dropping chunk headers** cut recall@1 from **0.82 to 0.59**. None of these raised an error. Only the "wrong embedding model" bug crashed. And one documented best practice (e5's query/passage prefixes) *lowered* recall@1 on this small corpus, a reminder to measure rather than recite.

**You will be able to:**
- Recognise the formats of FDE technical rounds, and prepare for each.
- Solve practical coding problems cleanly: parsing messy data, calling APIs robustly, validating, testing.
- Debug a broken AI system systematically, including silent failures that raise no errors.
- Plan and deliver a 60-minute live LLM build and a take-home project that impress.
- Think aloud, manage time, and follow the interview's rules on AI tools.

**Key terms:**
- **Practical coding round:** a problem resembling real work (data wrangling, API integration, small services) rather than abstract algorithm puzzles.
- **Pair coding:** coding with an interviewer who observes, asks questions and may give hints.
- **Debugging round:** fixing a provided broken program or system, often with tests or logs as clues.
- **Take-home:** a time-boxed project done on your own and reviewed afterwards, often followed by a discussion.
- **Silent failure:** a bug that produces wrong results without errors (Chapter 36's silent SQL errors).
- **Thinking aloud:** narrating your reasoning so the interviewer can follow and help.
- **Time box:** a fixed time limit you plan within, deciding in advance what to cut.

## Mind map

```mermaid
mindmap
  root((Technical rounds))
    Formats
      Pair coding
      Debugging
      Take home
      Live LLM build
    Practical coding
      Messy data
      API clients
      Validation
      Tests
    Debugging
      Reproduce
      Isolate
      Hypothesis
      Bisect
      Fix and test
      Silent failures
    Live build
      Clarify
      Skeleton
      Core path
      Tiny eval
      Explain trade offs
    Take home
      Scope
      Polish
      Write up
      Time honesty
    Conduct
      Think aloud
      Manage time
      AI tool rules
```

## Why this matters for an FDE

FDE work is building and fixing real systems with someone watching: in a customer's war room, on a call with their engineers, in a demo that breaks. Technical rounds simulate that. Interviewers look for code that works and reads well, a calm and systematic approach to problems, judgement about what to build first, and clear communication. OpenAI's guide lists what it generally looks for in engineering interviews: "well-designed solutions to the challenge, high-quality code," along with performance and test coverage ([OpenAI interview guide](https://openai.com/interview-guide/)).

The good news for engineers coming from practical GenAI work: many of these rounds reward exactly what this book's labs practised. Parsing real data, building with retries and validation, evaluating outputs, and debugging pipelines by measurement.

> **Common misconception:** "FDE interviews are LeetCode with a customer twist." → Formats vary by company and team, and some still include algorithmic questions. But many technical rounds for FDE and applied roles are practical: build a small feature, fix a broken system, ship a take-home. OpenAI's guide says skills assessments "may include: pair coding interviews, take-home projects, technical tests." Prepare for practical work first, and keep your algorithm basics warm.

## 1. The formats you'll meet

OpenAI describes its overall process as "Application and résumé review," "Introductory calls," "Skills-based assessment," "Final interviews," and "Decision," with finals that typically run "4–6 hours of final interviews with 4–6 people over 1–2 days" ([OpenAI interview guide](https://openai.com/interview-guide/)). Other companies differ, so ask your recruiter for the format of each round.

| Format | What it tests | Typical length | How to prepare |
|---|---|---|---|
| **Practical pair coding** | Clean, working code on a realistic task; communication | 45–60 min | Practise the problem types in §2, aloud, with a timer |
| **Debugging** | A systematic approach, reading unfamiliar code, finding silent bugs | 45–60 min | The drill in §3; read other people's code regularly |
| **Live LLM build** | Shipping an AI feature fast with sensible safeguards | 60–90 min | The plan in §4; a ready-to-use project template |
| **Take-home** | Scope, quality, evaluation, write-up | A few hours to a weekend (time-boxed) | §5; a README case-study template (Chapter 47) |
| **Algorithms** (some companies) | Data structures and complexity | 45 min | Keep the basics fresh: hashing, sorting, two pointers, BFS/DFS, heaps |

**AI tool rules differ by round, so ask.** OpenAI: "Expectations for AI and other tools vary by interview: some formats intentionally allow them," and "If you're unsure, please ask your recruiter before the interview." Anthropic's candidate guidance says take-homes should be completed "without Claude unless we indicate otherwise," and for live interviews, "This is all you–no AI assistance unless we indicate otherwise" ([Anthropic, candidate AI guidance](https://www.anthropic.com/candidate-ai-guidance), updated Jul 2025). When tools are allowed, show judgement in how you use them: review the output, test it, explain it. When they aren't, don't. Integrity is part of what's being assessed.

## 2. Practical coding: the problems that recur

**Typical problem types:**
- **Messy data:** parse a CSV or JSON export with inconsistent formats; deduplicate; validate; report rejects with reasons (Chapter 07).
- **API client:** call a paginated or rate-limited API; retries with backoff; timeouts; idempotency (Chapters 05, 06 and 32).
- **Small service:** a FastAPI endpoint with validation, an error model and a test (Chapter 06).
- **Text processing:** chunk documents, extract fields, normalise numbers and dates (Chapters 14, 16 and 18).
- **LLM plumbing:** structured output with a schema, validation and a repair-or-escalate path (Chapter 14).

**A worked example (run and tested this session, Python 3.14):** "Parse this claims export. Keep the latest row per claim, normalise IDs and amounts, and report rejected rows with reasons."

```python
from __future__ import annotations
import csv, io, re
from dataclasses import dataclass
from datetime import date

POLICY_RE = re.compile(r"^SM-POL-\d{6}$")

@dataclass(frozen=True)
class Claim:
    claim_no: str
    policy_no: str | None
    amount: int
    admitted: date

def parse_claims(text: str) -> tuple[list[Claim], list[tuple[int, str]]]:
    """Parse a messy claims CSV. Returns (valid claims, rejected rows with reasons). Keeps the latest row per claim_no."""
    good: dict[str, Claim] = {}
    rejected: list[tuple[int, str]] = []
    for i, row in enumerate(csv.DictReader(io.StringIO(text)), start=2):   # line 1 is the header
        claim_no = (row.get("claim_no") or "").strip().upper()
        if not claim_no:
            rejected.append((i, "missing claim_no")); continue
        pol = (row.get("policy_no") or "").strip().upper() or None
        if pol is not None and not POLICY_RE.match(pol):
            rejected.append((i, f"bad policy_no {pol!r}")); continue
        raw_amt = (row.get("amount") or "").replace(",", "").replace("₹", "").strip()
        if not raw_amt.isdigit():
            rejected.append((i, f"bad amount {row.get('amount')!r}")); continue
        try:
            admitted = date.fromisoformat((row.get("admitted") or "").strip())
        except ValueError:
            rejected.append((i, f"bad date {row.get('admitted')!r}")); continue
        good[claim_no] = Claim(claim_no, pol, int(raw_amt), admitted)       # later rows replace earlier ones
    return list(good.values()), rejected
```

On a seven-row sample with a duplicate claim, a lowercase ID, a rupee symbol, a quoted thousands separator, a bad policy number, a non-numeric amount, a non-ISO date and a missing ID, it returned the two valid claims (the duplicate resolved to the later amount, ₹32,100) and four rejected rows with reasons. The assertions pass.

**What interviewers notice in an answer like this:**
- **Clarifying questions first:** "Should the latest row win, or the first?" "Is a missing policy number allowed?" (Here it's allowed and kept as `None`, following Chapter 14's "unknown is better than invented".) "Which date formats appear?"
- **Rejects with reasons** rather than silently dropped rows. That's production thinking.
- **Types and small functions,** with readable names.
- **Tests or assertions** for the edge cases, written as you go.
- **Saying what you'd do next:** "In production I'd log reject counts per batch, alert above a threshold, and accept DD/MM/YYYY if the source uses it, after confirming with the data owner."

## 3. Debugging rounds, and the drill

**Core idea:** debugging is a method, not inspiration. Reproduce, observe, form a hypothesis, test it, fix it, and add a test so it stays fixed. In AI systems, the hardest bugs are **silent**: they return plausible wrong answers.

**The method, aloud:**
1. **Reproduce** with the smallest input that shows the problem.
2. **Observe:** read the logs, traces and intermediate outputs (Chapter 28). In RAG, print the retrieved chunk IDs and scores *before* blaming the model.
3. **Hypothesise:** name one cause and a check that would confirm or reject it.
4. **Bisect:** cut the pipeline in half (retrieval vs generation; data vs code; this commit vs the last) until the bug's location is clear.
5. **Fix and verify,** with a test that would have caught it.
6. **Say what else might be affected,** and how you'd prevent it next time.

**The drill: planted bugs and their measured effects.** We built a correct retrieval pipeline over Chapter 17's fictional policy corpus (with the superseded Arogya Plus v2 wording added), using multilingual-e5-large and 22 single-turn questions, then planted one bug at a time:

| Bug (one at a time) | Recall@1 | Recall@5 | Superseded clause at rank 1 | Error raised? | Symptom you'd see |
|---|---|---|---|---|---|
| None (correct pipeline) | 0.82 | 1.00 | 0/22 | n/a | n/a |
| Sort ascending (`argsort(s)` instead of `argsort(-s)`) | **0.00** | **0.00** | 0/22 | **No** | Irrelevant citations on every answer |
| Off-by-one slice (`[1:6]` instead of `[:5]`) | 0.14 | **0.18** | 0/22 | **No** | The "almost right" clause, rarely the best one |
| Version filter removed | 0.68 | 1.00 | **4/22** | **No** | Outdated limits quoted (Chapter 16's superseded-version failure) |
| Chunk text without headers (product/version/clause) | **0.59** | 0.86 | 0/22 | **No** | Right topic, wrong product |
| Missing e5 `query:`/`passage:` prefixes | 0.91 | 0.95 | 0/22 | No | Mixed: better rank 1, worse top 5 *on this corpus* |
| Context truncated to 300 characters before the LLM | n/a | n/a | n/a | **No** | Strict answer accuracy 15/22 vs 16/22 (a small effect here, because the answer usually sat in the first chunk) |
| Query embedded with a different model | n/a | n/a | n/a | **Yes** (`ValueError`) | Crash on the first query |

**What the drill teaches:**
- **Six of seven bugs were silent.** Only the dimension mismatch crashed. Write tests that check *behaviour*: a small labelled set with an expected top-1, and assertions that the retrieved IDs exist and are current.
- **Some bugs are catastrophic but easy to spot** if you look (ascending sort: every citation irrelevant). Others are subtle (headers missing: right topic, wrong product). That's why per-category evaluation matters (Chapter 17).
- **A "known best practice" can look wrong on a small set.** Removing e5's prefixes *raised* recall@1 here while lowering recall@5. In an interview, don't recite. Say "the model card recommends prefixes; on this 22-question set, here's what I measured; I'd check on a larger set before deciding."
- **The effect of a bug depends on the data.** Truncation barely mattered here because the answers sat in the first chunk. It would hurt badly for answers in the third chunk. Say what would make a bug matter more.

**A debugging checklist for LLM systems** (say it aloud in a round):
- Print the **retrieved IDs and scores** for a failing query (sorted the right way? the right versions? the right tenant? Chapter 35).
- Check the **final prompt** actually sent: truncation, the template, the history, the system prompt (Chapter 13).
- Check the **model and parameters**: name, temperature, max tokens; truncated outputs and parse failures (Chapter 30's 400-token truncation).
- Check **parsing and validation**: did a JSON parse fail silently? (Chapter 14.)
- Check **data freshness**: index build time and the document inventory (Chapter 28's missing Arogya Senior documents).
- Check **caches**: a stale or wrong cache key (Chapters 09 and 31).

## 4. The live "build an LLM feature in 60 minutes" round

**Core idea:** you can't build everything in 60 minutes. You can build one thin, working, safe path with a tiny evaluation, and explain what you'd do next. That's what interviewers want to see.

**A time plan:**

| Minutes | Do | Say |
|---|---|---|
| 0–5 | Clarify: the user, the input, the output, what "good" means, any constraints | "I'll build the happy path with structured output and a 10-case check, then harden it." |
| 5–15 | Skeleton: function signatures, schema (Pydantic), a fake LLM for tests (Chapter 05's `FakeLLM`) | Explain the shape before filling it in |
| 15–40 | Core path: prompt, structured output, validation, one tool or retrieval call, error handling | Narrate decisions: "unknown → null, not invented" |
| 40–50 | A tiny eval: 8–10 hand-written cases including an edge case and a refusal; run it; show the score | "7/10; the two misses are dates in DD/MM, and here's the fix" |
| 50–60 | Polish and wrap-up: what's next (more evals, retries, telemetry, guardrails), the risks | The production list from this book |

**Keys to doing well:** choose a structure you've practised (keep a project template ready); get *something* running end to end by minute 25; prefer a working simple version over an unfinished clever one; show validation and a refusal path (Chapters 14 and 29); and always measure something, even on 10 cases.

## 5. Take-home projects

**Core idea:** a take-home is a mini-engagement. Scope it, deliver a working thin slice, evaluate it, and write it up like a case study (Chapter 47).

**Do:**
- **Respect the time box.** State how long you spent, and what you'd do with more time. Overspending to impress can backfire if the reviewers value judgement.
- **Clarify ambiguity in writing** (an email to the recruiter), or state your assumptions in the README.
- **Ship a thin slice that runs with one command,** with tests.
- **Include a small evaluation:** a labelled set with results and n; failure examples; limits (Chapter 27).
- **Write the README result-first:** result, limits, key decisions, how to run, what's next (Chapter 47's template). Then check how a summariser reads it.
- **Follow the AI-tool rules** exactly as stated (Anthropic: "Complete these without Claude unless we indicate otherwise"). If tools are allowed, say how you used them.

**Don't:** over-engineer (Kubernetes for a take-home), leave failing tests, hide limitations, or submit without a README.

## 6. Practice problems

Practise each aloud, with a timer, ideally with a friend acting as interviewer:

| # | Problem | Tests | Book chapters |
|---|---|---|---|
| 1 | Parse and validate a messy claims export; report rejects with reasons | Data handling, edge cases | 07, 14 |
| 2 | Write an API client with pagination, retries with full jitter, and timeouts | Robustness | 05, 06, 32 |
| 3 | Build a FastAPI endpoint for claim intake with an idempotency key | Services, idempotency | 06, 25 |
| 4 | Chunk a policy document by structure; return clause IDs with headers | Text processing, retrieval | 16 |
| 5 | Fix a RAG pipeline that returns irrelevant citations (planted bug from §3) | Debugging | 15–17 |
| 6 | Extract 8 fields from a bill into a schema, with nulls and validation | Structured output | 14, 18 |
| 7 | Build a 10-case eval with a programmatic grader, and report n and failures | Evaluation | 27 |
| 8 | Add a guardrail that blocks outcome promises; measure catch and false positives on 20 cases | Safety | 29 |
| 9 | Debug an agent loop that never stops | Agents, limits | 22 |
| 10 | Text-to-SQL for 5 questions with a SELECT-only validator; find one silent error | Analytics safety | 36 |

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Opening move | **Clarify, then a thin working path** | Start coding immediately | Always | The task is fully specified | Building the wrong thing |
| Debugging | **Reproduce, observe intermediates, bisect** | Guess and change things | Always | Never | Silent bugs survive (6 of 7 here raised no error) |
| Evidence | **A tiny eval with n, even 10 cases** | "It works on my example" | Always | Never | No proof; no discussion of failures |
| Best practices | **Measure on the task** | Recite | When time allows a quick check | Clear, established requirements | Wrong conclusions (prefixes lowered recall@1 here) |
| Take-home scope | **Thin slice, time-boxed, honest write-up** | Everything, overnight | Always | Never | Looks like poor judgement; burnout |
| AI tools | **Follow the stated rules; ask if unsure** | Assume | Always | Never | Integrity concerns; disqualification |

## Anvaya Labs: the debugging round for the Pune role

*Anvaya Labs and the candidates are fictional.*

Anvaya's technical round for the Pune FDE role (Chapters 46–47) uses this chapter's drill: a small RAG service with two planted bugs (descending sort replaced by ascending, and the version filter removed), a failing user report ("it quotes the old room-rent limit, and the citations look random"), and 50 minutes. AI tools aren't allowed in this round, as the candidates were told in writing beforehand.

**Candidate R:** printed the retrieved IDs and scores for the reported query in the first five minutes, noticed the scores were *increasing* down the list, fixed the sort, then saw a v2 clause at rank 1 and found the missing filter. They added two tests (top-1 for a known question; no superseded documents in results), and spent the last minutes saying what else they'd check: index freshness, tenant filters, caches. That's a strong hire signal for debugging.

**Candidate T:** changed the prompt three times ("the model is confused") before looking at retrieval. They found the sort bug at minute 35, but not the version filter. In the debrief the panel noted: good communication, but no systematic method. The feedback offered: "Look at the intermediate outputs before changing the model's inputs."

## Build spec: A practice kit for technical rounds

- **Goal:** build the materials and habits for coding, debugging and live-build rounds.
- **Deliverables:**
  1. A project template you can start a live build from in 2 minutes: pydantic schemas, a FakeLLM, a tiny eval runner, a FastAPI stub, pytest.
  2. A bug-drill repo: a working RAG pipeline plus a script that plants one of N bugs at random; practise finding each within 20 minutes, aloud.
  3. Solutions to the 10 practice problems in §6, each with tests and a three-line "what I'd do in production" note.
  4. Two mock interviews recorded (with a friend), with notes on what to improve.
- **Acceptance criteria:**
  - [ ] Each practice problem is solved within its time box at least once
  - [ ] Every planted bug is found within 20 minutes, using the method in §3
  - [ ] The live-build template produces a working thin path plus a 10-case eval within 40 minutes
  - [ ] Recordings reviewed; three concrete improvements noted

**Hand this to your coding agent:**
```text
Create interview-kit/ (Python 3.12, pydantic, fastapi, pytest, numpy, fastembed). template/: schemas.py, fake_llm.py,
service.py (FastAPI stub), eval_runner.py (CSV of cases -> score, n, failures), tests/. drill/: rag_pipeline.py (correct
retrieval over a small corpus with versions and headers), plant.py that applies one random bug from a list (ascending
sort, off-by-one slice, missing version filter, headers removed, missing prefixes, context truncation, wrong embedding
model) and records which one in a sealed file, and check.py that reports recall@1/@5 and the superseded-at-rank-1
count. problems/: 10 folders with a README task statement, starter code and hidden tests.
```

## Mental game

Technical rounds feel like exams, but they're closer to a working session with a future colleague. Narrate your thinking, ask the questions you'd ask a customer, and when you're stuck, say what you're checking next. That's what interviewers want to see. If a bug beats you, explain your method and what you'd try with more time. And follow the tool rules exactly: integrity is noticed more than any single answer.

## Interview corner

1. **"This RAG system gives irrelevant citations. Debug it."**
   *Outline:* reproduce with one query; print the retrieved IDs and scores; check the sort direction and slicing; check filters (version, tenant); check chunk text and headers; check the embedding model and prefixes; fix; add behaviour tests (expected top-1; no superseded documents).

2. **"Build an endpoint that extracts claim fields from text using an LLM, in 45 minutes."**
   *Outline:* clarify the fields and the null policy; a pydantic schema; structured output; validation and business rules; repair once, then escalate; a FakeLLM for tests; an 8-case eval; error handling; what's next.

3. **"Write a client for this paginated, rate-limited API."**
   *Outline:* pagination loop with a cursor; timeouts; retries with capped exponential backoff and full jitter on 429/5xx, respecting `retry-after`; no retry on 4xx; idempotency for writes; tests with a fake server.

4. **"Your take-home: what would you do with another week?"**
   *Outline:* grow the eval set and per-segment results; add telemetry and guardrails; harden retries and timeouts; security review; user testing; explain the order by risk.

5. **"How do you know your fix worked?"**
   *Outline:* the reproduction passes; a regression test is added; the metric on the eval set (with n) has improved or held; nothing else regressed (the full test suite and per-category results).

## Checklist

- [ ] I've asked the recruiter about each round's format and AI-tool rules.
- [ ] I can solve practical data and API problems cleanly, with tests and rejects-with-reasons.
- [ ] I debug by reproducing, printing intermediates, bisecting and adding tests.
- [ ] I can find silent bugs in a RAG pipeline within 20 minutes.
- [ ] My live-build plan gets a working thin path plus a 10-case eval within 40 minutes.
- [ ] My take-homes are time-boxed, tested, evaluated and written up result-first.

## Key takeaways

- **FDE technical rounds are often practical:** pair coding, debugging, take-homes, live builds. Formats vary, so ask.
- **AI-tool rules vary by round** (OpenAI, Anthropic). Follow them exactly.
- **Practical coding:** clarify, validate, reject with reasons, test, and say what production would add.
- **Debugging is a method:** reproduce, observe intermediates, bisect, fix, test.
- **Most RAG bugs are silent:** 6 of 7 planted bugs raised no error. Ascending sort gave recall 0.00, and the off-by-one slice 0.18.
- **Measure rather than recite:** a documented best practice lowered recall@1 on our small set.
- **Live builds and take-homes reward a thin working path plus a small eval and an honest write-up.**

## Answers to "Pause and think"

This chapter's checks are in the Interview corner and the practice problems. Do problem 5 against a planted bug before reading the drill table.

## What's next

Chapter 49 covers the second half of the loop: the AI system design round and the customer case round, where you design under constraints and handle a role-played customer, using Chapters 34–39 as your toolkit.

## Sources

- [OpenAI, "Interview guide"](https://openai.com/interview-guide/): process stages; skills assessments including pair coding, take-home projects and technical tests; final interviews of 4–6 hours with 4–6 people; what engineering interviews look for; AI-tool expectations varying by interview. Read this session.
- [Anthropic, "Guidance on candidates' AI usage"](https://www.anthropic.com/candidate-ai-guidance) (updated 10 Jul 2025): take-homes and live interviews without AI unless indicated; encouraged and not-allowed uses. Read this session.
- [Gergely Orosz, "What are Forward Deployed Engineers…", *The Pragmatic Engineer*](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers): Palantir hiring people with as little as a year of post-college experience; Ramp's emphasis on drive and work ethic. Read this session (partly via summary).
- Chapters 05, 06, 07, 14, 16, 17, 22, 27, 28, 29, 32 and 36 for the problem types and debugging checks.
- **Measurements (this session, Apple M4):** (1) the worked parsing example run under Python 3.14 with its assertions passing; (2) the bug drill: Chapter 17's corpus plus the superseded PW-AP-v2 document, multilingual-e5-large, 22 single-turn questions; recall@1 and @5 and the superseded-at-rank-1 count for the correct pipeline and each planted bug; context truncation measured with Qwen2.5-3B-Instruct (4-bit, temperature 0, top-3 context) using Chapter 27's strict numbers grader; the dimension-mismatch bug using BAAI/bge-small-en-v1.5 queries against e5 document vectors.
