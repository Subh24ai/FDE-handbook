# Chapter 19: Fine-tuning and Adaptation

> **In one minute:** Fine-tuning means changing a model's weights with your own examples. It's powerful, often unnecessary, and frequently misunderstood. Customers ask for it because it sounds like "teaching the AI our business," but most "our business" knowledge belongs in RAG (Chapters 16–17), and most behaviour can be shaped by prompting (Chapter 13). Fine-tuning earns its place when you need consistent behaviour or format at scale, a smaller and cheaper model for a narrow task, or a skill prompting can't deliver, *and* you have good data and evals. This chapter gives you the decision ladder, explains SFT, LoRA/QLoRA, preference tuning (DPO) and distillation, and covers data, evaluation and the current managed-service landscape. That landscape is changing fast: OpenAI is winding down its fine-tuning platform. It's grounded in a measured experiment on a multilingual intent classifier. A frozen embedding model with a tiny trained head reached **0.93 accuracy**, while LoRA and full fine-tuning of a small transformer on the same 40 examples reached only **0.50 and 0.57**. That's a vivid lesson in when *not* to fine-tune.

**You will be able to:**
- Decide between prompting, few-shot, RAG, a trained head, distillation and fine-tuning, using a cost-and-evidence ladder.
- Explain SFT, LoRA, QLoRA, DPO and distillation, and when each fits.
- Build training and evaluation data that gives honest results (no leakage, per-language coverage).
- Evaluate a fine-tuned model against the best non-fine-tuned baseline, and watch for overfitting and forgetting.
- Navigate the managed fine-tuning landscape (as of Nov 2026), including residency and lifecycle constraints.

**Key terms:**
- **Fine-tuning:** further training a pre-trained model on task-specific examples, changing its weights.
- **Supervised fine-tuning (SFT):** training on input → ideal-output pairs.
- **Full fine-tuning:** updating all of a model's parameters.
- **PEFT / LoRA:** parameter-efficient methods. LoRA freezes the base weights and trains small low-rank matrices added to them.
- **QLoRA:** LoRA training on top of a 4-bit quantised base model, to save memory.
- **Preference tuning / DPO:** training from pairs of preferred vs rejected outputs (Direct Preference Optimisation).
- **Reinforcement fine-tuning (RFT):** training with a reward signal from a grader.
- **Distillation:** training a smaller "student" model on outputs from a larger "teacher" model.
- **Trained head:** a small classifier (for example logistic regression) trained on top of frozen embeddings.
- **Overfitting:** fitting the training examples so closely that performance on new data suffers.
- **Catastrophic forgetting:** losing previously learned general abilities after fine-tuning.

## Mind map

```mermaid
mindmap
  root((Fine-tuning and adaptation))
    Decide
      Prompt first
      Few-shot
      RAG for knowledge
      Trained head
      Distillation
      Fine-tune last
    Methods
      SFT
      Full vs LoRA
      QLoRA
      DPO and preferences
      Reinforcement fine-tuning
    Data
      Quantity and quality
      Label guidelines
      No leakage splits
      Languages
      PII and residency
    Evaluation
      Best baseline first
      Held-out test
      Per-class and per-language
      Overfitting
      Forgetting
    Platforms
      Managed services
      Open-weight self-hosted
      Lifecycle tied to base model
    Economics
      Training cost
      Hosting cost
      Latency gains
```

## Why this matters for an FDE

"Can we fine-tune it on our data?" comes up in almost every engagement, often in the first meeting. The question usually hides one of four real needs:

| What they say | What they usually need | Usually solved by |
|---|---|---|
| "Teach it our policies" | Accurate answers from current documents, with citations | **RAG** (Chapters 16–17) |
| "Make it talk like us" | Consistent tone, format and terminology | **Prompting with examples** (Chapter 13); fine-tuning if prompting can't hold it at scale |
| "Make it cheaper and faster" | A small model for a narrow, high-volume task | **A trained head, distillation, or fine-tuning a small model** |
| "Make it better at our task" | Higher accuracy on a specific skill | **Evals first**, then the ladder in §1 |

