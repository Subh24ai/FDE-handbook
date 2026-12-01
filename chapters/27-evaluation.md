# Chapter 27: Evaluation, the FDE's Superpower

> **In one minute:** Every decision in this book (which model, which chunking, which prompt version, whether to ship, whether to raise autonomy) depends on one thing: an evaluation the customer trusts. Evals turn "it seems better" into "correctness went from 0.81 to 0.88 on 120 expert-labelled questions, with no regression on Marathi." This chapter shows how to build that capability. You'll do error analysis on real outputs, build golden datasets with domain experts, choose metrics (programmatic, reference-based, rubric, LLM-as-judge, pairwise), and, above all, **calibrate any automated judge against human labels before trusting it**. We measured this directly. A 3B local judge agreed with known labels at **kappa 0.95**, while a 0.5B judge reached **50% raw agreement but a kappa of 0.00**: it simply called everything correct, and the 50% was pure chance on a balanced set. The 0.5B judge also showed **complete position bias** (it always picked answer A). And our system's 0.73 accuracy on 22 questions carried a 95% confidence interval of **0.55 to 0.91**, a reminder that small eval sets give fuzzy numbers.

**You will be able to:**
- Start every engagement's quality work with error analysis on real outputs, not with metrics.
- Build a golden dataset with domain experts: sampling, guidelines, agreement, splits and versioning.
- Choose the cheapest reliable metric for each quality criterion.
- Calibrate an LLM judge against human labels using agreement *and* kappa, and test it for position and verbosity bias.
- Report results with confidence intervals and per-category breakdowns, and use evals to gate changes.

**Key terms:**
- **Eval (evaluation):** a repeatable measurement of system behaviour on a defined set of cases.
- **Golden dataset:** labelled cases with expected outputs or grading criteria, agreed with domain experts.
- **Error analysis:** reading real outputs, naming the failure types, and counting them.
- **Programmatic grader:** code that checks an output (exact match, regex, schema, citation existence).
- **LLM-as-judge:** an LLM that grades outputs against criteria or a reference.
- **Pairwise comparison:** a judge choosing the better of two outputs.
- **Calibration:** measuring how well an automated grader agrees with human labels, and fixing it until it does.
- **Cohen's kappa:** an agreement statistic that corrects for agreement expected by chance.
- **Position / verbosity / self-enhancement bias:** judges favouring an answer because of its order, its length, or because it came from the judge's own model family.
- **Confidence interval:** a range likely to contain the true metric value, given the sample size.
- **Criteria drift:** grading outputs changes your understanding of what "good" means.
- **Eval-driven development:** changing the system only with an eval to show the change helped.

## Mind map

```mermaid
mindmap
  root((Evaluation))
    Why first
      Decisions need numbers
      Safe changes
      Customer sign-off
    Error analysis
      Read real outputs
      Name failure types
      Count them
      Criteria drift
    Golden data
      Stratified sampling
      Expert guidelines
      Inter-annotator agreement
      Splits and versioning
      Adversarial and refusal cases
    Metrics
      Programmatic
      Reference-based
      Rubric judge
      Pairwise
      RAG and agent metrics
    LLM judge
      Calibrate vs humans
      Kappa not just agreement
      Position bias
      Verbosity bias
      Recalibrate
    Statistics
      Confidence intervals
      Paired comparison
      Per-category n
    Process
      Offline and online
      CI gates
      Production sampling
      A-B tests
```

## Why this matters for an FDE

Chapter 02's stage gates, Chapter 12's model bake-off, Chapter 13's prompt regression tests, Chapter 17's step-by-step retrieval improvements, Chapter 19's ladder and Chapter 22's agent reliability all rested on evaluation. Without it, an FDE is stuck in "vibes": every change is a guess, every model upgrade is a risk, and every steering-committee meeting turns into a debate about anecdotes.

Evals are also how you earn trust. A claims head who sees a well-run eval (built with *their* adjusters, broken down by *their* claim types, with honest uncertainty) starts believing the numbers. And once the customer believes the numbers, decisions get made quickly. That's why this chapter's title calls evals the FDE's superpower.

> **Common misconception:** "We'll use an LLM judge, so we don't need human labels." → An LLM judge is a model that makes its own mistakes. In our test, a small judge looked 50% accurate but had zero real agreement with the labels, because it simply said "correct" to everything. Judges must be calibrated against human labels before you trust their scores, and re-checked as things change.

