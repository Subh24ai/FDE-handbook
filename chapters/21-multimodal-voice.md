# Chapter 21: Multimodal and Voice AI

> **In one minute:** Many Indian customers would rather *speak* than type, and many enterprise inputs are images, not text. This chapter covers both. On the vision side: what images cost, and how to use vision inputs safely. On the voice side, the bigger topic: speech-to-text (STT), text-to-speech (TTS), real-time voice pipelines with voice activity detection and barge-in, cascaded versus speech-to-speech architectures, telephony constraints, and the hard parts of Indian-language, code-mixed speech. Voice is unforgiving: every stage adds latency, and a human notices a pause of a second or two. We measured a local pipeline on an Apple M4. Whisper "small" transcribed a 5.6-second English clip in about **1.4 seconds** and a Hindi clip in about **3 seconds**. English errors were almost all *number formatting* ("one percent" → "1%"), while Hindi errors hit domain words: **"बीमा" (insurance) heard as "भीमा."** The larger model halved the Hindi error rate, but ran at about real-time speed on CPU, too slow for live conversation without a GPU or streaming. Those numbers frame every design decision in this chapter.

**You will be able to:**
- Design a voice pipeline and its latency budget, stage by stage.
- Choose between a cascaded pipeline (STT → LLM → TTS) and a speech-to-speech model.
- Evaluate speech recognition with WER/CER *after* proper normalisation, per language, including domain terms.
- Handle Indian-language and code-mixed speech, telephony audio and human handover.
- Use vision inputs with an eye on cost, resolution and fabrication.

**Key terms:**
- **STT / ASR:** speech-to-text, also called automatic speech recognition.
- **TTS:** text-to-speech synthesis.
- **WER / CER:** word or character error rate, the edit distance between the transcript and the reference, divided by reference length.
- **Text normalisation / ITN:** converting between spoken and written forms ("thirty-six" ↔ "36") before scoring or display; ITN is inverse text normalisation.
- **RTF (real-time factor):** processing time ÷ audio duration. Below 1 is faster than real time.
- **VAD:** voice activity detection, deciding when speech starts and stops.
- **Endpointing / turn detection:** deciding that the user has finished speaking.
- **Barge-in:** the user interrupting while the system is speaking.
- **Cascaded vs speech-to-speech:** separate STT, LLM and TTS stages, vs one model that takes and produces audio.
- **Telephony audio:** narrowband phone audio, typically 8 kHz, often µ-law (G.711) encoded.

## Mind map

```mermaid
mindmap
  root((Multimodal and voice))
    Vision
      Document and photo inputs
      Resolution and token cost
      Fabrication risk
    Voice pipeline
      VAD and endpointing
      STT
      LLM
      TTS
      Barge-in
    Architectures
      Cascaded
      Speech to speech
      Hybrid
    Latency budget
      End of turn
      STT
      Time to first token
      First audio
      Network
    Indian speech
      Code-mixing
      Domain terms
      Numbers and names
      Many languages
    Telephony
      8 kHz audio
      SIP and PSTN
      Human handover
    Evaluation
      WER and CER normalised
      Domain term accuracy
      Latency percentiles
      Task success
    Governance
      Consent
      Recording retention
      Disclosure
```

## Why this matters for an FDE

Voice is where Indian enterprises see the biggest reach: call centres handling claims and policy queries, field agents who'd rather speak than type, customers more comfortable in Marathi or Hindi than in English text. It's also where demos and production diverge most sharply:
- The demo ran on a laptop microphone in a quiet room. Production runs on 8 kHz phone lines, with traffic noise and code-mixed speech.
- The demo answered in 4 seconds, and nobody minded. On a phone call, 4 seconds of silence feels like a dropped line.
- The demo recognised "insurance." Production has to recognise "बीमा," policy numbers read digit by digit, hospital names and drug names.

An FDE who understands the latency budget, the evaluation pitfalls and the Indian-language specifics can turn a voice pilot from an impressive demo into a working line.

