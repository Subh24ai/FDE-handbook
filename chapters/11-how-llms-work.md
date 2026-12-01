# Chapter 11: How LLMs Really Work

> **In one minute:** A large language model is a next-token predictor. It turns text into tokens, turns tokens into vectors, mixes information between them with attention across many layers, and outputs a probability for every possible next token. Then it does it again, one token at a time. Almost everything an FDE sees in the field follows from that mechanism. Hindi and Marathi cost more and run slower because they tokenize into more pieces. Long prompts lose information placed in the middle. Temperature changes behaviour. Models state falsehoods fluently. Reasoning models are slower and more expensive. Output length dominates latency. This chapter builds the mechanism up piece by piece, with intuition first and precision second, and uses measured numbers: we tokenized the same insurance sentences in English, Hindi, Marathi and Hinglish with six tokenizers, and the token counts differed by up to **5.9×**.

**You will be able to:**
- Explain how an LLM produces text, from tokens to attention to sampling, in plain language to a customer's CTO.
- Predict how language, prompt length and output length affect cost and latency, and measure it.
- Explain where model behaviours (following instructions, refusals, verbosity) come from in the training pipeline.
- Use temperature, top-p and context placement deliberately.
- Explain why models hallucinate, and which mitigations address which cause.
- Decide when a reasoning model is worth its extra cost.

**Key terms:**
- **Token:** the unit a model reads and writes: a word, part of a word, a character or a byte sequence, depending on the tokenizer.
- **Tokenizer / vocabulary:** the algorithm and fixed list of tokens that turn text into token IDs.
- **Embedding:** a vector (list of numbers) representing a token, learned so that similar meanings end up near each other.
- **Attention:** the mechanism by which each token's representation is updated using information from other tokens, weighted by relevance.
- **Transformer:** the neural-network architecture built from stacked attention and feed-forward layers.
- **Pre-training / instruction tuning / RLHF:** learning to predict text; learning to follow instructions from examples; learning preferred behaviour from human (or AI) feedback.
- **Context window:** the maximum number of tokens (input plus output) a model can process in one request.
- **Logits / softmax / sampling:** raw scores for every vocabulary token; their conversion into probabilities; choosing the next token from those probabilities.
- **Temperature / top-p:** settings that sharpen or flatten the probability distribution, or restrict sampling to the most likely tokens.
- **Hallucination:** fluent output that is false or unsupported by the provided sources.
- **Reasoning model / test-time compute:** a model that spends extra generated tokens "thinking" before answering, trading cost and latency for accuracy on hard problems.
- **Prefill / decode / KV cache:** processing the prompt; generating output tokens one at a time; the stored intermediate values that make decoding efficient.

## Mind map

```mermaid
mindmap
  root((How LLMs work))
    Tokens
      Tokenizers and vocabularies
      Indic scripts cost more
      Measure, don't guess
    Representations
      Embeddings
      Attention
      Transformer layers
    Training
      Pre-training
      Instruction tuning
      RLHF and RLAIF
    Context
      Window limits
      Lost in the middle
    Generation
      Logits and softmax
      Temperature and top-p
      Autoregressive loop
    Failure
      Hallucination causes
      Mitigations
    Reasoning
      Chain of thought
      Test-time compute
    Inference
      Prefill and decode
      KV cache
      Latency from output tokens
```

## Why this matters for an FDE

Customers will ask you questions that sound simple and have mechanistic answers:
- "Why does the bot cost twice as much in Marathi?" *(Tokenization.)*
- "Why did it ignore the clause we put in the prompt?" *(Context placement and attention.)*
- "Why did it give a different answer to the same question?" *(Sampling.)*
- "Why did it confidently invent a policy rule?" *(Hallucination causes.)*
- "Why is the 'smart' model so slow?" *(Reasoning tokens and decode latency.)*

If you answer from folklore ("AI is just like that"), you lose credibility and make poor design decisions. If you answer from the mechanism, you can predict behaviour, choose the right fix, and explain it in a sentence a CTO will remember. That's the bar this chapter sets.

> **Common misconception:** "LLMs look up answers in a database of facts." → They predict likely next tokens from patterns learned during training. Facts are stored only implicitly, in the model's parameters, which is why they can be wrong, outdated or blended. Reliable facts come from what you put in the context (retrieval, tools), not from the model's memory.

## 1. The whole machine in one picture

**Core idea:** generation is a loop. Turn text into tokens, compute a probability distribution over the next token, pick one, append it, repeat.

