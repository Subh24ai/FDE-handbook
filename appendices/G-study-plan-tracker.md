# Appendix G: 26-Week Study Plan and Tracker

> Chapter 04 explains the plan and why it's ordered this way. This appendix is the working tracker: the same weeks, milestones (M0–M7) and portfolio projects (P1–P3), with the skill IDs from Chapter 04's skill map (T1–T13, C1–C4, B1–B3, M1–M4) attached to each week, columns to log evidence, and fast-track variants. The plan assumes about 10–12 hours a week alongside a full-time job (Chapter 04's planning assumption). If you have less time, stretch the calendar rather than skipping the builds.

## The skill IDs (from Chapter 04)

| ID | Skill | ID | Skill |
|---|---|---|---|
| T1 | Production Python | C1 | Discovery and problem framing |
| T2 | APIs and services | C2 | Working inside a customer |
| T3 | Data engineering and SQL | C3 | Stakeholder management |
| T4 | Cloud, containers, DevOps | C4 | Delivery from POC to production |
| T5 | Enterprise integration | B1 | Business and domain acumen |
| T6 | LLM fundamentals and model selection | B2 | Scoping, metrics, business case |
| T7 | Prompting, structured output, tools | B3 | Field-to-product thinking |
| T8 | Retrieval and RAG | M1 | Technical writing |
| T9 | Documents, fine-tuning, serving, voice | M2 | Explaining AI to non-experts |
| T10 | Agents | M3 | Demos and presentations |
| T11 | Evaluation and observability | M4 | Interviewing and storytelling |
| T12 | Safety, security, cost, reliability, compliance | | |
| T13 | AI system design | | |

## The tracker

Copy this table into a spreadsheet. Fill in "Done" (date), "Evidence" (a link to the repo, write-up or recording) and "Re-audit" at each milestone.

| Week | Chapters | Build (evidence track) | Skills | Milestone | Done | Evidence |
|---|---|---|---|---|---|---|
| 1–2 | 01–04 | JD decoder; engagement kit; operating system; skill audit | B1, M1 | **M0:** audit done; 3 portfolio projects chosen | | |
| 3 | 05–06 | Typed async LLM client; streaming API with auth and queues | T1, T2 | | | |
| 4 | 07 | Ingestion pipeline with quality checks and PII masking | T3 | | | |
| 5 | 08 | Containerise and deploy with Terraform and CI/CD | T4 | | | |
| 6 | 09–10 | Permission-aware bot front end; spec-driven build with a coding agent | T5, T1 | **M1:** a deployed, tested service on a public URL; re-audit | | |
| 7 | 11–12 | Tokenizer comparison (English/Hindi/Marathi); model bake-off harness | T6, M2 | | | |
| 8 | 13–14 | Prompt-regression suite; validated structured extraction | T7 | | | |
| 9 | 15–16 | Vector-store comparison; baseline RAG with citations | T8 | | | |
| 10 | 17 | Measured advanced-RAG improvements | T8, T11 | | | |
| 11 | 18–19 | Document pipeline with field-level accuracy; small fine-tune vs prompting | T9 | | | |
| 12 | 20–21 | Self-hosted model throughput; voice prototype with latency breakdown | T9 | **M2:** portfolio project 1 (RAG plus evals) published with a write-up; re-audit | | |
| 13 | 22–23 | Agent from scratch, then in a framework | T10 | | | |
| 14 | 24–25 | MCP server; workflow with human approval that resumes after a crash | T10, T5 | | | |
| 15 | 26 | Browser agent on a mock legacy portal | T10, T12 | **M3:** portfolio project 2 (agentic workflow) published | | |
| 16 | 27 | Eval harness with a calibrated judge | T11 | | | |
| 17 | 28–29 | Tracing, feedback loop, guardrails | T11, T12 | | | |
| 18 | 30–31 | Red-team suite; cost and latency model | T12 | | | |
| 19 | 32–33 | Gateway with fallback, CI eval gate; compliance checklist | T12, T4 | **M4:** portfolio projects hardened to production grade; re-audit | | |
| 20 | 34–35 | Design template; 2 design case studies written up | T13, M1 | | | |
| 21 | 36–37 | 2 more design case studies; first mock design interview | T13, M4 | **M5:** a mock design interview scored on the Ch 34 rubric | | |
| 22 | 38–40 | Discovery questionnaire, scope doc, readiness checklist | C1, B2, C4 | | | |
| 23 | 41–44 | Access plan, status template, field-feedback report, personal system | C2, C3, B3, M1 | | | |
| 24 | 45 | Reduced capstone | C1–C4, M3 | **M6:** portfolio project 3 (the capstone) published | | |
| 25 | 46–48 | Target-company list; portfolio review; take-home practice | M4, M1 | Applications start | | |
| 26 | 49–51 | Mock loops; 30-60-90 plan | M4, M3 | **M7:** active interview pipeline | | |

*(Weeks, builds and milestones are copied from Chapter 04. The Skills column maps each week to Chapter 04's skill-to-chapter table.)*

**Portfolio projects (Chapter 04):** **P1** domain knowledge assistant (by M2) · **P2** agentic document workflow (by M3) · **P3** reduced capstone (by M6). Chapter 47 adds two optional signature projects chosen for your target roles.

## Weekly log

| Week | Hours planned / actual | Chapter summary from memory (5 lines) | "Pause and think" answered before reading? | Build status | Story added to the bank (Ch 50) | Quiz score (self) | Next week's top 3 |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |

## Milestone re-audits

At M1, M2, M4 and M5, rescore every skill (1–4, Chapter 04's rubric) **with evidence links**, and compare with the previous audit. Re-plan if any milestone slips by more than two weeks (Chapter 04: "A plan you re-plan is still a plan; a plan you ignore is a wish").

## Fast-track variants (from PLAN.md's learning paths)

| Path | Who | Order | Use with |
|---|---|---|---|
| **Full** | 6 months, from zero FDE experience | 01→51 in order | This tracker |
| **Interview in 4 weeks** | Already strong on RAG and agents | 01, 02, 03, 27, 34–37, 38–40, 46–50 | Appendix E (question bank), Appendix C (cheat sheets) |
| **Customer skills first** | Strong engineer, weak on client work | 02, 03, 38–44, then the capstone (45) | Appendix D (templates) |
| **Production first** | Built demos, never shipped | 05, 06, 08, 27–33, 40 | Appendix H (stack decisions) |

**The 4-week interview variant, week by week:**

| Week | Read | Do |
|---|---|---|
| 1 | 01, 02, 03, 27 | Write 6 STAR+ stories (Ch 50); build or refresh one eval harness; 4 coding practice sessions (Ch 48 problems 1–4) |
| 2 | 34–37 | Two timed design mocks (45 min) with a partner; 2 debugging drills (Ch 48) |
| 3 | 38–40, 46–47 | Rewrite your README and resume (Ch 47); 1 case-round mock (Ch 49); target list (Ch 46) |
| 4 | 48–50 | 2 full mock loops; finish 12 stories; apply; prepare questions for interviewers |
