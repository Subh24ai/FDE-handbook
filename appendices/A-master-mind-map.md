# Appendix A: Master Mind Map

> The whole book on one page: what the FDE role is, what you need to know, how the work is done, and how to get hired. Then a concept-dependency flowchart showing which parts build on which, so you can see why the chapters come in this order, and what to revisit when something feels shaky.

## The whole book as one mind map

```mermaid
mindmap
  root((Forward Deployed Engineer))
    Role and mindset
      What an FDE is Ch01
      Engagement lifecycle Ch02
      Nine habits Ch03
      26-week roadmap Ch04
    Engineering bedrock
      Production Python Ch05
      APIs and services Ch06
      Data engineering Ch07
      Cloud and DevOps Ch08
      Enterprise integration Ch09
      AI coding tools Ch10
    LLM foundations
      How LLMs work Ch11
      Model selection Ch12
      Prompts and context Ch13
      Structured output and tools Ch14
      Embeddings and vector search Ch15
      RAG Ch16-17
      Documents Ch18
      Fine-tuning Ch19
      Serving Ch20
      Multimodal and voice Ch21
    Agents
      Agent fundamentals Ch22
      Patterns and frameworks Ch23
      MCP A2A ACP Ch24
      HITL and durable execution Ch25
      Computer and browser agents Ch26
    Production AI
      Evaluation Ch27
      Observability Ch28
      Guardrails Ch29
      Security Ch30
      Cost and latency Ch31
      Reliability Ch32
      Privacy and compliance Ch33
    System design
      Framework Ch34
      Knowledge and search cases Ch35
      Agent and automation cases Ch36
      Platform and scale cases Ch37
    Forward deployed craft
      Discovery Ch38
      Scoping and metrics Ch39
      POC to production Ch40
      Inside the customer Ch41
      Communication Ch42
      Field to product Ch43
      Inner game Ch44
    Capstone
      Sahyadri end to end Ch45
    Getting hired
      Hiring landscape Ch46
      Portfolio Ch47
      Coding and debugging rounds Ch48
      Design and customer rounds Ch49
      Behavioural round Ch50
      Offer and first 90 days Ch51
    Delivery playbook
      Brief to delivered product Ch52
```

## Concept dependencies: what builds on what

```mermaid
flowchart TD
    R["Role, lifecycle, habits<br/>Ch 01-04"] --> E["Engineering bedrock<br/>Python, APIs, data, cloud, integration<br/>Ch 05-10"]
    E --> L["LLM foundations<br/>tokens, models, prompts, structured output<br/>Ch 11-14"]
    L --> RET["Retrieval<br/>embeddings, RAG, documents<br/>Ch 15-18"]
    L --> AD["Adaptation and serving<br/>fine-tuning, open models, voice<br/>Ch 19-21"]
    L --> AG["Agents<br/>loops, patterns, MCP, HITL, browser<br/>Ch 22-26"]
    RET --> AG
    RET --> EV["Evaluation and observability<br/>Ch 27-28"]
    AG --> EV
    EV --> SAFE["Guardrails, security, privacy<br/>Ch 29-30, 33"]
    EV --> OPS["Cost, latency, reliability<br/>Ch 31-32"]
    AD --> OPS
    SAFE --> SD["System design<br/>framework and cases<br/>Ch 34-37"]
    OPS --> SD
    R --> CRAFT["FDE craft<br/>discovery, scope, delivery, people<br/>Ch 38-44"]
    SD --> CAP["Capstone<br/>Sahyadri end to end<br/>Ch 45"]
    CRAFT --> CAP
    CAP --> HIRE["Getting hired<br/>landscape, portfolio, interviews, offer<br/>Ch 46-51"]
    CAP --> PLAY["Delivery playbook<br/>client brief to delivered product<br/>Ch 52"]
    SD --> PLAY
    EV -. "the habit behind everything:<br/>measure before you claim" .-> CRAFT
```

## How to use this map

- **When studying:** follow the arrows. If a later chapter feels hard, revisit the chapter it depends on. For example, if agent evaluation is confusing, return to Chapter 27, and to Chapter 22's pass^k.
- **When preparing for interviews:** system design (Ch 34–37) draws on almost everything above it. The craft chapters (Ch 38–44) feed the customer case and behavioural rounds (Ch 49–50).
- **When on an engagement:** the lifecycle (Ch 02) and the capstone (Ch 45) show the order in which these topics show up in practice. Discovery and access come first, evaluation runs throughout, and handover and field-to-product close the loop.
- **Detail:** every chapter opens with its own mind map, and Appendix B defines every term on these maps.
