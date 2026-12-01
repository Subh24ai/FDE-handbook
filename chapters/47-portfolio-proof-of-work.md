# Chapter 47: Portfolio and Proof of Work

> **In one minute:** For an FDE role, your portfolio has to prove three things: you ship working systems, you measure them honestly, and you can work with the people who use them. This chapter turns the projects you've built with this book into that proof. It covers choosing five signature projects (Chapter 04's P1–P3 plus two picks from the build specs), writing READMEs that read like case studies, recording short demo videos, writing technical posts, contributing to open source, structuring an FDE resume and LinkedIn profile, and getting referrals through outreach, all without exposing any customer's data. Recruiters and hiring managers increasingly skim with AI summaries, so we tested how a small model summarised three versions of the same project README, 12 times each. **Putting results first** made the summaries mention the key design decision **9/12** times instead of **2/12**. But it also made the screener turn the *problem context* ("adjusters spent a third of review time on lookup") into a **claimed time saving that was never measured, 11/12 times**, and describe the weakest language segment as "strong" **8/12** times. Adding explicit labels ("Known weakness: Marathi scored lower…", "Not measured: time saved") cut those errors to 5/12 and 2/12, but didn't remove them. Write results first, label limits plainly, and check what a summariser says about your work before a recruiter's does.

**You will be able to:**
- Choose five signature projects that together prove the FDE skill set.
- Write READMEs that read like case studies: result, problem, decisions, evidence, limits, setup.
- Produce short demo videos and technical posts that show judgement, not just features.
- Contribute to open source in ways that are visible and genuinely useful.
- Structure an FDE resume and LinkedIn profile, and get referrals through respectful outreach.
- Keep everything free of customer data and employer IP.

**Key terms:**
- **Signature project:** a portfolio project that demonstrates a specific FDE capability end to end, with measurements.
- **Case-study README:** a README that starts with the result and the problem, then the decisions and evidence, then the setup.
- **Proof of work:** evidence a reviewer can verify: code that runs, measured results with n, artefacts like eval sets and design docs.
- **Outcome bullet:** a resume line stating what changed, by how much, measured how. For example: "Raised answer correctness from 0.81 to 0.88 on a 120-question expert-written eval set."
- **Warm introduction:** an introduction from someone who knows both you and the person you want to reach.
- **Employer IP:** code and materials owned by your employer under your employment agreement. Not yours to publish.

## Mind map

```mermaid
mindmap
  root((Portfolio))
    Signature projects
      P1 knowledge assistant
      P2 document workflow
      P3 reduced capstone
      Two picks from build specs
    Case study READMEs
      Result first
      Problem and decisions
      Evidence with n
      Limits labelled
      Setup that works
    Media
      Demo videos
      Posts
      Talks
    Open source
      Small useful fixes
      Docs and examples
    Resume and LinkedIn
      Outcome bullets
      Customer evidence
      Projects section
    Outreach
      Referrals
      Warm intros
      Give first
    Safety
      No customer data
      No employer IP
      Fictional or public data
```

## Why this matters for an FDE

Hiring managers for FDE roles can't watch you work with a customer before hiring you, so they look for proxies. Have you shipped something end to end? Do you measure honestly? Can you explain trade-offs? Do you handle ambiguity and people? A two-year GenAI engineer at a services company or GCC (Chapter 01's worked example) often has strong experience they can't show, because it belongs to clients. A portfolio built on public or fictional data closes that gap.

It also tests the habits this book has taught. A README with a 120-question eval set, a confidence interval and a "known weakness" section signals more FDE judgement than one with twelve features and a screenshot.

> **Common misconception:** "A good portfolio shows many features and technologies." → Feature lists don't distinguish candidates. Every RAG project has "hybrid search" and "Docker". What distinguishes you is the result, the measurement, the decision and the limit. In our screener test, results-first READMEs surfaced the key decision 9/12 times against 2/12, but also attracted invented claims, which is why limits must be labelled explicitly.

## 1. Five signature projects

**Core idea:** five projects, each proving a different capability, beat twenty demos. Chapter 04 defined the core three. Add two that match the roles you're targeting (Chapter 46).

