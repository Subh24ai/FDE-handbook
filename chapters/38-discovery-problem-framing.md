# Chapter 38: Discovery and Problem Framing

> **In one minute:** Most AI projects that fail were aimed at the wrong problem from the start. RAND's interviews with 65 practitioners named, as the first root cause of AI project failure, that "industry stakeholders often misunderstand—or miscommunicate—what problem needs to be solved using AI." Discovery is the FDE's defence. It's a short, structured period (usually one to two weeks) of mapping stakeholders, interviewing people about what they actually do, shadowing users, mapping the process from real data, inventorying use cases, checking data readiness, and ranking what to build. Sometimes it ends with "AI isn't the answer here." This chapter gives you the methods, a question bank, and two worked analyses. In an event log of 200 claims (constructed for this chapter), the adjuster's hands-on time was **34 minutes** in a median cycle of **40.6 hours**, just **1.4%**. **Waiting for missing documents** took **53%** of all elapsed time, and **109 of 200** claims arrived incomplete. Promising to "cut triage time by 30%" without saying *which* time would have set the project up to fail. And a use-case scoring matrix, stress-tested with uncertain weights and ±1 scoring noise, kept its **top two choices stable** (82% and 14% chance of ranking first), while ranks three to six were **statistically a coin toss**. Matrices help you have the conversation. They don't make the decision.

**You will be able to:**
- Map stakeholders and plan a one-to-two-week discovery with clear outputs.
- Run discovery interviews that surface real behaviour rather than opinions, using a question bank.
- Shadow users and map the as-is process, including from event logs, and find where time and value actually go.
- Build a use-case inventory, score it (value × feasibility × data readiness × risk), and test how robust the ranking is.
- Assess data readiness, and recognise (and explain) when AI is not the answer.

**Key terms:**
- **Discovery:** the stage that answers "what problem, if solved, creates the most value?" (Chapter 02).
- **Problem owner:** the person accountable for the business metric the work should move (Rajesh, for claims).
- **Stakeholder map:** who has influence over and interest in the outcome, and what each needs.
- **Shadowing:** watching users do their real work, in their real setting, and timing it.
- **As-is / to-be process:** how work happens today, and how it would happen with the change.
- **Event log:** timestamped records of process steps (case ID, activity, time) from systems, the raw material of process mining.
- **Touch time vs cycle time:** time someone actively works on a case, vs total elapsed time from start to finish.
- **"Hair on fire" problem:** a problem so painful the owner is already spending time, money or workarounds on it.
- **Use-case inventory:** the list of candidate problems, each described, scored and owned.
- **Data readiness:** whether the data needed exists, is accessible, is of usable quality, and is permitted for this use.

## Mind map

```mermaid
mindmap
  root((Discovery))
    People
      Stakeholder map
      Problem owner
      Champions and sceptics
      Interviews
      Shadowing
    Process
      As is map
      Event logs
      Touch vs cycle time
      Bottlenecks
      To be sketch
    Problems
      Hair on fire
      Use case inventory
      Value feasibility data risk
      Ranking robustness
    Data
      Exists and accessible
      Quality
      Permissions and PII
      Labels for evals
    Outputs
      Discovery notes
      Process maps
      Ranked use cases
      Baseline
      AI is not the answer
```

## Why this matters for an FDE

The customer's first sentence is rarely the problem. "We want a chatbot" is a solution, borrowed from what they've seen elsewhere. "Our claims backlog is three weeks and the regulator is asking questions" is a problem. The FDE's distinctive skill is getting from the first sentence to the second, quickly and respectfully, and then pointing the engineering at it.

RAND's root causes for AI project failure read like a list of discovery failures: misunderstood problems, a lack of the necessary data, a focus on "the latest and greatest technology" rather than real problems, inadequate infrastructure, and problems "too difficult for AI to solve" ([Ryseff, De Bruhl and Newberry, RAND, Aug 2024](https://www.rand.org/pubs/research_reports/RRA2680-1.html)). (RAND notes that its findings come from interviews with 65 practitioners, mostly non-managerial engineers, so they "may be skewed toward identifying leadership failures". The report also cites estimates that "more than 80 percent of AI projects fail" from a secondary source, not its own measurement.) Two weeks of discovery is cheap insurance against all five.

> **Common misconception:** "Discovery is a delay; the customer already knows what they want." → The customer knows what they *asked for*. Sahyadri asked for a customer chatbot. Discovery found that adjusters spend a third of their hands-on review time looking up policy clauses, and that most elapsed time goes to chasing missing documents. Neither fact was in the brief, and both shaped what was built.