Answering "yes, we'll fine-tune" too quickly leads to weeks of data labelling, a model whose knowledge goes stale the day policies change, a hosting bill, and a model tied to a base that will be retired (Chapter 12). Answering "no, never" ignores real wins. The FDE answer is the ladder, plus a measured experiment.

> **Common misconception:** "Fine-tuning is how you give a model knowledge of our documents." → Fine-tuning is poor at reliably *storing facts*. It offers no citations, no permissions, and no easy updates when documents change. Use RAG for knowledge, and fine-tuning for *behaviour, format and narrow skills*.

## 1. The adaptation ladder

**Core idea:** climb from the cheapest, most reversible option to the most expensive, and stop at the first rung that meets the target on your eval set.

```mermaid
flowchart TD
  A["1. Prompting<br/>clear instructions, rules with reasons"] --> B["2. Few-shot examples<br/>in the prompt"]
  B --> C["3. RAG<br/>for knowledge and facts"]
  C --> D["4. Trained head on frozen embeddings<br/>for classification and routing"]
  D --> E["5. Distillation<br/>big model labels, small model learns"]
  E --> F["6. Fine-tune<br/>SFT, LoRA, preference or RL"]
  A -. "stop when evals pass" .-> S(("Ship"))
  B -.-> S
  C -.-> S
  D -.-> S
  E -.-> S
  F -.-> S
```

OpenAI's own guidance reflects this ladder: "The prompt engineering process may be all you need in order to get great results for your use case," and "only invest in fine-tuning after setting up evals" ([OpenAI model optimisation guide](https://developers.openai.com/api/docs/guides/fine-tuning)).

**Our experiment, climbing the ladder.** We built a multilingual intent classifier for agent queries, with five intents: policy question, claim status, document submission, complaint, out of scope. There were **40 training examples** (8 per intent) and a **30-example held-out test set written with different phrasings** (no shared templates), across English, Hinglish, Hindi and Marathi. Results on the test set:

| Rung | Method | Accuracy | Notes |
|---|---|---|---|
| Zero-shot | Compare query embeddings with label *descriptions* (`multilingual-e5-large`) | 0.67 | Out-of-scope only 17% |
| Few-shot | Nearest labelled example (k = 1) | 0.87 | No training |
| **Trained head** | **Logistic regression on frozen e5 embeddings** | **0.93** | Trains in well under a second |
| Trained head, smaller model | Logistic regression on `paraphrase-multilingual-MiniLM` | 0.90 | About **4 ms** per query to embed on CPU (e5-large: about 22 ms) |
| Fine-tune (LoRA) | `distilbert-base-multilingual-cased`, LoRA r = 8 on attention q/v, 40 steps | **0.50** | 0.55% of parameters trained; training loss → 0.000 |
| Fine-tune (full) | Same model, all 135M parameters, 20 steps | **0.57** | |

*(Fictional data, written for this experiment; Apple-silicon laptop; torch 2.15, transformers 5.24, peft 0.22, scikit-learn 1.9, fastembed 0.9.1.)*

**What the numbers teach:**
1. **The cheapest adequate rung won.** A strong frozen embedding plus a tiny trained head beat both fine-tuning runs by a wide margin, and it trains in under a second, is easy to retrain, and is easy to explain.
2. **Fine-tuning with tiny data overfits.** The LoRA run drove its training loss to 0.000 (it memorised the 40 examples) while scoring 0.50 on new phrasings. That gap between training and test performance is the classic overfitting signature.
3. **The base model matters more than the method.** `multilingual-e5-large` was trained for sentence-level similarity across languages. The small DistilBERT model's raw features weren't, so with 40 examples there was too little signal to adapt it. With thousands of examples, the fine-tuned small model might well catch up. *That's an empirical question you'd answer with more data, not an argument for skipping the cheaper rungs.*
4. **Report the boring baseline.** If we had only compared "fine-tuned" against "zero-shot," fine-tuning would have looked bad and the conclusion would still have been wrong. The right comparison is always against the *best* non-fine-tuned option.

