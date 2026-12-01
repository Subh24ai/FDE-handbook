# Chapter 04: Your Roadmap: From GenAI Engineer to FDE

> **In one minute:** You probably already have the hardest-to-fake part of an AI FDE profile: you've built things with LLMs. What's usually missing is production depth, customer-facing evidence and system-design fluency, and above all *proof* of them. This chapter gives you a skill map with four domains and 24 skills, a scoring rubric that requires evidence rather than feelings, a 26-week plan that follows this book and fits alongside a full-time job, the learning techniques that research rates most effective, rules for learning with AI tools without fooling yourself, and a method for choosing three portfolio projects now so that every week of study produces evidence.

**You will be able to:**
- Score yourself on the 24 skills of the FDE skill map, backing each score with evidence.
- Prioritise your gaps by importance, size and leverage, not by what feels most comfortable.
- Follow a 26-week plan with milestones, weekly rhythm and checkpoints.
- Study with the techniques research rates most effective, and use AI tools in ways that build skill instead of eroding it.
- Choose three portfolio projects that together demonstrate all three FDE hats.

**Key terms:**
- **Skill map:** the structured list of capabilities a role requires, grouped into domains.
- **Evidence-based scoring:** rating a skill only as high as the strongest artifact or story that proves it.
- **Gap priority:** importance × gap size × leverage; it decides what to work on first.
- **Practice testing (retrieval practice):** learning by recalling information from memory, for example by quizzing yourself.
- **Distributed practice (spacing):** spreading study sessions over time instead of cramming.
- **Cognitive offloading:** letting a tool do the thinking, so that you finish the task but don't learn from it.
- **Proof of work:** public or shareable artifacts (code, write-ups, demos, measured results) that show what you can do.
- **Learning in public:** sharing what you learn as you learn it, so that teaching deepens your understanding and builds visibility.

## Mind map

```mermaid
mindmap
  root((Your roadmap))
    Skill map
      Technical
      Customer
      Business
      Communication
    Self-audit
      Evidence-based scoring
      Gap priority
    26-week plan
      Phases follow the book
      Weekly rhythm
      Milestones and checkpoints
    How to learn
      Practice testing
      Spacing
      Avoid rereading and highlighting
    AI tools
      Comprehension not delegation
      No-AI reps
      Measure don't feel
    Proof of work
      3 portfolio projects
      Learning in public
    Life
      Full-time job
      Energy and time
      Use your current job
```

## Why this matters for an FDE