## 1. Planning discovery: stakeholders and the two-week shape

**Core idea:** discovery has a plan, a time box and defined outputs. It isn't open-ended "getting to know the customer".

**Stakeholder map.** List everyone who can affect, or is affected by, the outcome. For each, note what they need, how much influence they have, and how much they care. Chapter 02's roles apply: the sponsor, the problem owner, champions, end users, IT, security, compliance and data owners.

```mermaid
flowchart TB
    subgraph High["High influence"]
      M["Meera (CIO, sponsor)<br/>needs: visible win, safe"]
      R["Rajesh (Head of Claims, problem owner)<br/>needs: backlog down, accuracy"]
      F["Farah (CCO)<br/>needs: compliant, explainable"]
      V["Vikram (CISO)<br/>needs: secure, in-tenant"]
    end
    subgraph Users["Daily users (high interest)"]
      S["Sunil (senior adjuster, sceptic)<br/>needs: less drudgery, no new errors"]
      A["Anita (call-centre manager)<br/>needs: shorter calls, fewer transfers"]
    end
    subgraph Enablers["Enablers"]
      D["Deepak (IT, legacy portal)<br/>needs: no outages, maintainable"]
    end
    M --> R
    R --> S
    A --> S
```

**The two-week shape** (fits Chapter 02's weeks 1–2 and gate G1):

| Days | Activity | Output |
|---|---|---|
| 1–2 | Kick-off with the sponsor and problem owner; stakeholder interviews (45 min each) | Stakeholder map; first problem hypotheses |
| 3–5 | Shadow 4–6 users; collect event logs and sample documents; data-access requests | Shadowing notes with timings; data inventory |
| 6–7 | As-is process map from logs plus observation; baseline metrics | Process map; baseline |
| 8 | Use-case inventory workshop with users and the problem owner | 6–12 candidate use cases |
| 9 | Scoring, data readiness, risk review with IT, security and compliance | Scored inventory |
| 10 | Readout: ranked use cases, baseline, what *not* to do, next steps | Discovery report; G1 decision |

## 2. Discovery interviews that surface behaviour, not opinions

**Core idea:** ask about specific past events and real numbers, not hypothetical futures or opinions about your idea.

People are bad at predicting what they'd use and generous with polite enthusiasm. Rob Fitzpatrick's *The Mom Test* is a short book on exactly this problem, "How to talk to customers & learn if your business is a good idea when everyone is lying to you" ([momtestbook.com](https://www.momtestbook.com/)). It's worth reading before your first discovery. The principles below are this chapter's own, consistent with that literature.

**Rules for the interview:**
- **Ask about the last time, not "usually":** "Walk me through the last claim you triaged" gets reality. "How do you triage claims?" gets the official process.
- **Ask for numbers, and how they know them:** "How long did that take? Where would I see that?"
- **Ask about workarounds and spend:** spreadsheets, macros, extra staff, overtime. These signal a "hair on fire" problem.
- **Don't pitch.** Explaining your solution turns an interview into a sales call, and people stop telling you the truth.
- **Listen for the second problem:** the first complaint is often a symptom, so ask "what happens next?"
- **End with access:** "Could I sit with you for an hour on Thursday?" and "Who else should I talk to?"

**A question bank** (to adapt; also in Appendix D):

| Theme | Questions |
|---|---|
| Goals | What are you measured on? What would make this quarter a success? |
| Recent work | Walk me through the last [claim / call / case]. What did you open first? Where did you get stuck? |
| Time | How long did each part take? What took longest? What did you wait for? |
| Errors | When did something last go wrong? What did it cost? How was it caught? |
| Workarounds | What do you do that isn't in the official process? Any personal spreadsheets or notes? |
| Data | Where does the information you need live? Who owns it? Can you show me? |
| Change | What has been tried before? Why didn't it stick? |
| Risk | What would worry you about automating part of this? What must never go wrong? |
| Value | If this took half the time, what would you do with the time? What would it be worth? |

## 3. Shadowing and process mapping

**Core idea:** watch the work, time it, and confirm the timings with system data. Most discoveries happen here.

**Shadowing.** Sit with users doing real cases for an hour or two each. Note every step, tool, copy-paste, lookup and wait, with timings. Ask "why did you do that?" afterwards, not during. Shadow different roles, sites, shifts and languages, because the experienced adjuster in Pune isn't the new one in Nagpur.

**Event logs.** Most enterprise systems record when cases move between states. Process mining uses such logs. As Wil van der Aalst's site puts it, "Process mining bridges the gap between traditional model-based process analysis" and data-centric techniques ([vdaalst.com](https://www.vdaalst.com/)). You don't need a process-mining product to start: a SQL query over (case, activity, timestamp) shows where the time goes.

**Worked example: 200 recent claims.** Chapter 02's G1 required a baseline triage time measured on 200 recent claims. Here's the analysis, run on an event log **constructed for this chapter**. The method is real; the numbers are illustrative.

| Step (from → to) | Claims | Median hours | Share of all elapsed time |
|---|---|---|---|
| Documents requested → documents received | 109 | 37.5 | **53%** |
| Documents received → review starts | 109 | 10.0 | 15% |
| Review ends → decision recorded | 200 | 4.3 | 13% |
| Received → review starts (complete claims) | 91 | 9.5 | 13% |
| Received → documents requested | 109 | 3.7 | 5% |
| Review: read documents → check policy → enter data | 200 | 0.2 + 0.2 + 0.1 | **1.3%** |

- **Median adjuster touch time: 34 minutes. Median cycle time: 40.6 hours.** Touch time is **1.4%** of the cycle.
- **Policy lookup** (opening wordings and SOPs, finding clauses) was a median **11 minutes**, about **33% of touch time**.
- **109 of 200 claims were incomplete at submission.**

**What this changes:**
- **"Triage time" must be defined** before any target is set (Chapter 39). An AI assistant that halves *touch* time saves about 17 minutes per claim of adjuster effort, which is valuable for capacity, and barely moves the *cycle* time a policyholder experiences.
- **The biggest cycle-time lever isn't reading documents faster.** It's getting complete documents sooner: a missing-document checklist at intake, and automated requests. That became part of the triage use case's scope.
- **Policy lookup is a third of touch time.** That's the agent-assist Q&A use case's value, now quantified.

The as-is process from the same log:

```mermaid
flowchart LR
    R["Claim received"] -->|"55% incomplete"| DQ["Docs requested<br/>(~4 h)"]
    DQ -->|"median 37.5 h wait"| DR["Docs received"]
    DR -->|"~10 h queue"| RV["Adjuster review<br/>34 min touch:<br/>read 13 / policy lookup 11 / entry 7"]
    R -->|"45% complete, ~9.5 h queue"| RV
    RV -->|"~4 h"| DEC["Decision"]
```

> **Pause and think (1):** The sponsor's brief says "AI to read claim documents faster." Using the analysis above, write two sentences to her explaining why that alone won't shorten the time customers wait, and what would.

## 4. The use-case inventory and prioritisation

**Core idea:** generate many candidates, describe each one the same way, score them on a few dimensions with the people who know, and test whether the ranking is robust before acting on it.

**Describe each candidate on one line:** the problem (in the user's words), the user, today's cost or pain (from the baseline), the proposed AI role, the data needed, the owner, and the main risks.

**Score on four dimensions (1–5):** **value** (size of the problem, from the baseline), **feasibility** (technical difficulty; Chapter 34's ladder rung), **data readiness** (§5), and **risk** (regulatory, safety and reputational; lower is better). Score with the problem owner, users, IT and compliance in the room. The disagreements are information.

**Sahyadri's inventory** (fictional scores, agreed at the day-8 workshop):

| Use case | Value | Feasibility | Data | Risk |
|---|---|---|---|---|
| A. Agent-assist policy Q&A | 4 | 5 | 4 | 2 |
| B. Claims intake and triage | 5 | 3 | 3 | 3 |
| C. Voice claim-status line | 4 | 2 | 3 | 4 |
| D. Public customer chatbot | 3 | 3 | 4 | 5 |
| E. Fraud pattern detection | 5 | 2 | 2 | 4 |
| F. Underwriting summaries | 3 | 3 | 2 | 3 |
| G. Service email auto-reply | 3 | 4 | 3 | 4 |
| H. Renewal reminders | 2 | 4 | 4 | 2 |

**Testing the ranking.** With fixed weights (value 0.4, feasibility 0.3, data 0.15, low risk 0.15), the order is A, B, H, E, G, C, D, F. But weights are opinions, and scores are rough. We drew 20,000 weight sets around those values (Dirichlet) and added ±1 noise to individual scores (20% chance each way):

| Use case | P(ranked 1st) | P(in top 3) | Median rank |
|---|---|---|---|
| A. Policy Q&A | **82%** | **99%** | 1 |
| B. Intake and triage | 14% | **85%** | 2 |
| H. Renewal reminders | 2% | 36% | 4 |
| E. Fraud detection | 1% | 26% | 5 |
| G. Email auto-reply | 1% | 26% | 5 |
| C. Voice line | 0.4% | 12% | 6 |
| D. Public chatbot | 0.1% | 9% | 6 |
| F. Underwriting summaries | 0.1% | 7% | 6 |

**What this teaches:**
- **The top two are robust.** Under almost any reasonable weighting and scoring noise, A and B lead. You can commit to them confidently.
- **Ranks three to six are a coin toss.** Their probabilities of reaching the top three are 12–36%. The matrix can't choose between them, so a *conversation* must: strategy, sponsor goals, dependencies, sequencing.
- **That's exactly how Sahyadri's third use case was chosen.** The voice line ranked low on the matrix (lower feasibility, higher risk), but Meera's goal was customer-facing value, and many policyholders prefer to speak (Chapter 21). The decision: the voice line becomes the **third** use case, as **Phase 2** after the internal tools have built the evaluation data and controls (Chapter 02). That's a judgement, recorded with its reasons, not a matrix output.
- **Share the robustness, not just the ranking.** "A and B lead under any weighting we tried; the rest are close, so here's how we'd choose" builds more trust than a spreadsheet with false precision.

## 5. Data readiness

**Core idea:** for each shortlisted use case, check that the data **exists**, is **accessible** to you, is of **usable quality**, is **permitted** for this purpose, and can produce **labels** for evaluation.

| Question | How you check | Red flag |
|---|---|---|
| Does it exist? | Ask for samples; look at the systems | "It's in people's heads" or "in email" |
| Can we access it? | Request read access in week 1 (Chapter 09) | Access takes longer than the discovery itself; no owner |
| Is it usable? | Profile samples: formats, scans vs text (Chapter 18), languages, completeness | Mostly scanned, handwritten, or missing key fields |
| Is it permitted? | Purpose, consent and residency with compliance (Chapter 33) | Collected for another purpose; can't leave a region the provider requires |
| Can we evaluate? | Find experts who can label 100+ cases (Chapter 27) | No one with time or authority to define "correct" |

Chapter 02's G1 made this a gate: "read access to SharePoint and a claims-data extract confirmed", with a re-scope rule if claims data wasn't available by week 3.

## 6. Saying "AI is not the answer here"

**Core idea:** some problems are better solved by fixing a process, a form, a rule or a report. Saying so earns trust, and protects the customer from an expensive failure.

**Signals that AI isn't the right tool:**
- The decision rules are fully known and stable: write the rules (Chapter 25's automation spectrum).
- The real bottleneck is a policy, an approval or a missing form, not information processing (the waiting for documents above).
- There's no data, or the data isn't permitted for this use.
- Errors are unacceptable and can't be caught by a human or a check (RAND: problems "too difficult for AI to solve").
- The value is too small to justify ongoing evaluation, monitoring and operations (Chapters 27–32).

**How to say it:** lead with the problem and the evidence, offer the better fix, and show where AI *would* help. For example: "Making the claim form require the discharge summary would cut the 37-hour document wait more than any model. Here's where AI still saves adjusters an hour a day: policy lookup."

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Starting point | **Time-boxed discovery (1–2 weeks)** | Build what was asked | Almost always | The problem, data and baseline are already proven and documented | Building the wrong thing; RAND's root cause #1 |
| Evidence | **Shadowing + event logs** | Interviews alone | Process problems | No system data exists | Optimising the stated process, not the real one |
| Metric definition | **Touch time and cycle time, separately** | "Triage time" | Always | Never | Promising a 30% cut that the system can't deliver |
| Prioritisation | **A scored matrix + robustness check + judgement** | Highest score wins | Always | Never | Acting on noise in ranks 3–6 |
| Data | **Readiness checked before scope** | Assume access | Always | Never | A stalled POC in week 4 |
| AI or not | **Recommend non-AI fixes where better** | AI for everything | When rules, process or forms are the bottleneck | When the task needs language understanding at scale | Expensive systems that don't move the metric |

## Sahyadri Mutual: from "build a chatbot" to three ranked use cases

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 0, the brief: Meera wants "a customer chatbot, like the one our competitor launched." You ask for two weeks of discovery first, and she agrees, provided Rajesh is involved.

**What the two weeks find:**
- **Interviews:** Rajesh's real problem is the claims backlog and the regulator's questions about turnaround. Anita's is call volume about claim status. Sunil's is "I spend half my review digging through PDFs for the right clause."
- **Shadowing** six adjusters in Pune and Nagpur: policy lookup across three versions of wordings; a personal spreadsheet of "clauses I always need" on Sunil's desktop (a workaround, and a hair-on-fire signal); Marathi and Hindi notes from branch staff.
- **Event logs** from 200 recent claims: the 34-minute touch time inside a 40-hour cycle, 11 minutes of policy lookup, and 109 claims waiting on documents. Baseline recorded for G1.
- **Data readiness:** SharePoint wordings accessible; claims extract approved by Farah for this purpose; scanned bills confirmed (Chapter 18's problem, now known early).
- **The inventory workshop** produces eight candidates. The robustness check shows A and B leading under any weighting.

**The readout (day 10):** three ranked use cases. (1) Agent-assist policy Q&A: the fastest, safest value, attacking a third of touch time. (2) Claims intake and triage: the biggest value, now including a missing-document checklist to attack the 37-hour wait. (3) The voice claim-status line, as Phase 2: Meera's customer-facing goal, sequenced after the internal tools. You also recommend one **non-AI** change: make the discharge summary mandatory on the claim form. Rajesh takes that one to operations the same week. Meera's reaction: "The chatbot is still the destination. Now I know the road." G1 passes.

## Build spec: A discovery kit

- **Goal:** build the discovery questionnaire, scoring matrix and process analysis you'll reuse in every engagement (they go into Appendix D).
- **Deliverables:**
  1. A discovery plan template (two-week shape, stakeholder map, outputs).
  2. An interview guide with the question bank, plus a one-page notes template (facts, numbers, workarounds, quotes, follow-ups).
  3. A shadowing sheet (step, tool, minutes, wait, pain, workaround).
  4. An event-log analysis script: from (case, activity, timestamp), compute step durations, touch vs cycle time, bottlenecks, and an as-is Mermaid diagram.
  5. A use-case scoring matrix with a robustness check (weight sampling + score noise → P(rank 1), P(top 3)).
  6. A data-readiness checklist and a discovery readout template (including "what not to do").
- **Acceptance criteria:**
  - [ ] The event-log script runs on any (case, activity, timestamp) CSV and separates touch time from cycle time
  - [ ] The robustness check shows which ranks are stable
  - [ ] Templates fit on one page each
  - [ ] Practise on a process you know (for example, your own team's ticket workflow)

**Hand this to your coding agent:**
```text
Create discovery-kit/ (Python 3.12, duckdb, numpy). eventlog.py: load CSV (case_id, activity, timestamp[, resource]);
compute per-transition counts, median and total durations, share of elapsed time; given which activities bracket "touch"
work, compute touch vs cycle time per case; output a Markdown table and a Mermaid flowchart of the main path with median
durations. rank.py: read usecases.csv (name, value, feasibility, data, risk 1-5) and base weights; Monte Carlo with
Dirichlet weights around the base and +/-1 score noise; print fixed ranking, P(rank 1), P(top 3), median rank. templates/:
discovery_plan.md, interview_guide.md (question bank), shadowing_sheet.csv, data_readiness.md, readout.md.
```

## Mental game

Discovery asks you to be curious without being a pushover, and confident without being a know-it-all. The hardest moment is the sponsor's "we already know what we want". Respect it, ask for a short time box, and come back with evidence they couldn't have had without you. The second hardest is recommending a non-AI fix when you were hired to do AI. Do it anyway. It's the fastest way to become the advisor they call first.

## Interview corner

1. **"A bank wants AI. Where do you start?"** (the customer-case round)
   *Outline:* ask who's sponsoring it and what business problem is driving it; propose a time-boxed discovery; map stakeholders (sponsor, problem owner, risk, compliance, IT, users); interview about recent events; shadow users; pull event logs for a baseline; build a use-case inventory scored on value, feasibility, data readiness and risk; check data readiness and regulation (RBI, DPDP); rank with a robustness check; present the top use cases with baselines, what not to do, and next steps.

2. **"The customer insists on a chatbot. What do you do?"**
   *Outline:* respect the goal; ask what outcome the chatbot is for; propose a short discovery to find the fastest safe path; show evidence; sequence (internal tools first, building evals and controls); keep the chatbot as the destination where it makes sense.

3. **"How do you find the real problem in interviews?"**
   *Outline:* ask about the last specific event, numbers and how they're known, workarounds and spend; don't pitch; ask "what happens next?"; shadow to verify; confirm with data.

4. **"How would you prioritise eight possible AI use cases?"**
   *Outline:* describe each the same way; score value, feasibility, data readiness and risk with the stakeholders; test robustness (weight and score uncertainty); commit to the stable leaders; decide close calls by strategy and sequencing, with reasons written down.

5. **"Tell me about a time you recommended not using AI."** (behavioural)
   *Outline:* the situation, the evidence (e.g. waiting time dominated by a missing form), the non-AI recommendation, how you said it, the outcome, and where AI still helped.

6. **"What's the difference between touch time and cycle time, and why does it matter?"**
   *Outline:* active work vs total elapsed time; AI that speeds up work reduces touch time but may barely move cycle time when waits dominate (1.4% touch share in our example); define the metric before promising improvements.

## Checklist

- [ ] I time-box discovery and define its outputs before starting.
- [ ] I've mapped stakeholders, including the problem owner and a sceptic.
- [ ] My interviews ask about recent specific events, numbers and workarounds, without pitching.
- [ ] I shadow users and analyse event logs to find where time actually goes.
- [ ] I separate touch time from cycle time in every baseline.
- [ ] I score use cases with stakeholders and check the ranking's robustness.
- [ ] I check data readiness before scoping, and recommend non-AI fixes when they're better.

## Key takeaways

- **Misunderstanding the problem is RAND's first root cause of AI project failure.** Discovery is the fix.
- **Plan discovery:** two weeks, a stakeholder map, interviews, shadowing, logs, an inventory, readiness, a readout.
- **Interview for behaviour, not opinions,** and verify by shadowing and with data.
- **Event logs reveal where time goes:** in our constructed example, touch time was 1.4% of cycle time, and waiting for documents was 53%.
- **Define metrics precisely** (touch vs cycle time) before promising improvements.
- **Scoring matrices start conversations:** our top two were robust, and ranks three to six were a coin toss, so judgement decided.
- **Check data readiness early, and say "AI isn't the answer" when it isn't.**

## Answers to "Pause and think"

**(1) To the sponsor:** "Reading claim documents takes adjusters about 34 minutes of a claim's roughly 40-hour journey, so even halving it would barely change how long customers wait. More than half of that waiting is for missing documents. A completeness check at intake, plus a mandatory discharge summary on the claim form, would shorten customers' wait far more, while AI saves adjusters' time on policy lookup and review."

## What's next

Chapter 39 turns the ranked use cases into scope: success metrics with precise definitions and baselines, acceptance criteria, the business case, risks, and a signed-off scope document. That's where "triage time down 30%" becomes a measurable, agreed target.

## Sources

- [Ryseff, De Bruhl and Newberry, "The Root Causes of Failure for Artificial Intelligence Projects and How They Can Succeed," RAND, 13 Aug 2024](https://www.rand.org/pubs/research_reports/RRA2680-1.html): five root causes (misunderstood problems, lack of data, technology over problems, inadequate infrastructure, problems too hard for AI); the 80% estimate attributed to other sources; methodology (interviews with 65 practitioners) and its stated skew. Read this session.
- [Rob Fitzpatrick, *The Mom Test* (book site)](https://www.momtestbook.com/): customer conversations and avoiding biased feedback. Read this session (site only; the interview principles in §2 are this chapter's own).
- [Wil van der Aalst (vdaalst.com)](https://www.vdaalst.com/): process mining as a bridge between model-based process analysis and data-centric techniques. Read this session.
- Christensen et al., "Know Your Customers' 'Jobs to Be Done'," *Harvard Business Review*, Sep 2016: a related framing of customer needs. ⚠ unverified link (https://hbr.org/2016/09/know-your-customers-jobs-to-be-done; paywalled, only the summary was read).
- Chapter 02 for the engagement stages, the G1 gate and the Sahyadri plan; Chapter 01 for Palantir's description of forward-deployed work (via *The Pragmatic Engineer*).
- **Analyses (this session):** (1) an event log of 200 claims, **constructed** to illustrate the method (case, activity, timestamp; 55% incomplete at submission, log-normal waits), analysed with DuckDB window functions for step durations, touch time and cycle time; (2) the use-case ranking robustness check: 8 fictional use cases, base weights (0.4, 0.3, 0.15, 0.15), 20,000 Dirichlet weight draws (α = 8, 6, 3, 3) with ±1 score noise (p = 0.2 each way), reporting P(rank 1), P(top 3) and the median rank.
