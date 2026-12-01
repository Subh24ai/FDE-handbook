# Chapter 43: Field to Product: Closing the Loop

> **In one minute:** An FDE who only delivers for one customer is an expensive consultant. An FDE who also turns what they learn into product leverage is why companies hire FDEs at all. Chapter 01 called this "Hat 3, product scout," and quoted OpenAI's postings asking FDEs to "share field feedback that helps Research and Product." This chapter covers how to do it well: capturing field notes, finding patterns across customers, writing feature requests with evidence, deciding when to generalise and when to keep a one-off, building reusable components and accelerators, working with core product and engineering teams, documenting patterns, and keeping customer data out of it. The experiment shows why cross-customer synthesis is a deliberate job. Across 26 constructed field notes from six anonymised customers, **no single customer's list had more than two notes on any theme**, so nobody looking at one account would see a pattern. Yet four themes recurred across three to five customers. **Embedding clustering** found **three of the four** at its best threshold, and was fragile: a small change in threshold merged or split everything. **Tagging against a fixed taxonomy** with a small local model found **all four**, getting 22 of 26 notes right, but mis-tagged four one-off requests into real categories. Machines can suggest the patterns. People still decide which ones are real.

**You will be able to:**
- Capture field notes in a consistent form that makes cross-customer patterns visible.
- Find recurring patterns with taxonomies, tagging and clustering, and know their failure modes.
- Write a feature request with evidence that a product team can prioritise.
- Decide when to generalise (rule of three, cost of carry) and when to keep code customer-specific.
- Build reusable components, work well with core product and engineering, and document patterns without leaking customer data.

**Key terms:**
- **Field note:** a short structured record of a problem, workaround or request observed at a customer.
- **Pattern:** a problem and solution that recurs across customers. The candidate for product investment.
- **Taxonomy:** a fixed list of categories for tagging field notes, maintained by people.
- **Feature request with evidence:** a request stating the problem, who has it (how many customers), the cost of today's workaround, and how success would be measured.
- **Accelerator:** a reusable asset (library, template, reference architecture) that shortens future deployments.
- **Rule of three:** "Three strikes and you refactor": abstract when similar code appears a third time.
- **YAGNI:** "You Aren't Gonna Need It": don't build presumed future capabilities now.
- **Fork:** a customer-specific copy of product code. Expensive to maintain, and usually a sign the product needs an extension point.
- **Extension point:** a designed place where customer-specific behaviour plugs into the product (configuration, plugins, hooks).

## Mind map

```mermaid
mindmap
  root((Field to product))
    Sense
      Field notes
      Workarounds and their cost
      Requests and failures
    Synthesise
      Taxonomy
      Tagging
      Clustering
      Cross customer review
    Decide
      Rule of three
      YAGNI
      Cost of carry
      One off vs pattern
    Build
      Accelerators
      Extension points
      Upstream not forks
    Communicate
      Feature request with evidence
      Pattern write ups
      Product partnership
    Protect
      Patterns not data
      Customer permission
```

## Why this matters for an FDE