```mermaid
flowchart LR
  T["Text"] --> TK["Tokenizer<br/>text to token IDs"]
  TK --> E["Embeddings<br/>IDs to vectors"]
  E --> L["Transformer layers<br/>attention + feed-forward, repeated"]
  L --> O["Logits<br/>a score for every vocabulary token"]
  O --> S["Softmax + sampling<br/>temperature, top-p"]
  S --> N["Next token"]
  N -->|append and repeat| E
  N --> D["Detokenize to text<br/>stream to user"]
```

Each pass through the loop produces *one* token. A 300-token answer means 300 passes. Keep this picture in mind: most of the practical consequences in this chapter, especially cost and latency, follow directly from it.

## 2. Tokens: the unit of cost, speed and context

**Core idea:** models don't see characters or words; they see tokens. How text splits into tokens decides how much it costs, how fast it runs, and how much fits in the context window.

**Intuition.** A tokenizer is like a set of rubber stamps. Common pieces ("the", "insurance", "ing") get their own stamp, so they print in one press. Rare pieces must be spelled out with many small stamps. A tokenizer built mostly from English text has big stamps for English and tiny ones for Devanagari.

**Precision.** Most modern tokenizers use subword algorithms (for example byte-pair encoding) that learn a vocabulary of frequent character sequences from training text, and fall back to smaller pieces, ultimately raw bytes, for anything else. Devanagari characters take **3 bytes each in UTF-8**. Our Hindi sample was 479 characters but 1,265 bytes, against 475 characters and 475 bytes for English. When a tokenizer has few Devanagari pieces in its vocabulary, it falls back towards those bytes, and the token count balloons.