| # | Project | Proves | Built in | Must include |
|---|---|---|---|---|
| **P1** | Domain knowledge assistant | Retrieval, citations, permissions, evals with a domain user, cost per query | Chapters 13–17, 27–29 | An expert-written eval set; per-segment results; pre-filtered permissions; a cost per query |
| **P2** | Agentic document workflow | Extraction, validation, human approval, durability, audit | Chapters 14, 18, 22–25 | Field-level accuracy; a crash-and-resume demo; an idempotency test |
| **P3** | Reduced capstone | All three hats: discovery, scope, pilot-style measurement, handover | Chapters 38–45 | Discovery notes; a scope one-pager; an analysis with the right unit; a handover pack |
| Pick 1 | One of: red-team suite (Ch 30), gateway + CI eval gate (Ch 32), text-to-SQL harness with silent-error detection (Ch 36), calibrated-judge eval harness (Ch 27) | Depth in one hard area | — | A measured before/after |
| Pick 2 | One of: voice pipeline with per-language WER (Ch 21), self-hosted serving with throughput measurements (Ch 20), observability with planted drift (Ch 28), privacy lineage with a deletion test (Ch 33) | Breadth matched to target roles | — | A measured result and its limits |

**Choose picks by target role:** for AI labs, eval and red-team depth. For enterprise or services roles, gateway, privacy and observability. For voice-heavy startups, the voice pipeline.

**Data rules:** use public datasets, synthetic data, or fictional organisations (as this book does with Sahyadri). Never use client or employer data, screenshots or code. Check your employment agreement before publishing anything related to your day job (§6).

## 2. READMEs that read like case studies

**Core idea:** the first screen of your README is your interview's first minute. Lead with what changed and how you know, then the problem, the decisions, the limits, and finally how to run it.

GitHub's documentation lists what READMEs typically cover: "What the project does", "Why the project is useful", "How users can get started with the project", "Where users can get help", and "Who maintains and contributes" ([GitHub Docs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)). For a portfolio, put a case-study block *above* that standard content.

**The measurement.** We wrote three versions of the same P1-style README and asked a local model (Qwen2.5-3B, temperature 0) to "screen candidates for a Forward Deployed Engineer role" and summarise "what this candidate built and what it achieved" in 3 bullets, 12 times per version, with the feature list shuffled each time. The facts were identical across versions: correctness 0.81 → 0.88 (95% CI 0.82–0.93) on a 120-question expert-written eval set; citation accuracy 0.97; Marathi the *weakest* segment at 0.84 (n = 25); the key decision (pre-filtered retrieval); and, as context, a time study showing policy lookup took about a third of review time. **No time saving was measured.**

| README version | Measured result mentioned | Key decision mentioned | Marathi called "strong" (**wrong**) | Marathi correctly flagged as weak | **Unmeasured time saving claimed** |
|---|---|---|---|---|---|
| Tutorial (features, setup, results under "Notes" at the end) | 12/12 | 2/12 | 4/12 | 1/12 | 0/12 |
| Case study (result, problem and decision first) | 12/12 | **9/12** | **8/12** | 4/12 | **11/12** |
| Case study with explicit labels ("Known weakness: … LOWER than average", "Not measured: time saved", "Context (the problem, not a result)") | n/a | 1/12 | 2/12 | 2/12 | 5/12 |

An example summary of the case-study version, as generated:
> **Impact:** Reduced adjusters' time spent looking up policy clauses by about a third, as evidenced by a time study of 200 claims.

That's a claim the README never made. The time study described the *problem*.

**What this teaches** (one small model and simple keyword scoring; an illustration, not a general rate):
- **Results first gets your decisions noticed** (9/12 vs 2/12). The tutorial layout buried them.
- **Summarisers turn context numbers into claims.** A number near the top tends to become "impact". Keep problem-context numbers clearly labelled, or out of the first screen.
- **Limits get softened or inverted.** "Weakest segment" became "strong performance" in most summaries. State weaknesses with an explicit comparison ("lower than average: 0.84 vs 0.88").
- **Labels help, and don't fully solve it.** With explicit labels, the invented claim dropped from 11/12 to 5/12. Run your own README through a summariser, read what comes out, and fix the wording. Be ready to correct misreadings in interviews.
- **More labels can crowd out the decision** (1/12 in the labelled version). Keep the first screen short: result, limit, decision, then the details below.

**A case-study README template:**
```text
# <project>: <one-line value for a specific user>
Result (measured): <metric> from X to Y (95% CI …, n = …) on <eval set, who wrote it>.
Known limits: <segment> scored LOWER (… vs …, n = …). <what wasn't measured>.
Key decision: <choice> because <evidence>.
Context (not a result): <the problem, with its source>.
---
Demo: <90-second video link>   Design doc: <link>   Eval report: <link>
## How it works (diagram)   ## Run it (3 commands)   ## Evaluate it   ## What I'd do next
```

## 3. Demo videos, posts and talks