Every deployment teaches you something the product team can't see from headquarters: which integrations repeat, which failure modes recur, which features customers build workarounds for. Chapter 01 cited examples. OpenAI FDEs' evaluation work for a call-centre customer fed back into its Realtime API. At Ramp, a per-diem abstraction built for one defence contractor became a feature other customers used. Marty Cagan frames the platform side of this: "Platform product is about understanding how to synthesize what is being learned across many FDEs" ([SVPG, "Forward Deployed Engineers," Sep 2025](https://www.svpg.com/forward-deployed-engineers/)).

The loop is also how the FDE role scales. Chapter 01's worked example: after ten deployments, half of the last mile becomes product, and each new deployment gets faster. Without the loop, every engagement starts from scratch, margins shrink, and the FDE becomes a permanent bespoke cost.

> **Common misconception:** "If something matters, the product team will notice it." → They see aggregated tickets and sales notes, not the workaround you wrote at 11 pm. In our constructed set, no customer had more than two notes on any theme, so the pattern exists only when someone looks *across* accounts. That someone is usually an FDE, or nobody.

## 1. Capturing field notes

**Core idea:** a pattern can only be found if the raw observations are captured consistently, close to when they happen.

**A field-note template** (one note per observation, a few lines each):

| Field | Example (customer A = Sahyadri) |
|---|---|
| Date, customer (anonymised ID), segment | 2027-02-03, A, insurer (mid-size) |
| Problem, in the user's words | "Adjusters must only see policy docs their SharePoint groups allow." |
| What we did (workaround) | Hand-built ACL sync into chunk metadata; pre-filtering in retrieval |
| Cost of the workaround | ~6 engineer-days; one incident (group overage, Chapter 09) |
| Frequency and impact | Every query; a leak risk if wrong |
| Product area | Retrieval / connectors |
| Evidence links | Design doc, incident note, eval results (internal) |

**Habits:** write notes weekly (Chapter 01's sample week has a Thursday slot for a field-feedback note); record *workaround costs* in engineer-days and incidents, because that's what a product team can weigh; and use the customer's anonymised ID, never their data (§6).

## 2. Finding patterns across customers

**Core idea:** patterns appear only when notes from many customers are put side by side and grouped. Tools help, and people decide.

**The experiment.** We wrote 26 field notes from six anonymised customers (A–F, across insurance, banking, a TPA, logistics, retail and energy), **constructed for this chapter**. Eighteen notes belonged to five themes: permission-aware retrieval (5 customers), Indian-language quality (4), scanned-document extraction (4), per-team cost attribution (3), and citation verification (2). Eight were genuine one-offs ("print answers on thermal receipt printers"; "the bot's avatar should match the TPA's mascot"). The four themes that recurred across three or more customers are the **true patterns**.

**What a single account sees:** at most **two** notes on any theme. No customer, and no account team, sees a pattern on its own.

| Method | True patterns found (of 4) | Notes | Main failure |
|---|---|---|---|
| Per-customer lists | 0 | n/a | Patterns invisible by construction |
| Embedding clustering (multilingual-e5, average linkage), best threshold (0.18) | **3** | ARI 0.54 vs the true grouping | A **junk cluster** of one-offs spanning 3 customers. At 0.16 only 1 pattern was found; at 0.20, 10 notes merged into one 50%-pure cluster; at 0.25+, everything merged |
| **Fixed taxonomy + LLM tagging** (Qwen2.5-3B, one category per note) | **4** | 22/26 correct | All 4 errors pushed **one-offs into real categories** (a mainframe batch adapter tagged "OCR"; disclaimer fonts tagged "permissions"), slightly inflating pattern counts |

**What this teaches:**
- **Clustering is good for exploring, and fragile for counting.** The useful threshold band was narrow, and nothing outside the labelled data tells you where it is.
- **A people-maintained taxonomy plus automated tagging** is more reliable for recurring reporting, because the categories mean something stable to the product team.
- **Both methods over-group one-offs.** A human review of each pattern's members ("are these really the same problem?") is required before anything goes to the roadmap.
- **Count customers, not notes.** A theme with 10 notes from one customer is a big account's priority, not a pattern.

**In practice:** a monthly cross-customer review where FDEs bring tagged notes, a product manager and an engineering lead attend, and the taxonomy is updated (new themes added, old ones split). Clustering runs as a prompt for "what are we missing?", not as the answer.

## 3. Writing a feature request with evidence

**Core idea:** product teams prioritise among many requests. Give them the evidence they need to rank yours: who has the problem, how much it costs today, and how success would be measured.

**The template:**
1. **Problem** in one sentence, from the user's perspective.
2. **Evidence:** the number of customers (anonymised), notes, workaround costs (engineer-days, incidents), and segments affected.
3. **Impact if solved:** faster deployments, fewer incidents, unblocked deals, quality gains, with numbers where possible.
4. **What exists today:** the workarounds you built, and why they don't scale.
5. **Proposed capability** (not an implementation): what the product should do, plus the extension points needed.
6. **Success measure:** how the product team will know it worked (deployment time, incident rate, adoption).
7. **What's not needed:** the scope limits, to avoid over-building (YAGNI).
8. **Customer permission:** confirmation that no customer data is included, and that patterns may be shared.

**Why evidence wins:** "Customers want X" competes with every other opinion. "Five of six customers needed permission-aware retrieval; we spent about 24 engineer-days on workarounds; two incidents came from stale permissions; post-filtering left small tenants with empty results (Chapter 35)" gives the product team something to rank.

## 4. Generalise or keep it one-off?

**Core idea:** generalising too early builds the wrong abstraction; generalising too late multiplies maintenance. Use evidence and simple rules.

**Two principles from software engineering:**
- **YAGNI:** "some capability we presume our software needs in the future should not be built now," because of the costs Fowler lists, including "the cost of delayed value" and the added complexity that "makes it harder to modify and debug that software" ([Fowler, "Yagni," 2015](https://martinfowler.com/bliki/Yagni.html)).
- **The rule of three:** "two instances of similar code do not require refactoring, but when similar code is used three times" it should be extracted, because "Attempting premature refactoring risks selecting a wrong abstraction" ([Wikipedia, Rule of three](https://en.wikipedia.org/wiki/Rule_of_three_(computer_programming)), attributed to Don Roberts and popularised in Fowler's *Refactoring*).

```mermaid
flowchart TD
    A["Customer-specific need"] --> B{"Seen at 3+ customers<br/>(tagged, human-reviewed)?"}
    B -- no --> C["Keep it customer-specific:<br/>configuration or extension, not a fork;<br/>log a field note"]
    B -- yes --> D{"Same underlying problem,<br/>or just similar words?"}
    D -- "similar words" --> C
    D -- "same problem" --> E{"Can the product own it<br/>(roadmap, support, security)?"}
    E -- no --> F["Shared accelerator<br/>(library/template owned by the FDE team)"]
    E -- yes --> G["Feature request with evidence;<br/>pair with product engineering"]
```

**Signals that something should stay one-off:** it's tied to one customer's legacy system (the fixed-width mainframe export); it's branding or presentation (the mascot avatar); or it's a policy choice that varies by customer (it belongs in configuration).

**Signals for product:** a recurring problem with security or correctness stakes (permissions, data deletion, guardrails); recurring workaround costs; and deals blocked or slowed without it.

## 5. Accelerators, extension points and working with core teams

**Accelerators** are the middle ground between one-offs and product features: reusable assets the FDE team owns. This book's build specs are a set of them: `llmkit` (Chapter 05), `evalkit` (Chapter 27), `guardkit` (Chapter 29), `redteam` (Chapter 30), `costkit` (Chapter 31), the gateway (Chapter 32), `privacy` lineage (Chapter 33), the design and scope templates (Chapters 34 and 39), `pilotkit` (Chapter 40), and the access kit (Chapter 41). Treat them as products: versioned, tested, documented, with an owner and a changelog.

**Extension points, not forks.** When a customer needs behaviour the product doesn't have, prefer configuration, plugins or hooks over copying product code. Forks drift, miss security fixes, and make upgrades painful. If you find yourself forking, that's itself a field note: the product needs an extension point here.

**Working with core product and engineering teams:**
- **Respect their roadmap:** they balance many customers' needs. Bring evidence, not pressure.
- **Offer to pair:** an FDE who has built the workaround three times is the best design partner for the product version.
- **Contribute upstream** where the company allows it, following the core team's standards and review, as you would with a customer's engineers (Chapter 41).
- **Close the loop with customers:** when the product feature ships, migrate their workarounds onto it. Less custom code means easier support, and a better story for renewals.
- **Report back on what shipped:** product teams value knowing their feature worked in the field.

## 6. Documenting patterns, and protecting customers

**A pattern write-up** (one or two pages, internal): *Context* (where this arises), *Problem*, *Forces* (constraints that make it hard), *Solution* (what works, with design notes), *Consequences* (trade-offs), and *Evidence* (anonymised: how many deployments, what was measured). Chapters 35–37's case studies are patterns written this way.

**Patterns, not data.** Chapter 41's confidentiality rules apply in full:
- No customer data, documents, prompts or identifiable details in field notes, feature requests or pattern write-ups. Use anonymised customer IDs, and describe structures, not contents.
- No customer names in internal broadcasts without permission. Customer-identifying detail stays in the account's private notes.
- Confirm contract terms about using learnings (IP clauses in the MSA, Chapter 39). Most allow general know-how. Some restrict more.
- When a feature was inspired by one customer, ask before naming them, even internally in wide forums.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Capturing learnings | **Structured field notes, weekly** | Memory and Slack threads | Always | Never | Patterns invisible; evidence lost |
| Pattern finding | **Taxonomy + tagging + human review; clustering to explore** | Clustering alone | Recurring reporting | One-off exploration | Fragile counts; junk "patterns" |
| Generalising | **Rule of three, same underlying problem, an owner exists** | Generalise at first sight | Evidence across ≥3 customers | Never on a single request | Wrong abstractions; maintenance drag |
| Customer-specific needs | **Configuration or extension points** | Fork product code | Almost always | A short-lived prototype, isolated | Drift, missed fixes, painful upgrades |
| Feature requests | **Evidence: customers, workaround costs, success measure** | "Customers want X" | Always | Never | Ignored, or mis-prioritised |
| Sharing learnings | **Patterns, anonymised, contract-checked** | Customer details | Always | Never | Confidentiality breaches; lost trust |

## Sahyadri Mutual: the connector becomes a product feature

*Everything about Sahyadri Mutual, Anvaya Labs, their people and numbers is fictional.*

Month 3 after Sahyadri's go-live. At Anvaya's monthly cross-customer review, your tagged field notes sit alongside those of four other FDEs. The "permissions" category shows notes from **five of six** customers: Sahyadri's SharePoint ACL sync, a bank's Confluence spaces, a TPA's revocation delay, a logistics firm's group-overage failure, a retailer's document-management folders. Clustering had split two of them into a different group; the human review put them back.

**Your field-feedback report** (one page) to Anvaya's head of product and the retrieval team:
- **Problem:** every enterprise deployment needs retrieval that respects source permissions, kept in sync.
- **Evidence:** 5 of 6 customers; about 24 engineer-days of workarounds across them; two stale-permission incidents; Chapter 35's measurement that post-filtering left 91% of small-tenant queries empty.
- **Proposed capability:** a permission-aware connector framework: ACL sync from SharePoint and Confluence, pre-filtering inside retrieval, a revocation SLA with monitoring, group-overage handling, and an extension point for other document systems.
- **Success measure:** connector setup time per deployment; zero permission-leak tests failing; revocation lag under 15 minutes.
- **Not included:** search UI changes; customer-specific folder mappings (configuration).
- **Customer permission:** no customer data; Sahyadri's and the bank's sponsors agreed to be named internally as design partners.

The retrieval team adds it to the next quarter's roadmap and asks you to pair with them for two weeks. When it ships, you migrate Sahyadri's hand-built ACL sync onto it. Deepak is happy to delete 600 lines of custom code he'd otherwise have maintained. The bank's FDE estimates the next deployment's connector work at two days instead of seven.

## Build spec: A field-feedback report on a product gap

- **Goal:** turn one gap you hit while building this book's labs into a product-quality field-feedback report, backed by a small cross-customer synthesis.
- **Requirements:**
  1. At least 20 field notes (your own labs, plus constructed notes for fictional customers) in the §1 template.
  2. A taxonomy (5–8 categories, plus "one-off"), with LLM tagging and your own tagging; report the agreement.
  3. An exploratory clustering of the notes; compare its groups with the taxonomy, and list where it over- or under-groups.
  4. One pattern selected by the rule of three, with a feature request using the §3 template, including workaround costs and a success measure.
  5. A pattern write-up (context, problem, forces, solution, consequences, evidence).
- **Acceptance criteria:**
  - [ ] Patterns counted by distinct customers, not notes
  - [ ] Tagging agreement reported, and every pattern's members human-reviewed
  - [ ] The feature request includes evidence, the proposed capability, a success measure and scope limits
  - [ ] No real customer data anywhere

**Hand this to your coding agent:**
```text
Create fieldkit/ (Python 3.12, fastembed, scikit-learn). notes.csv schema: date, customer_id, segment, problem,
workaround, cost_days, incidents, area, evidence_link. taxonomy.yaml: categories with descriptions + 'one_off'. tag.py:
LLM tagging via my gateway (JSON {tag}), plus a CSV of my manual tags; report agreement and the confusion list. cluster.py:
multilingual-e5 embeddings, agglomerative clustering (cosine, average) over a threshold sweep; for each threshold, list
clusters spanning >=3 customers with purity vs manual tags. patterns.py: per category, distinct customers, total cost_days,
incidents; flag categories with >=3 customers as candidates. templates/: feature_request.md, pattern_writeup.md.
```

## Mental game

Field-to-product work is easy to postpone: the customer always has something more urgent. But it's what makes you more than an excellent contractor, and it's how your company learns to need fewer heroics. Protect a small, regular slot for it, write notes even when they feel obvious, and bring evidence rather than enthusiasm to product teams. The FDEs who become product leaders (Chapter 01's career paths) are the ones who did this consistently.

## Interview corner

1. **"How do you balance customer-specific work with product work?"**
   *Outline:* customer outcomes come first during delivery; protect a regular slot for field notes and synthesis; use configuration and extension points rather than forks; generalise by the rule of three with evidence; pair with product teams on patterns; migrate customers to product features when they ship.

2. **"Tell me about a time field work changed the product."** (behavioural)
   *Outline (STAR):* the recurring problem you saw across customers, your evidence (customers, workaround costs, incidents), the feature request, how you worked with the product team, the result (deployment time, incidents), and what you'd do differently.

3. **"How would you decide whether to build a customer request into the product?"**
   *Outline:* is it the same underlying problem across ≥3 customers (human-reviewed)? Workaround costs, risk stakes and deal impact; can the product own it (roadmap, support, security)? If not, configuration or an accelerator; YAGNI for presumed futures.

4. **"How do you find patterns across many customers' feedback?"**
   *Outline:* structured field notes; a maintained taxonomy; LLM-assisted tagging with human review; clustering for exploration only (fragile thresholds; junk clusters in our test); count distinct customers; monthly cross-customer reviews with product and engineering.

5. **"What makes a good feature request from the field?"**
   *Outline:* the problem from the user's view; evidence (customers, notes, workaround cost, incidents); impact; the current workarounds; the proposed capability, not an implementation; a success measure; what's not needed; no customer data.

6. **"What do you do when a customer needs something the product can't do yet?"**
   *Outline:* build it via configuration or an extension point; avoid forking; log a field note with the cost; if it recurs, raise it with evidence; plan migration to the product feature later.

## Checklist

- [ ] I write structured field notes weekly, with workaround costs and evidence links.
- [ ] I tag notes against a maintained taxonomy, review the groupings myself, and count distinct customers.
- [ ] I use clustering only to explore, knowing it's fragile.
- [ ] My feature requests carry evidence, a proposed capability, a success measure and scope limits.
- [ ] I generalise by the rule of three, and prefer extension points to forks.
- [ ] I treat accelerators as products, with owners, tests and versions.
- [ ] I share patterns, never customer data, and check contract terms.

## Key takeaways

- **Field to product is the FDE's leverage:** synthesising learnings across deployments.
- **Patterns are invisible inside one account.** In our set, no customer had more than 2 notes on any theme, yet 4 themes spanned 3–5 customers.
- **Taxonomy + tagging found all 4 patterns (22/26 correct), and clustering found 3 at best,** with fragile thresholds. Both over-grouped one-offs, so humans decide.
- **Evidence wins roadmap slots:** customers, workaround costs, incidents, success measures.
- **Generalise by the rule of three; resist presumed futures (YAGNI).**
- **Accelerators and extension points** sit between one-offs and product features. Avoid forks.
- **Share patterns, not data,** within the contract.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Use §2's results to answer question 4 aloud before reading the outline.

## What's next

Chapter 44, "The inner game", turns inward: the mental side of forward-deployed work. That means handling ambiguity, pressure and travel, managing energy and boundaries, learning continuously as the field changes, and sustaining a career in a demanding role.

## Sources

- [Marty Cagan, "Forward Deployed Engineers," SVPG (17 Sep 2025)](https://www.svpg.com/forward-deployed-engineers/): FDEs and product discovery; synthesising learning across many FDEs; sending FDEs to multiple customers. Read this session.
- [Martin Fowler, "Yagni" (26 May 2015)](https://martinfowler.com/bliki/Yagni.html): presumptive features and their costs. Read this session.
- [Wikipedia, "Rule of three (computer programming)"](https://en.wikipedia.org/wiki/Rule_of_three_(computer_programming)): "three strikes and you refactor"; attribution to Don Roberts and Fowler's *Refactoring*; the risk of premature abstraction. Read this session.
- Chapter 01's sources for the field-feedback loop: OpenAI's FDE postings (as of Nov 2026); *The Pragmatic Engineer* on OpenAI's Realtime API work and Ramp's per-diem feature.
- Chapters 09, 35 and 41 for the permission incidents, the post-filtering measurement, and confidentiality rules.
- **Analysis (this session):** 26 constructed field notes from six anonymised customers (A–F), 5 themes plus 8 one-offs; multilingual-e5-large embeddings with agglomerative clustering (cosine, average linkage) over thresholds 0.10–0.35, scored by adjusted Rand index against the constructed labels and by the recovery of themes spanning ≥3 customers; Qwen2.5-3B-Instruct (4-bit, temperature 0) tagging each note into one of six categories (JSON).