Research measured this across languages. Petrov et al. (NeurIPS 2023) found that "the same text translated into different languages can have drastically different tokenization lengths, with differences up to 15 times in some cases," affecting "the cost of accessing commercial language services," "the processing time and latency," and "the amount of content that can be provided as context to the models" ([arXiv 2305.15425](https://arxiv.org/abs/2305.15425)).

**Our measurement.** We wrote five parallel sentences from a health-insurance context in English, Hindi, Marathi and romanised Hinglish, and counted tokens for the full sample with six tokenizers (tiktoken 0.14.0 and Hugging Face tokenizers 0.23.3; Google's Gemma tokenizer was skipped because it requires gated access):

| Tokenizer | English | Hindi | Marathi | Hinglish |
|---|---|---|---|---|
| tiktoken `cl100k_base` | 88 | 464 (**5.27×**) | 516 (**5.86×**) | 114 (1.30×) |
| tiktoken `o200k_base` | 88 | 137 (1.56×) | 178 (2.02×) | 107 (1.22×) |
| Qwen2.5-0.5B | 88 | 440 (5.00×) | 480 (5.45×) | 114 (1.30×) |
| BLOOM-560m | 92 | 109 (1.18×) | 109 (1.18×) | 112 (1.22×) |
| Sarvam-1 (Indic-focused) | 100 | 108 (1.08×) | 116 (1.16×) | 147 (1.47×) |
| IndicBERTv2 (an encoder model, for reference) | 89 | 97 (1.09×) | 92 (1.03×) | 112 (1.26×) |

*(The ratio in brackets is tokens relative to English for the same tokenizer. These are full-sample totals: 5 sentences, about 475–500 characters per language.)*

What the numbers teach:
1. **Tokenizer design matters more than the language.** The same Marathi text costs 516 tokens with one tokenizer and 92–178 with others. That's a 3–5× swing in cost and output latency for identical content.
2. **Newer, larger vocabularies help.** `o200k_base` cut Hindi from 5.27× to 1.56× English, compared with `cl100k_base`.
3. **Indic-focused tokenizers approach parity** (about 1.03–1.18×), but they aren't automatically better at everything. Sarvam-1 used more tokens than the others for *romanised* Hinglish.
4. **Marathi costs more than Hindi** with most tokenizers here, plausibly because of longer agglutinative words, such as "रुग्णालयांमध्येच" ("only in hospitals").

**Caveats you must state when you use these numbers:** this is a small, self-written sample (five sentences in one domain). A tokenizer isn't the same thing as a model, and which current commercial models use which tokenizer changes over time ⚠ Verify for the models you're actually evaluating. Your customer's real queries may tokenize differently. **Measure on their data.**

**So what.** For Indian-language deployments, token efficiency is a model-selection criterion (Chapter 12), alongside quality. Budget cost and latency per language, not per request. And always measure with the exact tokenizer of the model you'll deploy.

> **Pause and think (1):** A customer's Marathi chatbot hits its context limit with documents that fit easily in English. Using the table, explain why, and give two remedies.

## 3. Embeddings: meaning as geometry

**Core idea:** each token ID is mapped to a learned vector, and training arranges those vectors so that related meanings sit near each other. Everything after this step is arithmetic on vectors.

**Intuition.** Picture a map where cities that share trade, language or climate cluster together, even though nobody drew the clusters. Embeddings are a map like that for meanings, in hundreds or thousands of dimensions instead of two.

**Precision.** The first layer of a transformer is an embedding table: a row of numbers for each token in the vocabulary. As the vectors pass through the layers, they become *contextual*. The vector for "claim" after "insurance" ends up different from "claim" after "I". Chapter 15 covers *sentence and document embeddings* (separate models that produce one vector per passage for search), which build on the same idea.

**So what.** "Similar meaning → nearby vectors" is the principle behind semantic search and RAG (Chapters 15–17). It's also why models can generalise across paraphrases, and why they confuse things that are close in meaning but different in fact (two similar policy riders, say).

## 4. Attention and the transformer

**Core idea:** attention lets every token gather information from the other tokens that matter to it. A transformer stacks many layers of attention, each refining every token's representation.

**Intuition.** Read "The adjuster rejected the claim because **it** lacked a discharge summary." To understand "it", you look back and decide that "claim" (not "adjuster") is relevant. Attention does this for every token, in every layer, learning which earlier tokens to "look at" for each purpose.

**Precision.** The 2017 paper that introduced the architecture described the Transformer as "based solely on attention mechanisms, dispensing with recurrence and convolutions entirely" ([Vaswani et al., arXiv 1706.03762](https://arxiv.org/abs/1706.03762)). In each attention layer, every token produces three vectors: a **query** ("what am I looking for?"), a **key** ("what do I contain?") and a **value** ("what do I pass on?"). Each token's query is compared with every token's key, the scores are normalised into weights with a softmax, and the token receives a weighted mix of the values:

> Attention(Q, K, V) = softmax(Q·Kᵀ / √d) · V

The pieces that matter to an FDE:
- **Multiple heads** run attention in parallel, learning different relationships (grammar, references, formatting).
- **Many layers** stack these operations, interleaved with feed-forward networks. The model's knowledge lives in the weights of all these layers.
- **Causal masking** in today's generative (decoder-only) models means each token can attend only to *earlier* tokens, which is what makes left-to-right generation possible.
- **The cost of attention grows with sequence length.** Every token compares against every earlier token, which is one reason long contexts are expensive and why there's a large body of engineering devoted to making them efficient.

**How to explain it to a CTO in two sentences:** "For every word it reads, the model works out which other words in the conversation are relevant, and blends their meaning in. It does that dozens of times in a row, and that's how it tracks who 'it' refers to or which clause applies to which policy."

**So what.** Attention is learned, not guaranteed. Nothing forces the model to attend to the one sentence in your prompt that matters. That's why prompt structure and context placement (§6) affect results.

## 5. From text predictor to assistant: the training pipeline

**Core idea:** a model learns *language and knowledge* in pre-training and *behaviour* in post-training. Most of the behaviours customers notice (following instructions, tone, refusals, verbosity) come from post-training.

```mermaid
flowchart LR
  P["Pre-training<br/>predict the next token<br/>on very large text corpora"] --> B["Base model<br/>knows language and facts<br/>does not follow instructions well"]
  B --> S["Instruction tuning (SFT)<br/>learn from example<br/>prompts and good answers"]
  S --> R["Preference tuning<br/>RLHF or RLAIF:<br/>learn which answers are preferred"]
  R --> A["Assistant model"]
```

**Precision.**
- **Pre-training:** next-token prediction over very large text collections. The result, a *base model*, continues text plausibly but doesn't reliably follow instructions.
- **Instruction tuning and RLHF.** OpenAI's InstructGPT paper described the now-standard recipe: "fine-tune GPT-3 using supervised learning" on demonstrations, collect "rankings of model outputs," and "further fine-tune this supervised model using reinforcement learning from human feedback." Its striking result: "outputs from the 1.3B parameter InstructGPT model are preferred to outputs from the 175B GPT-3, despite having 100x fewer parameters" ([Ouyang et al., arXiv 2203.02155](https://arxiv.org/abs/2203.02155)).
- **AI feedback.** Anthropic's Constitutional AI trains "a harmless AI assistant through self-improvement, without any human labels identifying harmful outputs," where "the only human oversight is provided through a list of rules or principles." It introduced the term "RL from AI Feedback" (RLAIF) ([Bai et al., arXiv 2212.08073](https://arxiv.org/abs/2212.08073)).

**What this means in the field:**
- **Size isn't everything.** The InstructGPT result is the original evidence that *how a model is trained to behave* can matter more to users than raw scale. Smaller, well-tuned models often win for specific tasks (Chapters 12 and 19).
- **Behaviours are trained tendencies, not rules.** Verbosity, hedging, over-refusal and agreeableness are learned preferences. Prompts can shift them, but not always reliably, which is why you measure behaviour (Chapter 27) instead of assuming it.
- **Knowledge has a cutoff.** Pre-training data stops at some date. Anything newer, and anything private to the customer, must come in through the context.

## 6. The context window and where information sits

**Core idea:** the context window limits how much a model can read at once, and even within that limit the model doesn't use every position equally well.

**Precision.** The context window counts input and output tokens together. Larger windows let you include more documents, but:
- **Cost and latency rise with input length** (§9).
- **Placement matters.** The "Lost in the Middle" study found that "performance is often highest when relevant information occurs at the beginning or end of the input context, and significantly degrades when models must access relevant information in the middle of long contexts" ([Liu et al., TACL 2023, arXiv 2307.03172](https://arxiv.org/abs/2307.03172)). Newer models have improved at long-context retrieval, but the lesson still holds as a design default: don't assume a long context is used uniformly. Measure on your own task ⚠ Verify for current models.

**Practical rules:**
1. **Retrieve less, but better.** Five highly relevant chunks usually beat fifty loosely related ones (Chapters 16–17).
2. **Put the critical material where it's most likely to be used:** instructions at the start, the specific question near the end, the most relevant evidence near the question.
3. **Structure long inputs** with clear headings or tags, so the model can locate things.
4. **Budget the window:** system instructions + retrieved context + conversation history + room for the output. History grows with every turn, so summarise or trim it (Chapter 13).

**So what.** "Just use a bigger context window" is rarely the full answer. It costs more, runs slower, and may not even be more accurate. Treat context as a scarce resource you allocate deliberately.

## 7. Sampling: why the same question gets different answers

**Core idea:** the model outputs a probability for every possible next token, and a sampling step picks one. Temperature and top-p control how adventurous that pick is.

**Intuition.** Imagine a survey of what word comes next. Low temperature means "always go with the most popular answer." High temperature means "occasionally pick a less popular one." Top-p means "only consider the answers that together cover, say, 90% of the votes."

**Precision.** The final layer produces **logits** (one score per vocabulary token). A **softmax** turns them into probabilities, and **temperature** divides the logits before the softmax. We computed the effect for four candidate next tokens in a claim-status sentence, with logits 2.0, 1.0, 0.5 and −2.0:

| Temperature | "approved" | "rejected" | "pending" | "banana" |
|---|---|---|---|---|
| 0.2 | 0.993 | 0.007 | 0.001 | 0.000 |
| 1.0 | 0.621 | 0.229 | 0.139 | 0.011 |
| 1.5 | 0.513 | 0.263 | 0.189 | **0.036** |

Low temperature concentrates probability on the top choice. High temperature spreads it out, raising the chance of the absurd option ("banana") more than threefold between 1.0 and 1.5. **Top-p (nucleus) sampling** cuts off the long tail by sampling only from the smallest set of tokens whose probabilities add up to *p*.

**Field rules:**
- **Extraction, classification, structured output, factual Q&A:** low temperature.
- **Drafting, brainstorming, rephrasing:** moderate temperature.
- **Don't promise perfect determinism.** Even at temperature 0, production systems may not return byte-identical outputs on every call (for reasons such as batching and numerical effects), and some providers restrict or remove these settings. Anthropic, for example, lists `temperature`, `top_p` and `top_k` as removed in its API version `2026-10-21` (see Chapter 12, §5), and recommends steering behaviour through prompting instead ⚠ Verify per provider. Design tests and evals to tolerate variation (Chapter 05, §7).
- **Use sampling variation as a tool:** generating several answers and checking whether they agree is a useful uncertainty signal (Chapter 27).

## 8. Hallucination: causes and the fixes that match them

**Core idea:** a model generates *plausible* continuations, not *verified* ones. Hallucinations have several distinct causes, and each needs a different mitigation.

| Cause | What happens | Mitigation |
|---|---|---|
| **No knowledge** (private, recent or long-tail facts) | The model fills the gap with something plausible | Ground answers in retrieved sources (Chapters 16–17), or in tool results |
| **Retrieval failure** | The right document wasn't retrieved, so the model answers from memory | Improve retrieval; measure context recall (Chapter 27) |
| **Ignoring the context** | The evidence is present, but the model blends it with its prior beliefs | Clear instructions, the evidence near the question, citations required, groundedness checks (Chapter 29) |
| **Pressure to answer** | Trained helpfulness pushes it to answer even when it shouldn't | Explicitly allow "I don't know / not in the documents"; reward refusals in evals |
| **Ambiguous question** | The model picks one interpretation silently | Ask clarifying questions, or present the interpretations |
| **Format pressure** | Required fields get filled with invented values | Allow null or "unknown" in schemas (Chapter 14); validate |
| **Long reasoning chains** | Small errors compound over many steps | Tools for calculation and lookup; verification steps; reasoning models where justified |

**So what.** "Reduce hallucination" isn't one task. Ask *which cause* you're seeing, using examples from traces, and apply the matching fix. And measure: hallucination rate on a labelled evaluation set is a number you can report (Chapter 27), while "it hallucinates less now" is not.

> **Common misconception:** "A bigger, smarter model won't hallucinate." → Better models hallucinate less on many tasks, but every model will produce unsupported content when the needed information isn't in its context, or isn't in its training. In enterprise work, grounding and verification are design requirements, not optional extras.

## 9. Reasoning models and test-time compute

**Core idea:** some models are trained to produce intermediate reasoning before their final answer. That improves accuracy on multi-step problems, at a cost in tokens and latency.

**Precision.** Wei et al. showed that prompting models to write out intermediate steps ("chain-of-thought prompting") "improves performance on a range of arithmetic, commonsense, and symbolic reasoning tasks" ([arXiv 2201.11903](https://arxiv.org/abs/2201.11903)). Modern *reasoning models* build this in: they generate reasoning tokens (sometimes hidden or summarised by the provider) before answering, and many APIs let you control how much reasoning effort to spend (as of Nov 2026; parameter names and billing differ by provider ⚠ Verify in the provider's docs). This is often called **test-time compute**: spending more computation when answering, instead of only during training.

**When it's worth it, and when it isn't:**

| Use a reasoning model or higher effort for | Use a standard model or low effort for |
|---|---|
| Multi-step analysis: checking a claim against several policy clauses | Extraction, classification, routing |
| Planning in agents (Chapter 22) | Short factual answers from retrieved text |
| Code generation and debugging | Rephrasing, summarising, translation |
| Hard maths or logic | High-volume, latency-sensitive steps |

**The cost model:** reasoning tokens are generated tokens, so they add latency (§10) and are usually billed (often as output). A reasoning model that "thinks" for 2,000 tokens before a 100-token answer has a very different cost profile from a standard model that answers in 100 tokens. Measure both accuracy and cost per task (Chapter 31) before choosing.

## 10. Inference mechanics: why output length dominates latency

**Core idea:** a request has two phases. *Prefill* processes all input tokens at once, in parallel. *Decode* generates output tokens one at a time. For typical requests, the number of output tokens drives total latency.

**Precision.**
- **Prefill** processes the whole prompt in parallel. It determines **time to first token** (TTFT), which grows with input length.
- **Decode** generates one token per step (§1's loop). Total time ≈ TTFT + (number of output tokens × time per output token). Because decode is sequential, **halving the output length roughly halves the generation time**, whereas trimming the input mostly affects TTFT and cost.
- **The KV cache.** To avoid recomputing attention over all previous tokens at every step, the model stores each token's keys and values. The vLLM paper (PagedAttention) notes that "the key-value cache (KV cache) memory for each request is huge and grows and shrinks dynamically" ([Kwon et al., SOSP 2023, arXiv 2309.06180](https://arxiv.org/abs/2309.06180)).

**Worked memory example** (an illustrative model configuration, not a specific product): KV cache bytes per token = 2 (K and V) × layers × KV heads × head dimension × bytes per value. With 32 layers, 8 KV heads, a head dimension of 128 and 16-bit values, that's **128 KiB per token**: about **0.49 GiB** for a 4,000-token sequence, **3.9 GiB** at 32,000 tokens and **15.6 GiB** at 128,000 tokens, *per concurrent sequence*. That's why long contexts and many concurrent users are an infrastructure problem when you self-host (Chapter 20), and why providers price long contexts and output tokens the way they do.
- **Prompt caching.** Many providers can cache the processed form of a repeated prompt prefix (for example a long system prompt or a document set), reducing cost and TTFT for repeated requests (as of Nov 2026; terms vary ⚠ Verify per provider). Put stable content first and variable content last to benefit (Chapters 13 and 31).

**So what. Latency levers, in order of typical impact:** (1) generate fewer output tokens (concise formats, max-token limits, structured output); (2) stream, so users see progress (Chapter 06); (3) shorten and cache the input; (4) choose a faster or smaller model for simple steps; (5) avoid unnecessary reasoning effort.

> **Pause and think (2):** A response takes 9 seconds: 1 second to first token, then 400 output tokens. The customer wants it under 4 seconds. Which two changes would you try first, and why?

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Model for Indian languages | **A token-efficient tokenizer** (measured) | Whatever model is default | Indic volume is significant | English dominates and quality is equal | 2–5× cost and latency for the same content |
| Context strategy | **Fewer, better chunks** | Stuff the window | Most RAG use cases | Small corpora that genuinely need full reading | Higher cost, slower, possibly *less* accurate |
| Temperature | **Low** | Moderate or high | Extraction, classification, factual Q&A | Drafting, ideation | Inconsistent facts; or dull creative output |
| Reasoning | **Standard model / low effort** | Reasoning model / high effort | Simple, high-volume steps | Multi-step analysis, planning, code | Wasted cost and latency; or poor accuracy on hard tasks |
| Hallucination fix | **Match the fix to the cause** | Switch to a bigger model | Always diagnose first | Evidence shows a capability gap | An expensive change that doesn't fix the cause |
| Latency fix | **Cut output tokens + stream** | Bigger hardware or a faster model | Most latency complaints | Prefill-heavy, or limited by model capability | Paying for speed you could have gained by design |

## Sahyadri Mutual: why Marathi is slower and costlier

*Everything about Sahyadri Mutual, its people and its numbers is fictional, except the tokenizer measurements, which are real and come from §2.*

Pilot week 2. Anita (call-centre manager) forwards a complaint from agents in Kolhapur: the assistant is noticeably slower in Marathi, and the cost dashboard (Chapter 28) shows Marathi conversations costing more per question.

You investigate the way this chapter suggests:
1. **Tokens first.** You run the pilot's real (masked) Marathi and English queries through the deployed model's tokenizer. The ratio matches the pattern in §2: Marathi questions and answers need roughly twice the tokens of their English equivalents. (In our real measurement, `o200k_base` gave 2.02× for Marathi; older English-centric tokenizers gave over 5×.) More output tokens means proportionally more decode time and more output cost.
2. **Output length second.** Marathi answers are also *longer in words*. The prompt asks for "a complete explanation," and the model obliges. Combined with the token ratio, that's the latency gap.
3. **Context third.** Because Marathi policy summaries tokenize larger, fewer of them fit in the retrieval budget, so the assistant sometimes saw less evidence for Marathi questions.

The fixes, agreed with Rajesh and Anita:
- **A concise answer format** for all languages: the answer first, then the cited clause, with a "show more" option. Output tokens fall substantially (measured in the next week's dashboard), and latency follows.
- **The retrieval budget is set in tokens, not chunks,** so Marathi questions get the same *amount* of evidence.
- **Model selection reopened** (Chapter 12): you add *token efficiency on Sahyadri's Marathi and Hindi samples* to the bake-off criteria, alongside quality on a Marathi evaluation set built with Marathi-speaking adjusters. Cheaper tokens are useless if the answers are worse.

You explain it to Meera in one sentence: "The model reads Marathi in smaller pieces than English, about twice as many for the same meaning, so every Marathi answer takes about twice the work. We've cut the answer length and we're testing models that read Marathi more efficiently."

## Build spec: Tokenizer and latency lab

- **Goal:** measure, for your own languages and domain, how tokenization and output length drive cost and latency, and turn it into a reusable estimator.
- **Stack:** Python 3.12, tiktoken, Hugging Face `tokenizers` / `huggingface_hub`, and access to one or two LLM APIs (or a local model) for latency measurement.
- **Inputs:** at least 30 parallel sentences in English and two Indian languages relevant to you (write them, or use a public parallel corpus whose licence permits it), plus 10 romanised code-mixed sentences.
- **Steps:**
  1. Reproduce the §2 table with at least 4 tokenizers, including the exact tokenizer of every model you might deploy. Record versions.
  2. Compute tokens per character and tokens relative to English, per language and tokenizer.
  3. For one API model, measure TTFT and total latency for prompts of fixed input length while varying the max output tokens (50, 200, 800). Fit latency ≈ a + b × output_tokens.
  4. Build `estimate.py`: given a language mix, average input and output lengths, a tokenizer and prices (from config, dated), output the cost per 1,000 conversations and the expected p50 latency.
  5. Write a one-page memo for a fictional customer recommending how to budget for multilingual traffic.
- **Acceptance criteria:**
  - [ ] A token table with at least 4 tokenizers × 4 language variants, with version numbers and the sample size stated
  - [ ] A latency fit with measured data points (at least 5 runs per setting), reporting TTFT and per-output-token time
  - [ ] An estimator whose prices come from a dated config file, not hard-coded
  - [ ] The memo states the caveats (sample size, tokenizer ≠ model, measure on real data)
- **Stretch:** add a quality check: translate 20 questions, answer them in each language, and have a native speaker rate the answers. Report whether the cheapest-tokenizing model is also acceptable on quality.

**Hand this to your coding agent:**
```text
Create `tokenlab/` (Python 3.12, tiktoken, tokenizers, huggingface_hub, pydantic). 1) data/parallel.jsonl: one record per
sentence with fields id, en, hi, mr, hinglish (I will provide the text). 2) measure_tokens.py: load encoders from a
config list (tiktoken encodings by name; HF repos via hf_hub_download('tokenizer.json'); skip gated repos gracefully
and report them), count tokens with add_special_tokens=False, output a CSV and a Markdown table with counts, tokens/char
and ratio vs English; print library versions. 3) measure_latency.py: for a configured API model, send a fixed prompt
with max_tokens in [50,200,800], 5 runs each, streaming; record time-to-first-token and total time; fit a linear model
latency = a + b*output_tokens; save the results. 4) estimate.py: inputs = language mix, avg input/output words per language,
tokenizer name, prices from prices.yaml (with an as_of date); output cost per 1k conversations and p50 latency.
Include tests for the ratio calculation and the estimator arithmetic.
```

## Mental game

It's tempting to treat LLMs as magic, or as mysterious black boxes, and to explain their behaviour with vague words like "it gets confused." Resist both. Every behaviour you see has a mechanism, and you now know the main ones. When something surprises you, ask: is this tokenization, context, attention, sampling, training, or inference? That habit turns surprises into diagnoses, and diagnoses into fixes the customer can see.

## Interview corner

1. **"Explain how an LLM generates text to a non-technical executive."**
   *Testing:* clarity.
   *Outline:* it breaks text into pieces (tokens), works out which earlier pieces matter (attention), and predicts the most likely next piece, one at a time, hundreds of times per answer. It learned these patterns from vast text, then was trained to follow instructions. It predicts what's plausible, not what's verified, which is why we ground it in your documents.

2. **"Why do LLMs hallucinate, and how would you reduce it in a customer deployment?"**
   *Testing:* mechanistic diagnosis.
   *Outline:* plausible-continuation generation, with causes including missing knowledge, retrieval failure, ignored context, pressure to answer, ambiguity and format pressure. Match the fix to the cause: grounding with citations, better retrieval, allowing "not found," schemas with nulls, verification, evals that measure the hallucination rate.

3. **"Our Hindi chatbot costs much more than the English one. Why?"**
   *Testing:* tokenization awareness.
   *Outline:* Devanagari is 3 bytes per character in UTF-8, and many tokenizers have few Devanagari pieces, so the same meaning takes more tokens (published research found up to 15× in some cases; in our measurement, 1.1–5.9× depending on the tokenizer). More tokens mean more cost, latency and context use. Remedies: measure with the deployed tokenizer, consider token-efficient models (checking quality), use concise outputs, budget retrieval in tokens.

4. **"What does temperature do? What would you set for a claims-extraction pipeline?"**
   *Testing:* sampling fundamentals.
   *Outline:* it divides the logits before the softmax: low values sharpen the distribution, high values flatten it. Use low for extraction and classification; don't promise perfect determinism; validate outputs and design evals to tolerate variation.

5. **"We have a 200k-token context window. Why not just put all the policy documents in every prompt?"**
   *Testing:* context engineering.
   *Outline:* cost and TTFT grow with input; the "lost in the middle" effect means more context isn't uniformly used; permissions (Chapter 09) still apply; retrieval of fewer, better chunks is usually more accurate and cheaper. Long context is a tool for specific cases, not a default.

6. **"When would you choose a reasoning model?"**
   *Testing:* cost–capability judgement.
   *Outline:* multi-step analysis, planning, code and hard logic. Not for extraction, classification or high-volume simple steps. Reasoning tokens add latency and cost, so measure accuracy and cost per task before choosing. Mix models by step.

7. **"A response takes 9 seconds. How do you make it faster?"**
   *Testing:* inference mechanics.
   *Outline:* split TTFT from decode time; output tokens usually dominate, so cut answer length and cap max tokens; stream; shorten and cache the prompt prefix; use a smaller or faster model for simple steps; reduce reasoning effort; then look at infrastructure.

## Checklist

- [ ] I can draw the generation loop and explain each stage in one sentence.
- [ ] I've measured token counts for my languages with the tokenizers of the models I use.
- [ ] I can explain attention with the "it refers to the claim" example, and write the formula.
- [ ] I can explain why InstructGPT's smaller model was preferred to a much larger one.
- [ ] I place critical context deliberately, and budget the window in tokens.
- [ ] I choose temperature per task, and design tests that tolerate variation.
- [ ] I can map a hallucination example to its cause and the matching mitigation.
- [ ] I can estimate latency from TTFT and output tokens, and explain the KV cache's memory cost.

## Key takeaways

- An LLM is a **next-token predictor in a loop**: tokens → embeddings → attention layers → probabilities → sampling, one token per step.
- **Tokens are the unit of cost, speed and context.** The same Indian-language text can need **1.0–5.9× the tokens of English depending on the tokenizer** (our measurement). Measure with the deployed model's tokenizer.
- **Attention** lets tokens draw on relevant context, but nothing guarantees the model attends to *your* crucial sentence. Structure and placement matter.
- **Behaviour comes from post-training** (instruction tuning, RLHF/RLAIF). A well-tuned smaller model can beat a much larger one.
- **Context isn't free or uniformly used.** Retrieve less but better, and put the important material at the edges.
- **Hallucinations have several causes.** Diagnose the cause, then ground, verify and measure.
- **Output tokens dominate latency.** Concise outputs, streaming and caching are the first levers. Use reasoning models only where their accuracy pays for their cost.

## Answers to "Pause and think"

**(1) Marathi hits the context limit.** The same content takes many more tokens in Marathi with English-centric tokenizers (5.86× English with `cl100k_base` in our sample, about 2× with `o200k_base`), so documents that fit in English overflow in Marathi. Remedies: (a) choose a model whose tokenizer is efficient for Marathi (verify quality); (b) budget retrieval in tokens and retrieve fewer, more relevant chunks; (c) summarise or compress long documents; (d) trim conversation history.

**(2) 9 seconds → under 4.** Decode dominates: about 8 seconds for 400 tokens means about 20 ms per token. First, **cut output length** (a concise answer-first format, and a max-tokens limit of about 120 would bring decode to about 2.4 seconds). Second, **stream**, so the user sees the first words after about 1 second even while the rest generates. If needed, also try a faster model for this step, or reduce reasoning effort. Infrastructure changes come after these design changes.

## What's next

Chapter 12 turns mechanism into choice: how to choose the right model for a job (closed or open, large or small, the reasoning trade-off, Indic support, hosting and residency constraints) and defend the choice with a bake-off on the customer's own examples.

## Sources

- [Vaswani et al., "Attention Is All You Need" (2017), arXiv 1706.03762](https://arxiv.org/abs/1706.03762): the Transformer is based solely on attention mechanisms. Abstract read this session; the attention formula is the paper's standard formulation.
- [Liu et al., "Lost in the Middle: How Language Models Use Long Contexts" (TACL 2023), arXiv 2307.03172](https://arxiv.org/abs/2307.03172): performance highest at the beginning or end of the context, degrading in the middle. Read this session.
- [Ouyang et al., "Training language models to follow instructions with human feedback" (2022), arXiv 2203.02155](https://arxiv.org/abs/2203.02155): the SFT → rankings → RLHF recipe; 1.3B InstructGPT preferred over 175B GPT-3. Read this session.
- [Bai et al., "Constitutional AI: Harmlessness from AI Feedback" (2022), arXiv 2212.08073](https://arxiv.org/abs/2212.08073): self-improvement guided by principles; RLAIF. Read this session.
- [Petrov et al., "Language Model Tokenizers Introduce Unfairness Between Languages" (NeurIPS 2023), arXiv 2305.15425](https://arxiv.org/abs/2305.15425): tokenization length differences up to 15× in some cases; the effects on cost, latency and context. Read this session.
- [Wei et al., "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models" (2022), arXiv 2201.11903](https://arxiv.org/abs/2201.11903): chain-of-thought improves arithmetic, commonsense and symbolic reasoning. Read this session.
- [Kwon et al., "Efficient Memory Management for Large Language Model Serving with PagedAttention" (SOSP 2023), arXiv 2309.06180](https://arxiv.org/abs/2309.06180): the KV cache per request is huge and grows and shrinks dynamically. Read this session.
- Provider documentation on reasoning-effort settings, determinism and prompt caching: not read this session ⚠ Verify in each provider's current docs before relying on specifics.
- **Measurements (this session):** token counts from tiktoken 0.14.0 (`cl100k_base`, `o200k_base`) and Hugging Face tokenizers 0.23.3 (Qwen/Qwen2.5-0.5B, bigscience/bloom-560m, sarvamai/sarvam-1, ai4bharat/IndicBERTv2-MLM-only; google/gemma-3-1b-it skipped because the repository is gated) on five self-written parallel sentences per language variant. The temperature table and KV-cache figures were computed with Python 3.14.6 from the stated inputs (the model configuration is illustrative).
