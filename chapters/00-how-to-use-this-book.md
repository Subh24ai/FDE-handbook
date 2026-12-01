# How to Use This Book

> **In one minute:** A Forward Deployed Engineer (FDE) is paid to close the gap between what AI can do in a demo and what it actually does inside a real organisation. Closing that gap takes four kinds of skill at once: engineering, AI depth, system design, and the human craft of making a customer succeed. This book teaches all four, in the order you will need them, by following a single (fictional) engagement with **Sahyadri Mutual**, a Pune-based insurer, from the first call to production. Each chapter explains *why* before *how*, ends with a build spec you can ship, and prepares you for the interview questions on that topic.

## The whole book on one page

```mermaid
mindmap
  root((AI FDE))
    Why
      The role
      Operating model
      Mindset
      Your roadmap
    Engineering bedrock
      Production Python
      APIs and services
      Data engineering
      Cloud and DevOps
      Enterprise integration
      AI coding tools
    LLM foundations
      How LLMs work
      Model selection
      Prompt and context engineering
      Structured outputs and tools
      Embeddings and vector search
      RAG basic and advanced
      Document intelligence
      Fine-tuning
      Serving open models
      Multimodal and voice
    Agents
      Agent loop
      Patterns and frameworks
      MCP
      Multi-agent and HITL
      Computer use
    Production AI
      Evaluation
      Observability
      Guardrails
      Security
      Cost and latency
      Reliability
      Privacy and compliance
    System design
      Framework
      Knowledge assistants
      Agents and automation
      Platforms at scale
    Forward-deployed craft
      Discovery
      Scoping and business case
      POC to production
      Inside the customer
      Communication
      Field to product
      Inner game
    Proof
      Capstone
      Portfolio
      Interview loop
      First 90 days
    Method
      Brief to delivered product
```

## How an engagement flows, and where each Part fits

```mermaid
flowchart LR
  A["Pre-sales and brief<br/>Part 0"] --> B["Discovery<br/>Ch 38"]
  B --> C["Scope and metrics<br/>Ch 39"]
  C --> D["POC build<br/>Parts I-III"]
  D --> E["Security and compliance<br/>Ch 30, 33"]
  E --> F["Pilot with real users<br/>Part IV"]
  F --> G["Production rollout<br/>Ch 32, 40"]
  G --> H["Adoption, handover, expansion<br/>Ch 40-43"]
  H -. "field feedback" .-> I["Core product<br/>Ch 43"]
  D -. "design reasoning" .-> J["System design<br/>Part V"]
```

## The four skill layers

| Layer | The question it answers | Parts |
|---|---|---|
| **Engineering** | Can you build and integrate real software in someone else's environment? | I |
| **AI depth** | Do you understand LLMs, retrieval and agents well enough to debug them? | II, III |
| **Production and design** | Can you make it trustworthy, affordable and reliable, and defend the architecture? | IV, V |
| **Forward-deployed craft** | Can you find the real problem, align people and drive adoption? | 0, VI |

Most GenAI engineers with two years of experience are strong on AI depth, uneven on production, and untested on the forward-deployed craft. Interviewers for FDE roles probe all four. Start with Chapter 04's self-assessment to find your own gaps.

## How every chapter is built

1. **In one minute**, **Key terms** and a **mind map**: the orientation.
2. **Why this matters for an FDE**: the field reality.
3. **Concept sections**: core idea → intuition → precision → worked example → so what.
4. **Decisions and trade-offs**: when to pick what.
5. **Sahyadri Mutual beat**: the concept applied in the running engagement.
6. **Build spec**: a lab you can build by hand or hand to an AI coding agent.
7. **Mental game**, **Interview corner**, **Checklist**, **Key takeaways**, **Answers to "Pause and think"**, **What's next** and **Sources**.

## The appendices

| Appendix | Use it for |
|---|---|
| **A: Master mind map** | The whole book on one page, plus which Parts build on which |
| **B: Glossary** | Every key term, A–Z, with the chapter that defines it |
| **C: Cheat sheets** | One page per Part: the decisions, the measured numbers and a checklist |
| **D: Templates** | Discovery questions, scope one-pager, design one-pager, status update, PRR checklist, handover pack, field note, README, STAR+ and more |
| **E: Interview question bank** | Every interview question in the book, with what it tests and an answer outline |
| **F: Reading list and sources** | Every source cited, grouped by Part, with its verification notes |
| **G: 26-week study plan and tracker** | Chapter 04's plan as a working tracker, plus fast-track variants |
| **H: Stack decision tables** | When to pick which model, vector store, framework, OCR, serving, eval, observability and gateway option |

## How to read the experiments

Most chapters include a small experiment run for this book: retrieval tests, judge calibration, guardrail rates, fault injection, pilot simulations and so on. They ran on one laptop (an Apple M4) with small local models (mostly 0.5B–3B parameters), self-written fictional data, and modest sample sizes, all stated in each chapter's Sources. Some analyses use **constructed** or **simulated** data to demonstrate a method, and they say so. Read the numbers as "in one test, under these conditions": they show mechanisms, failure modes and methods you can rerun on your own data, not general rates for any product or model. Each build spec gives you the shape of the code to repeat them.

## Pick your path

| Path | Who it is for | Order |
|---|---|---|
| **Full** | about 6 months, new to FDE work | Chapters 01 → 51, with the Appendix G plan |
| **Interview in 4 weeks** | already strong on RAG and agents | 01–03, 27, 34–40, 46–50, plus Appendix E |
| **Customer skills first** | strong engineer, little client exposure | 02, 03, 38–44, then the 45 capstone |
| **Production first** | built demos, never shipped | 05, 06, 08, 27–33, 40 |
| **Client delivery / independent FDE** | you take client briefs and must deliver end to end | 52 first, then the chapters it points to (38–40, 34, 27–33, 08), then 45 as the worked example |

## A note on accuracy

AI tools, model names and prices change month to month. Every fast-moving fact in this book carries an "as of" date. Any number that could not be checked is tagged **⚠ Verify**. Every chapter ends with sources you can check yourself. Sahyadri Mutual, its people and its numbers are **fictional**. Real companies appear only as described in public sources.
