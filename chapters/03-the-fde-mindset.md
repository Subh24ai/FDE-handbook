# Chapter 03: The FDE Mindset

> **In one minute:** Technical skill gets you into an FDE role; mindset decides whether you succeed in it. In the field you'll meet incomplete information, conflicting stakeholders, unfamiliar systems and deadlines that don't care about any of them. This chapter breaks the FDE mindset into nine habits: ownership, customer obsession (not obedience), bias to ship with rigour, root-cause thinking, comfort with ambiguity, learning velocity, writing as thinking, low ego with high standards, and judgement about when to hack and when to build properly. For each habit you get the reason it matters, what it looks like in behaviour, how it fails, and how to show it in an interview.

**You will be able to:**
- Name the nine habits of the FDE mindset and explain why each one exists.
- Tell customer *obsession* from customer *obedience* in a real request.
- Use reversible/irreversible decisions to decide when to move fast and when to slow down.
- Run a root-cause analysis on a vague customer request.
- Build a story bank that shows these habits with evidence, for interviews.

**Key terms:**
- **Ownership:** acting as if the outcome is yours, including the parts nobody assigned to you.
- **Customer obsession vs obedience:** serving the customer's underlying goal vs executing their literal request.
- **Two-way door decision:** a reversible decision that should be made quickly, with a lightweight process.
- **One-way door decision:** a decision that is hard or impossible to reverse and deserves care.
- **Disagree and commit:** challenging a decision openly, then backing it fully once it's made.
- **5 Whys:** asking "why" repeatedly to get past symptoms to a root cause.
- **Learning velocity:** how fast you become useful in an unfamiliar domain, system or stack.
- **Writing as thinking:** using written documents to clarify reasoning, not just to report it.

## Mind map

```mermaid
mindmap
  root((FDE mindset))
    Own it
      Ownership
      Outcome over task
      No that's not my job
    Serve the goal
      Obsession not obedience
      Root cause thinking
      5 Whys
    Move
      Bias to ship
      Rigour where it counts
      Two-way vs one-way doors
    Cope
      Comfort with ambiguity
      Learning velocity
    Communicate
      Writing as thinking
      Disagree and commit
    Character
      Low ego
      High standards
      Judgement hack vs build
```

## Why this matters for an FDE

The people quoted in Chapter 01 rarely talk about frameworks or models when they describe great FDEs. They talk about character. First Round Review's panel lists grit ("willingness to eat pain"), being compulsive builders, arriving without a fixed playbook, and curiosity about how businesses work ([First Round Review](https://review.firstround.com/so-you-want-to-hire-a-forward-deployed-engineer/), Feb 2026). Ramp's head of FDE calls "drive and work ethic" "the single best predictor" they've found ([Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers), Aug 2025).

There's a structural reason. A product engineer is surrounded by a system that catches mistakes: product managers define the problem, designers shape it, reviewers check it, and a roadmap protects focus. An FDE operates much of the time *outside* that system, in someone else's building, network and politics. Habits replace the missing structure. If you don't own the outcome, nobody does. And if you don't question the request, nobody will until the pilot fails.

> **Common misconception:** "Mindset is soft stuff; interviews are about technical skill." → FDE interviews test mindset directly, through behavioural questions, customer role-plays and ambiguous case problems (Chapters 49–50). First Round's panel recommends open-ended problem solving over pure coding tests, while still including a coding test.

## Habit 1: Ownership

**Core idea:** you own the customer outcome, not just the tasks you were given.

**Intuition.** A contractor paints the wall they were told to paint. An owner notices the damp patch behind it and asks why it's there. Both painted the wall; only one of them will be trusted with the next house.