Chapter 01 showed that, of the FDE postings that state an experience requirement, 60% ask for mid-level experience (3–5 years), 20% for senior, 8% for staff+, and 12% for entry-level, 0–2 years ([Bloomberry](https://bloomberry.com/blog/i-analyzed-1000-forward-deployed-engineer-jobs-what-i-learned/), Jan 2026). OpenAI's FDE postings ask for 5+ years, including customer-facing work (as of Nov 2026). With about two years of experience you're below the most common band.

That isn't a reason to wait three years. It's a reason to be deliberate. Years of experience are a proxy for things interviewers actually want to know: *Has this person shipped to production? Handled a real user? Owned an outcome under ambiguity?* You can produce direct evidence of those things faster than you can accumulate years. Engineers who don't plan usually drift into one of two traps: endless tutorials that produce no evidence, or applying too early with a portfolio of demos. This chapter is designed to avoid both.

> **Common misconception:** "I need to know every framework before I apply." → Postings emphasise fundamentals and outcomes. In Bloomberry's sample, Python appears in 66% of postings, while LangChain and LlamaIndex appear in 4% and 2%. Interviewers test whether you can deliver, not whether you've memorised a tool list.

## 1. The FDE skill map

**Core idea:** the FDE role needs four domains of skill, and most candidates are strong in one or two.

**Intuition.** Think of a four-legged table: technical, customer, business and communication. A very long technical leg doesn't make a stable table. Interviewers push on every leg to see which one wobbles.

**Precision.** Here are the 24 skills, grouped by domain, each linked to the chapters that build it:

| Domain | Skill | What "strong" looks like | Chapters |
|---|---|---|---|
| **Technical** | T1 Production Python | Typed, tested, async code others can maintain | 05 |
| | T2 APIs and services | Robust, secure, streaming services with background jobs | 06 |
| | T3 Data engineering and SQL | Gets messy enterprise data into shape, with quality checks | 07 |
| | T4 Cloud, containers, DevOps | Deploys into a customer's cloud or VPC with CI/CD and IaC | 08 |
| | T5 Enterprise integration | Single sign-on, permissions, legacy systems, enterprise apps | 09 |
| | T6 LLM fundamentals and model selection | Reasons from mechanisms; picks and defends models | 11–12 |
| | T7 Prompting, structured output, tools | Reliable, typed, tested prompts and tool calls | 13–14 |
| | T8 Retrieval and RAG | Debugs retrieval; measures and improves it step by step | 15–17 |
| | T9 Documents, fine-tuning, serving, voice | Handles real documents; knows when to fine-tune or self-host | 18–21 |
| | T10 Agents | Builds workflows and agents with human approval and durability | 22–26 |
| | T11 Evaluation and observability | Golden sets, calibrated judges, tracing, feedback loops | 27–28 |
| | T12 Safety, security, cost, reliability, compliance | Threat models, guardrails, cost models, safe rollouts | 29–33 |
| | T13 AI system design | Structured, quantified designs with trade-offs, under time pressure | 34–37 |
| **Customer** | C1 Discovery and problem framing | Finds the real problem, owner and baseline | 38 |
| | C2 Working inside a customer | Gets access, builds trust, navigates IT and security | 41 |
| | C3 Stakeholder management | Aligns sponsor, problem owner, users and control functions | 42 |
| | C4 Delivery from POC to production | Runs gates, pilots, rollouts and handovers | 02, 40 |
| **Business** | B1 Business and domain acumen | Understands how the customer makes and loses money | 03, 38 |
| | B2 Scoping, metrics, business case | Defines success and value before building | 39 |
| | B3 Field-to-product thinking | Generalises field work into product leverage | 43 |
| **Communication** | M1 Technical writing | Bottom-line-first docs that change decisions | 03, 42 |
| | M2 Explaining AI to non-experts | Clear, honest explanations of capability and limits | 11, 42 |
| | M3 Demos and presentations | Demos on real data that fail gracefully | 40 |
| | M4 Interviewing and storytelling | STAR stories, mock interviews, the customer role-play | 48–50 |

**So what.** Notice how the map is weighted. Technical skills make up 13 of the 24, but the other 11 are where two-year GenAI engineers usually have no evidence at all. Those are often your highest-leverage gaps.

## 2. The self-audit: score with evidence, not feelings

**Core idea:** a skill score is only as high as the best evidence you can show for it.

**Intuition.** Self-assessment without evidence measures confidence, not skill. People tend to rate themselves highly on things they've read about and poorly on things they've actually tried and found hard. Requiring evidence fixes this.

**Precision.** Use this 0–4 rubric:

| Score | Level | Evidence required |
|---|---|---|
| 0 | Unaware | None. You can't explain what it is |
| 1 | Aware | You can explain it, but you haven't done it |
| 2 | Practised | You did it in a tutorial, course or personal project |
| 3 | Applied | You did it in real work or for a real user, and you can show the artifact or tell the story |
| 4 | Proven | You did it in production with a measured result, and you could teach it |

**Rules:**
1. **No artifact, no score above 2.** An "artifact" is code, a document, a demo, a dashboard or a write-up you can show.
2. **"Real user" means someone who isn't you** (a colleague, a client, a small business, an NGO), using it for a real task.
3. **Score from memory first, then check.** Explain the skill out loud for two minutes without notes. If you can't, lower the score by one.

**Gap priority.** For each skill, compute:

> **priority = importance (1–3) × gap (target − current) × leverage (1–3)**

- **Importance:** how heavily FDE interviews and jobs weigh it. Engineering fundamentals, evaluation, system design, discovery and communication score 3.
- **Gap:** your target (usually 3 for most skills, 4 for your signature strengths) minus your current score.
- **Leverage:** how much improving this skill helps other skills. Evaluation (T11) scores 3, because it strengthens RAG, agents, demos and business cases at once.

**Worked example: an illustrative profile.** Here's a typical starting point for a GenAI engineer with about two years at an Indian IT services firm or GCC. It's invented for illustration, not measured.

| Skill | Current | Target | Importance | Leverage | Priority |
|---|---|---|---|---|---|
| T8 Retrieval and RAG | 3 | 4 | 3 | 2 | 6 |
| T11 Evaluation and observability | 1 | 4 | 3 | 3 | **27** |
| T4 Cloud and DevOps | 1 | 3 | 3 | 2 | 12 |
| T13 AI system design | 1 | 3 | 3 | 3 | **18** |
| C1 Discovery and problem framing | 1 | 3 | 3 | 3 | **18** |
| M1 Technical writing | 2 | 3 | 3 | 3 | 9 |
| B2 Scoping and metrics | 0 | 3 | 2 | 2 | 12 |

The surprise for most people: their strongest area (RAG) is *not* where they should spend the next month. Evaluation, system design and discovery offer far more return.

**So what.** Redo the audit every 6 weeks. The plan in §3 is a default; your audit decides where to spend extra time.

> **Pause and think (1):** Choose the three skills you'd score highest today. For each one, name the single best artifact you could show an interviewer tomorrow. If you can't name one, what is your real score?

## 3. The 26-week plan

**Core idea:** follow the book's order, ship a build every one or two weeks, and run interview preparation alongside from the start, not at the end.

**Intuition.** Picture three tracks running together. The **main track** is the book. The **evidence track** is your builds and portfolio projects. The **interview track** covers coding practice, stories and mock interviews. If you leave the third track to the end, you'll be well prepared on paper and rusty in the room.

**Precision.** The plan assumes about **10–12 hours a week** alongside a full-time job: four weekday sessions of about 1.5 hours, plus one longer weekend session. That's a planning assumption, not a requirement. If you have less time, stretch the calendar rather than skipping the builds.

```mermaid
gantt
  title 26-week roadmap - main track by book Part
  dateFormat YYYY-MM-DD
  axisFormat W%W
  section Main track
  Part 0 Orientation, Ch 01-04          :p0, 2027-01-04, 14d
  Part I Engineering bedrock, Ch 05-10  :p1, after p0, 28d
  Part II LLM foundations, Ch 11-21     :p2, after p1, 42d
  Part III Agents, Ch 22-26             :p3, after p2, 21d
  Part IV Production AI, Ch 27-33       :p4, after p3, 28d
  Part V System design, Ch 34-37        :p5, after p4, 14d
  Part VI FDE craft, Ch 38-44           :p6, after p5, 14d
  Part VII Capstone, Ch 45              :p7, after p6, 7d
  Part VIII Hiring, Ch 46-51            :p8, after p7, 14d
  section Interview track
  Coding practice, 2 sessions a week    :i1, 2027-01-04, 182d
  Story bank, built weekly              :i2, 2027-01-18, 168d
  Mock interviews and applications      :i3, 2027-05-17, 49d
```

*(The dates are placeholders. Shift the whole chart to your own start date.)*

**Week-by-week:**

| Weeks | Chapters | Build (evidence track) | Milestone / checkpoint |
|---|---|---|---|
| 1–2 | 01–04 | JD decoder (Ch 01), engagement kit (Ch 02), operating system (Ch 03), skill audit (this chapter) | **M0:** audit done; 3 portfolio projects chosen |
| 3 | 05–06 | Typed async LLM client, and a streaming API with auth and queues | |
| 4 | 07 | Ingestion pipeline with quality checks and PII masking | |
| 5 | 08 | Containerise and deploy with Terraform and CI/CD | |
| 6 | 09–10 | Permission-aware bot front end; spec-driven build with a coding agent | **M1:** a deployed, tested service on a public URL; re-audit |
| 7 | 11–12 | Tokenizer comparison (English/Hindi/Marathi); model bake-off harness | |
| 8 | 13–14 | Prompt-regression suite; validated structured extraction | |
| 9 | 15–16 | Vector-store comparison; baseline RAG with citations | |
| 10 | 17 | Measured advanced-RAG improvements | |
| 11 | 18–19 | Document pipeline with field-level accuracy; small fine-tune vs prompting | |
| 12 | 20–21 | Self-hosted model throughput; voice prototype with latency breakdown | **M2:** portfolio project 1 (RAG plus evals) published with a write-up; re-audit |
| 13 | 22–23 | Agent from scratch, then in a framework | |
| 14 | 24–25 | MCP server; workflow with human approval that resumes after a crash | |
| 15 | 26 | Browser agent on a mock legacy portal | **M3:** portfolio project 2 (agentic workflow) published |
| 16 | 27 | Eval harness with a calibrated judge | |
| 17 | 28–29 | Tracing, feedback loop, guardrails | |
| 18 | 30–31 | Red-team suite; cost and latency model | |
| 19 | 32–33 | Gateway with fallback, CI eval gate; compliance checklist | **M4:** portfolio projects hardened to production grade; re-audit |
| 20 | 34–35 | Design template; 2 design case studies written up | |
| 21 | 36–37 | 2 more design case studies; first mock design interview | **M5:** a mock design interview scored on the Ch 34 rubric |
| 22 | 38–40 | Discovery questionnaire, scope doc, readiness checklist | |
| 23 | 41–44 | Access plan, status template, field-feedback report, personal system | |
| 24 | 45 | Reduced capstone | **M6:** portfolio project 3 (the capstone) published |
| 25 | 46–48 | Target-company list; portfolio review; take-home practice | Applications start |
| 26 | 49–51 | Mock loops; 30-60-90 plan | **M7:** active interview pipeline |

**The weekly rhythm (about 11 hours):**

| Slot | Time | Activity |
|---|---|---|
| Mon | 1.5 h | Read the chapter's first half; write a 5-line summary from memory |
| Tue | 1.5 h | Finish the chapter; do the "Pause and think" questions *before* reading the answers |
| Wed | 1.5 h | Build spec, part 1 |
| Thu | 1.5 h | Coding practice (interview track); add a story to the story bank |
| Sat | 4 h | Build spec, part 2; write up the result |
| Sun | 1 h | Quiz yourself on this week's *and earlier weeks'* chapters; plan next week |

**Why this order.** Engineering basics come first because every later build deploys on them. LLM foundations come before agents, because agents are LLMs plus tools plus control flow. Production practices come after you have systems worth hardening. System design comes once you've built enough pieces to reason about whole systems. The FDE craft chapters come late in the reading order, but the *habits* start in week 1 (Chapter 03's operating system), and discovery practice can start at your current job immediately.

**So what.** Treat milestones as gates (Chapter 02): if you miss M1 by more than two weeks, re-plan rather than silently sliding. A plan you re-plan is still a plan; a plan you ignore is a wish.

## 4. How to learn so it sticks

**Core idea:** use the techniques with the strongest research support, testing yourself and spacing your practice, and stop relying on the ones that only feel productive.

**Intuition.** Rereading a chapter feels like learning, because the material looks familiar. But familiarity isn't recall. The test is whether you can explain a concept from memory a week later.

**Precision.** In a 2013 review of ten common learning techniques published in *Psychological Science in the Public Interest*, Dunlosky and colleagues found that "two strategies — practice testing and distributed practice — made the grade, receiving the highest overall utility rating." Five techniques received a *low* utility rating, including "summarization, highlighting and underlining, and rereading." As lead author John Dunlosky put it, rereading and highlighting "seem to provide minimal benefits to their learning and performance" ([APS press release](https://www.psychologicalscience.org/news/releases/which-study-strategies-make-the-grade.html), Jan 2013).

How to apply this to the book:

| Instead of | Do | How, concretely |
|---|---|---|
| Rereading a chapter | **Practice testing** | Answer the Interview corner questions out loud without notes; use "quiz me on chapter N" mode (see below) |
| Highlighting | **Retrieval, then check** | Close the chapter, write the key ideas from memory, then compare and fix the gaps |
| Cramming before interviews | **Distributed practice** | Re-quiz each chapter at spaced intervals (for example after 1 day, 1 week and 1 month; a common heuristic, so adjust to taste) |
| Studying one topic for days | **Mixed review** | Each Sunday, quiz across several earlier chapters, not just this week's |
| Watching tutorials | **Build, then explain** | Every build spec ends with a written explanation of *why* each design choice was made |

**Quiz mode.** This handbook's project instructions define a strict interviewer mode: say **"quiz me on chapter N"** and Claude asks one question at a time, grades your answer out of 10, names the gaps, gives a model answer, then asks a harder follow-up. That's practice testing with feedback. Use it weekly.

**So what.** The Sunday quiz is the most important hour of the week. If you only have time for one study activity, make it retrieval practice on earlier chapters.

> **Common misconception:** "If I understood it while reading, I've learned it." → Understanding while reading is recognition. Interviews test recall and application under pressure. Only practice testing trains that.

## 5. Learning with AI tools without fooling yourself

**Core idea:** AI tools can make you faster or keep you from learning. The difference lies in *how* you use them, and your own sense of which is happening isn't reliable.

**Precision. Two studies to know:**

**1. Skill formation (Anthropic, January 2026).** In a randomised controlled trial with 52 mostly junior software engineers learning an unfamiliar Python library (Trio), the group with AI assistance "averaged 50% on the quiz, compared to 67% in the hand-coding group", and the largest gap was on debugging questions. The AI group "finished about two minutes faster, although the difference was not statistically significant." *How* people used the AI mattered:
- **Lower-scoring patterns** (quiz averages below 40%) showed "less independent thinking and more cognitive offloading": wholesale **AI delegation**, **progressive AI reliance**, and **iterative AI debugging**.
- **Higher-scoring patterns** (65% or higher): **generation-then-comprehension** (generate code, then ask follow-up questions to understand it), **hybrid code-explanation** (ask for code *with* explanations), and **conceptual inquiry** (ask only conceptual questions, then write the code yourself).
- The authors note the sample was small, the quiz measured comprehension shortly after the task, and the pattern analysis does not establish cause. Their summary for individuals: "Cognitive effort—and even getting painfully stuck—is likely important for fostering mastery" ([Anthropic](https://www.anthropic.com/research/AI-assistance-coding-skills)).

**2. Perceived vs actual speed (METR, July 2025).** In a randomised controlled trial with 16 experienced open-source developers working on 246 real issues in repositories they knew well, using early-2025 AI tools, developers who were allowed AI tools took **19% longer**. Beforehand they expected AI to speed them up by 24%. Afterwards they *still* believed it had sped them up by 20% ([METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)). METR stresses that this is a snapshot of one setting, that its developers aren't representative of all software work, and that AI may help more in unfamiliar codebases or for less experienced developers. **METR's own page now marks these results as out of date and links to a February 2026 update.** ⚠ Verify the current state before citing the 19% figure.

Together, the two studies teach the lesson that matters most: **your feeling of productivity and learning isn't a reliable measurement.** Measure instead.

**Rules for this book:**

| Rule | Why | How |
|---|---|---|
| **1. First attempt without AI** for core skills (SQL, Python, retrieval logic, eval design) | Getting stuck is part of how mastery forms | Give it a 30–45-minute timebox before asking for help |
| **2. Use AI to explain, not just to produce** | The higher-scoring patterns combined generation with comprehension | After generating code, ask "why this approach, and what would break it?" Then explain it back in your own words |
| **3. Delegate freely only once you understand** | You must be able to debug and defend everything you ship | Delegate boilerplate and refactors once you can do them yourself |
| **4. Measure, don't feel** | Perceived speed-ups can be wrong | Log time-to-done and defects for a few builds with and without AI |
| **5. Explain every line in your portfolio** | Interviewers will ask "why did you do it this way?" | Before publishing, walk through the code aloud as if in an interview |
| **6. Own the spec** | In FDE work, deciding what to build is the scarce skill | Write the build spec yourself; let the agent implement it (Chapter 10) |

**So what.** Every build spec in this book includes a "hand this to your coding agent" prompt. Use it *after* you've written your own design and attempted the core logic, not instead of doing so. An interviewer can tell within five minutes whether you understand your own project.

> **Pause and think (2):** For your last AI-assisted coding session, which of the six interaction patterns above best describes what you did? Would you pass a debugging quiz on that code tomorrow?

## 6. Choose three portfolio projects now

**Core idea:** decide on your three portfolio projects in week 2, so that every later build feeds one of them instead of producing scattered exercises.

**Intuition.** Fifty small labs show that you're diligent. Three deep, well-documented projects show that you can deliver. Interviewers remember stories, not lists.

**Precision.** Taken together, the three projects should cover all three FDE hats (Chapter 01) and the highest-priority gaps from your audit:

| Project | Covers | Built from | What makes it FDE-grade |
|---|---|---|---|
| **P1: Domain knowledge assistant** | Engineer + problem finder | Ch 13–17, 27–29 | Permission-aware retrieval, citations, an eval set built with a real domain user, measured improvements, a cost per query |
| **P2: Agentic document workflow** | Engineer + product scout | Ch 14, 18, 22–25 | Document extraction, validation, human approval, resumes after a crash, an audit trail, field-level accuracy |
| **P3: Reduced capstone** | All three hats | Ch 38–45 | Discovery notes, a scope doc with metrics, a pilot-style measurement and handover docs, alongside the system |

**Rules for choosing:**
1. **Find a real user.** A friend's business, a local NGO, a college department, or a team at your current company (with permission). One real user beats any amount of synthetic polish. Never use confidential data in a public project. Use public datasets, or data the owner has cleared.
2. **Pick a domain with Indian relevance if you can:** insurance, lending, healthcare, government services, multilingual support. It's differentiated, and you understand the context.
3. **Measure something.** Every project needs at least one number: accuracy on an eval set, time saved in a timed comparison, cost per task.
4. **Write it up as a case study:** the problem, the user, the constraints, the design, the trade-offs, the results, what you'd do next. Chapter 47 covers the format.

**So what.** By week 24 you should have three projects, each with a public repository, a write-up and a short demo video. That's the core of your application (Chapter 47).

## 7. Learn in public

**Core idea:** sharing what you learn, as you learn it, deepens your understanding and creates visibility, both of which you need.

**Precision.** In his essay "Learn in Public," swyx (Shawn Wang) recommends "a habit of creating learning exhaust" (blogs, talks, answers, videos), and advises: "make the thing you wish you had found" when you were learning. His argument: "by far the biggest beneficiary of you trying to help past you is future you." He also warns against judging results by likes or stars: "just talk to yourself from 3 months ago" ([swyx](https://www.swyx.io/learn-in-public), Jun 2018).

For an FDE candidate, learning in public is also *practice for the job*. Explaining a technical result clearly to a non-specialist audience is skill M2, and writing a measured write-up is skill M1.

**A sustainable cadence:**
- **Weekly:** one short post on what you built or learned, with one number or one surprise in it.
- **Per milestone:** one long-form write-up (the portfolio case study).
- **Never:** share employer-confidential information, customer data, or anything covered by an NDA. In FDE work, confidentiality is a hard line, so practise it now.

**So what.** Twenty-six weekly posts and three case studies, by week 26, form a public record of how you think. Recruiters and hiring managers do read them.

## 8. Doing this alongside a full-time job

**Core idea:** your current job is your best training ground, so use it deliberately instead of treating it as competition for your study time.

**Precision. Four practical moves:**

1. **Turn your job into field practice.** Volunteer for anything customer-facing: requirement calls, demos, user acceptance testing, production support. Apply Chapter 03's habits at work: the 5 Whys, the assumptions log, bottom-line-first updates. Those become story-bank material.
2. **Look for an internal path.** Many IT services firms and GCCs have client-facing AI teams. An internal transfer into one is a low-risk step toward FDE work (the "first move" options in Chapter 01's trade-off table).
3. **Protect energy, not just time.** Put build sessions where your energy is highest, often early mornings or weekends, and put the lighter tasks (reading, quizzing) on tired weekday evenings.
4. **Plan for bad weeks.** Releases, travel and illness will happen. A **minimum viable week** keeps momentum: the Sunday quiz plus one build step. Two minimum weeks in a row means it's time to re-plan, not to feel guilty.

**So what.** Consistency beats intensity. Eleven focused hours a week for 26 weeks is about 280 hours of deliberate practice, enough to transform a portfolio. Thirty hours a week for three weeks followed by burnout isn't.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Breadth vs depth | **Follow the whole book** | Focus on your top-priority gaps | You have about 26 weeks and want completeness | You have an interview in under 6 weeks (use the 4-week path in the front matter) | Breadth with no depth gives weak projects; depth with no breadth leaves design-round blind spots |
| When to apply | **After M4/M5** (about week 19–21) | Now | Your portfolio is thin | You already have 2 or more production stories and a strong project | Applying too early burns good opportunities; applying too late misses market timing |
| AI tool use | **Comprehension-first** | Delegation-first | Learning a new core skill | The skill is boilerplate you've mastered | Delegating too early creates skill gaps that interviews expose |
| Portfolio user | **Real user** | Synthetic scenario | Any real user is reachable | Data access is impossible (then use public data plus a realistic fictional brief) | Synthetic-only projects lack Hat 2 evidence |
| Learning in public | **Weekly short posts** | Occasional long posts | You want habit and visibility | You prefer deep writing and can commit to one a month | Silence means no visibility; oversharing risks confidentiality breaches |
| First move | **Internal transfer** | External FDE role | Your company has client-facing AI work | Your portfolio meets the bar and the market is open | A slower start vs a riskier jump |

## Sahyadri Mutual: where you come in

*No engagement beat in this chapter.* This chapter is about you. One connection, though: the reduced capstone (portfolio project P3, week 24) is your own version of the Sahyadri engagement. Pick a fictional or volunteer organisation, and run it through discovery, scope, a thin-slice POC, a pilot-style measurement and a handover, using Chapters 02, 38–40 and 45. When an interviewer asks "have you ever run an engagement?", P3 is the start of your answer, together with whatever real field moments you've collected at work.

## Build spec: Skill audit and roadmap tracker

- **Goal:** produce your evidence-based skill audit, your personalised 26-week plan and your portfolio choice, plus a tracker that keeps them current.
- **Stack:** YAML plus a small Python CLI, and Markdown output. Optionally a radar chart (matplotlib).
- **Inputs:** your own work history and artifacts.
- **Steps:**
  1. Create `skills.yaml` with the 24 skills. For each skill, record: current (0–4), target, importance (1–3), leverage (1–3), and evidence (a list of links or story titles).
  2. Build `roadmap.py audit`, which validates the evidence rule (a score above 2 requires at least one evidence item; flag any violations), computes priorities and prints the top 8 gaps.
  3. Build `roadmap.py plan`, which takes your start date and hours per week and produces `plan.md`: the week table from §3 with real dates, stretched proportionally if your hours are under 10.
  4. Write `portfolio.md`: your three projects, the real user for each, the metric each will report, and which gaps each one closes.
  5. Run the audit again at weeks 6, 12, 19 and 24, and commit each snapshot so you can see your progress over time.
- **Acceptance criteria:**
  - [ ] All 24 skills scored; any score above 2 without evidence makes the command exit with an error (write a test for this)
  - [ ] Top-8 gap list with priorities, and a one-line action for each
  - [ ] `plan.md` with real dates and all milestones M0–M7
  - [ ] `portfolio.md` naming a real or clearly described user and one metric per project
  - [ ] An optional radar chart comparing current scores with targets
- **Stretch:** add `roadmap.py week`, which prints this week's chapters, build, interview-track tasks and the chapters due for a spaced re-quiz.

**Hand this to your coding agent:**
```text
Build a Python CLI `roadmap.py` (argparse, pydantic, PyYAML, optional matplotlib).
`audit skills.yaml`: load 24 skills {id, domain, name, current 0-4, target 0-4, importance 1-3, leverage 1-3,
evidence: list[str]}; fail with a clear error if current > 2 and evidence is empty; compute
priority = importance * max(0, target-current) * leverage; print the top 8 as a table; `--radar out.png` draws
current vs target per skill. `plan --start YYYY-MM-DD --hours N`: render the 26-week plan from a bundled
weeks.yaml into plan.md with real dates; if N < 10 stretch each week by 10/N (round up). `week --date D`:
show that week's plan plus chapters due for spaced re-quiz at +1 day, +7 days, +30 days after their first study
date. Include pytest tests for the evidence rule, the priority formula and the stretching logic.
```

## Mental game

The gap between where you are and an FDE offer can feel huge when you look at the whole of it. Don't look at the whole of it. Look at this week's build and this Sunday's quiz. Progress in this plan is designed to be visible: re-audits every six weeks, a public post every week, a published project every few months. When motivation dips, and it will, look back at your week-6 audit snapshot. The point of recording evidence isn't just to convince interviewers. It's to convince yourself that you're improving.

## Interview corner

1. **"What have you been learning recently, and how?"**
   *Testing:* learning velocity and self-direction.
   *Outline:* name a specific topic, why you chose it (a gap you identified), how you learned it (built X, measured Y, wrote it up), and what surprised you. Mentioning practice testing or spaced review signals a deliberate learner.

2. **"You have two years of experience; most of our FDEs have more. Why are you ready?"**
   *Testing:* self-awareness and evidence.
   *Outline:* acknowledge the gap honestly, then present proof: production systems with measured results, customer-facing stories, portfolio projects with real users. Show that you've identified your gaps and are closing them on purpose.

3. **"How do you use AI tools in your work and learning?"**
   *Testing:* judgement about AI-assisted engineering.
   *Outline:* you use them heavily, but deliberately: comprehension-first for new skills, delegation for mastered boilerplate, owning the spec, reviewing everything. Mention that perceived speed-ups can mislead (METR), and that you measure instead.

4. **"Walk me through the project you're proudest of."**
   *Testing:* depth and ownership.
   *Outline:* the problem and the user, the constraints, the key design decisions with the alternatives you rejected, the measured results, what went wrong, what you'd do next. Be ready for "why not X?" on any choice.

5. **"Where are you weakest, and what are you doing about it?"**
   *Testing:* honesty and a growth plan.
   *Outline:* a real gap from your audit (not a disguised strength), the evidence that it's a gap, your concrete plan, and your progress so far.

6. **"How do you keep up with a field that changes this fast?"**
   *Testing:* sustainable learning.
   *Outline:* stable fundamentals first (retrieval, evals, systems), a light routine for new developments, learning by building small tests of new tools, and writing up findings.

## Checklist

- [ ] I've scored all 24 skills, with evidence for every score above 2.
- [ ] I know my top 8 gaps by priority, with one action each.
- [ ] I have a dated 26-week plan with milestones M0–M7 in my calendar.
- [ ] I've chosen 3 portfolio projects, each with a user and a metric.
- [ ] I've scheduled a weekly retrieval-practice session (the Sunday quiz).
- [ ] I follow the six AI-tool rules, and I've logged at least one with/without-AI comparison.
- [ ] I've published my first learning-in-public post.

## Key takeaways

- With two years of experience you sit below the most common FDE experience band, so **compensate with direct evidence**: production work, real users, measured results.
- The FDE skill map has **four domains and 24 skills**. Your biggest return is usually in evaluation, system design, discovery and writing, not more RAG.
- **Score with evidence:** no artifact, no score above 2.
- Follow the **26-week plan** on three tracks (book, evidence, interview), with milestones treated as gates.
- Learn with **practice testing and spacing**. Rereading and highlighting are rated low-utility.
- **Use AI tools comprehension-first** for core skills. Studies show that how you use them affects learning, and that perceived productivity can be wrong.
- **Choose 3 portfolio projects in week 2**, learn in public weekly, and **use your current job** as field practice.

## Answers to "Pause and think"

**(1) Your three strongest skills.** If you named a concrete artifact for each (a repository, a document, a dashboard, a story with a number in it), your scores are probably honest. If you hesitated on any of them, apply the rule: no artifact, no score above 2. Most people lower at least one score here. That's the audit working, not failing.

**(2) Your last AI-assisted session.** If it looked like delegation or progressive reliance and you can't explain the code, that code is a liability in an interview. Redo the core part without AI, or go through it with the generation-then-comprehension pattern until you can explain every line and predict what breaks it.

## What's next

Part 0 is complete: you know what the role is, how an engagement runs, the mindset it needs, and your own plan. Part I starts building the engineering foundation, beginning with Chapter 05: production Python and the craft of writing code a customer's team can keep running after you leave.

## Sources

- [Henley Wing Chiu, "What I learned analyzing 1K forward deployed engineer jobs", Bloomberry, updated 25 Jan 2026](https://bloomberry.com/blog/i-analyzed-1000-forward-deployed-engineer-jobs-what-i-learned/): experience-band distribution and technology frequencies in FDE postings. Read this session (for Ch 01).
- [OpenAI careers, "Forward Deployed Engineer (FDE) – SF"](https://openai.com/careers/forward-deployed-engineer-(fde)-sf-san-francisco/): the 5+ years requirement, including customer-facing work. Read this session (for Ch 01); postings change.
- [Association for Psychological Science, "Which Study Strategies Make the Grade?", 10 Jan 2013](https://www.psychologicalscience.org/news/releases/which-study-strategies-make-the-grade.html): Dunlosky et al.'s review of ten learning techniques. Practice testing and distributed practice were rated high utility; summarisation, highlighting and rereading low. Read this session.
- [Anthropic, "How AI assistance impacts the formation of coding skills", 29 Jan 2026](https://www.anthropic.com/research/AI-assistance-coding-skills): an RCT with 52 engineers; quiz scores of 50% vs 67%; no significant speed difference; the six interaction patterns; the authors' caveats and recommendations. Read this session. Paper: [arXiv 2601.20245](https://arxiv.org/abs/2601.20245) ⚠ unverified link (abstract page not opened this session).
- [METR, "Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity", 10 Jul 2025](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/): an RCT with 16 developers and 246 issues; 19% longer with AI; a 24% forecast speed-up and a 20% perceived one; caveats. Read this session. The page is marked out of date and links to a February 2026 update, which was not read (⚠ Verify the current findings).
- [swyx (Shawn Wang), "Learn In Public", Jun 2018](https://www.swyx.io/learn-in-public): "learning exhaust," "make the thing you wish you had found," the benefit to your future self, and not judging by likes. Read this session.