**So what.** Before proposing fine-tuning, run rungs 1–4 on the customer's data with a proper held-out set. It takes a day. Half the time, the conversation about fine-tuning ends there.

## 2. How fine-tuning works

**Core idea:** fine-tuning continues training on your examples. Parameter-efficient methods make that affordable by training only a small number of added parameters.

**Precision.**
- **SFT** trains on input → ideal-output pairs: a question and the ideal answer, a document and the ideal JSON, a query and the right label.
- **Full fine-tuning** updates every weight. It needs the most memory (weights, gradients and optimiser state for all parameters), and produces a full model copy per task.
- **LoRA** "freezes the pre-trained model weights and injects trainable rank decomposition matrices into each layer of the Transformer architecture." Compared with fine-tuning GPT-3 175B with Adam, it "can reduce the number of trainable parameters by 10,000 times and the GPU memory requirement by 3 times" ([Hu et al., arXiv 2106.09685](https://arxiv.org/abs/2106.09685)). In our small run, LoRA trained **741,893 of 136 million parameters (0.55%)**. The trained adapter is small, so many task adapters can share one base model.
- **QLoRA** "backpropagates gradients through a frozen, 4-bit quantized pretrained language model into Low Rank Adapters," making it possible to "finetune a 65B parameter model on a single 48GB GPU while preserving full 16-bit finetuning task performance" ([Dettmers et al., arXiv 2305.14314](https://arxiv.org/abs/2305.14314)).
- **Tooling:** Hugging Face PEFT is "a library for efficiently adapting large pretrained models to various downstream applications without fine-tuning all of a model's parameters" ([PEFT docs](https://huggingface.co/docs/peft/index)). Managed services hide most of this (§6).

**Key hyperparameters to understand** (not to memorise): learning rate (too high and training diverges or forgets; too low and it learns nothing), epochs (too many overfit; watch validation loss), LoRA rank (capacity of the adapter), and which layers to adapt.

## 3. Preference tuning and reinforcement fine-tuning

**Core idea:** SFT teaches "produce this output." Preference and reinforcement methods teach "prefer outputs like this over outputs like that," which suits qualities that are easier to judge than to write: tone, helpfulness, refusing correctly.

- **RLHF** (Chapter 11) trains a reward model from human rankings, then optimises the model with reinforcement learning.
- **DPO** introduces "a new parameterization of the reward model in RLHF that enables extraction of the corresponding optimal policy in closed form," solving the RLHF problem "with only a simple classification loss," and eliminating "the need for sampling from the LM during fine-tuning" ([Rafailov et al., arXiv 2305.18290](https://arxiv.org/abs/2305.18290)). In practice, you provide pairs (prompt, preferred response, rejected response).
- **Reinforcement fine-tuning (RFT)** uses a grader (rules or a model) to score outputs, and optimises against it. It's offered by some managed platforms (§6), and useful when correctness can be checked automatically.

**When it fits an FDE engagement:** you have many examples of "good vs bad" responses from reviewers (for example adjusters marking answers), and prompting can't consistently produce the preferred style or refusal behaviour. It's rarely the first thing to try.

## 4. Distillation: big model quality, small model cost

**Core idea:** use a strong (expensive) model to label or generate training data, then train a small (cheap, fast) model to imitate it on the narrow task.

**The pattern:**
1. Write clear labelling guidelines with the domain expert.
2. Have a large model label thousands of real (masked) examples. Have humans check a sample, and resolve disagreements.
3. Train the small model, which could be a trained head (as in our experiment) or a fine-tuned small LLM.
4. Evaluate it against human-labelled test data, *not* against the teacher's labels alone.
5. Keep the teacher as a fallback for low-confidence cases (Chapter 12's cascade).

**Cautions:** check the teacher model's terms of service regarding using its outputs to train other models ⚠ Verify per provider. The student inherits the teacher's errors and biases, so human-labelled test data is essential. Managed platforms increasingly offer distillation directly; Amazon Bedrock lists it alongside fine-tuning (§6).

## 5. Data and evaluation: where fine-tuning succeeds or fails

**Core idea:** the quality, coverage and honesty of your data decide the outcome. A fine-tuning project is mostly a data project.

**Data rules:**
- **Quantity guidance is a starting point, not a guarantee.** OpenAI's guide says "the minimum number of examples you can provide for fine-tuning is 10" and recommends "starting with 50 well-crafted demonstrations and evaluating the results." Our 40-example run shows why "minimum" doesn't mean "enough." Plan for hundreds to thousands of examples for robust narrow tasks, and measure the learning curve (accuracy vs number of examples).
- **Labelling guidelines** written with the domain expert, with edge cases. Measure agreement between two labellers on a sample. If humans disagree, the model can't learn a consistent rule.
- **Coverage:** every class, language and script, and every channel (formal English, Hinglish, Devanagari).
- **Honest splits:** train, validation and test must not share templates, near-duplicate phrasings or the same customer conversations. We split by *phrasing*. Random splits of templated data produce inflated scores.
- **Personal data:** training data is a data store too. Mask PII (Chapter 07), get compliance approval for using customer data in training, and record where training happens (§6, residency).

**Evaluation rules:**
- **Compare against the best baseline**, not the weakest (§1).
- **Report per class and per language.** Our zero-shot baseline's 0.67 hid a 17% score on out-of-scope queries.
- **Watch the train/validation gap** for overfitting, and stop training when validation stops improving.
- **Test for forgetting.** Fine-tuning can damage general abilities. A study of continual fine-tuning found that "catastrophic forgetting is generally observed in LLMs ranging from 1b to 7b parameters," that "as the model scale increases, the severity of forgetting intensifies," and that "general instruction tuning can help alleviate the forgetting phenomenon" ([Luo et al., arXiv 2308.08747](https://arxiv.org/abs/2308.08747)). Keep a small general-ability test set alongside the task eval (for example: does the fine-tuned assistant still refuse out-of-scope requests, still answer in Marathi, still follow the citation format?).
- **Plan for drift:** customer language changes (new products, new slang), so schedule re-evaluation, and retraining when needed.

> **Pause and think (1):** A team reports 98% accuracy for its fine-tuned claim-type classifier. What three questions would you ask before believing it?

## 6. The managed fine-tuning landscape (as of November 2026)

**Core idea:** managed fine-tuning offerings change quickly (methods, models, regions, even whether the service exists), so check the current docs before you design around them.

| Platform | What the docs say (read this session) |
|---|---|
| **OpenAI** | **"OpenAI is winding down the fine-tuning platform. The platform is no longer accessible to new users,"** and "eligible existing customers can create training jobs until December 15, 2026." Methods documented include supervised fine-tuning, vision fine-tuning and DPO ([OpenAI](https://developers.openai.com/api/docs/guides/fine-tuning)) |
| **Microsoft Foundry** | Supervised fine-tuning, "preference fine-tuning, using direct preference optimization (DPO)," and "reinforcement fine-tuning (RFT)." **South India appears in the "Global training" region table** (managed training, with some models excluded), while "Standard and Data zone training have separate regional support," and South India wasn't found in the Standard list ([Microsoft Learn: fine-tuning overview](https://learn.microsoft.com/en-us/azure/foundry/fine-tuning/overview); [how-to](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/fine-tuning)) ⚠ Verify the data-processing terms for Global training |
| **Amazon Bedrock** | Customisation methods listed: "Supervised fine-tuning, Reinforcement fine-tuning, and Distillation" ([AWS docs](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html)) |
| **Open-weight, self-hosted** | Fine-tune with PEFT/LoRA/QLoRA on your own or the customer's GPUs; serve with an inference server (Chapter 20) |

**Three implications for FDE designs:**
1. **Platform risk.** A design that depends on one provider's fine-tuning service can be stranded. The OpenAI notice is a real example. Prefer approaches that are portable: open-weight fine-tunes, trained heads, or distillation into models you control.
2. **Training-data residency.** "Global" training may process training data outside the deployment's geography, just as Global inference does (Chapter 08). For regulated data, confirm *where training happens*, not just where the model is deployed.
3. **Lifecycle coupling.** A fine-tuned model depends on its base model. When the base is deprecated (Chapter 12), the fine-tune usually has to be redone on a new base ⚠ Verify each provider's policy. Keep the training data, scripts and evals so retraining is routine.

## 7. Costs and hosting

**Core idea:** fine-tuning has three costs (data, training and hosting), plus the ongoing cost of retraining. Compare them with the savings at production volume.

| Cost | What drives it |
|---|---|
| **Data** | Expert labelling time; usually the largest and most underestimated cost |
| **Training** | GPU hours or managed training fees; repeated for every iteration and retrain |
| **Hosting** | Managed fine-tuned deployments may be priced differently from base models (some charge for dedicated capacity) ⚠ Verify; self-hosting needs GPUs and operations (Chapter 20) |
| **Maintenance** | Re-evaluation, retraining on drift, migration when the base model retires |

**Where fine-tuning (or a trained head) pays off:** high volume, narrow tasks, where a small model replaces calls to a large one. In our experiment, the trained head answered in about 4–22 ms on a laptop CPU (embedding time) versus the seconds of a typical LLM call (Chapter 11). At millions of queries a month, that's a large cost and latency difference. Compute it with Chapter 12's cost-per-task method.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Knowledge from documents | **RAG** | Fine-tuning | Facts change; citations and permissions needed | Never for facts alone | Stale, uncitable knowledge |
| Classification at volume | **Trained head on strong embeddings** | Fine-tuned LLM | Narrow labels; limited data | A complex output structure, or a lot of data where the head plateaus | Months of work for worse results (0.93 vs 0.50–0.57 in our test) |
| Tone, format consistency | **Prompting + examples** | SFT/DPO | Prompting meets the bar on evals | Prompting fails at scale, and you have good examples or preferences | Unneeded training and hosting cost |
| Small, fast model | **Distillation** | A prompted large model | High volume, latency or cost pressure | Low volume; complex reasoning | High bills; or an under-performing student |
| Method | **LoRA / QLoRA** | Full fine-tuning | Most cases (memory, cost, many adapters) | Maximum quality on a small model, with ample compute | Wasted GPU cost |
| Platform | **Portable (open-weight, own heads)** | Provider-locked managed service | Long-lived systems; regulated data | Fast experiments; the provider's terms fit | A stranded model (provider wind-downs) |

## Sahyadri Mutual: a claim-type classifier at volume

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 7. Two classification jobs emerge. First, routing **call-centre and portal queries** by intent (policy question, claim status, documents, complaint, out of scope) at about 25,000 queries a day. Second, labelling **incoming claim documents** by type (bill, discharge summary, KYC, prescription) before extraction (Chapter 18). Meera asks, "Should we fine-tune our own model? Rajesh heard another insurer did."

You run the ladder on Sahyadri's data, presenting the results at the Monday sync:
- **Data:** 1,200 masked historical queries, labelled by Anita's team using guidelines you drafted together. You measure two-labeller agreement on 150 of them (high for four intents, lower for "complaint vs claim status," which leads to a clarified guideline). Test data comes from a *different month* than the training data, to avoid leakage.
- **Results** (fictional figures):

| Approach | Accuracy | Complaint recall | Latency | Notes |
|---|---|---|---|---|
| Prompted mid-tier LLM, few-shot | 0.92 | 0.85 | ~1.2 s | ~25k LLM calls a day |
| **Trained head on multilingual embeddings** | **0.94** | **0.90** | **~10 ms** | Runs inside the API container |
| Fine-tuned small open model (LoRA, 1,200 examples) | 0.93 | 0.88 | ~40 ms on GPU | Needs a GPU host |

- **Decision:** the trained head, with the prompted LLM as a fallback when the head's confidence is low (about 7% of queries). The reasons, as you put them to Meera: equal or better accuracy, 100× lower latency, no GPU to operate, retrainable in minutes when new products launch, and **no dependence on a managed fine-tuning service**. You point out that one major provider is winding down its fine-tuning platform, and that training residency in South India would need separate confirmation.
- **Distillation for the document-type classifier:** the large model labels 8,000 masked document first pages, adjusters check a 400-page sample, and a trained head on image-and-text embeddings handles the volume. Low-confidence pages go to the larger model (Chapter 12's cascade).

Rajesh's question, "So we didn't fine-tune?", gets a precise answer: "We trained a small classifier on top of a strong model, which is the cheapest form of fine-tuning that works. If we ever need the model itself to write differently, we have the data and evals to do it properly."

## Build spec: Adaptation ladder experiment

- **Goal:** on a narrow classification task, compare every rung of the ladder honestly, and produce a recommendation.
- **Stack:** Python 3.12; fastembed or sentence-transformers (multilingual embeddings); scikit-learn; Hugging Face transformers + PEFT (LoRA) on CPU/MPS/GPU; optionally an LLM via `llmkit` for zero- and few-shot prompting and for distillation labels.
- **Inputs:** a labelled dataset of at least 300 examples across 4–6 classes and at least two languages. Create it with a domain guideline, or use a public intent dataset whose licence permits it. **Split train and test by source or phrasing**, not randomly over templates.
- **Steps:**
  1. Zero-shot (label descriptions, or a prompted LLM).
  2. Few-shot (nearest neighbours, or LLM few-shot).
  3. A trained head on frozen embeddings (two embedding models).
  4. LoRA fine-tuning of a small model, and full fine-tuning if feasible.
  5. Distillation: LLM-labelled training data (if available) → trained head. Evaluate on *human* labels.
  6. A learning curve: accuracy vs training-set size (25%, 50%, 100%) for rungs 3 and 4.
- **Acceptance criteria:**
  - [ ] A results table with accuracy, per-class recall, per-language accuracy and latency for each rung, measured
  - [ ] Train vs test accuracy reported for the fine-tuning runs (overfitting visible, or ruled out)
  - [ ] A learning-curve plot or table
  - [ ] A forgetting check: a small "general behaviour" test (for example out-of-scope refusals) before and after fine-tuning
  - [ ] A recommendation memo comparing cost, latency, maintenance and platform risk
- **Stretch:** a DPO run on a small open model using preference pairs (preferred vs rejected answers), evaluated for tone and refusal behaviour.

**Hand this to your coding agent:**
```text
Create `adapt/` (Python 3.12; fastembed, scikit-learn, torch, transformers, peft). data/: train.jsonl and test.jsonl
{text, label, language, source}; assert no shared `source` between splits. rungs.py: (1) zero-shot via label-description
embeddings; (2) kNN k=1 and k=5; (3) LogisticRegression on frozen embeddings for two models; (4) LoRA (r=8, alpha=16,
target attention q/v) and full fine-tune of a small multilingual encoder, with early stopping on a validation split;
(5) optional distillation: llmkit labels train texts -> train head, evaluate on human test labels. eval.py: accuracy,
per-class recall, per-language accuracy, train-vs-test gap, ms/query (embedding + head, or model forward); learning
curves at 25/50/100% of train data. forgetting.py: a small general-behaviour set evaluated before/after fine-tuning.
Write results.md with library versions and hardware. Seed everything for reproducibility.
```

## Mental game

Fine-tuning carries prestige. It sounds like "real ML," and customers and colleagues sometimes treat it as the serious option. Don't let prestige drive the decision. The senior move is to run the cheap rungs first, show the numbers, and recommend the simplest thing that works, while keeping the data and evals ready so that fine-tuning, if it's ever needed, is a measured step rather than a leap of faith.

## Interview corner

1. **"When would you fine-tune instead of using RAG?"**
   *Testing:* the core distinction.
   *Outline:* RAG for knowledge (changing facts, citations, permissions). Fine-tuning for behaviour, format, style and narrow skills, or to make a small model viable at volume. Often both: RAG for content, light fine-tuning or prompting for behaviour. Evals decide.

2. **"A customer wants to 'train the model on our data.' How do you respond?"**
   *Testing:* consultative judgement.
   *Outline:* clarify the underlying need (knowledge, tone, cost, accuracy); propose the ladder; run cheap rungs on their data with a held-out set; recommend based on numbers; explain the data, hosting, maintenance and platform-risk costs of fine-tuning.

3. **"Explain LoRA and why it's popular."**
   *Testing:* method understanding.
   *Outline:* freeze base weights; train small low-rank matrices added to layers; far fewer trainable parameters (the paper reports 10,000× fewer trainable parameters and 3× less GPU memory than full fine-tuning of GPT-3 175B); small adapters, so many tasks can share one base. QLoRA adds 4-bit quantisation of the base to fit larger models on less memory.

4. **"Your fine-tuned model scores 99% on training data and 60% in production. What happened?"**
   *Testing:* overfitting and leakage.
   *Outline:* overfitting (too many epochs, too little or too narrow data); distribution shift (production queries differ from the training data); leakage hiding the problem in evaluation. Fixes: a held-out test from a different source or time, early stopping, more diverse data, regularisation, or a simpler approach (a trained head).

5. **"What is DPO, and when would you use it?"**
   *Testing:* preference tuning.
   *Outline:* trains from (prompt, preferred, rejected) pairs with a classification-style loss instead of an explicit RL loop. Use it when "better" is easier to judge than to write (tone, refusals, helpfulness), and you have reviewer preference data.

6. **"How do you evaluate whether fine-tuning was worth it?"**
   *Testing:* evaluation rigour and business sense.
   *Outline:* compare against the best non-fine-tuned baseline on a leakage-free held-out set, per class and per language; check forgetting on general behaviours; include cost (data, training, hosting, retraining) and latency; consider platform and lifecycle risk.

## Checklist

- [ ] I run the adaptation ladder (prompt → few-shot → RAG → trained head → distillation → fine-tune) and stop at the first rung that passes.
- [ ] I can explain SFT, LoRA, QLoRA, DPO, RFT and distillation in a sentence each.
- [ ] My splits are leakage-free (by source, phrasing or time), and I report per-class and per-language results.
- [ ] I compare fine-tuning against the *best* baseline, and report the train/test gap.
- [ ] I test for forgetting on general behaviours.
- [ ] I check managed fine-tuning availability, training residency and lifecycle terms before designing around them.

## Key takeaways

- **RAG for knowledge; fine-tuning for behaviour, format and narrow skills.** Customers often ask for the wrong one.
- **Climb the ladder, and stop at the first rung that passes evals.** In our test, a trained head on frozen embeddings (0.93) beat LoRA (0.50) and full fine-tuning (0.57) of a small model on 40 examples.
- **Tiny data overfits:** a training loss of 0.000 and a test accuracy of 0.50 is the signature.
- **LoRA/QLoRA make fine-tuning affordable,** with far fewer trainable parameters (0.55% in our run), but they don't fix missing data.
- **Data is the project:** guidelines, agreement, coverage, honest splits, PII handling.
- **Compare against the best baseline, report per class and language, and test for forgetting.**
- **Platforms change:** OpenAI is winding down its fine-tuning platform (as of Nov 2026). Training residency and base-model retirement affect designs, so prefer portable approaches.

## Answers to "Pause and think"

**(1) 98% accuracy: three questions.** (a) **How was the test set split?** Randomly from the same templates, time period or conversations as the training data, or from a different source or month? Leakage inflates scores. (b) **What's the per-class and per-language breakdown, and the class balance?** 98% overall can hide a 40% recall on a small but critical class (complaints), or on Marathi queries. Also ask what accuracy a trivial "always predict the majority class" baseline gets. (c) **What's the best non-fine-tuned baseline on the same test set?** If a trained head or a few-shot prompt gets 97%, fine-tuning may not be worth its cost. Bonus question: does performance hold on *recent production* data?

## What's next

Chapter 20 covers running models yourself: inference servers, GPUs and memory maths, quantisation, batching and throughput, and the on-prem and air-gapped constraints that make self-hosting necessary.

## Sources

- [Hu et al., "LoRA: Low-Rank Adaptation of Large Language Models" (arXiv 2106.09685)](https://arxiv.org/abs/2106.09685): freezing weights and injecting low-rank matrices; 10,000× fewer trainable parameters and 3× less GPU memory vs full fine-tuning of GPT-3 175B. Read this session.
- [Dettmers et al., "QLoRA: Efficient Finetuning of Quantized LLMs" (arXiv 2305.14314)](https://arxiv.org/abs/2305.14314): a 4-bit quantised base with LoRA; a 65B model on a single 48GB GPU. Read this session.
- [Rafailov et al., "Direct Preference Optimization" (arXiv 2305.18290)](https://arxiv.org/abs/2305.18290): a reward-model reparameterisation solving RLHF with a classification loss, no sampling during fine-tuning. Read this session.
- [Luo et al., "An Empirical Study of Catastrophic Forgetting in Large Language Models During Continual Fine-tuning" (arXiv 2308.08747)](https://arxiv.org/abs/2308.08747): forgetting observed from 1B to 7B parameters, intensifying with scale in their study; general instruction tuning helps. Read this session.
- [Hugging Face PEFT documentation](https://huggingface.co/docs/peft/index): PEFT library description. Read this session.
- [OpenAI, model optimisation / fine-tuning guide](https://developers.openai.com/api/docs/guides/fine-tuning) and [supervised fine-tuning guide](https://developers.openai.com/api/docs/guides/supervised-fine-tuning): the fine-tuning platform wind-down (no new users; jobs for eligible existing customers until 15 Dec 2026), methods, a minimum of 10 examples and a recommended start of 50, "prompt engineering… may be all you need," evals before fine-tuning. Read this session.
- [Microsoft Learn, Foundry fine-tuning overview](https://learn.microsoft.com/en-us/azure/foundry/fine-tuning/overview) and [how-to](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/fine-tuning): SFT, DPO and RFT; South India in the Global training region table; separate Standard/Data Zone regional support. Read this session (updated Nov 2026).
- [Amazon Bedrock, custom models](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html): supervised fine-tuning, reinforcement fine-tuning and distillation. Read this session.
- **Measurements (this session):** a fictional multilingual intent dataset (40 training and 30 held-out test examples, phrasings not shared). Embeddings via fastembed 0.9.1 (`multilingual-e5-large`, `paraphrase-multilingual-MiniLM-L12-v2`); logistic regression from scikit-learn 1.9.1; LoRA (r=8, alpha=16, q/v attention) and full fine-tuning of `distilbert-base-multilingual-cased` with transformers 5.24.1, peft 0.22.0 and torch 2.15.0 on Apple MPS; seed 0. Results as in §1.