> **Common misconception:** "Speech recognition is accurate enough now; WER is low." → On clean English, yes. But a single WER number hides a lot. Our English WER of 6–7% was almost entirely number formatting (correct content scored as errors), while our Hindi errors corrupted the *key domain word*. Measure per language, normalise properly, and score the words that matter.

## 1. Vision inputs: brief, practical rules

**Core idea:** images are another kind of input token. Treat them with the same care as text: cost, context budget, permissions and verification.

- **Uses in enterprise work:** documents and forms (Chapter 18), photos of damage or bills, screenshots of legacy screens (Chapter 26), charts in reports.
- **Cost and resolution:** providers convert images to tokens, typically scaling with resolution, and may downscale large images ⚠ Verify each provider's image-token rules. Crop to the relevant region, and choose the resolution the task needs: small print needs more pixels than "is this a car?"
- **Fabrication:** vision models can misread or invent details in unclear images, just as text models invent fields (Chapter 14). Validate extracted values, and cross-check with OCR for critical fields (Chapter 18).
- **Privacy:** images often contain more personal data than intended (faces, IDs, addresses in the background). Apply the same masking and residency rules (Chapters 07 and 08).

The rest of this chapter focuses on voice, where the engineering differs most from text.

## 2. The voice pipeline and its latency budget

**Core idea:** a voice turn is a relay race: detect the end of the user's speech, transcribe, think, speak. The user experiences the *sum* of all the stages before they hear the first sound.

```mermaid
sequenceDiagram
  participant U as Caller
  participant V as VAD / endpointing
  participant S as STT
  participant L as LLM (+ RAG, tools)
  participant T as TTS
  U->>V: speaks ... stops
  Note over V: wait for silence window<br/>(end-of-turn decision)
  V->>S: utterance audio (or streamed partials)
  S->>L: transcript
  L->>T: first tokens (streamed)
  T-->>U: first audio
  Note over U,T: perceived latency = end-of-turn wait + STT + LLM time-to-first-token + TTS first audio + network
  U-->>T: barge-in (user interrupts)
  T-->>T: stop audio, cancel generation
```

**Precision. Where the time goes,** with our measured numbers where we have them (Apple M4 laptop, CPU, single user):

| Stage | What drives it | Our measurement or assumption |
|---|---|---|
| End-of-turn detection | Silence window before deciding the user has finished | A configurable parameter (several hundred ms is common) *(assumption)* |
| STT (batch, after the utterance) | Model size, hardware, audio length | Whisper small: **~1.4 s** for a 5.6 s English clip, **~3.0 s** for a 6.2 s Hindi clip (RTF 0.25 / 0.47). large-v3-turbo: **~5.8 s / ~7.2 s** (RTF ≈ 1.0–1.2) |
| LLM time to first token | Model, prompt length, retrieval, tools | Small local model: **~30 ms** (Chapter 20). Cloud models and RAG add more ⚠ measure |
| TTS first audio | Engine, streaming support | macOS `say`: **~0.65 s** to synthesise a whole sentence to a file (not streamed) |
| Network and telephony | Carrier, codec, region | Varies ⚠ measure on the customer's lines |

**What the numbers teach:**
1. **Batch STT after the user stops is too slow for natural conversation on CPU.** Even the small model adds 1.4–3 seconds, and the larger, more accurate model runs at roughly real time. Production voice systems use **streaming STT** (transcribing while the user speaks), **GPU or managed STT services**, or **speech-to-speech models**.
2. **Every stage must stream:** partial transcripts into the LLM, LLM tokens into TTS, TTS audio out to the caller sentence by sentence. Chapter 06's streaming patterns, applied to audio.
3. **Accuracy and latency trade directly.** The larger Whisper model halved Hindi errors (§5), but cost four times the time on this hardware. Choosing the STT model is a product decision about errors versus waiting.

