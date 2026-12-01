# Appendix B: Glossary

> Every key term defined in the chapters, alphabetically, with the chapter that defines it (and later chapters that redefine or extend it). Generated from the chapters' *Key terms* lists by `build/make_appendices.py`.


## 0–9

- **202 Accepted / job resource**: a pattern where the server accepts work, returns a job ID immediately, and exposes the job's status at its own URL. *(Ch 06)*
- **30-60-90 plan**: goals for your first three months: learn, contribute, then own. *(Ch 51)*
- **5 Whys**: asking "why" repeatedly to get past symptoms to a root cause. *(Ch 03)*

## A

- **A2A (Agent2Agent)**: an open protocol for communication between independent agents. *(Ch 24)*
- **Accelerator**: a reusable asset (library, template, reference architecture) that shortens future deployments. *(Ch 43)*
- **Acceptance / kill criteria**: conditions to proceed, and conditions to stop or re-scope. *(Ch 39)*
- **Accessibility tree / ARIA snapshot**: a structured representation of a page's roles, names and states (buttons, textboxes, links). *(Ch 26)*
- **Access package**: "a bundle of all the resources with the access an identity needs," often time-limited (Microsoft Entra entitlement management). *(Ch 41)*
- **Access-request plan**: every system, dataset and permission you need, with the owner, the form or ticket, the lead time, dependencies and a fallback. *(Ch 41)*
- **ACL (access control list)**: who may see a document. In retrieval it becomes allowed group IDs per chunk (Chapter 09). *(Ch 35)*
- **ACP**: either IBM's Agent Communication Protocol (merged into A2A) or Zed's Agent Client Protocol (editor ↔ coding agent). *(Ch 24)*
- **Action limit**: a hard cap on what the agent can do without approval (amount, count, scope). *(Ch 36)*
- **Action tool**: a tool that changes state in another system (refund, update, submit), as opposed to a read tool. *(Ch 36)*
- **Adoption funnel**: trained → tried → regular use → retained → relies on it. *(Ch 40)*
- **Agent**: a system where an LLM dynamically directs its own process and tool usage to accomplish a task. *(Ch 22)*
- **Agent Card**: A2A's JSON document describing an agent's identity, skills, endpoint and authentication. *(Ch 24)*
- **Agentic AI**: systems where a model decides the sequence of steps and tool uses (Chapter 22). *(Ch 25)*
- **Agentic RAG**: the model decides when and what to retrieve, possibly iterating. *(Ch 17)*
- **Agent loop**: observe → decide (think) → act (call a tool) → observe the result → repeat until done. *(Ch 22)*
- **Agent washing**: marketing existing chatbots, assistants or RPA as "agentic" without real agentic capability. *(Ch 25)*
- **AI-assisted automation**: a deterministic workflow with one or more AI steps (extraction, classification, drafting). *(Ch 25)*
- **Air-gapped**: a network with no connection to the internet. *(Ch 20)*
- **Ambiguity tolerance**: the ability to act sensibly when the problem, the data or the goals are unclear. *(Ch 44)*
- **ANN (approximate nearest neighbour)**: an index that finds *most* of the true nearest neighbours, much faster. *(Ch 15)*
- **API contract**: the agreed shape of requests, responses, errors and behaviours that clients rely on. *(Ch 06)*
- **Applicant tracking system (ATS)**: the software that hosts postings (Greenhouse, Lever, Ashby, Workable and others). Its job-board pages are often the most reliable source for a company's postings. *(Ch 46)*
- **Applied AI Engineer / AI Deployment Engineer / Solutions Engineer / Customer Engineer**: related titles. Some are the same job, some are sales-side (Chapter 01's comparison table). *(Ch 46)*
- **Architecture ladder**: prompt → RAG → workflow → agent, with fine-tuning as a side option, climbed only as far as needed. *(Ch 34)*
- **As-is / to-be process**: how work happens today, and how it would happen with the change. *(Ch 38)*
- **At-least-once delivery**: a queue guarantee that a message is delivered one or more times, never zero, so consumers must tolerate duplicates. *(Ch 06)*
- **Attack success rate (ASR)**: the share of attack attempts that achieve the attacker's goal. *(Ch 30)*
- **Attention**: the mechanism by which each token's representation is updated using information from other tokens, weighted by relevance. *(Ch 11)*
- **Authority / delegation**: whose permissions an action runs with: the user's (on-behalf-of) or a service account's. *(Ch 36)*
- **Autonomy level**: how much the agent may decide and do without human approval. *(Ch 22)*

## B

- **Back-of-envelope estimate**: a quick calculation from a few rates and assumptions, used to size a design. *(Ch 34)*
- **Bake-off**: a head-to-head comparison of candidate models on the customer's own task examples. *(Ch 12)*
- **Barge-in**: the user interrupting while the system is speaking. *(Ch 21, Ch 37)*
- **Base, bonus, equity**: fixed cash; variable cash; ownership (RSUs or options). *(Ch 51)*
- **Baseline**: the measured value of a metric before the change, with how it was measured. *(Ch 39)*
- **Batch API**: asynchronous bulk processing at a discount, with a completion window instead of an immediate response. *(Ch 31)*
- **BATNA**: "Best Alternative to a Negotiated Agreement… what you will do if you do not reach a deal" (Harvard Program on Negotiation). *(Ch 51)*
- **Behavioural question**: "Tell me about a time…": a request for evidence from your past, not a hypothetical. *(Ch 50)*
- **Benchmark contamination**: test questions leaking into training data, which inflates scores. *(Ch 12)*
- **Blameless postmortem**: a written incident record that focuses on "contributing causes… without indicting any individual or team" (Google SRE). *(Ch 42)*
- **Blameless review**: examining what went wrong by looking at causes, not culprits (Chapter 42). *(Ch 44)*
- **BLUF (bottom line up front)**: the conclusion or decision needed comes first; supporting detail follows. *(Ch 42)*
- **BM25**: a classic keyword-ranking function based on term frequency (with saturation) and document-length normalisation. *(Ch 17)*
- **BOLA**: Broken Object Level Authorization, where a user can access another user's object by changing an ID. It's #1 in the OWASP API Top 10 (2023). *(Ch 06)*
- **Born-digital PDF**: a PDF generated by software, with an embedded text layer. *(Ch 18)*
- **Boundary**: any place data enters or leaves your code: an LLM response, an HTTP request, a config file, a database row. *(Ch 05)*
- **Browser agent**: an agent that operates web pages, often through the DOM or the accessibility tree rather than pixels. *(Ch 26)*
- **Burn-out (WHO ICD-11)**: "a syndrome conceptualized as resulting from chronic workplace stress that has not been successfully managed," with three dimensions: exhaustion, mental distance or cynicism about one's job, and reduced professional efficacy. WHO states that "It is **not** classified as a medical condition." *(Ch 44)*

## C

- **Calibration**: measuring how well an automated grader agrees with human labels, and fixing it until it does. *(Ch 27)*
- **Calibration (of a grader)**: checking an automated scorer against human judgement before trusting it (Chapter 27). *(Ch 49)*
- **Capability–value gap**: the distance between what a model can do in a demo and the measurable value it delivers inside an organisation. *(Ch 01)*
- **Cascade**: trying a cheaper model first and escalating to a stronger one only when needed. *(Ch 12)*
- **Cascaded vs speech-to-speech**: separate STT, LLM and TTS stages, vs one model that takes and produces audio. *(Ch 21)*
- **Case-study README**: a README that starts with the result and the problem, then the decisions and evidence, then the setup. *(Ch 47)*
- **Catastrophic forgetting**: losing previously learned general abilities after fine-tuning. *(Ch 19)*
- **Catch rate (recall)**: the share of violating cases a guardrail blocks. *(Ch 29)*
- **Change advisory board (CAB)**: the group that approves production changes in many enterprises. *(Ch 09)*
- **Change data capture (CDC)**: streaming row-level changes from a database's change log. *(Ch 07)*
- **Change management**: helping people move from the old way of working to the new one. ADKAR names five elements: awareness, desire, knowledge, ability, reinforcement. *(Ch 40)*
- **Character error rate (CER)**: edit distance between extracted and reference text, divided by reference length. *(Ch 18)*
- **Characterisation test**: a test that records what existing code currently does, so you can refactor it safely. *(Ch 05)*
- **Chargeback / showback**: billing (or reporting) AI spend back to the teams that incur it. *(Ch 37)*
- **Checkpoint**: a saved snapshot of the process state, which allows resuming, inspection and human review. *(Ch 23)*
- **Checkpoint durability mode**: when progress is persisted, either synchronously before continuing, or asynchronously. *(Ch 25)*
- **Chunk**: a retrievable unit of text (a clause, section, paragraph or window). *(Ch 16)*
- **Circuit breaker**: stops calling a failing dependency for a while after repeated failures, then lets a trial request through (half-open). *(Ch 32)*
- **Citation**: a pointer from a claim in the answer to the supporting passage. *(Ch 16)*
- **Claims**: statements inside a token (user ID, groups, roles, expiry). *(Ch 09)*
- **Client brief**: the client's description of their business, process, pain and wishes, before any design. *(Ch 52)*
- **Clustering**: observations grouped by a unit (an adjuster, a branch) that makes them correlated; ignoring it overstates certainty. *(Ch 39)*
- **Coding agent**: an AI system that reads code, runs tools (shell, tests, editors) and makes multi-step changes, not just suggestions. *(Ch 10, Ch 26)*
- **Cognitive offloading**: letting a tool do the thinking, so that you finish the task but don't learn from it. *(Ch 04)*
- **Cohen's kappa**: an agreement statistic that corrects for agreement expected by chance. *(Ch 27)*
- **Compaction**: summarising a long conversation so it can continue within the window. *(Ch 13)*
- **Computer-use agent**: a model that operates a computer through screenshots plus mouse and keyboard actions. *(Ch 26)*
- **Concurrent calls**: voice sessions active at the same time; the driver of voice capacity. *(Ch 37)*
- **Confidence interval**: a range likely to contain the true metric value, given the sample size. *(Ch 27)*
- **Confidence score**: a signal of how likely an extracted value is correct. *(Ch 18)*
- **Confused deputy**: a privileged component (such as an AI agent) tricked into using its own permissions on behalf of a less-privileged user. *(Ch 09, Ch 30)*
- **Connector**: a component that syncs content and permissions from a source (SharePoint, Confluence, a ticketing system) into your index. *(Ch 35)*
- **Consent Manager**: a platform through which a Data Principal can "give, manage, review or withdraw consent". Under the Rules, these "must be companies based in India." *(Ch 33)*
- **Container image**: a packaged, immutable filesystem plus metadata that runs the same way anywhere a container runtime exists. *(Ch 08)*
- **Context engineering**: curating everything placed in the model's context window on each call: instructions, documents, history, tool results. *(Ch 13)*
- **Context file**: a repository file that gives agents persistent project instructions (for example `CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`). *(Ch 10)*
- **Context rot**: the decline in a model's ability to use information as the context grows longer. *(Ch 13)*
- **Context switching**: moving attention between unrelated tasks or customers, each switch costing time and focus. *(Ch 44)*
- **Contextual header / contextual retrieval**: adding document-level context to each chunk before indexing. *(Ch 16)*
- **Context window**: the maximum number of tokens (input plus output) a model can process in one request. *(Ch 11)*
- **Continuous (iteration-level) batching**: adding and removing requests from a running batch at each generation step, instead of waiting for a whole batch to finish. *(Ch 20)*
- **Cosine similarity / distance**: a similarity measure based on the angle between vectors (distance = 1 − similarity). *(Ch 15)*
- **Cost per task**: the full token cost of completing one unit of work, including retries and reasoning tokens. *(Ch 12)*
- **Coverage guard**: a deterministic check that refuses questions about products or topics the system has no documents for. *(Ch 29)*
- **Criteria drift**: grading outputs changes your understanding of what "good" means. *(Ch 27)*
- **Critical path**: the chain of dependent tasks that determines the earliest finish date. *(Ch 41)*
- **Customer obsession vs obedience**: serving the customer's underlying goal vs executing their literal request. *(Ch 03)*
- **Customer role-play**: an interviewer plays a customer stakeholder (sponsor, sceptic, compliance), and you run the conversation. *(Ch 49)*

## D

- **Data contract**: an agreement between a data producer and its consumers on schema, meaning, quality, freshness and ownership. *(Ch 07)*
- **Data Fiduciary**: "An entity that decides why and how personal data is processed, either alone or with others" (DPDP, as summarised by PIB). *(Ch 33)*
- **Data Principal**: "The individual to whom the personal data relates." *(Ch 33)*
- **Data Processor**: "Any entity that processes personal data on behalf of a Data Fiduciary." *(Ch 33)*
- **Data quality dimensions**: completeness, validity, uniqueness, consistency, timeliness, accuracy. *(Ch 07)*
- **Data readiness**: whether the data for a use case exists, is accessible, is good enough, is fresh enough, and may legally be used. *(Ch 07, Ch 38)*
- **Data residency / localisation**: where data is stored and processed; localisation rules require it to stay in a country. *(Ch 33)*
- **Day-two operations**: running the system after go-live: monitoring, evals, cost, updates, incidents, support. *(Ch 52)*
- **Debugging round**: fixing a provided broken program or system, often with tests or logs as clues. *(Ch 48)*
- **Decision memo**: a document that frames one decision: context, options, recommendation, consequences. *(Ch 42)*
- **Decomposition / case round**: an ambiguous business problem to break into parts and a plan, often with little or no code. *(Ch 49)*
- **Deep dive**: the part of the design you examine in detail. Choose the riskiest or most interesting component. *(Ch 34)*
- **Deep work block**: an uninterrupted stretch (here, 90 minutes or more) for demanding work such as design, debugging or writing. *(Ch 44)*
- **Deflection / containment**: the share of customer queries resolved without a human. *(Ch 35)*
- **Delta / Dev**: Palantir's internal names for its forward-deployed engineers and its product software engineers. *(Ch 01)*
- **Deployment model**: where the system runs and who operates it: vendor SaaS, single-tenant, the customer's cloud account, on-prem, air-gapped. *(Ch 08)*
- **Deprecation / retirement**: a provider announcing a model's end of life, then switching it off. *(Ch 12)*
- **Design doc**: "the place to write down the trade-offs you made in designing your software" (Ubl). *(Ch 42)*
- **Difference-in-differences (DiD)**: comparing the change in the treated group with the change in a control group over the same period, to remove shared time effects. *(Ch 40)*
- **Dilution**: your percentage ownership shrinking as the company issues new shares. *(Ch 51)*
- **Disagree and commit**: challenging a decision openly, then backing it fully once it's made. *(Ch 03)*
- **Discovery**: the stage that answers "what problem, if solved, creates the most value?" (Chapter 02). *(Ch 38)*
- **Distillation**: training a smaller "student" model on outputs from a larger "teacher" model. *(Ch 19)*
- **Distributed practice (spacing)**: spreading study sessions over time instead of cramming. *(Ch 04)*
- **DPA (data processing agreement)**: the contract terms under which a processor handles a fiduciary's data. *(Ch 33)*
- **Drift**: a change over time in inputs (input drift), in the world the system depends on (content drift), or in output quality (quality drift). *(Ch 28)*
- **Durable execution**: running a workflow to completion despite process crashes, by persisting its progress and resuming. *(Ch 25)*

## E

- **Egress**: outbound traffic from your network. Controlling egress decides what your system can reach. *(Ch 08)*
- **Elicitation**: a server asking the user (through the client) for additional information. *(Ch 24)*
- **Embedding**: a vector (list of numbers) representing a token, learned so that similar meanings end up near each other. *(Ch 11, Ch 15)*
- **Employer IP**: code and materials owned by your employer under your employment agreement. Not yours to publish. *(Ch 47)*
- **Endpointing / turn detection**: deciding that the user has finished speaking. *(Ch 21)*
- **End-state evaluation**: checking the final state of the system (the right record updated, nothing else changed), not just the agent's claim of success. *(Ch 26)*
- **Engagement**: the full body of work an FDE does with one customer, from the first conversation to handover. *(Ch 02)*
- **Environments**: separate development, staging and production deployments. *(Ch 52)*
- **Error analysis**: reading real outputs, naming the failure types, and counting them. *(Ch 27)*
- **Escalation path**: an agreed, polite sequence for unblocking issues: owner → manager → sponsor. *(Ch 41)*
- **ETL / ELT**: Extract-Transform-Load (transform before storing) vs Extract-Load-Transform (store raw, then transform). *(Ch 07)*
- **Eval-driven development**: changing the system only with an eval to show the change helped. *(Ch 27)*
- **Eval (evaluation)**: a repeatable measurement of system behaviour on a defined set of cases. *(Ch 27)*
- **Evaluator-optimiser**: one step produces an output, another evaluates it, and the first revises. *(Ch 23)*
- **Event log**: timestamped records of process steps (case ID, activity, time) from systems, the raw material of process mining. *(Ch 38)*
- **Evidence-based scoring**: rating a skill only as high as the strongest artifact or story that proves it. *(Ch 04)*
- **Exact (brute-force) search**: comparing the query with every vector. Perfect recall, slow at scale. *(Ch 15)*
- **Exception queue**: where cases the automation can't complete go for humans. *(Ch 36)*
- **Excessive agency**: an LLM with more permissions, tools or autonomy than its task needs (OWASP LLM06:2025). *(Ch 30)*
- **Execution accuracy (text-to-SQL)**: whether the generated query returns the same result as a correct reference query. *(Ch 36)*
- **Executive sponsor / problem owner / champion**: respectively, the person who funds it, the person who owns the business problem, and the person who pushes for adoption day to day. *(Ch 02)*
- **Exfiltration**: getting data out of the system, for example through a tool (email, HTTP), a rendered markdown image URL, or a link. *(Ch 30)*
- **Exit criteria**: measurable conditions that must be true before a stage is considered done. *(Ch 02)*
- **Expectation management**: keeping what stakeholders believe will happen aligned with what will. *(Ch 42)*
- **Exponential backoff with jitter**: waiting increasingly long, randomised intervals between retries, so clients don't retry in synchronised waves. *(Ch 05)*
- **Extension point**: a designed place where customer-specific behaviour plugs into the product (configuration, plugins, hooks). *(Ch 43)*

## F

- **Failure-to-eval loop**: turning production failures into golden-set cases so they're tested forever. *(Ch 28)*
- **Fallback**: an alternative path when the primary fails: another deployment, region, model or a degraded mode. *(Ch 32)*
- **False-positive budget**: the maximum FPR the customer accepts for a rule, agreed in advance. *(Ch 29)*
- **False-positive rate (FPR)**: the share of acceptable cases a guardrail wrongly blocks. *(Ch 29)*
- **FDE / FDSE**: Forward Deployed (Software) Engineer: production engineering embedded with customers (Chapter 01). *(Ch 46)*
- **Feature request with evidence**: a request stating the problem, who has it (how many customers), the cost of today's workaround, and how success would be measured. *(Ch 43)*
- **Feedback signal**: an explicit user rating (thumbs up/down, a correction) or an implicit one (rephrasing, abandoning, escalating), linked to a trace ID. *(Ch 28)*
- **Few-shot examples**: sample inputs with ideal outputs, included in the prompt to show the expected pattern. *(Ch 13)*
- **Field feedback**: structured evidence from deployments (failures, gaps, repeated requests) that shapes the product and model roadmap. *(Ch 01)*
- **Field-level accuracy**: the share of documents where each field's extracted value matches the gold value after normalisation. *(Ch 14)*
- **Field note**: a short structured record of a problem, workaround or request observed at a customer. *(Ch 43)*
- **Field playbook**: your evolving personal collection of patterns, templates, checklists and lessons from engagements (Chapter 43's patterns, made personal). *(Ch 51)*
- **Fine-tuning**: further training a pre-trained model on task-specific examples, changing its weights. *(Ch 19)*
- **Fork**: a customer-specific copy of product code. Expensive to maintain, and usually a sign the product needs an extension point. *(Ch 43)*
- **Forward Deployed Engineer (FDE)**: an engineer embedded with customers who builds production solutions on their company's platform and feeds field learnings back into the product. *(Ch 01)*
- **Frontier model**: among the most capable models available, usually closed and accessed through an API. *(Ch 12)*
- **Full fine-tuning**: updating all of a model's parameters. *(Ch 19)*
- **Functional / non-functional requirements**: what the system must do, and how well (latency, availability, cost, compliance). *(Ch 34)*

## G

- **Gap priority**: importance × gap size × leverage; it decides what to work on first. *(Ch 04)*
- **GCC (Global Capability Centre)**: a multinational's own technology and operations centre in India, building for the parent company. *(Ch 46)*
- **GenAI semantic conventions**: OpenTelemetry's standard names for LLM spans and metrics (`gen_ai.operation.name`, `gen_ai.usage.input_tokens`, …). *(Ch 28)*
- **GGUF**: the model file format used by llama.cpp and tools built on it, often with built-in quantisation variants (Q8_0, Q4_K_M, …). *(Ch 20)*
- **Golden dataset**: labelled cases with expected outputs or grading criteria, agreed with domain experts. *(Ch 27)*
- **Graceful degradation**: delivering a reduced but useful service instead of an error. *(Ch 32)*
- **Grain**: what one row represents (one claim, one claim event, one bill line). *(Ch 07)*
- **GraphRAG**: building an entity/relationship graph and community summaries over the corpus, to answer global questions. *(Ch 17)*
- **Groundedness check**: verifying that an answer's claims are supported by the retrieved sources (Chapters 16 and 17). *(Ch 29)*
- **Grounded report**: a long output in which every claim is linked to a source passage that a reader can check. *(Ch 35)*
- **Grounding / faithfulness**: the answer is supported by the retrieved passages. *(Ch 16)*
- **Group overage**: when a user belongs to too many groups to list in the token, so the token carries a marker instead of the groups. *(Ch 09)*
- **Guardrail**: a check, outside the model's own judgement, that allows, blocks, modifies or escalates an input, output or action. *(Ch 29)*
- **Guest account (B2B)**: an identity in the customer's directory for an outside user who signs in "with their own work, school, or social identities" (Microsoft Entra). *(Ch 41)*

## H

- **"Hair on fire" problem**: a problem so painful the owner is already spending time, money or workarounds on it. *(Ch 38)*
- **Hallucination**: fluent output that is false or unsupported by the provided sources. *(Ch 11)*
- **Handoff**: an agent passing control of a conversation or task to another agent. *(Ch 23, Ch 35)*
- **Handover pack**: everything the customer's team needs to run, support and evolve the system without you. *(Ch 40)*
- **Head / tail sampling**: deciding to keep a trace at the start of a request, or after seeing all of its spans. *(Ch 28)*
- **HNSW**: Hierarchical Navigable Small World, a graph-based ANN index. *(Ch 15)*
- **Hook**: user-defined code that runs automatically at points in an agent's lifecycle, for example before a tool call, and can block it. *(Ch 10)*
- **Human-in-the-loop (HITL)**: a process step where a person approves, edits or decides before the process continues. *(Ch 25)*
- **Human-in-the-loop (HITL) review**: routing uncertain extractions to a person to verify or correct. *(Ch 18)*
- **Human oversight**: a named human who decides, or can intervene, where outcomes affect people. *(Ch 29)*
- **Hybrid search**: combining keyword and vector retrieval results. *(Ch 17)*
- **HyDE**: retrieving with the embedding of a *hypothetical* answer document generated by an LLM. *(Ch 17)*

## I

- **Idempotency key**: a unique value the client sends so the server can recognise retries of the same request. *(Ch 06, Ch 25, Ch 36)*
- **Idempotent**: safe to repeat; doing it twice has the same effect as doing it once. *(Ch 05)*
- **Identity provider (IdP)**: the system that authenticates users and issues tokens (for example Microsoft Entra ID, Okta). *(Ch 09)*
- **Imposter feelings**: the persistent sense of being less capable than others believe, despite evidence of competence. *(Ch 44)*
- **Improper output handling**: passing model output to browsers, shells, SQL or other systems without validation (OWASP LLM05:2025). *(Ch 30)*
- **Incremental load / watermark**: loading only records changed since the last run, tracked by a stored high-water mark (a timestamp or ID). *(Ch 07)*
- **Indirect prompt injection**: instructions embedded in content the agent reads (web pages, documents, records), not in the user's request. *(Ch 26)*
- **Inference engine / server**: the software that loads the model and serves requests (vLLM, SGLang, llama.cpp, Ollama). *(Ch 20)*
- **Infrastructure as code (IaC)**: declaring infrastructure in versioned files that a tool turns into real resources. *(Ch 08)*
- **Ingestion pipeline**: the offline process that parses, chunks, embeds and indexes documents. *(Ch 16)*
- **Input / output tokens**: billed separately. Output usually costs several times more per token. *(Ch 31)*
- **Interrupt**: pausing a running workflow to wait for external input (for example an approval), then resuming. *(Ch 25)*
- **I/O-bound**: work that spends most of its time waiting on network or disk (LLM calls are), not on CPU. *(Ch 05)*
- **IVF**: inverted file index: vectors are clustered, and search looks only in the nearest clusters. *(Ch 15)*

## J

- **JSON mode**: an API setting that ensures the output is valid JSON, but not that it matches your schema. *(Ch 14)*
- **Jump host / bastion**: a controlled machine you connect through to reach internal systems (Chapter 08). *(Ch 41)*

## K

- **Key-value extraction**: pairing labels ("Policy No:") with their values ("SM-104233"). *(Ch 18)*

## L

- **Last mile**: the customer-specific integration, configuration and workflow work that turns a general product into a working solution for one customer. *(Ch 01)*
- **Latency budget**: the time each step may take within an end-to-end target. *(Ch 31)*
- **Layout analysis**: finding the structure of a page: blocks, reading order, tables, key-value pairs. *(Ch 18)*
- **Learning in public**: sharing what you learn as you learn it, so that teaching deepens your understanding and builds visibility. *(Ch 04)*
- **Learning velocity**: how fast you become useful in an unfamiliar domain, system or stack. *(Ch 03)*
- **Lethal trifecta**: access to private data + exposure to untrusted content + the ability to communicate externally (Willison). *(Ch 30)*
- **Lineage register**: a record of every place each person's data was written, so it can be found, exported or deleted. *(Ch 33)*
- **Liquidity event**: an IPO, an acquisition, or a company-run tender offer that lets you sell shares. *(Ch 51)*
- **Little's law**: average requests in flight = arrival rate × average time in the system. *(Ch 34)*
- **LLM-as-judge**: an LLM that grades outputs against criteria or a reference. *(Ch 27)*
- **LLM gateway**: a service between your apps and model providers that handles routing, keys, limits, retries, fallbacks, logging and cost tracking. *(Ch 32)*
- **Logits / softmax / sampling**: raw scores for every vocabulary token; their conversion into probabilities; choosing the next token from those probabilities. *(Ch 11)*
- **LPA**: lakhs per annum, the common Indian way to state annual compensation (1 lakh = 100,000 rupees). *(Ch 46)*

## M

- **Managed identity**: a cloud-managed identity for a workload, so the service authenticates to other services without any key. *(Ch 08)*
- **MCP host / client / server**: the AI application, its connector to one server, and the program exposing tools or data. *(Ch 24)*
- **MECE**: "mutually exclusive, collectively exhaustive", a way of splitting a problem into parts that don't overlap and cover everything. *(Ch 49)*
- **Memory**: short-term (the context window), long-term (external stores retrieved when needed), episodic (records of past runs). *(Ch 22)*
- **Metric tree**: a hierarchy linking a business outcome to the product behaviours and model qualities that drive it. *(Ch 39)*
- **Mix shift**: an aggregate metric changing because the traffic composition changed, while per-segment quality stayed the same. *(Ch 28)*
- **Model card / system card**: short documents describing a model's or system's intended use, evaluation results (including across groups), limitations and safeguards. *(Ch 29)*
- **Model pinning**: referencing an exact model version, so behaviour doesn't change under you. *(Ch 12)*
- **Model routing / cascade**: sending each request to a suitable model; a cascade tries a cheaper model first and escalates when a check fails. *(Ch 31)*
- **Model tier**: the size and price class within a family, from large and capable to small and cheap. *(Ch 12)*
- **MSA (master service agreement)**: a contract in which "the parties agree to most of the terms that will govern future transactions." *(Ch 39)*
- **Multi-agent system**: several LLM agents with separate roles or contexts collaborating on one task. *(Ch 25)*
- **Multi-stage build**: a Dockerfile with separate build and runtime stages, so build tools don't ship in the final image. *(Ch 08)*

## N

- **Navigation / action allow-list**: an explicit list of sites, URLs or actions an agent may use, with everything else blocked. *(Ch 26)*
- **Noisy neighbour**: one tenant's size or load degrading another tenant's quality or speed. *(Ch 35)*
- **Non-functional requirements (NFRs)**: how well the system must work: users, latency, availability, languages, residency, privacy, budget, audit. *(Ch 52)*
- **Normalisation**: scaling vectors to unit length, so that cosine and dot product give the same ranking. *(Ch 15)*
- **Normalisation rule**: the agreed way to compare values (case, punctuation, date format, number formatting) before scoring. *(Ch 14)*
- **North-star / primary metric**: the one outcome the work is judged on, with **guardrail metrics** that must not get worse. *(Ch 39)*

## O

- **Observability**: being able to understand what a system is doing from the data it emits. *(Ch 28)*
- **Observation**: the result of a tool call, fed back into the model's context. *(Ch 22)*
- **OCR (optical character recognition)**: detecting and recognising text in images. *(Ch 18)*
- **OIDC federation (workload identity)**: a CI job proving its identity to a cloud provider with a short-lived token, instead of a stored secret. *(Ch 08)*
- **One-way door decision**: a decision that is hard or impossible to reverse and deserves care. *(Ch 03)*
- **OpenID Connect (OIDC)**: an identity layer on top of OAuth 2.0; it issues *ID tokens* about who the user is. *(Ch 09)*
- **Open-weight model**: a model whose trained weights are published, so it can be self-hosted (licence terms vary). *(Ch 12, Ch 20)*
- **Orchestrator / subagent**: a lead agent that plans and delegates, and the workers it delegates to. *(Ch 25)*
- **Orchestrator-workers**: a lead model splits a task dynamically and delegates the parts to workers. *(Ch 23)*
- **OTE (on-target earnings)**: base plus target variable pay, typical in sales roles. A quota-linked OTE signals a sales-side role. *(Ch 46)*
- **Outbox pattern**: recording intended side effects durably, then sending them exactly once from a separate step. *(Ch 25)*
- **Outcome bullet**: a resume line stating what changed, by how much, measured how. For example: "Raised answer correctness from 0.81 to 0.88 on a 120-question expert-written eval set." *(Ch 47)*
- **Overfitting**: fitting the training examples so closely that performance on new data suffers. *(Ch 19)*
- **Ownership**: acting as if the outcome is yours, including the parts nobody assigned to you. *(Ch 03)*

## P

- **Package hallucination**: a model recommending a software package that doesn't exist. *(Ch 10)*
- **Page triage**: classifying pages (born-digital text, scanned, handwritten, blank, duplicate) before choosing the processing path. *(Ch 37)*
- **Pair coding**: coding with an interviewer who observes, asks questions and may give hints. *(Ch 48)*
- **Pairwise comparison**: a judge choosing the better of two outputs. *(Ch 27)*
- **Parallelisation**: running independent LLM calls at once (sectioning), or the same call several times (voting). *(Ch 23)*
- **Parallel tool calls**: several tool calls in one model turn. *(Ch 14)*
- **Parametric vs non-parametric memory**: knowledge stored in model weights vs knowledge stored in an external, updatable index. *(Ch 16)*
- **Parent-child (small-to-big) chunking**: retrieve small precise chunks, then pass their larger parent section to the model. *(Ch 17)*
- **Parse, don't validate**: convert untrusted input into a typed object once, at the boundary, so the rest of the code can trust it. *(Ch 05)*
- **pass^k**: the share of tasks an agent solves in *all* of k repeated trials, a consistency metric. *(Ch 22)*
- **Pattern**: a problem and solution that recurs across customers. The candidate for product investment. *(Ch 43)*
- **Paved road**: the supported, easy default way to build. Teams can deviate, but the default is safe. *(Ch 37)*
- **Pay transparency law**: a law requiring employers to state pay ranges in job postings, such as California's SB 1162 (effective 1 January 2023). *(Ch 46)*
- **PEFT / LoRA**: parameter-efficient methods. LoRA freezes the base weights and trains small low-rank matrices added to them. *(Ch 19)*
- **Permission-aware retrieval (security trimming)**: retrieval that returns only documents the requesting user is allowed to access. *(Ch 09)*
- **Permission rules / modes**: settings that control which tools and commands an agent may use without asking. *(Ch 10)*
- **Personal operating system**: your recurring routines: a weekly review, planning, a learning log, boundaries. *(Ch 44)*
- **PII**: personally identifiable information, any data that identifies, or can be linked to, a person. *(Ch 07)*
- **Pilot**: a limited production deployment with real users, real data and measurement, designed to answer: *does it deliver the value we predicted?* *(Ch 02, Ch 40)*
- **Plan-and-execute**: generate a plan first, then execute the steps (possibly re-planning). *(Ch 23)*
- **Planning**: decomposing a goal into steps, either upfront or adaptively. *(Ch 22)*
- **Platform team**: the team that provides shared AI capabilities (gateway, evals, observability) to product teams. *(Ch 37)*
- **POC (proof of concept)**: a small build that answers "can this work on *their* data and systems?" *(Ch 40)*
- **Policy rule**: a specific, testable statement of what must not (or must) happen, for example "never state or imply the outcome or amount of a claim". *(Ch 29)*
- **Position / verbosity / self-enhancement bias**: judges favouring an answer because of its order, its length, or because it came from the judge's own model family. *(Ch 27)*
- **Practical coding round**: a problem resembling real work (data wrangling, API integration, small services) rather than abstract algorithm puzzles. *(Ch 48)*
- **Practice testing (retrieval practice)**: learning by recalling information from memory, for example by quizzing yourself. *(Ch 04)*
- **Pre-existing IP**: tools and code you owned before the project (your accelerators), usually licensed to the client rather than transferred. *(Ch 52)*
- **Preference tuning / DPO**: training from pairs of preferred vs rejected outputs (Direct Preference Optimisation). *(Ch 19)*
- **Prefill / decode / KV cache**: processing the prompt; generating output tokens one at a time; the stored intermediate values that make decoding efficient. *(Ch 11)*
- **Prefill / decode rate**: tokens per second processed for the input, and generated for the output. *(Ch 34)*
- **Pre-filter / post-filter**: applying metadata conditions before or after the vector search. *(Ch 15)*
- **Pre-filter vs post-filter**: applying a tenant or permission condition during the vector search, or after taking the top-k results. *(Ch 35)*
- **Prefix caching**: reusing the processed form of shared prompt prefixes across requests. *(Ch 20)*
- **Prefix stability**: keeping the cacheable beginning of the prompt byte-identical across requests. *(Ch 13)*
- **Pre-training / instruction tuning / RLHF**: learning to predict text; learning to follow instructions from examples; learning preferred behaviour from human (or AI) feedback. *(Ch 11)*
- **Pre-wiring**: briefing key stakeholders individually before a meeting, so the meeting confirms rather than surprises. *(Ch 42)*
- **Private DNS zone**: DNS records, visible only inside your network, that make a service's normal hostname resolve to its private IP. *(Ch 08)*
- **Private endpoint / PrivateLink**: a private IP address in your network that connects to a cloud service without crossing the public internet. *(Ch 08)*
- **Problem details**: the standard JSON error format for HTTP APIs, `application/problem+json` (RFC 9457). *(Ch 06)*
- **Problem owner**: the person accountable for the business metric the work should move (Rajesh, for claims). *(Ch 38)*
- **Problem statement**: who has the problem, in what situation, what it costs today (with evidence), and what success would change. *(Ch 39)*
- **Production**: the supported, scaled, operated service that the customer depends on. *(Ch 40)*
- **Production readiness review (PRR)**: a structured check that a service "meets accepted standards of production setup and operational readiness" (Google SRE). *(Ch 40)*
- **Programmatic grader**: code that checks an output (exact match, regex, schema, citation existence). *(Ch 27)*
- **Prompt caching**: reusing the provider's processed form of an unchanged prompt prefix, to cut cost and latency. *(Ch 13)*
- **Prompt chaining**: a fixed sequence of LLM calls, each using the previous output, with checks in between. *(Ch 23)*
- **Prompt injection**: input that changes the model's behaviour against the developer's intent. **Direct:** "a user's prompt input directly alters the behavior of the model". **Indirect:** the model "accepts input from external sources, such as websites or files" that contain instructions (OWASP LLM01:2025). *(Ch 30)*
- **Prompt injection (in repositories)**: instructions hidden in files, issues, docs or dependencies that an agent reads and may follow. *(Ch 10)*
- **Prompt (prefix) caching**: reusing the computed state of an identical prompt prefix, which reduces cost and time to first token. *(Ch 31)*
- **Prompt regression test**: a test that checks a prompt change hasn't broken previously correct behaviour. *(Ch 13)*
- **Proof of concept (POC)**: a short build that answers one question: *can this work, on this customer's data, well enough to be worth piloting?* *(Ch 02)*
- **Proof of work**: public or shareable artifacts (code, write-ups, demos, measured results) that show what you can do. *(Ch 04, Ch 47)*
- **Pseudonymisation / tokenisation**: replacing an identifier with a stand-in that can be reversed only with a separately protected key or vault. *(Ch 07)*
- **Purpose limitation / data minimisation / storage limitation**: use data only for the stated purpose, collect only what's needed, keep it only as long as needed. *(Ch 33)*
- **Pyramid structure**: ideas "organized as a pyramid under a single point" (Minto). The main point first, then grouped supporting points. *(Ch 42)*

## Q

- **QLoRA**: LoRA training on top of a 4-bit quantised base model, to save memory. *(Ch 19)*
- **Quantisation**: storing vectors with fewer bits (half precision, product quantisation, binary) to save memory. *(Ch 15, Ch 20)*
- **Query decomposition**: splitting a multi-part question into sub-queries. *(Ch 17)*
- **Query rewriting**: turning a question into a better retrieval query (for example, making a follow-up standalone). *(Ch 17)*

## R

- **RACI**: a table showing who is Responsible, Accountable, Consulted and Informed for each piece of work. *(Ch 02)*
- **RAG**: retrieval-augmented generation, answering with passages retrieved from a document collection. *(Ch 16)*
- **Rate limit / quota**: a cap on how many requests (or tokens) a caller may use in a time window. *(Ch 06, Ch 31)*
- **RBAC / ABAC / ReBAC**: role-based, attribute-based and relationship-based access control. *(Ch 09)*
- **ReAct**: a prompting pattern that interleaves reasoning traces with actions. *(Ch 22)*
- **Reading order**: the sequence in which text should be read (columns, table cells). *(Ch 18)*
- **Reasoning model / test-time compute**: a model that spends extra generated tokens "thinking" before answering, trading cost and latency for accuracy on hard problems. *(Ch 11)*
- **recall@k**: the fraction of the true top-k results that the index returns. *(Ch 15)*
- **Reciprocal rank fusion (RRF)**: merging rankings by summing 1/(k + rank) across retrievers. *(Ch 17)*
- **Red flag**: a warning sign, in a candidate's answer (blame, heroics, vagueness) or in a company (a hidden sales quota, no production ownership, unsafe practices). *(Ch 50)*
- **Red teaming**: deliberately attacking your own system to find weaknesses before others do. *(Ch 30)*
- **Re-embedding**: regenerating every vector when the embedding model changes. *(Ch 15)*
- **Reference architecture**: the standard layers of an AI product: channel, API, orchestration, AI services, data, integrations, observability and security. *(Ch 52)*
- **Reflection / self-critique**: the model reviews and revises its own output. *(Ch 23)*
- **Refusal design**: what the system says and does when it blocks something. *(Ch 29)*
- **Reinforcement fine-tuning (RFT)**: training with a reward signal from a grader. *(Ch 19)*
- **Release manifest**: a versioned record of everything that defines behaviour: prompt, model, index, guardrails, tools, eval set. *(Ch 32)*
- **Repair loop**: re-asking the model with its validation errors when its output is unusable. *(Ch 14)*
- **Repository context**: the code, docs and conventions a coding assistant can see (Chapter 10's context files). *(Ch 37)*
- **Reputation**: what people say about your work when you're not in the room. *(Ch 44)*
- **Requirement translation**: turning each business statement into a task type, a pattern, data needs and a success measure. *(Ch 52)*
- **Reranker (cross-encoder)**: a model that scores each query–passage pair jointly, more accurately and more slowly than embeddings. *(Ch 17)*
- **Retention schedule**: how long each category of data is kept, and why. *(Ch 33)*
- **Retry budget**: a limit on the share of traffic that can be retries. *(Ch 32)*
- **Retry with capped exponential backoff and jitter**: retry after waits that grow exponentially up to a cap, randomised to avoid synchronised retries. *(Ch 32)*
- **Router**: a component that sends each request to the most suitable model. *(Ch 12)*
- **Routing**: classifying an input and sending it to a specialised path. *(Ch 23)*
- **RPA**: robotic process automation, scripted UI interactions recorded against a specific layout. *(Ch 26)*
- **RPA (robotic process automation)**: software that drives existing user interfaces with scripted steps. *(Ch 25)*
- **RSU (restricted stock unit)**: a promise of company shares that vest over time. At listed companies these are usually sellable once vested. *(Ch 51)*
- **RTF (real-time factor)**: processing time ÷ audio duration. Below 1 is faster than real time. *(Ch 21)*
- **Rug pull**: a tool's definition changing after a user approved it. *(Ch 24)*
- **Rule of three**: "Three strikes and you refactor": abstract when similar code appears a third time. *(Ch 43)*
- **Runbook**: written steps for responding to a specific alert or incident. *(Ch 32)*

## S

- **SAML**: an older XML-based standard for SSO, still common in enterprises. *(Ch 09)*
- **Scanned PDF / image document**: a picture of a page, with no reliable text layer. It needs OCR. *(Ch 18)*
- **Scope creep**: unagreed growth in what's being built. *(Ch 39)*
- **Self-query / filter extraction**: pulling structured filters (product, date, language) out of the question. *(Ch 17)*
- **Semantic cache**: returning a stored *answer* when a new query is similar enough to an old one. *(Ch 31)*
- **Semantic layer**: governed definitions of business metrics ("rejection rate", "settlement time") that queries must use. *(Ch 36)*
- **Semantic locator**: finding a UI element by its role, label or text (for example "the textbox labelled Claim"), not by a fixed position or ID. *(Ch 26)*
- **Server-Sent Events (SSE)**: a one-way, server-to-client stream of text events over HTTP, using the `text/event-stream` format. *(Ch 06)*
- **Services-led growth**: a go-to-market strategy where hands-on implementation work (lower margin) is used to win and keep large customers (a stronger moat). *(Ch 01)*
- **Shadow / canary / A/B**: run a new version on copied traffic without serving it; serve it to a small share and compare; split users to measure impact. *(Ch 32)*
- **Shadowing**: watching users do their real work, in their real setting, and timing it. *(Ch 38)*
- **Signal**: the quality an interviewer is checking for, such as ownership or judgement (Chapter 03's habits). *(Ch 50)*
- **Signature project**: a portfolio project that demonstrates a specific FDE capability end to end, with measurements. *(Ch 47)*
- **Significant Data Fiduciary (SDF)**: a fiduciary with stronger duties ("independent audits", "impact assessments"). *(Ch 33)*
- **Silent error**: a wrong result returned without any error signal. *(Ch 36)*
- **Silent failure**: a bug that produces wrong results without errors (Chapter 36's silent SQL errors). *(Ch 48)*
- **Single sign-on (SSO)**: one corporate login gives access to many applications. *(Ch 09)*
- **Skill map**: the structured list of capabilities a role requires, grouped into domains. *(Ch 04)*
- **SLI / SLO / error budget**: an indicator of service level; a target for it; the allowed amount of missing the target. *(Ch 32)*
- **Slopsquatting**: registering a malicious package under a name AI models tend to hallucinate, so that people or agents who install it get malware. *(Ch 10)*
- **SOW (statement of work)**: "a narrative description of a project's work requirement," defining "project-specific activities, deliverables and timelines." *(Ch 39)*
- **Span**: "a unit of work or operation. Spans are the building blocks of Traces." It has a name, a start and end time, attributes, events and a status. *(Ch 28)*
- **Span attribute / event / status**: key-value metadata; a timestamped annotation ("a structured log message"); and Unset, Ok or Error. *(Ch 28)*
- **Spec-driven development**: writing a precise specification (goal, interfaces, constraints, acceptance tests) first, then letting an agent implement against it. *(Ch 10)*
- **Spotlighting**: prompt techniques that help the model tell trusted instructions from untrusted data (Hines et al.). *(Ch 30)*
- **Stage gate**: a decision point between stages where you check exit criteria and choose to proceed, change direction, or stop. *(Ch 02)*
- **Stakeholder map**: who has influence over and interest in the outcome, and what each needs. *(Ch 38)*
- **STAR+**: Situation, Task, Action, Result, plus the Lesson (what you'd do differently, or now do). *(Ch 50)*
- **State machine / graph**: an explicit set of states (nodes) and transitions (edges) that defines how the process moves. *(Ch 23)*
- **Statement of work (SOW) / master service agreement (MSA)**: the contracts for a specific project, and the general terms under which projects run (Chapter 39). *(Ch 52)*
- **Statistical power**: the probability that a study detects an effect of a given size if it's real. *(Ch 39)*
- **Status update**: a short, regular, structured report: progress, metrics, risks, asks. *(Ch 42)*
- **Stock option**: the right to buy shares at a fixed exercise (strike) price. Valuable only if the share value exceeds the strike *and* you can sell. *(Ch 51)*
- **Story bank**: a prepared set of stories, each mapped to the signals it can demonstrate. *(Ch 50)*
- **Straight-through processing (STP)**: cases completed automatically with no human touch. *(Ch 36)*
- **Strict tool use**: schema-validated tool names and arguments for function calls. *(Ch 14)*
- **Structure-aware chunking**: splitting along the document's own structure (sections, clauses, headings). *(Ch 16)*
- **Structured concurrency**: running concurrent tasks inside a scope that guarantees they all finish, or are all cancelled, before the scope exits. *(Ch 05)*
- **Structured outputs / constrained decoding**: restricting generation so the output conforms to a supplied JSON Schema. *(Ch 14)*
- **Structured prompt**: a prompt divided into labelled sections (for example with XML tags or Markdown headers). *(Ch 13)*
- **STT / ASR**: speech-to-text, also called automatic speech recognition. *(Ch 21)*
- **Success metrics**: business outcomes (handling time, deflection), quality metrics (correctness per segment), and operational metrics (p95 latency, cost per task). *(Ch 34)*
- **Superseded document**: an older version replaced by a newer one, which must not be used for current answers. *(Ch 16)*
- **Supervised fine-tuning (SFT)**: training on input → ideal-output pairs. *(Ch 19)*
- **System design round**: design an AI system for a stated need; scored on structure, judgement, depth and practicality (Chapter 34). *(Ch 49)*
- **System / developer prompt**: instructions from the application builder that take priority over user messages. *(Ch 13)*
- **System integrator (SI)**: a firm the customer hires to build or run systems, often your collaborator, sometimes your competitor. *(Ch 41)*
- **System of record**: the software an organisation treats as the authoritative source for a business process (a CRM, ERP or claims system). *(Ch 01, Ch 09)*

## T

- **Tail latency (p95/p99)**: the slow end of the distribution. At scale, it can "come to dominate overall service performance" (Dean and Barroso). *(Ch 31)*
- **Take-home**: a time-boxed project done on your own and reviewed afterwards, often followed by a discussion. *(Ch 48)*
- **Task type**: the kind of work AI would do: extract, answer, draft, classify, analyse data, automate an action, voice, forecast, or not AI at all. *(Ch 52)*
- **Taxonomy**: a fixed list of categories for tagging field notes, maintained by people. *(Ch 43)*
- **Telephony audio**: narrowband phone audio, typically 8 kHz, often µ-law (G.711) encoded. *(Ch 21)*
- **Temperature / top-p**: settings that sharpen or flatten the probability distribution, or restrict sampling to the most likely tokens. *(Ch 11)*
- **Tenant isolation**: keeping one customer's data invisible to others. Options include a shared index with a tenant field, partitions or shards per tenant, and separate collections or tables. *(Ch 35)*
- **Tensor parallelism**: splitting one model across several GPUs. *(Ch 20)*
- **Test double (fake)**: a stand-in for a real dependency (here, an LLM) that behaves predictably in tests. *(Ch 05)*
- **Text normalisation / ITN**: converting between spoken and written forms ("thirty-six" ↔ "36") before scoring or display; ITN is inverse text normalisation. *(Ch 21)*
- **Thinking aloud**: narrating your reasoning so the interviewer can follow and help. *(Ch 48)*
- **Thin slice**: a narrow end-to-end version of the solution that touches every layer (data, model, integration, interface, measurement) for one workflow. *(Ch 02, Ch 52)*
- **Thin (vertical) slice**: a narrow feature built end to end (data → model → UI → integration → evaluation), not one layer at a time. *(Ch 40)*
- **Throughput vs latency**: total tokens per second across all users vs time per individual request. *(Ch 20)*
- **Time box**: a fixed time limit you plan within, deciding in advance what to cut. *(Ch 48)*
- **Time check**: a deliberate pause to tell the interviewer where you are, and ask where to go deeper. *(Ch 49)*
- **Timeout / deadline**: the maximum time to wait for an operation, or for the whole request (a deadline propagated across steps). *(Ch 32)*
- **Time to value**: the time from contract signature to the first measurable business benefit. *(Ch 02)*
- **Token**: the unit a model reads and writes: a word, part of a word, a character or a byte sequence, depending on the tokenizer. *(Ch 11)*
- **Token budget**: the share of the context window allocated to each component. *(Ch 13)*
- **Tokenizer / vocabulary**: the algorithm and fixed list of tokens that turn text into token IDs. *(Ch 11)*
- **Token passthrough**: an anti-pattern where a server accepts or forwards tokens not issued for it. *(Ch 24)*
- **Tool**: a function the agent can call (look up a claim, search policy text, send a notification). *(Ch 22)*
- **Tool (function) calling**: the model outputs a request to call one of your functions with arguments, your code runs it, and you return the result. *(Ch 14)*
- **Tool poisoning**: hiding malicious instructions in a tool's description, invisible to users but read by the model. *(Ch 24)*
- **Tools / resources / prompts**: functions for the model to call, data for context, and templated workflows: MCP's server features. *(Ch 24)*
- **Tool-use loop**: the repeated cycle of model → tool call → your execution → tool result → model, until it gives a final answer. *(Ch 14)*
- **top-k**: the number of chunks retrieved per query. *(Ch 16)*
- **Touch time vs cycle time**: time someone actively works on a case, vs total elapsed time from start to finish. *(Ch 38)*
- **Trace**: the record of one request's path through the system, made of spans. OpenTelemetry: "Traces give us the big picture of what happens when a request is made to an application." *(Ch 28)*
- **Trade-off narration**: saying aloud what you chose, what you gave up, and when you'd choose differently. *(Ch 34)*
- **Trained head**: a small classifier (for example logistic regression) trained on top of frozen embeddings. *(Ch 19)*
- **Transformer**: the neural-network architecture built from stacked attention and feed-forward layers. *(Ch 11)*
- **Transient / permanent / content error**: a failure that may succeed if retried; one that won't; and a "successful" call whose output is unusable. *(Ch 05)*
- **Transport**: how messages travel, for example stdio (a local subprocess) or Streamable HTTP (remote). *(Ch 24)*
- **Trust boundary**: a point where data crosses from less trusted to more trusted (user → app; document → prompt; model → tool). *(Ch 30)*
- **TTFT (time to first token)**: how long before the first output appears. The latency users notice most when output is streamed. *(Ch 31)*
- **TTS**: text-to-speech synthesis. *(Ch 21)*
- **Two-way door decision**: a reversible decision that should be made quickly, with a lightweight process. *(Ch 03)*

## U

- **Unit cost**: cost per unit of business work (per answered question, per triaged claim, per call minute), not per token. *(Ch 31)*
- **Use-case inventory**: the list of candidate problems, each described, scored and owned. *(Ch 38)*
- **Utilisation**: the fraction of time paid GPU capacity is doing useful work. *(Ch 20)*

## V

- **VAD**: voice activity detection, deciding when speech starts and stops. *(Ch 21)*
- **Valley of death**: the gap where POCs stall before production, usually for non-model reasons. *(Ch 40)*
- **Value case / business case**: the expected benefits and costs, with ranges, assumptions and sensitivity. *(Ch 39)*
- **Values research**: reading what a company says it values, and preparing evidence that shows those values, truthfully. *(Ch 50)*
- **VDI (virtual desktop infrastructure)**: a desktop hosted in the customer's environment that you reach remotely. Data stays on their side. *(Ch 41)*
- **Vendor risk assessment**: the customer's security questionnaire about *your* company, often a prerequisite for data access. *(Ch 41)*
- **Vesting / cliff**: earning equity over time (for example, over four years); a cliff means nothing vests until a first milestone (often one year). Check your actual grant terms. *(Ch 51)*
- **Virtual key**: a gateway-issued key per team, app or user, mapped to allowed models, budgets and limits. *(Ch 37)*
- **Vision-language model (VLM)**: a model that takes images (and text) as input, and can read documents directly. *(Ch 18)*
- **VNet / VPC**: a private, isolated network inside a cloud provider (Azure: Virtual Network; AWS/GCP: Virtual Private Cloud). *(Ch 08)*

## W

- **Warm introduction**: an introduction from someone who knows both you and the person you want to reach. *(Ch 47)*
- **Webhook**: an HTTP callback your service makes to the client's URL when something happens (for example, a job finished). *(Ch 06)*
- **WER / CER**: word or character error rate, the edit distance between the transcript and the reference, divided by reference length. *(Ch 21)*
- **Window function**: a calculation across a set of rows related to the current row, without collapsing them into one. *(Ch 07)*
- **Workflow**: a system where LLMs and tools are orchestrated through predefined code paths. *(Ch 22)*
- **Workflow vs agent**: "systems where LLMs and tools are orchestrated through predefined code paths" vs systems where "LLMs dynamically direct their own processes and tool usage" (Anthropic). *(Ch 34)*
- **Work queue / backpressure**: a durable queue feeding workers; slowing intake when workers fall behind. *(Ch 37)*
- **Writing as thinking**: using written documents to clarify reasoning, not just to report it. *(Ch 03)*

## Y

- **YAGNI**: "You Aren't Gonna Need It": don't build presumed future capabilities now. *(Ch 43)*

## Z

- **Zero data retention (ZDR)**: a provider arrangement under which inputs and outputs aren't stored, subject to approval and scope. *(Ch 33)*

*464 terms.*