## 1. Start with error analysis, not metrics

**Core idea:** before choosing metrics, read real outputs, name what goes wrong, and count it. The categories you find become your metrics.

**Precision.** Hamel Husain's widely read guide makes the point bluntly: "You must remove all friction from the process of looking at data," and "You can never stop looking at data—no free lunch exists" ([Husain, "Your AI Product Needs Evals," Mar 2024](https://hamel.dev/blog/posts/evals/)). Research supports why: Shankar et al. found "criteria drift: users need criteria to grade outputs, but grading outputs helps users define criteria" ([arXiv 2404.12272](https://arxiv.org/abs/2404.12272)). You don't know what "good" means until you've looked at enough outputs.

**The procedure:**
1. Sample 50–100 real outputs (pilot traces, or a prototype run on realistic inputs), stratified across categories and languages.
2. Read each one with a domain expert, and write a short note on what's wrong, if anything.
3. Group the notes into failure categories. Chapter 16's RAG taxonomy, Chapter 14's fabrication types and Chapter 22's agent failures are starting points, but use the customer's own words.
4. Count. The biggest categories become the first metrics, and the first fixes (Chapter 17's loop).

**So what.** Your first eval deliverable to the customer isn't a dashboard. It's a one-page error analysis: "Of 100 answers, 81 correct; the 19 failures were 9 retrieval misses, 5 follow-up misunderstandings, 3 table-parsing errors, 2 missing documents." That page tells everyone what to work on.

## 2. Building the golden dataset with domain experts

**Core idea:** a golden dataset is a product. Design its coverage, its labelling process and its maintenance as deliberately as the system it measures.

**Sampling:**
- **Stratify** by the dimensions that matter: question type, product, language (English, Hindi, Marathi, code-mixed), difficulty, channel.
- **Include hard and adversarial cases:** unanswerable questions (correct refusal), ambiguous questions, near-duplicate products (Chapter 17), injected content (Chapters 26 and 30), and edge cases from past incidents.
- **Use production traces once available** (Chapter 28): they're the most realistic source.
- **Mask personal data** (Chapter 07) before cases go into a shared eval set.

**Labelling:**
- **Write guidelines with the experts:** what counts as correct, partially correct, or a correct refusal; how to judge citations; examples of each. Expect them to change as you label (criteria drift). Version them.
- **Measure agreement between labellers** on an overlapping sample. **Cohen's kappa** corrects raw agreement for chance: κ = (p_o − p_e) / (1 − p_e), where p_o is observed agreement and p_e is the agreement expected by chance ([scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html); formula from a summary of the page). Cohen's original interpretation bands treat 0.41–0.60 as moderate, 0.61–0.80 as substantial and 0.81–1.00 as almost perfect, but McHugh warns that "this interpretation allows for very little agreement among raters to be described as 'substantial'," and suggests that "any kappa below 0.60 indicates inadequate agreement" ([McHugh 2012, Biochem Med](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/)).
- **If two experts can't agree on a case, the case is ambiguous.** Fix the guideline, or drop the case. A model can't be measured against a label humans dispute.

**Size, splits and versioning:**
- **Size for the decision.** Small sets give wide intervals (§6). 50–100 cases can show large differences, while detecting small improvements or measuring rare categories needs hundreds.
- **Keep a held-out test split** that's never used to tune prompts, examples or thresholds (Chapters 12 and 13). Use a development split for iteration.
- **Version the dataset** (cases, labels, guideline version), and record which version produced each result.
- **Refresh regularly** with new production failures, and retire cases that no longer reflect reality (an old product version, for example).

The audit checklist bundled with Anthropic's eval guidance makes the same points from the other direction: check that success criteria are unambiguous ("Would two independent domain experts, shown the same output, agree on pass vs fail?"), that reference answers actually pass the grader, that labels are correct, and where the ground truth came from, whether "human-written, human-verified, or a model's outputs" (Claude API skill reference, `shared/evals/eval-audit.md`, read this session).

## 3. Choosing metrics: cheapest reliable grader per criterion

**Core idea:** break "quality" into specific criteria, and grade each with the cheapest method that's reliable *for that criterion*.

| Grader type | How it works | Best for | Example from this book |
|---|---|---|---|
| **Programmatic** | Code checks: exact match, regex, schema validation, numeric tolerance, citation existence | Facts with a clear form: IDs, numbers, formats, refusals | ClaimForm validation (Chapter 14); citation-ID checks (Chapter 16); the numbers check in §5 |
| **Reference-based** | Compare against an expert-written answer (matching, similarity, or a judge with the reference) | Factual Q&A with known answers | Policy Q&A against Sunil's reference answers |
| **Rubric judge** | An LLM grades against explicit criteria | Tone, completeness, instruction-following, groundedness | "Does the answer avoid promising claim outcomes?" (Chapter 13) |
| **Pairwise judge** | An LLM picks the better of two outputs | Comparing prompt or model versions | Prompt v5 vs v6 |
| **Human review** | Experts grade | Calibration, ambiguous criteria, high-stakes sign-off | Adjuster review samples |

Husain's levels describe the same cost ladder: "Level 1: Unit Tests," "Level 2: Model & Human Eval," "Level 3: A/B testing," and "the cost of Level 3 > Level 2 > Level 1." Use programmatic checks wherever they suffice, judges where meaning matters, and humans to calibrate both.

**RAG-specific metrics** (Chapters 15–17): measure retrieval separately (recall@k, precision, rows returned after filters). For generation, RAGAS proposed reference-free metrics: **faithfulness** ("claims that are made in the answer can be inferred from the context"), **answer relevance** ("directly addresses the question"), and **context relevance** (the context "exclusively contains information that is needed") ([Es et al., arXiv 2309.15217](https://arxiv.org/abs/2309.15217)). These are typically computed with LLM judges, so they need the same calibration as any judge.

**Agent metrics** (Chapters 22–26): end-state task success (checked in the system, not the agent's report), tool-call accuracy, step counts, escalation and wrong-answer rates (Chapter 23's three columns), pass^k consistency, and cost and latency per task.

## 4. LLM-as-judge: powerful, and only as good as its calibration

**Core idea:** LLM judges can approach human agreement on many tasks, but they have systematic biases, and their quality varies hugely by model and task. Measure before trusting them.

**Precision.** Zheng et al. found that "strong LLM judges like GPT-4 can match both controlled and crowdsourced human preferences well, achieving over 80% agreement, the same level of agreement between humans," while documenting "position, verbosity, and self-enhancement biases, as well as limited reasoning ability" ([arXiv 2306.05685](https://arxiv.org/abs/2306.05685), NeurIPS 2023). OpenAI's evaluation guidance lists the same practical risks, "position bias (response order), verbosity bias (preferring longer responses)," and advises scaling up an LLM judge only "once [it] reaches a point where it's faster, cheaper, and consistently agrees with human annotations" ([OpenAI](https://developers.openai.com/api/docs/guides/evaluation-best-practices)).

**Our calibration experiment.** We built a labelled set with known answers: for 21 policy questions (from Chapter 17's corpus), the *correct* answer was the gold clause's text, and the *incorrect* answer was the same text with its key number changed (for example "36 months" → "72 months"). That gave 42 cases, half correct and half incorrect. *(Labels here are correct by construction. In an engagement, labels come from domain experts, and the cases are real outputs.)* Two local judges (Qwen2.5 3B and 0.5B, 4-bit, temperature 0) graded each answer against the reference clause:

| Judge | Raw agreement with labels | **Cohen's kappa** | Wrong answers passed | Right answers rejected |
|---|---|---|---|---|
| 3B | 0.98 | **0.95** | 0 | 1 |
| 0.5B | 0.50 | **0.00** | **21 (all of them)** | 0 |

**The key lesson is in the second row.** "50% agreement" sounds mediocre but not useless. The kappa of 0.00 shows the truth: the judge said "correct" to *everything*, and on a balanced set that produces 50% agreement by pure chance. Always report a chance-corrected statistic (kappa), the confusion matrix (what kinds of errors), and the label balance.

**Position bias** (pairwise: "which answer agrees with the reference?", each pair shown in both orders):

| Judge | Accuracy when the right answer is shown first | …when shown second | Order-consistent verdicts |
|---|---|---|---|
| 3B | 1.00 | 1.00 | 1.00 |
| 0.5B | 1.00 | **0.00** | **0.00** (it always chose "A") |

The 0.5B judge's apparent perfection when the right answer came first was an artefact: it always picked the first answer. **Always run pairwise judgements in both orders**, and count only order-consistent verdicts (or average the two).

**Verbosity bias:** the 3B judge chose a *long wrong* answer (the wrong number plus a padded paragraph of plausible policy language) over the *short right* answer in **0 of 21** pairs.

**Caveat on difficulty:** our discrimination task (a changed number against a reference) is easy. Judges perform worse on subtle criteria: partial correctness, tone, whether an answer *implies* a claim outcome. That's exactly why every judge must be calibrated *on the criterion you'll use it for*, with real outputs and expert labels.

**How to build a judge you can trust:**
1. **One criterion per judge prompt,** with a binary or small-scale verdict ("correct / incorrect," "promises an outcome: yes / no"), and the reference or context included.
2. **Calibrate on 50–100+ expert-labelled real outputs per criterion.** Report agreement, kappa and the confusion matrix. Aim for kappa well above 0.6, and much higher for gating decisions.
3. **Test the biases:** swap orders, vary lengths, and where possible use a judge from a different model family than the system being judged (self-enhancement).
4. **Inspect the disagreements** with the experts. They often reveal guideline gaps (criteria drift), not just judge errors.
5. **Recalibrate** when the judge model, the system or the domain changes. Judges drift too.

> **Pause and think (1):** A vendor reports their judge "agrees with human graders 92% of the time." What two questions do you ask before accepting that number?

## 5. Eval-driven development and where evals run

**Core idea:** evals should run continuously, at three points: while you develop, before you deploy, and in production.

OpenAI's guidance summarises the practice: "Adopt eval-driven development: Evaluate early and often," "Design task-specific evals," "Log everything… so you can mine your logs for good eval cases," and "Use human feedback to calibrate automated scoring."

| Where | What runs | Purpose |
|---|---|---|
| **Development** | Fast subsets of the golden set; unit-style assertions (Chapter 05) | Quick feedback on each change |
| **CI / pre-deploy gate** (Chapter 32) | The full golden set (or a large stratified sample), several runs for non-deterministic systems | Block regressions: no merge if a category drops beyond a threshold |
| **Production, online** (Chapter 28) | Sampled live outputs scored by calibrated judges and programmatic checks; user feedback; periodic expert review | Detect drift, find new failure types, refresh the golden set |
| **A/B tests** (Level 3) | Real users split between versions, with business metrics | The final word on impact, at the highest cost |

**The loop that makes evals compound:** production failure → triage (Chapter 16's taxonomy) → new eval case → fix → regression test forever. After a few months, the golden set encodes the engagement's hard-won knowledge.

## 6. Statistics: how sure are you?

**Core idea:** an eval score is an *estimate* from a sample. Report its uncertainty, especially with small sets and small categories.

**Our system eval.** We ran the 3B RAG system (multilingual retrieval over Chapter 17's corpus, top-3 clauses, temperature 0) on 22 single-turn questions, graded programmatically (the key numbers from the gold clause must appear in the answer). Accuracy: **0.73**. A bootstrap over the 22 questions (5,000 resamples) gives a **95% interval of 0.55 to 0.91**. The per-category counts are even shakier: Hindi/Marathi 1/3, acronyms 1/2, exact references 4/4.

**What that means in practice:**
- **Twenty-two questions can't distinguish 0.73 from 0.85.** Don't declare a winner on small sets.
- **Per-category numbers need per-category sample sizes.** Three Marathi questions say "look closer," not "Marathi is 33%."
- **Compare systems on the same cases (paired):** bootstrap the *difference* between two systems over the same questions. That's far more sensitive than comparing two independent intervals.
- **For non-deterministic systems, repeat runs** and report variation (pass^k for agents; Chapter 22).
- **Report the n** next to every number, always.

## 7. Tools, and keeping evals portable

**Core idea:** use tools for convenience, but keep the eval set, graders and results in formats you control, because tools change.

The landscape includes open-source eval frameworks, observability platforms with eval features (Chapter 28), and provider-hosted eval services ⚠ Verify current options. One example of why portability matters: **OpenAI's evaluation guide states that "OpenAI is deprecating the Evals platform," which "is scheduled to shut down on November 30, 2026"** (read this session, 29 Nov 2026). Teams that kept their datasets and graders in their own repositories can move on. Teams that didn't have a migration project.

**Portable eval assets:** cases as JSONL or CSV in version control; graders as code (programmatic checks and judge prompts, with versions); judge calibration results stored alongside; result files keyed by system version, eval-set version and grader version.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Where to start | **Error analysis on real outputs** | Pick metrics from a framework | Always | Never | Measuring the wrong things precisely |
| Grader | **Programmatic** | LLM judge | Clear-form facts (numbers, IDs, schemas, citations) | Meaning, tone, completeness | Paying for, and trusting, a judge where code is exact; or brittle regex for meaning |
| Judge trust | **Calibrate with kappa + confusion matrix** | Trust raw agreement or vendor claims | Always | Never | A judge that passes everything (kappa 0.00, 50% "agreement") |
| Pairwise | **Both orders, count consistent verdicts** | A single order | Always | Never | Position-bias artefacts (0.5B: always "A") |
| Eval size | **Sized for the decision, with intervals** | "Fifty is enough" | Gating, close comparisons, per-category claims | Early, large-effect exploration | Wrong conclusions from noise (0.55–0.91 at n=22) |
| Tooling | **Portable assets in your repo** | Platform-locked evals | Long-lived engagements | Short experiments | Migration when platforms shut down |

## Sahyadri Mutual: Rajesh signs off only on numbers

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 5, before the pilot gate (G2, Chapter 02). Rajesh is blunt: "I won't let my adjusters rely on this until I see numbers my team agrees with."

**How you build the eval with his team:**
- **Error analysis first:** you and Sunil read 100 outputs from the POC together. His notes ("cites the wrong rider," "right answer but would confuse a customer," "should have said 'not covered'") become the failure categories, and they change the guideline twice in the first week. That's criteria drift, in real life.
- **The golden set:** 120 Q&A cases (stratified by product, question type, and English/Hindi/Marathi/code-mixed, including 12 that should be refused) and 150 claim documents for extraction (Chapter 14). Two adjusters label an overlapping 40 cases. Their first kappa on "answer correct" is 0.71. The disagreements are mostly about partial answers, so the guideline gets a clearer rule for "partially correct," and the re-labelled kappa is 0.86 (fictional figures).
- **Graders:** programmatic checks for citations, numbers and refusals; a judge for "correct and complete vs the reference" and one for "no outcome promise," each calibrated on 80 adjuster-labelled outputs. The correctness judge reaches kappa 0.83 against the adjusters. The outcome-promise judge starts at 0.58, too low to trust, and reaches 0.79 after the prompt adds examples of *implied* promises ("this should be fine"). Until then, that criterion is reviewed by humans.
- **Reporting at the gate:** each metric with its n and a 95% interval, broken down by language and product, plus the three-column view for the agentic step (Chapter 23). The headline for the steering committee: "Correctness 0.88 (95% CI 0.82–0.93, n=120); Marathi 0.84 (n=25); zero outcome promises in 120 answers; citation accuracy 0.97."

Rajesh asks how the numbers were produced, and you walk him through his own adjusters' labels and the judge calibration. He approves the pilot, and asks that the golden set be refreshed monthly from pilot failures. That's exactly what you were going to propose.

## Build spec: An eval harness with a calibrated judge

- **Goal:** build a portable eval harness for your RAG or agent system, with a judge calibrated against human labels and honest statistics.
- **Stack:** Python 3.12; your Chapter 16/17 system via `llmkit`; pandas or Polars; scikit-learn (kappa, confusion matrix); numpy (bootstrap); a judge model.
- **Inputs:** at least 100 cases (questions + reference answers + categories), stratified, including refusal and adversarial cases. **Human labels from you plus at least one other person** on at least 60 of the system's actual outputs.
- **Requirements:**
  1. Error analysis on 50 outputs: a CSV of notes and categories, plus a summary table.
  2. Graders: at least 2 programmatic (for example numbers or citations, and refusal) and 1 LLM judge (one criterion, binary).
  3. Inter-annotator agreement between the two human labellers (kappa) on an overlapping sample.
  4. Judge calibration vs human labels: agreement, kappa, confusion matrix; a bias test (pairwise in both orders; a long-vs-short test).
  5. A results report: overall and per-category scores with n and bootstrap 95% CIs; a paired comparison of two system versions.
  6. Everything versioned: cases, guidelines, judge prompt, results.
- **Acceptance criteria:**
  - [ ] Error-analysis summary with counts per failure category
  - [ ] Human–human kappa and judge–human kappa reported, with confusion matrices
  - [ ] Position-bias result (order consistency) reported
  - [ ] Every metric shown with n and a 95% CI; a paired comparison of two versions
  - [ ] A CI job that fails when any category's score drops more than your threshold (a demo with a deliberately worse prompt)
- **Stretch:** add RAGAS-style faithfulness and context-relevance judges, and calibrate them against human labels too.

**Hand this to your coding agent:**
```text
Create `evalkit/` (Python 3.12, pandas, numpy, scikit-learn, pydantic) using my `llmkit`. data/cases.jsonl {id, input,
reference, category, language, must_refuse}; labels/human_*.csv {output_id, labeller, verdict}. graders/: numbers_check
(all key numbers from the reference present), citation_check (cited IDs exist in the retrieved set), refusal_check, and
llm_judge(criterion, output, reference) -> binary JSON verdict (prompt versioned in graders/prompts/). calibrate.py:
human-human kappa on overlap; judge vs majority human label -> agreement, Cohen's kappa, confusion matrix; pairwise judge
run in both orders -> order-consistency rate; a long-vs-short verbosity probe. run.py: run system version X on cases,
grade, write results/<system>_<evalset>_<grader>.jsonl. report.py: per category -> score, n, bootstrap 95% CI (5000
resamples); paired bootstrap of the difference between two system versions. ci_gate.py: exit 1 if any category drops more
than THRESHOLD vs baseline. Tests for kappa computation and bootstrap.
```

## Mental game

Evaluation is unglamorous work: reading outputs, arguing with experts about edge cases, recomputing intervals. It's also where you gain the most leverage. Every hour spent building an eval the customer trusts saves days of debate later, and it turns you from "the vendor's engineer" into "the person whose numbers we rely on." Be the FDE who always asks "how do we know?", and who's comfortable saying "we can't tell yet; we need more cases."

## Interview corner

1. **"How do you know your system is good enough to go live?"**
   *Testing:* the evaluation mindset.
   *Outline:* error analysis on real outputs, then a golden set built with the customer's experts (stratified, versioned, held-out test split), programmatic checks plus calibrated judges, acceptance thresholds agreed in advance per criterion and category, results with n and confidence intervals, a pilot with production sampling, and the sign-off owner named (Chapter 02's gate).

2. **"How do you validate an LLM-as-judge?"**
   *Testing:* calibration rigour.
   *Outline:* expert labels on 50–100+ real outputs for the specific criterion; agreement *and* Cohen's kappa *and* the confusion matrix (raw agreement can hide a judge that passes everything: our 0.5B judge had 50% agreement and kappa 0.00); bias tests (order swaps, length); inspect disagreements; recalibrate on changes.

3. **"What's wrong with comparing two prompts on 30 questions?"**
   *Testing:* statistical sense.
   *Outline:* wide intervals (our 22-question run spanned 0.55–0.91); small per-category n; non-determinism. Use paired comparisons on the same cases, bootstrap the difference, repeat runs, and grow the set where decisions depend on small differences.

4. **"What metrics would you use for a RAG system?"**
   *Testing:* layered metrics.
   *Outline:* retrieval (recall@k, precision, rows returned after filters); generation (correctness vs reference, faithfulness/groundedness, citation accuracy, answer relevance, refusal quality); system (latency, cost). Each one graded by the cheapest reliable method, with judges calibrated.

5. **"How do you handle domain experts disagreeing on labels?"**
   *Testing:* label quality.
   *Outline:* measure inter-annotator agreement (kappa); discuss disagreements; refine the guideline (criteria drift is normal); re-label; drop truly ambiguous cases; record the guideline version with the labels.

6. **"How do evals fit into deployment?"**
   *Testing:* process.
   *Outline:* fast subsets in development, the full set as a CI gate with per-category regression thresholds, production sampling with calibrated judges and expert review, new failures added to the golden set, and A/B tests for business impact. Keep assets portable (platforms shut down: OpenAI's Evals platform on 30 Nov 2026).

## Checklist

- [ ] I start with error analysis on real outputs, with a domain expert.
- [ ] I build golden sets with stratified sampling, written guidelines, agreement checks, held-out splits and versions.
- [ ] I choose the cheapest reliable grader per criterion.
- [ ] I calibrate every LLM judge against human labels using kappa and a confusion matrix, and test position and verbosity bias.
- [ ] I report every metric with n and a confidence interval, and compare systems on paired cases.
- [ ] My evals run in development, as CI gates, and on production samples, and my eval assets are portable.

## Key takeaways

- **Evals are the basis of every decision**, and the source of the customer's trust.
- **Start with error analysis.** Read real outputs with experts, name the failures, count them, and expect criteria drift.
- **Golden sets are products:** stratified, expert-labelled with measured agreement, versioned, with held-out tests and adversarial cases.
- **Use the cheapest reliable grader per criterion:** programmatic where possible, judges where meaning matters, humans to calibrate.
- **Calibrate judges with kappa, not just agreement.** Our 0.5B judge had 50% agreement and kappa 0.00. Test position bias in both orders (it always chose "A").
- **Report uncertainty:** 0.73 at n=22 meant 0.55–0.91. Use paired comparisons and enough cases for the decision.
- **Keep eval assets portable:** platforms change (OpenAI's Evals platform shuts down on 30 Nov 2026).

## Answers to "Pause and think"

**(1) "Our judge agrees with humans 92% of the time."** Ask: (a) **What's the label balance, and what's the chance-corrected agreement (kappa), with the confusion matrix?** If 90% of the cases are "correct," a judge that always says "correct" gets 90%. (b) **On what criterion, which cases and which humans?** Was it calibrated on outputs like ours, for the criterion we care about, labelled by qualified experts, and were biases (order, length) tested? A number calibrated on a different task, or on easy cases, doesn't transfer.

## What's next

Chapter 28 makes evaluation continuous: observability, tracing and feedback loops. That means seeing what the system does in production, capturing user feedback, detecting drift, and turning every production failure into a new eval case.

## Sources

- [Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena" (NeurIPS 2023), arXiv 2306.05685](https://arxiv.org/abs/2306.05685): over 80% agreement with human preferences for strong judges; position, verbosity and self-enhancement biases. Read this session.
- [Es et al., "Ragas: Automated Evaluation of Retrieval Augmented Generation" (arXiv 2309.15217)](https://arxiv.org/abs/2309.15217): reference-free RAG metrics (faithfulness, answer relevance, context relevance). Read this session.
- [Shankar et al., "Who Validates the Validators?" (arXiv 2404.12272)](https://arxiv.org/abs/2404.12272): criteria drift; aligning LLM evaluators with human grades. Read this session.
- [Hamel Husain, "Your AI Product Needs Evals" (29 Mar 2024)](https://hamel.dev/blog/posts/evals/): looking at data; unit tests as assertions; the three levels and their cost ordering. Read this session.
- [OpenAI, "Evaluation best practices"](https://developers.openai.com/api/docs/guides/evaluation-best-practices): eval-driven development; task-specific evals; log everything; human calibration; judge biases; the Evals platform deprecation (shutdown 30 Nov 2026). Read this session.
- [scikit-learn, `cohen_kappa_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html): the kappa definition and formula. Read this session (formula from a summary of the page).
- [McHugh, "Interrater reliability: the kappa statistic," Biochem Med 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/): Cohen's interpretation bands, McHugh's caution, and the kappa < 0.60 guidance. Read this session.
- Claude API skill reference, `shared/evals/eval-audit.md` (bundled with Claude Code): the eval health checklist (unambiguous criteria, reference passes the grader, label correctness, the provenance of ground truth). Read locally this session.
- **Measurements (this session, Apple M4):** the system eval used Chapter 17's corpus, `multilingual-e5-large` retrieval (top-3) and Qwen2.5-3B-Instruct (4-bit) generation at temperature 0, on 22 single-turn questions, with a programmatic numbers check and a 5,000-resample bootstrap. Judge calibration: 42 cases built from gold clauses (correct) and number-altered copies (incorrect), judged by Qwen2.5-3B and 0.5B (JSON verdicts, temperature 0); Cohen's kappa and confusion matrices via scikit-learn 1.9.1; pairwise judging in both orders (21 pairs); a verbosity probe with padded wrong answers (21 pairs). Labels were correct by construction (not human); in real engagements labels come from domain experts.
