# Chapter 42: Communication and Stakeholder Management

> **In one minute:** An FDE's technical work only matters if the right people understand it, believe it and act on it. This chapter covers the communication craft that makes that happen. Writing: status updates, design docs, decision memos and postmortems. Executive communication, with the bottom line first. Explaining AI's limits honestly. Managing expectations, delivering bad news, and saying no without losing the account. Running meetings and workshops. Navigating hierarchy and culture in Indian enterprises and global teams. Escalating well. One measurement makes the case for plain, early bad news, because executives increasingly read *AI summaries* of updates. We buried a project delay at different positions in a status update and had a local model summarise it for a CIO, 12 times per condition. Stated plainly, the delay survived summarisation **12/12** times when it came first and **8/12** when it came last. Stated in hedged language ("we are seeing some movement… we will share more on timing"), the summary reported the delay only **1–3 times in 12**, wherever it sat. In one example, the summary didn't mention the delayed workstream at all. Hedging doesn't soften bad news. It deletes it.

**You will be able to:**
- Write status updates, design docs, decision memos and postmortems that people read and act on.
- Communicate with executives bottom line first, and explain AI limits and uncertainty honestly.
- Deliver bad news early and well, and say no while keeping the relationship.
- Run meetings, steering committees and workshops that end in decisions.
- Adapt to hierarchy and culture in Indian enterprises and global teams, and escalate without drama.

**Key terms:**
- **BLUF (bottom line up front):** the conclusion or decision needed comes first; supporting detail follows.
- **Pyramid structure:** ideas "organized as a pyramid under a single point" (Minto). The main point first, then grouped supporting points.
- **Status update:** a short, regular, structured report: progress, metrics, risks, asks.
- **Design doc:** "the place to write down the trade-offs you made in designing your software" (Ubl).
- **Decision memo:** a document that frames one decision: context, options, recommendation, consequences.
- **Blameless postmortem:** a written incident record that focuses on "contributing causes… without indicting any individual or team" (Google SRE).
- **Expectation management:** keeping what stakeholders believe will happen aligned with what will.
- **Pre-wiring:** briefing key stakeholders individually before a meeting, so the meeting confirms rather than surprises.

## Mind map

```mermaid
mindmap
  root((Communication))
    Writing
      Status update
      Design doc
      Decision memo
      Postmortem
      Exec one pager
    Executives
      Bottom line first
      Decision needed
      Numbers with uncertainty
    Honesty
      AI limits
      Error rates per segment
      Safety nets
    Hard moments
      Bad news early and plain
      Saying no with options
      Pushback
    Meetings
      Agenda and decision
      Steering committee
      Workshops
      Notes and actions
    Culture
      Hierarchy
      Indirect disagreement
      Pre wiring
      Global teams and time zones
    Escalation
      Owner then manager then sponsor
      Asks in the status
```

## Why this matters for an FDE

The FDE sits between groups who speak different languages: a CIO who thinks in risk and budget, a claims head who thinks in backlog, a compliance officer who thinks in obligations, engineers who think in systems, and users who think in their next task. Most engagement failures in Chapter 02's anti-pattern table are partly communication failures: expectations that drifted, bad news that arrived late, decisions that were never written down.

Communication is also how your technical judgement gets used. A correct analysis that the sponsor doesn't understand changes nothing. Chapter 40's G3 decision went well because the uncertainty was explained clearly, in advance, in words the steering committee could act on.

> **Common misconception:** "Softening bad news protects the relationship." → It delays the damage and adds a second one: the stakeholder learns late *and* learns you weren't direct. And in a world of AI-summarised inboxes, softened news often doesn't arrive at all. In our test, hedged phrasing reduced the chance that a summary mentioned the delay from 8–12 in 12 to 1–3 in 12.

## 1. The documents an FDE writes