**Precision.** Amazon's leadership principles put it bluntly: "Leaders are owners. They think long term and don't sacrifice long-term value for short-term results," and "They never say 'that's not my job'" ([Amazon Leadership Principles](https://atoz.amazon/en-us/discover/leadership-principles)). For an FDE, ownership means three concrete things:
1. **Outcome scope.** You track the business metric (triage time, resolution rate), not just "feature delivered."
2. **Gap scope.** When something falls between teams (the customer's IT, your platform team, a third-party vendor), you make sure someone picks it up, even if that someone is you writing the email that gets it moving.
3. **Time scope.** You think past your own tenure: will this still run, and will anyone understand it, six months after you leave?

**Worked example.** Your retrieval pipeline works, but answers are poor for one product line. You dig in and find that the customer's SharePoint has two versions of those policy wordings and the old one isn't marked as superseded. "Not my job" says that's a content problem. Ownership says: tell the content owner, propose a metadata fix, add a filter in the meantime, and add a test so it can't silently happen again.

**How it fails.** Ownership turns into heroics: you do everything yourself, nobody else learns, and the engagement collapses when you leave. That's the "hero FDE" anti-pattern from Chapter 02. Ownership means *making sure* things happen, not *doing* all of them yourself.

**So what.** In every status update, report the outcome metric first, then your tasks. That one habit changes how a customer sees you.

## Habit 2: Customer obsession, not customer obedience

**Core idea:** serve what the customer is trying to achieve, which is often different from what they asked for.

**Intuition.** A patient says "I need antibiotics." A good doctor asks about the symptoms first. Prescribing on request is obedience; diagnosing is obsession.

**Precision.** Amazon frames customer obsession as working backwards: "Leaders start with the customer and work backwards. They work vigorously to earn and keep customer trust." Working backwards starts from the outcome the customer wants, not the feature they named. Paul Graham's advice to B2B founders shows the same instinct in its most extreme form: "pick a single user and act as if they were consultants building something just for that one user" ([Paul Graham, "Do Things That Don't Scale"](https://paulgraham.com/ds.html), Jul 2013). That's deep service, but in service of learning what to build, not of doing whatever is asked.

The difference shows up in how you respond to a request:

| Customer says | Obedient response | Obsessive response |
|---|---|---|
| "Build us a chatbot." | "Sure. Which colour scheme?" | "Who would use it, for what task, and how do they do that task today?" |
| "Add a summarise button." | Adds the button | "What decision do people make after reading the summary? Could we show that directly?" |
| "We need 99% accuracy." | Promises 99% | "What happens when it's wrong? Which errors are costly, and which are cheap?" |
| "Make it faster." | Optimises latency everywhere | "Which step feels slow, for whom, and what's the threshold where they stop waiting?" |

**How it fails.** Obsession curdles into arrogance: "I know what you *really* need." The fix is to come back with evidence, not opinions. Show the customer their own process, their own data and their own users' words, then propose.

**So what.** Before you accept any request, restate it as: *"So the goal is [outcome] for [user], measured by [metric], right?"* If the customer can't confirm it, you've found your next discovery question.

> **Pause and think (1):** A call-centre manager asks you to "make the bot's answers shorter." Write two "why" questions you'd ask before changing anything.

## Habit 3: Bias to ship, with rigour where it counts

**Core idea:** move fast on decisions that are cheap to reverse, and slow down deliberately on the ones that aren't.

**Intuition.** You don't deliberate for an hour over which café to try; you do deliberate over which flat to buy. Most engineering decisions are cafés. A few are flats. The skill is telling them apart.

**Precision.** Amazon's "Bias for Action" principle says: "Speed matters in business. Many decisions and actions are reversible and do not need extensive study. We value calculated risk taking." In his 2016 shareholder letter, Jeff Bezos writes that "many decisions are reversible, two-way doors. Those decisions can use a light-weight process," and that "most decisions should probably be made with somewhere around 70% of the information you wish you had. If you wait for 90%, in most cases, you're probably being slow" ([Amazon 2016 letter](https://www.aboutamazon.com/news/company-news/2016-letter-to-shareholders)).

Here's how that maps onto FDE work:

| Usually a two-way door: move fast | Usually a one-way door: slow down |
|---|---|
| Prompt wording, chunk sizes, UI copy | Where customer data is stored, and in which region |
| Which retrieval approach to try first | Anything that sends data to a new third party |
| Internal tooling and scripts | Actions an agent can take on real systems (payments, emails to customers) |
| A feature behind a flag for 5 users | Commitments made to the customer's executives |
| The order of experiments | Database schemas other teams will build on |
| Choice of logging library | Removing a human approval step |

**Worked example.** In a POC you can switch embedding models in an afternoon: that's a two-way door, so try two and measure. But letting the claims agent mark a claim "approved" in the core system is a one-way door, because a wrongly approved claim may pay out real money. That gets a design review, an explicit human-approval step, and an audit trail (Chapter 25).

**How it fails.** You treat everything as reversible and ship a data-residency violation. Or you treat everything as irreversible and spend three weeks choosing a vector database for a POC.

**So what.** Before a decision, say out loud which kind of door it is. That one sentence, in a meeting or a design doc, shows judgement more than any framework name.

> **Common misconception:** "Moving fast means cutting quality." → Moving fast means *not spending rigour where it buys nothing*. Amazon pairs Bias for Action with "Insist on the Highest Standards," which asks that "defects do not get sent down the line." The two principles work together: speed on two-way doors frees up time for rigour on one-way doors.

## Habit 4: Root-cause thinking

**Core idea:** keep asking why until you reach the cause, because fixing symptoms produces endless work.

**Intuition.** If the floor keeps getting wet, mopping is a symptom fix; finding the leaking pipe is a root-cause fix.

**Precision.** The Lean Enterprise Institute defines the 5 Whys as "the practice of asking *why* repeatedly whenever a problem is encountered in order to get beyond the obvious symptoms to discover the root cause." Its classic example, from Taiichi Ohno, traces a stopped machine through five whys to "no strainer attached and metal scraps got in." It adds: "The specific number five is not the point. Rather it is to keep asking until the root cause is reached and eliminated" ([Lean Enterprise Institute](https://www.lean.org/lexicon-terms/5-whys/)).

**Worked example: a vague request taken to its root.**

```mermaid
flowchart TD
  A["Request: build a chatbot for claims staff"] --> B["Why? Staff take too long to answer agent queries"]
  B --> C["Why? They search 200-page policy wordings manually"]
  C --> D["Why is that slow? Clauses differ by product version and rider"]
  D --> E["Why is that hard? Nobody knows which version applies to which policy"]
  E --> F["Root cause: no mapping from policy number to wording version"]
  F --> G["Implication: retrieval must be filtered by policy version, or answers will be confidently wrong"]
```

The chatbot request was real, but the root cause changes the design. A naive RAG system over all the wordings would retrieve plausible clauses from the *wrong* version, and that's worse than no system. You only find this by asking why.

**How it fails.** You interrogate people who don't have the answers, or you stop at the first comfortable answer ("they need training"). Check each "why" against data or observation, not opinion.

**So what.** Every problem statement in your scope document should be at least three whys deep. Chapter 38 turns this into a full discovery method.

## Habit 5: Comfort with ambiguity

**Core idea:** act usefully before the picture is complete, while making the remaining uncertainty explicit.

**Intuition.** A ship's navigator without GPS still steers: estimate the position, mark the uncertainty, adjust as landmarks appear. Waiting for certainty means drifting.

**Precision.** Ambiguity in FDE work comes in three forms. Each has its own response:

| Type | Example | Response |
|---|---|---|
| **Problem ambiguity:** we don't know what to solve | "Do something with AI in claims" | Discovery: interviews, shadowing, a ranked hypothesis list |
| **Solution ambiguity:** we know the problem, not the approach | "Can we extract data from handwritten forms?" | A timeboxed spike with a measurable question |
| **Context ambiguity:** we don't know the constraints | "We'll find out what security requires" | Ask early, write down assumptions, get them confirmed |

A practical tool is the **assumptions log**: a list of things you're treating as true, each with an owner and a date by which it will be confirmed. It turns vague worry into tasks.

**Worked example.** In week one at Sahyadri you don't know whether claims data can leave the core system. Instead of waiting, you write: "Assumption A3: a daily extract of claims metadata can be placed in the Azure tenant. Owner: Farah (compliance). Confirm by: Friday, week 1. If false: POC uses manually anonymised samples." Work continues, and the risk is visible.

**How it fails.** Hidden assumptions. You build on an assumption nobody confirmed, and it breaks in week 6. The defect isn't the ambiguity; it's failing to name it.

**So what.** Keep an assumptions log from day one of every engagement. In interviews, when given an ambiguous case, *say your assumptions out loud*. Interviewers are testing exactly that.

## Habit 6: Learning velocity

**Core idea:** your value grows with how quickly you become useful in an unfamiliar domain, not with how much you already know.

**Intuition.** A new FDE engagement is like moving to a new city. You don't need to know every street to get around, just the main roads, the landmarks and who to ask.

**Precision.** Paul Graham's essay "How to Do Great Work" describes curiosity as "both the engine and the rudder of great work." His recipe includes learning "enough to get to one of the frontiers of knowledge," and he notes that knowledge looks smooth from a distance but its edges "turn out to be full of gaps" once you get close ([Paul Graham](https://paulgraham.com/greatwork.html), Jul 2023). For an FDE, the frontier is the customer's domain, and the gaps are where the value is.

A one-week domain ramp-up you can reuse:

| Day | Goal | Method |
|---|---|---|
| 1 | Vocabulary | Build a glossary of 30 domain terms from the customer's documents; ask someone to correct it |
| 2 | Money flow | How does this business make and lose money? Read public annual reports or regulatory filings |
| 3 | Process | Shadow one user end to end; draw the process as-is |
| 4 | Rules | Read the regulations and internal policies that constrain the process |
| 5 | Pain | List the top 10 frictions you saw; validate them with two users |

**Worked example.** You've never worked in insurance. By Friday of week one you know what a *rider*, *sum insured*, *TPA* (third-party administrator), *cashless claim* and *reimbursement claim* are. You know that claim turnaround is something the regulator cares about, and you've watched an adjuster process three claims. That's enough to ask good questions, which is what week one is for.

**How it fails.** Learning becomes procrastination: weeks of reading before contributing. The ramp-up is timeboxed, and every day produces an artifact.

**So what.** Treat each engagement's glossary and process map as deliverables. They speed you up, they impress the customer ("you understand our business"), and they become reusable assets for the next FDE.

## Habit 7: Writing as thinking

**Core idea:** writing exposes gaps in reasoning that talking hides, and in the field your documents carry your influence when you aren't in the room.

**Intuition.** You can talk confidently about a plan for ten minutes without noticing it has a hole. Write it down, and the hole shows up in the second paragraph.

**Precision.** Bezos's 2017 shareholder letter describes Amazon's practice: "We don't do PowerPoint (or any other slide-oriented) presentations at Amazon. Instead, we write narratively structured six-page memos. We silently read one at the beginning of each meeting in a kind of 'study hall.'" The same letter warns about underestimating the effort. People "mistakenly believe a high-standards, six-page memo can be written in one or two days or even a few hours, when really it might take a week or more!" ([Amazon 2017 letter](https://www.aboutamazon.com/news/company-news/2017-letter-to-shareholders)).

The FDE's core documents, each covered later in the book:

| Document | When | What it forces you to think through |
|---|---|---|
| Discovery summary | End of discovery | What is the real problem, and how do we know? |
| Scope doc | Scoping | What does "done" and "worth it" mean? |
| Design doc | Before building | What are the options, and why this one? |
| Weekly status update | Every week | What changed, and what decisions are needed? |
| Decision record | At each significant decision | What did we decide, why, and what did we reject? |
| Postmortem | After incidents | What failed, why, and how do we prevent a repeat? |
| Field-feedback note | Whenever a product gap appears | What does the product team need to know, with evidence? |

**How it fails.** Long documents nobody reads. Field writing should put the **bottom line first**: the conclusion and the decision needed, then the reasoning. Chapter 42 covers the format.

**So what.** Write a short decision record for every one-way-door decision. Six months later, when someone asks "why did we do it this way?", the record answers for you, and it protects the customer after you've left.

## Habit 8: Low ego, high standards

**Core idea:** be relaxed about who gets credit and who was right; be uncompromising about the quality of what reaches the customer.

**Intuition.** A good surgeon doesn't care whose idea the procedure was, but cares enormously whether the stitches hold.

**Precision.** Two Amazon principles together capture this. "Have Backbone; Disagree and Commit": leaders "are obligated to respectfully challenge decisions when they disagree, even when doing so is uncomfortable or exhausting... Once a decision is determined, they commit wholly." And "Insist on the Highest Standards": standards that "many people may think... are unreasonably high." Bezos's 2016 letter offers a phrase to use: "Look, I know we disagree on this but will you gamble with me on it? Disagree and commit?"

Low ego in FDE work looks like:
- Doing unglamorous work (data cleaning, access tickets, writing runbooks) without resentment. As the Dive Deep principle puts it, "No task is beneath them."
- Letting the customer's engineers take credit for joint work. Their credibility drives adoption.
- Saying "I don't know; I'll find out by Thursday" in front of executives.

High standards look like:
- Not demoing on cherry-picked examples.
- Reporting eval results honestly, including the failures.
- Refusing to ship a known security gap because "it's only a pilot."

Bezos's 2017 letter also argues that "high standards are teachable" and "domain specific": you have to learn what good looks like separately in each area. That's why this book gives a quality bar for each area (evals, security, documentation) rather than one general idea of "quality."

**How it fails.** Low ego without high standards makes you a pushover. High standards without low ego makes you the person nobody wants to work with. The combination is rare, and that's why it's valued.

**So what.** When you disagree with a customer or colleague, say so once, clearly, with evidence. Then commit fully and write the decision down. Don't sulk, and don't relitigate.

## Habit 9: Judgement: when to hack and when to build properly

**Core idea:** the right level of engineering quality depends on what the code is for, how long it will live, and what happens if it breaks.

**Intuition.** A sketch on a napkin and an architect's drawing are both correct, for different purposes. Using one where the other is needed is the mistake.

**Precision.** A simple rule of thumb across the engagement stages:

| Stage | Purpose of the code | Right quality bar |
|---|---|---|
| Discovery spike | Answer one question quickly | Throwaway; notebooks fine; no customer data outside the agreed environment |
| POC | Prove feasibility on real data | Clean enough to extend; evals from day one; secrets handled properly |
| Pilot | Deliver value to real users | Tested, observable, secure, documented |
| Production | Run without you | Hardened, monitored, with runbooks, owned by someone who isn't you |

Paul Graham's "Do Things That Don't Scale" is the classic argument for the left-hand end of this range: "The most common unscalable thing founders have to do at the start is to recruit users manually." Early efforts are fragile, and manual, unscalable work is often the fastest way to learn. The FDE version: sometimes the right first step is a person running a script every morning, not an automated pipeline, as long as everyone knows it's temporary and the path to automation is written down.

Two non-negotiables apply at *every* stage, because they are one-way doors: **data security** and **honest measurement**. Hack the UI, never the access controls; hack the pipeline, never the eval numbers.

**How it fails.** POC code quietly becomes production code. The cure is to label temporary work clearly and to treat the gate from pilot to production (Chapter 40) as an explicit rebuild-or-harden decision.

**So what.** When you write a quick hack, write a one-line comment and a ticket: "TEMPORARY: replace with X before pilot." Being honest with yourself about what's temporary is the difference between pragmatic and sloppy.

> **Pause and think (2):** Which of the nine habits is your weakest today? Write down one recent moment where it showed, and what you'd do differently.

## From habit to evidence

Interviewers can't see your mindset, only your stories. This table connects each habit to behaviour interviewers look for and a story you should have ready (Chapter 50 builds the full story bank):

| Habit | Behaviour interviewers look for | Story to prepare |
|---|---|---|
| Ownership | Took responsibility beyond the assigned scope | A time you fixed something that "wasn't your job" |
| Obsession, not obedience | Reframed a request around the real goal | A time you built something different from what was asked, and it worked better |
| Bias to ship with rigour | Shipped fast *and* protected something critical | A time you moved fast but refused one shortcut |
| Root-cause thinking | Got past symptoms | A bug or problem where the first explanation was wrong |
| Comfort with ambiguity | Made progress without full information | A project that started with an unclear goal |
| Learning velocity | Became useful quickly in a new area | A new domain or stack you learned under time pressure |
| Writing as thinking | A document that changed a decision | A design doc or memo that shifted a plan |
| Low ego, high standards | Disagreed well, committed, and held quality | A time you disagreed with a decision and then committed |
| Judgement: hack vs build | Matched the quality bar to the purpose | A time you chose a quick hack deliberately, or refused to |

## Decisions and trade-offs

| Tension | Lean one way when | Lean the other way when | Cost of a wrong call |
|---|---|---|---|
| **Do what's asked vs question it** | The request is cheap, reversible, and the goal is clear: just do it | The request is expensive, or the goal is unclear: ask why first | Too much questioning feels obstructive; too little builds the wrong thing |
| **Speed vs rigour** | It's a two-way door | It's a one-way door (data, money, safety, commitments) | Fast on a one-way door is the expensive mistake |
| **Do it yourself vs enable others** | It's urgent and you're uniquely placed | The customer must run it after you leave | Doing everything yourself means the engagement collapses at handover |
| **Push back vs commit** | You have evidence and the stakes are high | You've been heard and the decision is made | Never pushing back leaves you complicit; never committing makes you a blocker |
| **Learn more vs act now** | A wrong action would be a one-way door | You have about 70% of the information on a two-way door | Over-learning is slow; under-learning repeats avoidable mistakes |

## Sahyadri Mutual: the CIO and the claims head

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

The second day of discovery. You've had back-to-back meetings with two people who seem to want different things.

**Meera Kulkarni (CIO)** wants "a GenAI chatbot for agents and customers." The board has asked every insurer's leadership about their AI strategy, and she needs a visible answer. She talks about the chatbot as a strategic signal.

**Rajesh Iyer (Head of Claims)** doesn't mention AI once in the first twenty minutes. His problem is a claims backlog. Health-claim turnaround is drifting up, adjusters are working weekends, and the regulator watches claim timelines. When you ask what would help, he says: "If my adjusters didn't have to dig through documents and policy wordings for every claim, they'd clear twice as many."

**The obedient reading:** two stakeholders, two requests; build both, or pick whoever is more senior. That means a chatbot.

**The FDE reading:** they aren't actually in conflict; they're describing the same thing at different levels.
- Meera's real goal is a *credible, visible AI success* she can present to the board. A chatbot is her guess at the form it should take.
- Rajesh's real goal is *faster claims at the same or better accuracy*, a metric the business, and the regulator, care about.
- A measurable cut in claim triage time, delivered with AI, is a stronger board story than a chatbot with no numbers behind it.

You use the habits explicitly:
- **Root cause (Habit 4):** with Rajesh's team, five whys take you from "backlog" to two causes: adjusters manually reading documents to extract fields, and manually finding the applicable clause in the right version of the policy wording.
- **Obsession, not obedience (Habit 2):** you don't drop the chatbot. You reframe it. The first "chatbot" is an internal assistant that answers policy questions for agents and adjusters, which directly attacks Rajesh's second cause.
- **Two-way vs one-way doors (Habit 3):** a customer-facing bot is a one-way door in a regulated business, because a wrong answer to a policyholder has real consequences. That justifies placing it in Phase 2, after the evidence exists.
- **Writing as thinking (Habit 7):** that evening you write a one-page memo to Meera. The bottom line comes first: "Start with an internal assistant and claims triage; measurable results in about 9 weeks; customer-facing voice in Phase 2." It also covers the reasoning, and the risks of starting customer-facing.
- **Low ego (Habit 8):** in the memo you frame the plan as building on Meera's vision ("the chatbot, delivered first where it's safest and most measurable"), and you credit Rajesh's team for the diagnosis.

Meera reads it before the next morning's meeting and says: "So the chatbot ships first to our own people, with numbers I can show the board." That's the plan you laid out in Chapter 02.

## Build spec: Personal operating system

- **Goal:** turn the nine habits into daily practice and evidence.
- **Stack:** Markdown files in a Git repo, plus an optional small Python CLI.
- **Inputs:** your own work over two weeks (your current job counts as the field).
- **Steps:**
  1. **Operating principles (day 1):** write one page with your personal version of the nine habits. One sentence each, in your own words, plus one behaviour you'll practise.
  2. **Assumptions log:** for your current project, list 5 assumptions, each with an owner and a confirm-by date. Review them on day 7 and day 14.
  3. **Decision journal:** for every non-trivial decision over two weeks, record the date, the decision, the options considered, whether it's a one-way or two-way door, and the expected outcome. On day 14, review: which doors did you misclassify?
  4. **5 Whys, twice:** apply the 5 Whys to two real problems or requests at work. Write up each chain and say what changed in your solution.
  5. **One memo:** write a one-page, bottom-line-first memo proposing a change at work, and get one person to read it and react.
  6. **Story bank v0:** draft one STAR story (Situation, Task, Action, Result) for each row of the "from habit to evidence" table. Leave a gap where you don't have a story yet; that gap is a development goal.
- **Acceptance criteria:**
  - [ ] Operating principles page committed
  - [ ] Decision journal with at least 10 entries, each tagged as a one-way or two-way door, plus a day-14 review
  - [ ] Two written 5-Whys chains, each with a "what changed" line
  - [ ] One memo, with a note on the reader's reaction
  - [ ] Story bank with at least 6 of the 9 stories drafted
- **Stretch:** build a CLI that prompts you for the decision-journal fields each evening and produces a weekly review summary.

**Hand this to your coding agent:**
```text
Build a tiny Python CLI `fdelog` that stores entries as dated Markdown files in ./journal/.
Commands: `fdelog decision` (prompts: decision, options considered, door: one-way|two-way, expected outcome,
review date), `fdelog assumption` (prompts: assumption, owner, confirm_by, fallback), `fdelog review --week`
(lists decisions due for review and unconfirmed assumptions past their date, and counts one-way vs two-way
decisions). Use only the standard library plus `rich` for display. Include tests for the date logic.
```

## Mental game

You'll often be the least knowledgeable person in the room about the customer's business, and the most accountable person for the outcome. That gap feels uncomfortable, and it's meant to. The habits in this chapter are how you work inside it: own the outcome, ask why, move fast on cheap decisions, write down what you don't know, learn deliberately, and keep your standards when nobody is checking. Confidence in this role doesn't come from knowing everything; it comes from trusting your process for finding out.

## Interview corner

1. **"Tell me about a time you took ownership of something outside your responsibilities."**
   *Testing:* ownership without heroics.
   *Outline:* a specific gap between teams; what you did to make sure it was resolved (not just what you did yourself); the outcome; how you prevented it from happening again.

2. **"A customer asks for a feature you think is a bad idea. What do you do?"**
   *Testing:* obsession vs obedience, and disagreeing well.
   *Outline:* ask about the underlying goal; bring evidence (their data, a quick prototype, user observation); propose an alternative tied to their metric; if they still want it and it's a two-way door, build it and measure; record the decision.

3. **"How do you decide how much rigour a piece of work needs?"**
   *Testing:* judgement.
   *Outline:* reversibility (one-way vs two-way doors), the purpose and stage of the code, the cost of failure. Data security and honest measurement are always non-negotiable. Give an example of each kind of decision.

4. **"Describe a time you had to deliver with very unclear requirements."**
   *Testing:* comfort with ambiguity.
   *Outline:* name the type of ambiguity; how you made assumptions explicit (an assumptions log); a timeboxed spike or discovery; how the plan changed when assumptions were confirmed or broken.

5. **"How do you learn a new domain quickly?"**
   *Testing:* learning velocity.
   *Outline:* a structured ramp-up (vocabulary, money flow, process, rules, pain), learning by shadowing users, building artifacts as you go, and a real example with a timeline.

6. **"Tell me about a time you disagreed with your manager or a customer."**
   *Testing:* backbone, plus the ability to commit.
   *Outline:* the disagreement and your evidence; how you raised it; the decision; how you committed (or how the decision changed); what you learned. Never "I was right and they were wrong."

7. **"What's a document you wrote that changed a decision?"**
   *Testing:* writing as thinking.
   *Outline:* the context, the bottom-line-first structure, what the document made clear that conversations hadn't, and the decision that followed.

## Checklist

- [ ] I can name the nine habits and give the reason for each.
- [ ] I can tell obsession from obedience in a real request, and respond with a goal-restating question.
- [ ] I classify decisions as one-way or two-way doors before making them.
- [ ] I've run the 5 Whys on a real problem and changed my solution because of it.
- [ ] I keep an assumptions log on my current project.
- [ ] I've written a bottom-line-first memo that someone acted on.
- [ ] I have story-bank drafts for at least 6 of the 9 habits.

## Key takeaways

- In the field, **habits replace the structure** (product managers, reviewers, roadmaps) that product engineers rely on.
- **Own the outcome**, including the gaps between teams, but make sure things happen rather than doing everything yourself.
- **Obsession, not obedience:** restate every request as an outcome for a user, measured by a metric.
- **Move fast on two-way doors and slow down on one-way doors.** Data, money, safety and commitments are one-way doors.
- **Ask why until you reach the root cause.** It often changes the design, not just the priority.
- **Name your assumptions**, **learn in timeboxes**, and **write to think**.
- **Low ego, high standards:** disagree once with evidence, then commit, and never hack security or measurement.

## Answers to "Pause and think"

**(1) "Make the answers shorter."** Two good whys: "Why: what happens today when an answer is long? Do agents skip it, misread it, or run out of time on the call?" and "Why does that matter: is the goal faster calls, fewer errors, or something agents can read aloud to customers?" Each answer leads to a different design: a summary-first format, highlighting the clause, or a read-aloud script.

**(2) Your weakest habit.** There's no single right answer. The point is the *specific moment* and the *specific behaviour change*. If you wrote something generic ("I should communicate more"), rewrite it as one observable action for next week ("I'll write a bottom-line-first status note every Friday").

## What's next

Chapter 04 turns these habits on yourself: an honest audit of your skills against what FDE roles require, and a 26-week plan to close the gaps.

## Sources

- [Amazon Leadership Principles](https://atoz.amazon/en-us/discover/leadership-principles): exact wording of Customer Obsession, Ownership, Bias for Action, Have Backbone; Disagree and Commit, Dive Deep, Insist on the Highest Standards, and Learn and Be Curious. Read this session (the amazon.jobs URL redirects here).
- [Jeff Bezos, 2016 Letter to Shareholders (published Apr 2017)](https://www.aboutamazon.com/news/company-news/2016-letter-to-shareholders): two-way-door decisions, deciding with about 70% of the information, "disagree and commit." Read this session.
- [Jeff Bezos, 2017 Letter to Shareholders (published Apr 2018)](https://www.aboutamazon.com/news/company-news/2017-letter-to-shareholders): six-page narrative memos, and high standards as teachable and domain-specific. Read this session.
- [Paul Graham, "Do Things That Don't Scale", Jul 2013](https://paulgraham.com/ds.html): recruiting users manually, delighting users, consulting for a single user, the fragility of early efforts. Read this session.
- [Paul Graham, "How to Do Great Work", Jul 2023](https://paulgraham.com/greatwork.html): curiosity as "the engine and the rudder," reaching the frontier of a field, knowledge's edges being full of gaps. Read this session (the first part of the essay verbatim).
- [Lean Enterprise Institute, "5 Whys"](https://www.lean.org/lexicon-terms/5-whys/): definition of the 5 Whys, Taiichi Ohno's machine example, "the specific number five is not the point." Read this session.
- [First Round Review, "So You Want to Hire a Forward Deployed Engineer", Feb 2026](https://review.firstround.com/so-you-want-to-hire-a-forward-deployed-engineer/): FDE hiring traits (grit, no playbook, compulsive builders, business curiosity) and the interview approach. Read this session (for Ch 01).
- [Gergely Orosz, "What are Forward Deployed Engineers...", *The Pragmatic Engineer*, Aug 2025](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers): Ramp's "drive and work ethic" as the best predictor. Read this session (for Ch 01).