**Demo videos (2–4 minutes):** start with the user's task, not the architecture (Chapter 40's demo craft). Show a real query with its citation, a designed failure (a refusal, a low-confidence item going to a human), the eval dashboard, and one number. Then 30 seconds on the key decision. Use captions; many reviewers watch without sound.

**Technical posts:** Google's Technical Writing One course "teaches you how to write clearer technical documentation," and starts with knowing your audience ([Google](https://developers.google.com/tech-writing/one)). Good portfolio posts are about one finding, with the evidence. For example: "Post-filtering left 91% of small-tenant queries empty; here's the fix" (Chapter 35), or "Hedged bad news disappeared from AI summaries" (Chapter 42). Show the experiment, the numbers, the limits and the code. Measured, surprising, honest posts travel further than tutorials.

**Talks:** local meetups and internal tech talks. Use the same structure: problem, measurement, finding, limits.

## 4. Open-source contributions

**Core idea:** contributions show you can work in someone else's codebase under their review, which is a core FDE skill (Chapter 41).

GitHub's Open Source Guides suggest starting small ("Submit small fixes such as a typo, a broken link or an obvious error") and reading the project's contributing docs, since "contributing docs help people contribute to the project" ([Open Source Guides](https://opensource.guide/how-to-contribute/)).

**High-value contributions for FDE candidates:**
- **A bug you hit while building a signature project,** with a minimal reproduction and a fix (the best kind of contribution: real use, real evidence).
- **Documentation and examples** for tools you used (an eval example, a multilingual retrieval example, an MCP server example).
- **Indian-language support:** test cases, fixes or documentation for Hindi, Marathi and other languages in libraries you use. It's useful to the community, and distinctive.

Quality beats count. One merged, well-reasoned pull request with review discussion says more than many trivial ones.

## 5. Resume and LinkedIn for FDE roles

**Resume structure** (one page for about two years of experience):
1. **Header and a one-line summary:** "GenAI engineer: shipped RAG and agent systems to production for enterprise users; measures with expert-built evals; works directly with business stakeholders."
2. **Experience** as outcome bullets: *what changed, by how much, how measured, with whom.* "Raised answer correctness from 0.81 to 0.88 on a 120-question eval set written with domain experts, by adding hybrid retrieval and a multilingual reranker." Include customer-facing evidence: "Ran weekly working sessions with the client's claims team; turned 40 feedback items into eval cases." Keep client names out unless they're public and permitted.
3. **Projects:** your five signature projects, one or two lines each with a measured result and a link.
4. **Skills:** grouped (languages, AI systems, cloud and data, evaluation), matched to the postings you target (Chapter 46), without keyword stuffing.
5. **Education, certifications:** brief.

**Outcome bullets vs task bullets:**

| Task bullet (weak) | Outcome bullet (strong) |
|---|---|
| "Worked on RAG chatbot using LangChain" | "Built a cited policy assistant (hybrid retrieval + reranker); correctness 0.81 → 0.88 on a 120-question expert-written eval set" |
| "Responsible for evaluation" | "Designed an eval set with 2 domain experts (agreement κ 0.86 after a guideline fix); added a CI gate that blocked 1 regressing prompt change" |
| "Interacted with clients" | "Ran discovery with a client's claims team; reframed a 'chatbot' request into 3 ranked use cases with a baseline" |

**Applicant tracking systems** parse resumes before people read them. Use a simple layout, standard headings, and text rather than images.

**LinkedIn:** a headline that states the role you want and your proof ("GenAI engineer → FDE | production RAG & agents | eval-driven"); an About section that's a short case study; and media samples. LinkedIn's help says you "can also add media samples to provide quick access to your work portfolio" ([LinkedIn Help](https://www.linkedin.com/help/linkedin/answer/a554351)), so link your best case-study README, demo video and post. Post occasionally about measured findings from your projects.

## 6. Confidentiality and IP: what you must not show

- **No customer or employer data,** documents, prompts, screenshots, architecture diagrams or names, unless public and permitted (Chapters 33, 41 and 43).
- **No employer code.** Check your employment agreement's IP and confidentiality clauses before publishing anything related to your job. When in doubt, rebuild the idea from scratch on public or fictional data.
- **Describe client work at the pattern level:** "an insurance client", "a regional bank", with outcome numbers only if your employer allows it.
- **Run a scan before publishing:** emails, phone numbers, keys, internal hostnames, and a deny-list of real organisation names (the build spec).

## 7. Referrals and outreach

**Core idea:** many FDE hires come through people. Earn introductions by being specific and useful, not by mass messaging.

**A good outreach message** (to an FDE or hiring manager at a target company, Chapter 46's list):
> "Hi Asha, I read your post on evaluating multilingual retrieval. I hit the same problem building a policy assistant: plain hybrid fusion dropped Hindi/Marathi recall, and a multilingual reranker fixed it (write-up and code: link). I'm applying for the FDE role in Bengaluru. Would you be open to a 15-minute chat about how your team handles evals with customers? Happy to share my eval harness if it's useful."

**Why it works:** it's specific, it shows proof, it offers something, and it asks small. Follow up once, politely. Thank people whether or not they help.

**Referrals:** ask people who've seen your work (colleagues, open-source maintainers, meetup organisers). Give them a short paragraph and your best link, so referring you is easy.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Portfolio size | **5 signature projects with measurements** | Many small demos | Always | Never | Reviewers see breadth without proof |
| README order | **Result, limits, decision first; setup later** | Features and setup first | Portfolio READMEs | Library docs for users | Decisions unnoticed (2/12 vs 9/12) |
| Limits | **Explicitly labelled weaknesses and "not measured"** | Implicit, or omitted | Always | Never | Summarisers invert or invent claims (8/12, 11/12) |
| Data | **Public, synthetic or fictional** | Work data "anonymised" by you | Always | Never | Confidentiality and IP breaches |
| Resume bullets | **Outcomes with measurement and stakeholders** | Tasks and tools | Always | Never | Indistinguishable from every other candidate |
| Outreach | **Specific, proof-backed, small asks** | Mass messages | Always | Never | Ignored; reputation cost |

## Anvaya Labs: reviewing portfolios for the Pune FDE role

*Anvaya Labs, Sahyadri Mutual and the candidates are fictional.*

Two weeks after the posting goes live (Chapter 46), you're on Anvaya's hiring panel. Out of 60 applications, you shortlist six by portfolio. What separated them:
- **Candidate R's README led with a result** ("correctness 0.79 → 0.86 on a 90-question eval set written with a hospital billing clerk"), a labelled weakness ("Tamil questions lower: 0.71, n = 15"), and a decision with evidence. You put a note in the interview plan: ask about the Tamil gap and what they'd try next.
- **Candidate S had twelve repositories,** each a tutorial clone with a feature list. There were no measurements, so you couldn't tell what they'd learned. Not shortlisted.
- **Candidate T's demo video showed a designed failure:** a blurry bill routed to human review, with the confidence threshold explained. Shortlisted.
- **Candidate U's portfolio contained a client's logo** in an architecture diagram. Despite a strong project, the panel flagged it: confidentiality is part of the job. You recommend telling U why, kindly, whatever the decision.
- **One recruiter's AI summary** of candidate R said "reduced billing time by 40%". You checked the README: no such claim existed; the 40% was a problem statistic. You note it for R to clarify in the interview, and add a line to Anvaya's screening guide: "Verify AI-summarised claims against the source."

## Build spec: Resume and portfolio review checklist

- **Goal:** prepare a portfolio and resume that pass a demanding FDE hiring panel, and check them the way screeners will read them.
- **Deliverables:**
  1. Five signature-project READMEs in the case-study template, each with a measured result, labelled limits and a key decision.
  2. One 2–4-minute demo video per core project (P1–P3).
  3. One technical post about a measured finding.
  4. A one-page resume with outcome bullets, and an updated LinkedIn profile.
  5. A **screener check:** run each README and your resume through a summariser 10 times; list any invented or inverted claims; fix the wording; repeat.
  6. A **publishing scan:** no emails, phone numbers, keys, internal hostnames, or real organisation names from your deny-list.
  7. Three outreach messages to target companies (Chapter 46's list), sent and logged.
- **Acceptance criteria:**
  - [ ] Every claimed number has an n and a source, in the README itself
  - [ ] Screener summaries contain no invented or inverted claims in at least 9 of 10 runs (or the wording has been fixed)
  - [ ] The publishing scan passes on every repository
  - [ ] A reviewer understands each project from its first screen alone

**Hand this to your coding agent:**
```text
Create portfolio-check/ (Python 3.12). readme_audit.py: for each README.md, check the first 25 lines contain a measured
result (a number plus n= or an eval set size), a 'Known limits' or 'Not measured' line, and a 'Key decision' line; flag
feature lists that appear before results. screener.py: call a summariser via my gateway N times with a recruiter-style
prompt; compare the summaries against a claims.yaml (allowed claims + forbidden claims, e.g. 'reduced time') and report
invented or inverted claims per run. publish_scan.py: scan repos for emails, phone numbers, API keys, internal hostnames
and a deny-list of organisation names; exit non-zero on any hit. resume_bullets.py: flag bullets without a number or
without an outcome verb.
```

## Mental game

Building a portfolio can feel like performing rather than working. Reframe it: it's the same work you'd do for a customer, measured, documented and handed over, with yourself as the customer. Be as honest in your README as you'd be in a G3 pack: label the weak segment, say what you didn't measure, show the decision. Reviewers trust candidates who show their limits. And if an AI screener misreads you, that's a writing problem you can fix, not a verdict on your ability.

## Interview corner

1. **"Walk me through a project in your portfolio."**
   *Outline:* the user and problem; the measured result with n and CI; the key decision and its evidence; the limits (weak segments, what wasn't measured); what you'd do next. Five minutes, using the README's first screen as your outline (Chapter 45's structure).

2. **"Your README says Marathi was weaker. What would you do about it?"**
   *Outline:* look at the failures (completeness vs correctness, Chapter 28); grow the Marathi eval set; try prompt changes for complete answers, a multilingual reranker, or a stronger model for that segment; measure per segment; report with n.

3. **"How did you build your eval set?"**
   *Outline:* error analysis first; a domain expert writing questions and guidelines; refusal cases; agreement measured; held-out split; versioned (Chapter 27).

4. **"Why should we trust these numbers?"**
   *Outline:* the eval-set provenance, n and CIs, a held-out split, calibrated judges or programmatic checks, reproducible scripts in the repo, and the limits stated alongside.

5. **"Tell me about something in this project that didn't work."**
   *Outline:* a real failure (e.g. hybrid fusion breaking Hindi recall, Chapter 17); how you found it (per-segment evaluation); the fix; what it taught you.

## Checklist

- [ ] My five signature projects each prove a different FDE capability, with measurements.
- [ ] Every README's first screen states the result, limits and key decision, with n.
- [ ] I've checked what an AI summariser says about my READMEs and resume, and fixed misreadings.
- [ ] Demo videos show a user task, evidence and a designed failure, in under four minutes.
- [ ] My resume uses outcome bullets; LinkedIn links to my best case study, demo and post.
- [ ] Nothing I publish contains customer data, employer IP or real organisation names.
- [ ] My outreach is specific, proof-backed and small in its ask.

## Key takeaways

- **Five signature projects, measured, beat many demos:** P1–P3 plus two targeted picks.
- **Case-study READMEs lead with result, limits and decision:** results-first surfaced the decision 9/12 vs 2/12.
- **Summarisers misread portfolios:** they invented an unmeasured time saving 11/12 times and called the weakest segment "strong" 8/12. Explicit labels reduced this (5/12, 2/12). Check, and fix your wording.
- **Show judgement in demos and posts:** evidence, failures, limits.
- **Contribute small, real fixes to open source,** especially from your own projects and in Indian-language support.
- **Outcome-based resume bullets and specific outreach** get interviews. Confidentiality is non-negotiable.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Run your best README through a summariser before answering question 1, and compare what it says with what you'd say.

## What's next

Chapter 48 begins the interview loop: coding, debugging and practical builds. That covers what FDE coding rounds test, live debugging of AI systems, take-home builds, and how to work under time pressure while thinking aloud.

## Sources

- [GitHub Docs, "About READMEs"](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes): what READMEs typically include. Read this session.
- [Google, "Technical Writing One"](https://developers.google.com/tech-writing/one): clearer technical documentation; identifying your audience. Read this session.
- [GitHub Open Source Guides, "How to Contribute to Open Source"](https://opensource.guide/how-to-contribute/): starting with small fixes; contributing docs. Read this session.
- [LinkedIn Help, "Create a good LinkedIn profile"](https://www.linkedin.com/help/linkedin/answer/a554351): profile sections and media samples for your portfolio. Read this session (the "Featured" section specifically wasn't covered on that page).
- Chapter 04 (projects P1–P3), Chapters 17, 27, 35, 42 and 45 for the findings used as example content; Chapters 33, 41 and 43 for confidentiality rules.
- **Measurement (this session, Apple M4):** three README versions of one P1-style project (same facts; feature list shuffled per run): tutorial, case study, and case study with explicit labels; Qwen2.5-3B-Instruct (4-bit, temperature 0) as a screener ("In 3 short bullet points, summarise what this candidate built and what it achieved"), 12 runs per version; keyword checks for the measured result, the key decision, Marathi described as strong (an inversion), Marathi correctly flagged as weak, and claimed time savings (invented). One small model; simple keyword scoring.