**Design techniques for latency:**
- **Short first sentences:** start speaking with a brief acknowledgement or the direct answer, while the rest generates.
- **Fillers, used carefully:** a short "let me check that claim" while a tool call runs. Don't overuse them, and make them honest.
- **Pre-fetching:** for claim-status lines, look up the caller's recent claims as soon as they're identified, before the question.
- **Barge-in:** when the user starts speaking, stop TTS playback and cancel generation immediately (Chapter 06's cancellation), then listen.

## 3. Cascaded vs speech-to-speech

**Core idea:** a cascaded pipeline gives you control and observability at every step. A speech-to-speech model gives you lower latency and more natural turn-taking, at the cost of some control.

| Aspect | Cascaded (STT → LLM → TTS) | Speech-to-speech (one model) |
|---|---|---|
| Latency | Sum of the stages; needs streaming everywhere | Typically lower; built for natural turn-taking |
| Control | A text transcript at every step; easy to log, filter, apply guardrails and run RAG | Less visibility, unless transcripts are provided |
| Language choice | Choose the best STT and TTS per language (for example Indic-specialised models) | Limited to the model's supported languages and voices |
| Tools and RAG | Straightforward (text in the middle) | Supported by some models ⚠ Verify |
| Guardrails and compliance | Text can be checked before it's spoken (Chapter 29) | Harder to intercept before audio is produced |
| Cost | Three components to price | One, often priced per audio minute or token ⚠ Verify |

**What the providers offer (as of Nov 2026):** OpenAI's Realtime API is designed to "build a speech-to-speech voice agent… The model works directly with audio, maintains conversation state, and can call tools," for agents "that need barge-in, low first-audio latency, natural turn taking, and realtime tool use." It connects "over WebRTC in the browser or WebSocket on the server," and offers two turn-detection modes: `server_vad` ("chunks the audio based on periods of silence") and `semantic_vad` (chunks "when the model believes… that they have completed their utterance") ([OpenAI Realtime](https://developers.openai.com/api/docs/guides/realtime); [VAD guide](https://developers.openai.com/api/docs/guides/realtime-vad)). Other providers offer similar live or real-time audio APIs ⚠ Verify current offerings, languages and regions.

**The FDE default for regulated Indian deployments:** a **cascaded pipeline with streaming at every stage**. It gives you the text transcript for RAG and citations (Chapter 16), guardrails before anything is spoken (Chapter 29), audit logs (Chapter 33), and the freedom to choose the best STT and TTS for Marathi and Hindi. Consider speech-to-speech where the supported languages, regions and control requirements allow it, and measure both.

## 4. Turn-taking: VAD, endpointing and barge-in

**Core idea:** knowing *when the user has finished* is surprisingly hard, and getting it wrong is the most noticeable failure in voice systems.

- **VAD** detects speech vs silence frame by frame. Silero VAD, for example, describes itself as a "pre-trained enterprise-grade Voice Activity Detector" in which "one audio chunk (30+ ms) takes less than 1ms to be processed on a single CPU thread," supporting 8 kHz and 16 kHz audio ([Silero VAD](https://github.com/snakers4/silero-vad); its LICENSE file is MIT, though one README badge shows a different licence, so check before use ⚠).
- **Endpointing** decides that a pause means "finished." Too short a silence window and the system interrupts people who pause mid-sentence (common when reading out a 12-digit policy number). Too long and every turn feels slow. Semantic endpointing (deciding from the words, not just the silence) helps.
- **Barge-in** needs echo cancellation (so the system doesn't hear its own voice), fast detection, and immediate cancellation of TTS and generation.
- **Expect domain-specific pauses:** callers reading claim numbers digit by digit, or pausing to find a document. Tune endpointing per conversation state ("collecting a number" allows longer pauses).

## 5. Indian-language and code-mixed speech

**Core idea:** Indian voice systems face several languages, code-mixing within sentences, accents, telephone-quality audio and domain vocabulary, so evaluate each explicitly.

**Our measurement.** We generated speech with macOS voices: Indian-English "Rishi" for five English sentences, and Hindi "Lekha" for the five parallel Hindi sentences from Chapter 11 (about 6 seconds each). We created wideband (16 kHz) and **telephone (8 kHz, µ-law)** versions with ffmpeg, and transcribed them with Whisper via faster-whisper (CPU, int8):

| Model | Audio | English WER | Hindi WER | Hindi CER | Real-time factor (en / hi) |
|---|---|---|---|---|---|
| Whisper small | 16 kHz | 0.074 | 0.247 | 0.111 | 0.25 / 0.47 |
| Whisper small | 8 kHz telephone | 0.062 | 0.247 | 0.130 | 0.25 / 0.49 |
| Whisper large-v3-turbo | 16 kHz | 0.062 | **0.129** | 0.066 | 1.04 / 1.14 |
| Whisper large-v3-turbo | 8 kHz telephone | 0.062 | **0.129** | 0.064 | 1.06 / 1.18 |

**What the numbers teach:**
1. **English "errors" were formatting, not mishearing.** Inspecting the transcripts showed "one percent" → "1%", "thirty-six months" → "36 months", "seven days" → "7 days". The transcripts were effectively correct. **Normalise numbers and formats before computing WER** (and decide which written form your downstream system needs; that's inverse text normalisation).
2. **Hindi errors hit the words that matter.** A telephone-quality Hindi transcript from the small model read "स्वास्खे भीमा पूलिसी… प्रतिषक," so "स्वास्थ्य बीमा पॉलिसी… प्रतिशत" (health insurance policy… percent) came out with **"बीमा" (insurance) as "भीमा."** A 25% WER where the errors land on domain terms is far worse for an insurer than the number suggests.
3. **Model size mattered most for Hindi:** large-v3-turbo halved the Hindi WER (0.247 → 0.129), but was about four times slower on this CPU.
4. **8 kHz telephone audio barely changed results here,** but that's because the speech was *synthetic and clean*. Real calls add noise, accents, crosstalk and network artefacts. **Benchmark on recorded (consented) real calls**, not on TTS output.

**Background on the models:** Whisper was trained on "680,000 hours of multilingual and multitask supervision," and was described as generalising to benchmarks "in a zero-shot transfer setting without the need for any fine-tuning" ([Radford et al., arXiv 2212.04356](https://arxiv.org/abs/2212.04356)). Indic-specialised options include **Sarvam's Saaras v4**: "speech-to-text model for 22 Indian languages and English," with a **codemix** mode ("English words in English and Indic words in native script") and a statement that it's "optimized for 8KHz telephony audio." Sarvam's **Bulbul v3** offers TTS voices for "11 languages (10 Indian + English)" ([Sarvam docs](https://docs.sarvam.ai/api/api-guides-tutorials/models/saaras)). Another is **AI4Bharat's IndicConformer**: "a suite of ASR models built to deliver accurate speech-to-text conversion in all 22 official Indian languages," under the MIT licence ([IndicConformer](https://github.com/AI4Bharat/IndicConformerASR)). Cloud speech services list Indian locales too. Azure Speech, for example, lists real-time STT for hi-IN, mr-IN, kn-IN and other Indian locales ([Azure Speech language support](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support), updated Nov 2026; TTS voice names from a summary of that page ⚠ Verify). Vendor accuracy claims are claims, so benchmark on the customer's calls.

**Practical rules for Indian voice:**
- **Language identification** per call or per utterance, and the ability to switch mid-call.
- **Code-mixing:** decide the output script for mixed speech (English words in Latin script, Indic words in native script, or a fully transliterated form) to match what your downstream LLM and RAG expect (Chapters 15 and 17).
- **Domain vocabulary:** provide custom vocabulary or hints where the STT supports them, test domain terms explicitly (बीमा, cashless, TPA, hospital names), and add a correction step that maps near-misses to known terms.
- **Numbers, IDs and names:** policy and claim numbers read digit by digit, dates in several formats, names in English and Indian scripts. Confirm critical values back to the caller ("I heard claim number S-M-H-C-0-0-4-2, is that right?").
- **TTS quality per language:** natural pronunciation of English insurance terms inside Marathi sentences, and correct reading of rupee amounts and dates.

> **Pause and think (1):** Your STT reports 8% WER on Marathi test calls. Why is that number not enough to decide whether the system is ready?

## 6. Telephony and channels

**Core idea:** most enterprise voice in India runs over phone lines, which means narrowband audio, telephony integration and contact-centre processes.

- **Audio:** telephone audio is narrowband. Systems commonly use 8 kHz sampling with G.711 µ-law or A-law encoding ⚠ Verify against the ITU-T G.711 text (not captured this session). Choose STT models proven on 8 kHz audio. Some Indic models explicitly target it (Saaras, above).
- **Integration:** the call reaches your pipeline through the customer's contact-centre platform or a telephony provider (SIP trunks, media streams). This is usually owned by the customer's telephony team and vendor, with their own change process (Chapter 09).
- **Human handover:** every voice agent needs a clean transfer to a human agent, with the context passed along (the transcript, identified intent, claim number), so the customer doesn't repeat themselves. For WhatsApp-based voice or messaging, Meta's policy also requires escalation paths (Chapter 09).
- **Identity:** verify the caller before discussing claim details (registered number, OTP or policy details), as the human agents do.

## 7. Evaluating voice systems

**Core idea:** evaluate each stage *and* the whole conversation, with metrics that reflect what the customer experiences.

| Level | Metrics |
|---|---|
| STT | WER/CER per language **after normalisation**; **domain-term accuracy** (a list of critical words and their recognition rate); number and ID accuracy |
| Understanding | Intent accuracy (Chapter 19), entity extraction (claim numbers, dates) |
| Answer | Groundedness and correctness (Chapter 27), as for text |
| TTS | Pronunciation of domain terms, numbers and names; naturalness ratings by native speakers |
| Latency | Perceived response time p50/p95 (the end of the user's speech to the first audio); barge-in reaction time |
| Conversation | Task success (claim status delivered correctly), containment (resolved without transfer), transfer quality, repeat-call rate, customer satisfaction |

Build the voice eval set from **real, consented, masked calls** across languages, accents, noise conditions and call types. Synthetic speech (as in our experiment) is useful for pipeline smoke tests, not for go-live decisions.

## 8. Consent, recording and disclosure

- **Tell callers they're speaking with an automated system,** and how to reach a human.
- **Recording and processing call audio involves personal data.** Get explicit guidance from the customer's compliance and legal teams on consent, notice, retention and use for model improvement, under India's data-protection law (Chapter 33) and any sector-specific or telecom rules ⚠ Verify the applicable requirements with them, rather than assuming.
- **Minimise:** store transcripts with PII masked (Chapter 07) where audio isn't required. Set retention periods. Restrict access to recordings.
- **Residency:** STT, TTS and speech-to-speech services must meet the same processing-location rules as LLMs (Chapter 08).

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Architecture | **Cascaded, streaming everywhere** | Speech-to-speech | Regulated content; RAG, guardrails and audit; best-of-breed Indic STT/TTS | Supported languages and regions fit, and latency and naturalness dominate | Weak control and compliance; or a sluggish experience |
| STT model | **Larger / Indic-specialised** | Small general | Hindi/Marathi, domain terms, telephone audio | English-only, latency-critical, clean audio | Domain-word errors (बीमा → भीमा); or slow turns |
| STT mode | **Streaming** | Batch after the utterance | Live conversation | Post-call analytics | 1–7 s added per turn (our measurements) |
| Endpointing | **Semantic / state-aware** | A fixed short silence window | Callers read numbers, pause to think | Quick command-style interactions | Interrupting callers; or slow turns |
| Evaluation data | **Real consented calls** | Synthetic TTS audio | Go-live decisions | Pipeline smoke tests | Over-optimistic accuracy |
| Critical values | **Read back and confirm** | Trust the transcript | Claim numbers, amounts, dates | Low-stakes chit-chat | Wrong claim looked up; customer frustration |

## Sahyadri Mutual: the multilingual claim-status line (Phase 2)

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 12, planning Phase 2. Anita (call-centre manager) explains the opportunity: a large share of inbound calls (fictional: about 40%) are claim-status queries, in Marathi, Hindi and English, often mixed. They're short, repetitive and well suited to automation, as long as callers can reach a human at any point.

**The design you propose:**
- **A cascaded pipeline, streaming end to end.** Streaming STT shortlisted from an Indic-specialised model (Sarvam Saaras, given its stated code-mixed and 8 kHz support) and a cloud speech service with hi-IN and mr-IN locales, both subject to the South India residency check (Chapter 08) ⚠. The policy Q&A and claim-status tools come from Phase 1 (Chapters 14 and 16). TTS is chosen by native-speaker listening tests in Marathi and Hindi.
- **Scope limited to claim status and simple policy questions.** Anything else, or any sign of frustration (Chapter 19's complaint intent), transfers to a human, passing along the transcript and the claim number.
- **Identity:** the caller is verified through the registered mobile number and policy details before any claim information is shared.
- **Numbers:** claim numbers are read back for confirmation, and endpointing allows longer pauses while the caller reads digits.
- **Disclosure and consent:** an automated-assistant announcement and recording notice, with the wording, retention and model-improvement use approved by Farah's compliance team.

**The evaluation plan** (before any live caller):
- 300 consented, masked recordings of real claim-status calls across the three languages, from the call-centre archive, used only under Farah's approval.
- Metrics: normalised WER/CER per language, **domain-term accuracy** for a 60-word list (बीमा, cashless, TPA, the top 30 network hospitals…), **claim-number accuracy**, perceived latency p95 under 2 seconds (fictional target), task success, and transfer correctness.
- The lesson from the lab, which you share with the team: the synthetic test showed "बीमा" → "भीमा" on a small model. Domain-term accuracy is a gate metric, not a footnote.

Anita's main question ("Will it frustrate callers?") gets a measurable answer: a week of shadow mode, in which the system transcribes and drafts answers on live calls while human agents still handle them, before any caller hears the assistant.

## Build spec: Voice Q&A prototype with a latency breakdown

- **Goal:** a streaming voice question-answering prototype over your Chapter 16 RAG system, with honest per-stage latency and per-language accuracy.
- **Stack:** Python 3.12; an STT engine (faster-whisper or an Indic STT model; streaming if available); your RAG/LLM stack via `llmkit`; a TTS engine (an open model, or OS voices for prototyping); VAD (for example Silero); ffmpeg for audio conversion; WebSocket or WebRTC for a browser client (Chapter 06).
- **Inputs:** recorded questions in at least two languages, ideally your own voice plus consenting friends (never real customers without consent), in quiet and noisy conditions, at 16 kHz and converted to 8 kHz telephone audio.
- **Requirements:**
  1. VAD-based endpointing with a configurable silence window; barge-in that stops playback and cancels generation.
  2. STT → RAG → LLM (streaming) → TTS (sentence-level streaming).
  3. Per-turn timing: end of speech → transcript, → first LLM token, → first audio.
  4. Normalised WER/CER per language and audio condition, plus domain-term accuracy for a list of 20 domain words.
  5. Read-back confirmation for numbers and IDs.
- **Acceptance criteria:**
  - [ ] A latency table per stage (p50/p95) over at least 30 turns, measured
  - [ ] An accuracy table per language × audio condition, normalised, with domain-term accuracy
  - [ ] At least one documented case where raw WER was misleading (formatting, or a domain-term error)
  - [ ] A barge-in demo: interruption stops the audio within your target time (measured)
  - [ ] A consent and data-handling note for your test recordings
- **Stretch:** compare your cascaded pipeline with a speech-to-speech API (where available and permitted) on the same questions, for latency and answer quality.

**Hand this to your coding agent:**
```text
Build `voiceqa/` (Python 3.12, asyncio, websockets, numpy, faster-whisper or a pluggable STT, a pluggable TTS, silero-vad).
server.py: WebSocket endpoint receiving 16 kHz PCM frames; VAD-based endpointing with configurable silence_ms; on end of
turn, run STT (stream partials if the engine supports it), call my RAG service (llmkit, streaming), split the LLM stream into
sentences and send each to TTS, streaming audio frames back. Barge-in: if VAD detects user speech during playback, stop
sending audio and cancel the LLM/TTS tasks. timing.py: log per turn t_end_of_speech, t_transcript, t_first_token,
t_first_audio; summarise p50/p95. eval_stt.py: run STT on recorded files per language and condition (16k vs 8k mu-law via
ffmpeg), normalise text (lowercase, punctuation, number words to digits for English, Unicode NFC), report WER/CER (jiwer)
and accuracy on domain_terms.txt. Include a simple browser client page for testing.
```

## Mental game

Voice work humbles you quickly: the gap between "it understood me" and "it understood my mother calling from a noisy bus in Kolhapur" is enormous. Design for the hard caller, not the easy demo. Measure the pauses as carefully as the accuracy, and make "transfer to a human" a feature you're proud of, not a failure you hide. Customers forgive a bot that hands over gracefully. They don't forgive one that traps them.

## Interview corner

1. **"Design a voice agent for a call centre in Hindi and English."**
   *Testing:* end-to-end voice design.
   *Outline:* telephony integration; VAD and semantic endpointing; streaming STT chosen per language (code-mixed support, 8 kHz); RAG and tools with a text transcript; guardrails before TTS; streaming TTS; barge-in; caller verification; read-back of numbers; human handover with context; a latency budget per stage; evaluation on consented real calls (normalised WER, domain-term accuracy, task success); consent and retention.

2. **"Why is our voice bot slow, and how do you fix it?"**
   *Testing:* latency decomposition.
   *Outline:* measure each stage (end-of-turn wait, STT, LLM TTFT, TTS first audio, network); common culprits are batch STT after the utterance (in our CPU test, 1.4–7 s), long silence windows, non-streaming TTS, and long LLM answers. Fixes: streaming everywhere, smaller or faster STT on GPU or a managed service, semantic endpointing, short first sentences, pre-fetching.

3. **"Cascaded pipeline or speech-to-speech model?"**
   *Testing:* the architecture trade-off.
   *Outline:* cascaded for control (transcripts, RAG, guardrails, audit, best-of-breed Indic STT/TTS); speech-to-speech for latency and naturalness where its languages, regions and control features fit. Measure both on the same tasks.

4. **"How do you evaluate speech recognition?"**
   *Testing:* evaluation rigour.
   *Outline:* WER/CER per language and condition, after normalisation (numbers, punctuation, scripts); domain-term accuracy; ID and number accuracy; real consented audio, not synthetic. Example: our English WER of about 7% was formatting only, while Hindi errors hit "बीमा."

5. **"Callers keep getting cut off mid-sentence. What's wrong?"**
   *Testing:* turn-taking.
   *Outline:* the endpointing silence window is too short, or VAD is triggering on noise. Fixes: state-aware windows (longer when collecting numbers), semantic turn detection, noise suppression, tuning on real calls, metrics for interruptions.

6. **"What are the compliance considerations for a voice AI line?"**
   *Testing:* governance awareness.
   *Outline:* disclosure that it's automated; consent and notice for recording and processing; retention and access controls; masking transcripts; residency for speech services; human handover; specifics agreed with the customer's legal and compliance teams under the applicable law.

## Checklist

- [ ] I can draw a voice pipeline and assign a measured latency to each stage.
- [ ] I can explain cascaded vs speech-to-speech, and pick one for a given customer.
- [ ] I normalise text before WER/CER, and measure domain-term accuracy separately.
- [ ] I evaluate on real, consented audio per language and condition, including 8 kHz telephone audio.
- [ ] My designs include barge-in, state-aware endpointing, read-back of numbers and human handover.
- [ ] I get consent, disclosure, retention and residency agreed with compliance before any live call.

## Key takeaways

- **Voice latency is a sum.** End-of-turn detection + STT + LLM TTFT + TTS first audio + network. Stream every stage.
- **Batch STT on CPU is too slow for conversation:** 1.4–3 s with Whisper small, and about real-time with large-v3-turbo, in our test. Use streaming, GPU or managed STT, or speech-to-speech.
- **Normalise before scoring.** Our English WER was almost entirely formatting ("one percent" vs "1%").
- **Domain terms decide quality:** "बीमा" heard as "भीमा" on Hindi telephone audio. Track domain-term accuracy as a gate.
- **For regulated Indian deployments, a cascaded, streaming pipeline** gives the control, guardrails and Indic model choice you need. Measure speech-to-speech where it fits.
- **Design turn-taking for real callers:** state-aware endpointing, barge-in, number read-back, graceful human handover.
- **Synthetic audio is for smoke tests;** go-live decisions need consented real calls, per language and condition.

## Answers to "Pause and think"

**(1) Why 8% Marathi WER isn't enough.** (a) **Normalisation:** is the 8% real mishearing, or formatting (numbers, punctuation, script choices)? It might be much better or worse than it looks. (b) **What the errors hit:** 8% concentrated on domain terms, claim numbers or negations ("covered" vs "not covered") is far worse than 8% on filler words. Measure domain-term and number accuracy. (c) **Test conditions:** was it measured on real 8 kHz calls with noise and code-mixing, or on clean recordings? (d) **End-to-end impact:** does the downstream intent detection and answer stay correct despite the errors? Task success is the real readiness metric, alongside latency.

## What's next

Part II is complete: you know how LLMs work, how to choose and prompt them, how to retrieve and extract reliably, when to fine-tune, how to serve models yourself, and how to work with images and voice. Part III turns these capabilities into **agents**: Chapter 22 starts with what an agent actually is, the agent loop, and when *not* to build one.

## Sources

- [Radford et al., "Robust Speech Recognition via Large-Scale Weak Supervision" (Whisper), arXiv 2212.04356](https://arxiv.org/abs/2212.04356): 680,000 hours of multilingual, multitask supervision; zero-shot generalisation; approaching human robustness. Read this session.
- [OpenAI, "Realtime API" guide](https://developers.openai.com/api/docs/guides/realtime) and ["Voice activity detection"](https://developers.openai.com/api/docs/guides/realtime-vad): a speech-to-speech voice agent; WebRTC and WebSocket transports; `server_vad` and `semantic_vad` turn detection. Read this session.
- [Microsoft Learn, "Language and voice support for the Speech service"](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support): STT support for hi-IN, mr-IN, kn-IN and other Indian locales; Indian neural TTS voices (names from a summary ⚠ Verify). Read this session (updated Nov 2026).
- [Sarvam AI docs, Saaras](https://docs.sarvam.ai/api/api-guides-tutorials/models/saaras): Saaras v4 for 22 Indian languages and English; codemix mode; optimised for 8 kHz telephony audio; Bulbul v3 TTS for 11 languages. Read this session.
- [AI4Bharat IndicConformer](https://github.com/AI4Bharat/IndicConformerASR): ASR for all 22 official Indian languages; MIT licence. Read this session.
- [Silero VAD](https://github.com/snakers4/silero-vad): enterprise-grade VAD; under 1 ms per 30 ms chunk on one CPU thread; 8 kHz and 16 kHz support; MIT LICENSE file (a conflicting README badge noted). Read this session.
- [ITU-T Recommendation G.711](https://www.itu.int/rec/T-REC-G.711): PCM of voice frequencies (in force since 1988). Read this session; the 8 kHz sampling statement wasn't captured from these pages ⚠ Verify in the recommendation text.
- **Measurements (this session, Apple M4, CPU):** speech generated with macOS `say` (voices "Rishi" en_IN and "Lekha" hi_IN) from Chapter 11's parallel sentences; telephone versions made with ffmpeg (8 kHz, `pcm_mulaw`, resampled to 16 kHz for the model); STT with faster-whisper (`small` and `large-v3-turbo`, int8, beam size 5); WER/CER with jiwer after lower-casing and punctuation removal (numbers *not* normalised, which is why the English formatting differences appear as errors). Five utterances per language, single runs. Synthetic, clean speech, not representative of real calls.