| Document | Purpose | Shape | Frequency |
|---|---|---|---|
| **Status update** | Keep everyone aligned; surface risks and asks | One page: headline, progress, metrics, risks, asks, next | Weekly (Sahyadri: Friday 17:00) |
| **Design doc** | Record the design and its trade-offs, and get review | Context, goals and non-goals, design, **alternatives considered**, risks | Per significant component |
| **Decision memo** | Get one decision made, and record why | Decision needed, context, options with consequences, recommendation | When a decision is needed |
| **Postmortem** | Learn from incidents without blame | Timeline, impact, contributing causes, what went well, actions with owners | After each significant incident |
| **Exec one-pager** | Brief a senior person quickly | Bottom line, three supporting points, the ask, appendix | Before steering meetings and gates |

**Design docs.** Malte Ubl describes the design doc as "the place to write down the trade-offs you made in designing your software," including an "alternatives considered" section that "lists alternative designs that would have reasonably achieved similar outcomes" ([Ubl, "Design Docs at Google," Jul 2020](https://www.industrialempathy.com/posts/design-docs-at-google/)). Chapter 34's template is a design doc in miniature. Its trade-off sentences are the most valuable part.

**Memos instead of slides.** Amazon is the well-known example: "we write narratively structured six-page memos," and "We silently read one at the beginning of each meeting in a kind of 'study hall'" ([Bezos, 2017 letter to shareholders](https://www.aboutamazon.com/news/company-news/2017-letter-to-shareholders)). You don't need six pages, but writing in full sentences forces clear reasoning in a way bullet points don't. Try a one-to-two-page decision memo for any decision that matters.

**Postmortems.** Google SRE defines a postmortem as "a written record of an incident, its impact, the actions taken to mitigate or resolve it," and insists it "must focus on identifying the contributing causes of the incident without indicting any individual or team" ([Google SRE book](https://sre.google/sre-book/postmortem-culture/)). Chapter 32's settlement-day postmortem is the model. Blameless doesn't mean vague: it names causes and owners for actions, not culprits.

**The weekly status update** (Sahyadri's template):

```text
SAHYADRI AI — WEEKLY STATUS — Week 7 (Fri 19 Feb 2027)          Overall: 🟢 On track / 🟡 At risk / 🔴 Off track
HEADLINE: one sentence — the most important thing this week (good or bad).
DECISIONS / ASKS: who, what, by when.        (first, because it's what readers must act on)
PROGRESS vs plan: 3-5 bullets, each tied to a gate or metric.
METRICS: table — metric | baseline | this week | target (with n and CI where relevant).
RISKS: top 3 — risk | change since last week | mitigation | owner.
NEXT WEEK: 3 bullets.
```

## 2. Executive communication: bottom line first

**Core idea:** executives read the first lines, and often only those. Put the conclusion and the decision needed there.

**Bottom line first, in practice:**
- **Start with the answer or the ask:** "We recommend going to production. The pilot met its target within the uncertainty, and guardrails held. Decision needed today." Barbara Minto's Pyramid Principle teaches presenting ideas "organized as a pyramid under a single point" ([barbaraminto.com](https://www.barbaraminto.com/)): the point comes first, and the support follows.
- **Three supporting points, at most.** Put the rest in an appendix.
- **Numbers with context:** baseline, result, target, uncertainty, n. For example, "−28.8% (95% CI −23 to −34%) against a −30% target" (Chapter 40).
- **Their language, not yours:** backlog, risk, cost, customers, the regulator. Not embeddings, recall@k or kappa, unless they ask.
- **One page, plus a backup.** Have the detail ready, and don't lead with it.

**The AI-summary reality.** Many executives now get the gist of long emails and documents through AI summaries. That makes structure even more important, as the measurement in §3 shows.

## 3. The measurement: does bad news survive an AI summary?

**Setup.** We wrote a realistic weekly status update for Sahyadri with six good-news items (randomly chosen and ordered) and one bad-news item: the voice line (Phase 2) would go live three weeks late, because the Marathi speech-to-text model missed its accuracy threshold. The bad news was written in two ways:
- **Explicit:** the new date, the old date, the reason (word error rate 24% against a 15% target), and the mitigation (testing a second vendor).
- **Hedged:** "On the voice workstream, we are seeing some movement as we continue to refine Marathi speech recognition with our partners, and we will share more on timing as things evolve."

The bad news was placed first, in the middle, or last ("Other notes: …"). A local model (Qwen2.5-3B, temperature 0) summarised each update "for a busy CIO in exactly 3 short bullet points," 12 times per condition, with different good-news selections. We counted summaries that stated the delay ("delay", "slip", "later", "3 weeks", the date, and similar), and summaries that mentioned the voice workstream at all.

| Phrasing | Position | Summary states the delay | Summary mentions voice at all |
|---|---|---|---|
| Explicit | First | **12/12** | 12/12 |
| Explicit | Middle | 11/12 | 11/12 |
| Explicit | Last | 8/12 | 9/12 |
| Hedged | First | **3/12** | 12/12 |
| Hedged | Middle | 1/12 | 7/12 |
| Hedged | Last | 2/12 | 8/12 |

An example summary for the hedged, last-position version, in full:
> - Marathi user guide published and shared with all branches.
> - Deepak's team successfully ran the week's release using the new runbook with no incidents.
> - Adjusters added 14 new eval cases, and the updated retention schedule for the vector store and logs approved.

**What it shows:**
- **Hedged bad news doesn't survive summarisation**, even when placed first. The summary mentioned voice, but turned "some movement" into something that didn't sound like a delay.
- **Position matters for plain news too:** first 12/12, last 8/12. Busy *human* readers behave similarly, which is the whole argument for bottom line first.
- **Write the bad news so that any summary must carry it:** first, specific (what, how much, new date, why, what you're doing, what you need).

*(One small model, one document template, 12 runs per cell. This is an illustration of the mechanism, not a general rate. Larger models may summarise differently. The point about plain language stands either way.)*

## 4. Explaining AI limits honestly

**Core idea:** stakeholders make better decisions when they understand how often the system is wrong, where, and what catches it. Precision builds more trust than reassurance.

**How to say it:**
- **Rates, not adjectives:** "About 12 in 100 answers on the golden set aren't fully correct, mostly in Marathi questions. Every answer shows its source clause, and adjusters check them" (Chapters 27 and 29). Not "highly accurate".
- **Where it's weak:** per-segment results (language, product, claim type), and what's being done about it.
- **What catches the errors:** guardrails, human approval, sampled review, monitoring (Chapters 28 and 29).
- **What it won't do:** "It drafts the triage note; it doesn't decide the claim."
- **Uncertainty in plain words:** "Our best estimate is 29% less adjuster time. With this pilot size, the real figure is probably between 23% and 34%."
- **Change over time:** "Provider model updates can shift behaviour. Our CI gate catches regressions before they reach users" (Chapter 32).

**Analogies help, sparingly:** "Treat it like a capable new colleague who reads fast, cites their sources, and still needs a senior to sign off." Avoid analogies that imply understanding or certainty the system doesn't have.

## 5. Bad news, saying no, and pushing back

**Delivering bad news: a protocol.**

```mermaid
flowchart LR
    A["Know it"] --> B["Tell the owner within a day<br/>(before the status update)"]
    B --> C["Plain statement:<br/>what, how much, new date"]
    C --> D["Why (facts, no blame)"]
    D --> E["Options with consequences"]
    E --> F["Your recommendation"]
    F --> G["The decision or help you need"]
    G --> H["Confirm in writing;<br/>update the plan and status"]
```

- **Early:** bad news ages badly. Tell the owner as soon as you're confident, not at the next scheduled meeting.
- **In person (or by call) first, then in writing.** Nobody should learn bad news from a status email.
- **Own your part:** "We underestimated the Marathi speech work" lands better than a list of external causes.
- **Bring options:** "Ship English and Hindi on the original date, with Marathi three weeks later; or ship all three languages three weeks late; or switch vendors and risk more slip."

**Saying no without losing the account.** Most "no"s are really "not that way" or "not now":
- **"Yes, and here's what it moves"** (Chapter 39's change process). Make the trade-off visible, and let the sponsor decide.
- **"Not that way, but this way":** a customer-facing bot first → internal tools first (Chapter 02); free text-to-SQL → governed metrics (Chapter 36).
- **"Not now":** add it to the Phase 2 backlog, with the reason recorded.
- **A firm "no" on safety, legality and ethics:** promising claim outcomes, bypassing consent, hiding known risks. Say it calmly, explain why, and offer the closest safe alternative. Customers rarely leave over principled no's. They leave over broken promises.

**Pushing back on a senior customer:** do it privately first, with evidence, framed around *their* goal ("you want the regulator's confidence; here's what would undermine it"), and with an alternative. Then support the decision they make, unless it crosses a safety or legal line.

## 6. Meetings, steering committees and workshops

**Every meeting has a purpose, an agenda, an owner and an output** (decisions and actions). If there's no decision or information exchange that needs everyone at once, send a document instead.

**The steering committee** (every other Friday at Sahyadri):
- **Pre-read** sent 48 hours ahead: the exec one-pager and the status.
- **Pre-wire** the key decisions with each senior stakeholder individually (Meera, Rajesh, Farah, Vikram), so there are no surprises in the room.
- **Agenda:** decisions first, then risks, then progress (only what's needed).
- **Close by reading the decisions and actions aloud.** Send notes the same day.

**Workshops** (discovery inventories, eval-guideline sessions, design reviews): set a clear goal and output; use structured exercises (silent idea generation before discussion, dot-voting, a scoring matrix, Chapter 38); make sure junior voices are heard before senior ones; capture the output visibly; and follow up within a day.

## 7. Hierarchy and culture: Indian enterprises and global teams

**Core idea:** communication norms vary across organisations and cultures. Observe *this* organisation's norms, adapt your style, and never let style override substance.

These are tendencies many practitioners describe, not rules. Every organisation and person differs, so treat them as hypotheses to check:
- **Hierarchy shapes who speaks.** In many traditional enterprises, junior staff may not contradict seniors in meetings. Get juniors' views in smaller sessions, or through anonymous input in workshops, and pre-wire decisions with seniors.
- **"Yes" may mean "I heard you", not "I agree" or "it's possible".** Confirm commitments specifically: "So Farah will send the approval by Friday. Shall I put that in the notes?"
- **Disagreement may be indirect:** silence, "we'll see", or a delayed approval. Follow up privately, and ask open questions about concerns.
- **Titles and formality matter** in first meetings, even when people relax later. Follow their lead.
- **Language choices signal respect:** materials in Marathi or Hindi for branch users (Chapter 40's Marathi guide) are taken as care, not just translation.
- **Global teams:** time zones shift your decision windows (an India–US handoff gives one overlapping hour). Write things down so work continues asynchronously, and state deadlines with time zones.

What doesn't change: honesty about risks, plain bad news, and the same facts for every audience. Adapt the *delivery*, never the *content*.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Structure | **Bottom line and asks first** | Chronological narrative | Status updates, exec briefs | Postmortem timelines (inside a BLUF summary) | The important part goes unread, or unsummarised |
| Bad news | **Early, plain, specific, with options** | Softened, at the next meeting | Always | Never | Late surprises; hedged news dropped by summaries (1–3/12) |
| Decisions | **A written memo with options and a recommendation** | Slides and verbal agreement | Important or contested decisions | Trivial, reversible choices | Re-litigated decisions; no record of why |
| AI limits | **Rates per segment, safety nets, uncertainty** | "Highly accurate" | Always | Never | Lost trust at the first visible error |
| Saying no | **Options with trade-offs; a firm no on safety and legality** | A flat yes, or a flat no | Most requests | Clear safety or legal lines (firm no) | Broken promises, or damaged relationships |
| Meetings | **Pre-read, pre-wire, decisions first** | Open discussion | Steering committees, gates | Brainstorming sessions | Surprised seniors; no decisions |

## Sahyadri Mutual: telling Meera the voice line slips three weeks

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Phase 2, May 2027. The Marathi speech-to-text evaluation (Chapter 21's method, on consented call recordings) comes in at a word error rate of 24%, against the 15% threshold agreed in scope. The voice line's go-live, planned for 7 June, can't happen safely in Marathi.

**Tuesday, 10 minutes after you confirm the numbers:** you ask Meera for 15 minutes that afternoon, rather than waiting for Friday.

**In the meeting, bottom line first:** "The voice line will be three weeks late for Marathi. English and Hindi can still go live on 7 June. The Marathi speech model misses our accuracy bar, 24% errors against a 15% target, and at that level callers would be misheard on claim numbers. We underestimated this. I recommend launching English and Hindi on 7 June and Marathi on 28 June, after we test a second vendor. I need your approval to run the vendor test, and your help telling Anita's team."

**Options you show:** (1) all three languages on 7 June, rejected: the Marathi errors would reach customers; (2) all three on 28 June: simpler, but delays value for most callers; (3) the recommended split launch.

**Meera's reaction:** irritation, then a question: "Why didn't we see this earlier?" Your honest answer: "We shortlisted the speech vendor on clean recordings and ran the real-call evaluation (Chapter 21's 300 consented calls) last instead of first. From now on, the real-call set is the first gate." She approves the split launch.

**Friday's status update headline:** "🟡 Voice: English/Hindi go live 7 June as planned; Marathi moves to 28 June (speech accuracy 24% vs 15% target); second-vendor test under way." It's the first line, so no summary can drop it. Anita hears it from Meera before she reads it.

## Build spec: A status-update template and an exec one-pager

- **Goal:** create the communication templates you'll use weekly, and test them.
- **Deliverables:**
  1. A weekly status template (§1), with RAG status, headline, asks, metrics with n and CI, risks, next.
  2. An exec one-pager template: bottom line, three supporting points, the decision needed, an appendix.
  3. A decision-memo template: decision, context, options and consequences, recommendation, what would change our mind.
  4. A postmortem template (blameless): timeline, impact, contributing causes, what went well, actions with owners and dates.
  5. A "summary survival" check: run your status drafts through an LLM summariser and verify that every risk and ask appears; flag any that don't.
- **Acceptance criteria:**
  - [ ] Every template fits one page, with the bottom line and asks first
  - [ ] The summary-survival check runs on your real drafts, and flags hedged or buried risks
  - [ ] One real or practice bad-news message written with the §5 protocol

**Hand this to your coding agent:**
```text
Create comms-kit/ (Python 3.12). templates/: status_update.md, exec_onepager.md, decision_memo.md, postmortem.md.
survive.py: input a status draft (Markdown) and a list of must-carry items (each a short label + regex patterns); call
a summariser through my gateway N times ("summarise for a busy CIO in 3 bullets"); report, per item, how often it
appears in the summaries; flag hedging words near risk items (e.g. "some movement", "evolving", "refining", "as things
progress"); suggest moving any item below 100% survival to the headline. Unit tests with a fixture draft.
```

## Mental game

Communication takes a kind of courage engineers don't always practise: saying the uncomfortable thing first, plainly, to someone more senior. It gets easier with a protocol, and with the evidence that it works. Stakeholders forgive bad news. They rarely forgive surprises. Your credibility is built most in the moments you'd most like to avoid.

## Interview corner

1. **"Tell me about a time you pushed back on a customer."** (behavioural)
   *Outline (STAR):* the situation (e.g. a request to promise outcomes, or to launch a regulated feature early); the evidence you gathered; how you framed it around their goal, privately first; the options you offered; the decision and outcome; what you learned. Show respect, evidence and an alternative, not stubbornness.

2. **"How do you deliver bad news to an executive?"**
   *Outline:* early and in person; bottom line first (what, how much, new date); why, without blame; options with consequences; a recommendation; the specific ask; follow up in writing; never hedge (hedged news disappears in summaries: 1–3/12 in our test).

3. **"How would you explain to a non-technical sponsor that the AI will sometimes be wrong?"**
   *Outline:* error rates per segment in plain numbers; where it's weak; the safety nets (citations, approval, guardrails, monitoring); what it doesn't do; uncertainty ranges; how changes are controlled.

4. **"What's in your weekly status update?"**
   *Outline:* RAG status and a headline; decisions and asks first; progress tied to gates; metrics with baselines, targets, n and CI; top risks with changes and owners; next week. One page, sent at a fixed time.

5. **"A senior stakeholder agrees in meetings but nothing happens afterwards. What do you do?"**
   *Outline:* recognise that "yes" may mean "heard"; confirm commitments specifically in writing; follow up privately about concerns; pre-wire before meetings; involve the sponsor via the agreed escalation path if blocking continues.

6. **"How do you run a steering committee?"**
   *Outline:* a pre-read 48 hours ahead; pre-wiring of decisions; decisions first; risks; brief progress; read the decisions and actions aloud; notes the same day.

## Checklist

- [ ] My updates and briefs put the bottom line and asks first.
- [ ] I write design docs with alternatives, decision memos for real decisions, and blameless postmortems.
- [ ] I deliver bad news early, plainly and specifically, with options and a recommendation.
- [ ] I explain AI limits with rates, segments, safety nets and uncertainty.
- [ ] I say no with options, and I'm firm on safety and legality.
- [ ] My meetings have pre-reads, pre-wiring and decisions recorded.
- [ ] I adapt delivery to hierarchy and culture, never the content.

## Key takeaways

- **Communication is how technical work gets used.** Write and speak for the reader's decision.
- **Bottom line first:** executives (and their AI summarisers) read the top.
- **Hedging deletes bad news:** in our test, hedged delays survived summaries 1–3 times in 12, and plain ones 8–12.
- **Explain AI limits precisely:** rates, segments, safety nets, uncertainty.
- **Bad news early, with options; saying no with trade-offs; firm lines on safety and law.**
- **Run meetings for decisions:** pre-read, pre-wire, record.
- **Adapt style to hierarchy and culture,** and keep the substance the same for everyone.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Rewrite the hedged sentence from §3 using the bad-news protocol before reading the Sahyadri example.

## What's next

Chapter 43 closes Part VI's loop: from field to product. It covers how FDEs turn what they learn at customers into product improvements, reusable patterns and expansion, without leaking customer data, and how that feedback loop defines the role's value to its employer.

## Sources

- [Malte Ubl, "Design Docs at Google" (6 Jul 2020)](https://www.industrialempathy.com/posts/design-docs-at-google/): design docs as the place for trade-offs; the alternatives-considered section. Read this session.
- [Jeff Bezos, 2017 Letter to Shareholders (Amazon)](https://www.aboutamazon.com/news/company-news/2017-letter-to-shareholders): six-page narrative memos read silently at the start of meetings. Read this session.
- [Google SRE book, "Postmortem Culture: Learning from Failure"](https://sre.google/sre-book/postmortem-culture/): the postmortem definition and blamelessness. Read this session.
- [Barbara Minto (barbaraminto.com)](https://www.barbaraminto.com/): the Pyramid Principle, ideas organised under a single point. Read this session (site only).
- Hofstede Insights country comparison: ⚠ unverified link (https://www.hofstede-insights.com/country-comparison-tool; the page didn't render for our reader, so no cultural scores are cited here; §7's points are framed as practitioner tendencies to check, not data).
- **Measurement (this session, Apple M4):** a synthetic Sahyadri status update (6 of 8 good-news items, randomly chosen and ordered, plus one bad-news item, explicit or hedged, placed first, middle or last); Qwen2.5-3B-Instruct (4-bit, temperature 0) summarising "for a busy CIO in exactly 3 short bullet points"; 12 runs per condition; regex checks for delay language and for any mention of the voice workstream.
