# Chapter 46: The FDE Hiring Landscape

> **In one minute:** Part VIII is about getting the job, starting with where the jobs are and what they really are. "Forward Deployed Engineer" now appears on postings from AI labs, AI-native startups, enterprise software companies, IT services firms and staffing platforms, and it means different things at each. This chapter maps the titles, the company types (including India's Global Capability Centres, which Nasscom and Zinnov count at **2,117** for FY26 ⚠ Verify), where to find openings, how to decode job descriptions, remote versus on-site expectations, and how to research compensation without relying on rumours. We read real postings this session and recorded what they say. The spread is wide even in a small sample. OpenAI's San Francisco FDE lists **$185K–$300K plus equity**, "Travel up to 50%," and 5+ years. Anthropic's Applied AI FDE listed **$200,000–$300,000**, with travel "Estimated 25%" (the posting has since been removed). A Bengaluru FDE posted through a staffing platform lists **INR 20–80 LPA** for 2+ years. An IT-services FDE in seven Indian cities asks for 10–15 years (or "15+" elsewhere in the same posting). Another lesson came from the process itself: of 16 posting links we tried, **at least six had already been removed or closed**. Read postings on the day you find them, and save a copy.

**You will be able to:**
- Map FDE-adjacent titles to what the work actually is, and decide which you want.
- Distinguish the company types hiring FDEs, including in India, and what each values.
- Find openings systematically, beyond the obvious job boards.
- Decode a job description: coding share, customer exposure, travel, seniority, quota, and product-feedback signals.
- Research compensation from verifiable sources, dated and comparable, without inventing numbers.

**Key terms:**
- **FDE / FDSE:** Forward Deployed (Software) Engineer: production engineering embedded with customers (Chapter 01).
- **Applied AI Engineer / AI Deployment Engineer / Solutions Engineer / Customer Engineer:** related titles. Some are the same job, some are sales-side (Chapter 01's comparison table).
- **GCC (Global Capability Centre):** a multinational's own technology and operations centre in India, building for the parent company.
- **LPA:** lakhs per annum, the common Indian way to state annual compensation (1 lakh = 100,000 rupees).
- **Pay transparency law:** a law requiring employers to state pay ranges in job postings, such as California's SB 1162 (effective 1 January 2023).
- **OTE (on-target earnings):** base plus target variable pay, typical in sales roles. A quota-linked OTE signals a sales-side role.
- **Applicant tracking system (ATS):** the software that hosts postings (Greenhouse, Lever, Ashby, Workable and others). Its job-board pages are often the most reliable source for a company's postings.

## Mind map

```mermaid
mindmap
  root((Hiring landscape))
    Titles
      FDE and FDSE
      Applied AI engineer
      AI deployment engineer
      Solutions and customer engineer
    Company types
      AI labs
      AI native startups
      Enterprise software
      Data and AI platforms
      Cloud providers
      IT services and consultancies
      GCCs in India
    Finding roles
      Company ATS boards
      Investor job boards
      Indian portals
      Referrals
      Communities
    Reading a JD
      Coding share
      Customer exposure
      Travel
      Seniority
      Quota
      Feedback to product
    Compensation
      Posted ranges
      Pay transparency laws
      Crowdsourced data
      Offers from peers
      Date everything
```

## Why this matters for an FDE

You can be a strong FDE candidate and still waste months applying to the wrong roles. The title has spread faster than its meaning. Chapter 01 cited Bloomberry's analysis finding that about 30% of "FDE" postings in its sample were sales-engineering roles under a new title, and Analytics India Magazine's report (via Indeed data) that FDE postings in India grew nearly 19× in a year. When a title is fashionable, you have to read beyond it.

The Indian market adds its own shape: global AI companies hiring in India (or hiring Indians for roles abroad); Indian AI startups; enterprise software firms with Indian engineering centres; IT services firms relabelling AI architects; and more than two thousand GCCs building for their parent companies. Each wants something different, pays differently, and offers a different path. This chapter gives you the map and the methods.

> **Common misconception:** "FDE pay is X." → Pay depends on the company type, country, level, equity and the date, and the published ranges in our small sample span from INR 20 LPA (the bottom of one Bengaluru range) to $300,000 (the top of two US ranges). Any single number you hear is someone else's offer, in someone else's market, at some point in the past. Research with dated, comparable sources.

## 1. Titles and what they map to

| Title you'll see | What it often is | Check for |
|---|---|---|
| Forward Deployed Engineer / FDSE | Builder role embedded with customers (Chapter 01's "real thing"), or a relabelled sales engineer | Production code, travel, no quota, feedback to product |
| Forward Deployment Engineer | Usually the same idea. Several Indian postings use "Deployment" | Same checks |
| Applied AI Engineer | At AI labs, can be the FDE function (Anthropic's FDE sits in Applied AI); elsewhere an in-house ML/LLM engineer | Customer-facing or internal? |
| AI Deployment / Implementation Engineer | Deploying a product at customers; can be integration-heavy | How much custom code? Is there a real product? |
| Solutions Engineer / Solutions Architect | Usually pre-sales: demos, technical wins | Quota or OTE; time spent in sales cycles |
| Customer Engineer / Technical Account Manager | Post-sales support and success | Building vs advising |
| AI Architect (services firms) | Senior design and advisory role, sometimes with FDE in the title | Years required; "writing code" vs "advising" |

Chapter 01's three-way classification (Builder, Sales Engineer+, Internal Tools, from Bloomberry) is the quickest filter: **production code + travel + no quota + product feedback = a builder FDE.**

## 2. Company types, and what each values

| Company type | What FDEs do there | What they value in candidates | India angle |
|---|---|---|---|
| **AI labs** (frontier model companies) | Deploy frontier models with strategic customers; feed back to research and product | Production engineering, LLM systems in production, evals, customer judgement; often 3–5+ years | Some hire in India or for Indian customers; many roles are US/UK-based ⚠ Verify current locations |
| **AI-native application startups** (agents, vertical AI) | Build the last mile of the product for each customer; high ownership | Shipping speed, breadth, startup tolerance | Indian AI startups and global startups with India teams |
| **Enterprise software companies** adding AI | Integrate AI agents into customers' workflows on the company's platform | Integration skills, domain, platform knowledge | Many have large Indian engineering centres (e.g. IFS's Pune FDE posting, now closed) |
| **Data and AI platform companies** | Help customers build on the platform; may be pre- or post-sales | Data engineering + AI, platform depth | Customer-facing teams in India for APAC ⚠ Verify |
| **Cloud providers** | Customer engineering on AI services | Cloud depth, architecture, communication | Large India presence |
| **IT services firms and consultancies** | Client delivery; "FDE" titles for senior AI architects and engineers embedded with client teams | Delivery experience, architecture, client handling; often very senior | GlobalLogic's FDE posting lists seven Indian cities |
| **GCCs** | Build AI for the parent company's business units: internal FDE-like roles | Enterprise context, governance, scale | Nasscom–Zinnov count 2,117 GCCs in India in FY26, with 3,728 units, ~$98.4B revenue and ~2.36M employees ⚠ Verify (via press coverage of the report) |

**How to choose:** if you want the builder path this book teaches, prioritise companies with a real product (so field work compounds, Chapter 43), production ownership, and a culture of feedback to product. Services firms and GCCs can be good first steps from an Indian IT background (Chapter 01's decision table), as long as you'll build systems that reach production.

## 3. What real postings said (read this session)

We tried to read 16 FDE posting links found through search on 1 December 2026. Five gave usable content.

| Posting | Location / mode | Experience | Compensation (as stated) | Travel | Production code? | Feedback to product? |
|---|---|---|---|---|---|---|
| **OpenAI**, "Forward Deployed Engineer (FDE) - SF" | San Francisco; hybrid, 3 days in office | 5+ years ("engineering or technical deployment experience that includes customer-facing work") | **$185K – $300K + Offers Equity** | "Travel up to 50% is required" | Yes: "Write and review production-grade code across frontend and backend" | Yes: "Share field feedback that helps Research and Product…" |
| **Anthropic**, "Forward Deployed Engineer, Applied AI" (via a Built In copy; removed 18 Jun 2026) | 5 locations; in-office | 3+ years in a technical, customer-facing role | **$200,000–$300,000** | "Estimated 25%" | Yes: "build production applications with Claude models" | Yes: "contribute insights back to our Product and Engineering teams" |
| **Weekday client** (via the Weekday platform), "Forward Deployment Engineer" (posted 29 Sep 2026) | Bengaluru; on-site | 2+ years | **INR 20–80 LPA** | Not stated | Yes: "deploy production-quality applications and AI-powered solutions" | Partly: "stakeholder feedback to validate solutions" |
| **GlobalLogic**, "Forward Deployed Engineer" (published 10 Aug 2026) | 7 Indian cities; hybrid | **10–15 years** in the header; "15+ years" in must-haves | Not stated | Not stated | Yes: "leading by example by writing code" | No product-feedback language; client architecture focus |
| **IFS**, "Forward Deployment Engineer" (closed) | Pune | 2–5 years | Not stated | Not stated | Yes: "Integrate IFSLoops' platform with customer systems" | Yes: "feed customer insights into the roadmap" |

**What the sample shows (five postings is a small sample; treat these as illustrations, not market statistics):**
- **All five ask for production engineering,** and four of five mention customer-facing work explicitly. None mentions a quota.
- **Product feedback distinguishes product companies from services firms:** the AI labs and the enterprise software company said it explicitly; the services firm didn't.
- **Seniority varies hugely under the same title:** 2+ years (Bengaluru) to 10–15+ years (services).
- **Indian pay ranges can be very wide.** "INR 20–80 LPA" spans a factor of four, so ask early where in the range the role sits, and why.
- **Postings disappear quickly.** At least six of the 16 links had already been removed or closed ("410 Gone", "404", "removed… on Jun 18, 2026", "no longer accepting applications"). Others didn't render for our reader. Save postings as PDFs when you find them, and check the company's own careers page before applying.

## 4. Finding openings

**Where to look, in order of signal:**
1. **Company careers pages and their ATS boards** (Greenhouse, Lever, Ashby, Workable). This is the authoritative source, and usually the most current.
2. **Investor job boards:** venture firms publish their portfolio companies' openings (several Anthropic postings appeared on investor boards in our search). These are good for discovering AI-native startups.
3. **Startup boards and communities:** YC's "Work at a Startup", founder communities, and monthly "who's hiring" threads ⚠ Verify current links.
4. **Indian portals and platforms:** Naukri, Instahyre, Hirist, Cutshort and platforms like Weekday (whose client postings appeared in our search) ⚠ Verify; listings here are often recruiter-posted, so confirm the employer.
5. **LinkedIn:** search titles *and* phrases ("embed with customers", "production deployments", "field feedback").
6. **Referrals:** often the strongest route. FDE hiring managers value people vouched for by colleagues who've seen them work with customers.

**A search routine (30 minutes, twice a week):** run saved searches across 3–4 sources; read each new posting in full on the day; classify it (builder / sales / internal / services architect); save a PDF; log it in your target list (the build spec) with date, location, level, range and signals.

## 5. Decoding a job description

**Read for these signals** (extending Chapter 01's checklist):

| Signal | Builder FDE | Warning sign |
|---|---|---|
| Code | "Write and review production-grade code"; "ship production applications" | "Build demos", "technical win", "POCs" only |
| Customers | "Embed with customers", "lead deployments" | "Support the sales team" only |
| Ownership | "End-to-end", "to stable production" | "Advise", "hand off to delivery" |
| Feedback | "Feed insights into the roadmap/research" | No mention of product |
| Quota/OTE | None | Quota, OTE, pipeline targets |
| Travel | Stated, with a percentage | Unstated (ask) |
| Seniority | Consistent years and scope | Conflicting years (e.g. 10–15 vs 15+), or "junior" with architect scope |
| Pay | A stated range, a level, equity | No range, and the range is "negotiable" with no level |

**Questions to ask the recruiter or hiring manager:** What share of time is coding vs customer meetings? Who owns production after deployment? How many customers at once? What travel, to where? How does field feedback reach the product? What level is this, and where in the posted range would someone with my profile land?

## 6. Remote, hybrid, on-site, and travel

Our sample: OpenAI's SF role is **hybrid, 3 days in the office**, with up to 50% travel. Anthropic's was **in-office**, with about 25% travel to customer sites. The Bengaluru role was **on-site**, and the services role **hybrid**. FDE work involves the customer's site by design (Chapter 41), so "fully remote FDE" postings deserve questions: where are the customers, and how is presence handled?

**For candidates in India:** roles based abroad mean visas, relocation and time zones. Roles in India serving global customers mean overlapping hours and occasional travel. Indian-customer roles mean on-site days in Bengaluru, Mumbai, Pune or wherever the customers are. Decide which you want before applying, and weigh travel against your life constraints (Chapter 44).

## 7. Researching compensation without inventing numbers

**Principles:** every number must have a source, a date, a location, a level, and a structure (base, bonus, equity). Compare like with like, and treat any single figure as one data point.

**Sources, in order of reliability:**
1. **Posted ranges in job postings,** especially where pay-transparency laws require them. California's SB 1162 (effective 1 January 2023) requires employers with 15 or more employees to include pay scales in postings, and the Labor Commissioner's guidance extends this to remote roles that could be filled by someone in California ⚠ Verify (law-firm summaries of the Labor Commissioner FAQ; the FAQ itself wasn't read this session). That's why US postings from OpenAI and Anthropic show ranges. Many Indian postings don't, though some do (the Weekday client's INR 20–80 LPA).
2. **Offer data from people you trust:** peers, mentors, alumni groups. This is often the most accurate, and the most private. Protect it.
3. **Crowdsourced salary sites:** levels.fyi (strong on tech companies' levels and equity), Glassdoor, and AmbitionBox (India) ⚠ Verify. They're useful for ranges and level mapping, but they're self-reported, uneven by company, and they lag the market.
4. **Recruiters:** they know their own clients' bands. Ask for the level and the band for the role.

**What to compare:** base, variable or bonus, equity (type, vesting schedule, valuation basis; Chapter 51), benefits, location adjustments, travel compensation, and the level and title, since the level drives the band more than the title does. For roles abroad, use cost-of-living and tax-aware comparisons, not exchange-rate conversion alone.

**What this book won't do:** give "typical FDE salaries". Chapter 01 deliberately left salaries out, and this chapter quotes only ranges published in specific postings we read, with their dates. Chapter 51 covers negotiation once you have an offer.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Target roles | **Builder FDEs (production code, no quota, feedback)** | Any "FDE" title | You want this book's path | You're choosing a sales-engineering path on purpose | Months in the wrong role |
| Company type | **Product company with real deployments** | Services firm or GCC | You want field-to-product leverage | You want breadth, or an easier step from IT services | No compounding product learning; demos that never ship |
| Sources | **Company ATS boards + referrals** | Aggregators only | Always first | For discovery | Stale or duplicate listings; recruiter noise |
| Posting record | **Save on the day; log the signals** | Bookmark | Always | Never | Lost details: at least 6 of 16 links were already gone |
| Pay research | **Dated, level-matched, multi-source** | A single figure you heard | Always | Never | Under- or over-anchoring in negotiation |

## Anvaya Labs: writing an honest FDE posting

*Anvaya Labs, Sahyadri Mutual and their people are fictional.*

After the Sahyadri engagement, Anvaya opens a Pune FDE role, and the head of engineering asks you to review the draft job description. It reads "Forward Deployed Engineer: rockstar AI ninja; drive revenue growth; 2–15 years; competitive salary."

**Your edits, using this chapter's signals:**
- **What you'll do:** "Build and run production AI systems (RAG, agentic workflows, evaluation) inside our insurance and banking customers' environments, from discovery to handover, and bring what you learn back to our product team."
- **What it isn't:** "This isn't a sales role: no quota. You'll support pre-sales occasionally."
- **Seniority:** "3–6 years of software engineering, including at least one system you shipped to production."
- **Travel and mode:** "Hybrid in Pune; roughly 2–3 days a week at customer sites in Pune and Mumbai; occasional travel elsewhere."
- **Pay:** a stated range for the level, set by Anvaya's HR from its own bands. You don't supply numbers; you insist the range is stated.
- **Signals of a good fit:** "You've written an eval set with a domain expert. You've explained a confidence interval to a non-technical stakeholder. You've handed a system over to another team."

The head of engineering asks why the edits matter. Your answer: "Good candidates read postings the way this book taught them to. A vague posting attracts the wrong people, and loses the right ones."

## Build spec: A target-company list with role research notes

- **Goal:** build a researched list of 20–30 target roles or companies, and keep it current through your search.
- **Deliverables:**
  1. A tracker (spreadsheet or CSV): company, type, role title, link, saved-PDF path, date found, location and mode, level and years, posted range (with currency and structure), travel, signals (production code / customer / feedback / quota), your classification, the referral path, status.
  2. Research notes per company (half a page): product, customers, FDE team shape, recent news, who you know, why you fit, open questions.
  3. A compensation sheet: only dated, sourced data points, level-matched, with notes on structure.
  4. A JD-signal scorer: a small script that flags the signals in a posting's text (with your manual check).
- **Acceptance criteria:**
  - [ ] Every posting saved on the day it was found, with the date
  - [ ] Every compensation figure has a source, a date, a location and a level
  - [ ] At least 50% of targets are builder roles at product companies (if that's your goal)
  - [ ] Two referral paths identified

**Hand this to your coding agent:**
```text
Create jobhunt/ (Python 3.12). tracker.csv schema: company, company_type, title, url, pdf_path, date_found, location,
mode, years_min, years_max, pay_min, pay_max, currency, pay_structure, travel_pct, signals_code, signals_customer,
signals_feedback, signals_quota, classification, referral, status. jd_signals.py: read a saved posting's text and flag
regex matches for production code, customer embedding, product feedback, quota/OTE, travel %, years (detect conflicting
year ranges), and stated pay ranges (USD/GBP/INR incl. LPA); output a suggested classification for me to confirm.
comp_sheet.csv: source, date, company, location, level, base, bonus, equity, notes. A weekly report of new postings and
status changes. No scraping behind logins; I paste the posting text or save PDFs manually.
```

## Mental game

Job searching in a hot market creates two opposite pressures: fear of missing out ("apply to every FDE posting") and paralysis ("I'm not senior enough for any of them"). Use the system instead of your mood. Read postings properly, classify them, target the roles that fit the career you want, and keep dated notes. Our small sample alone ran from "2+ years" to "15+ years" under nearly the same title. The market has room for you, but you have to read it carefully.

## Interview corner

1. **"Why do you want to be an FDE, and why here?"**
   *Outline:* the builder-plus-customer combination you've practised (evidence from your portfolio); why this company type (product with real deployments; feedback culture); something specific from their posting or product; how you'd contribute in the first 90 days (Chapter 51).

2. **"What's the difference between an FDE and a solutions engineer?"**
   *Outline:* production ownership vs the technical win; code that ships vs demos; post-sales embedding vs the sales cycle; feedback to product; no quota (Chapter 01; Bloomberry's classification).

3. **"Where do you see FDE roles in India going?"**
   *Outline:* demand signals (postings growth per Analytics India Magazine; GCC scale per Nasscom–Zinnov, both with caveats); the mix of global AI companies, Indian startups, enterprise software, services and GCCs; differences in seniority and pay; a career path into product or leadership (Chapter 01).

4. **"How did you research this role's compensation?"** (often implicit in recruiter calls)
   *Outline:* posted ranges where available; level mapping; dated peer and crowdsourced data; structure (base, bonus, equity); asking the recruiter for the band.

5. **"This posting says 2+ years, but the scope sounds senior. How do you see your fit?"**
   *Outline:* evidence of senior-level outcomes (an end-to-end deployment, an eval set with experts, a handover); honesty about gaps; questions about the level and support.

## Checklist

- [ ] I classify roles by signals, not titles.
- [ ] I know which company types fit the career I want, and why.
- [ ] I search company ATS boards and referral paths first, and save postings on the day.
- [ ] I decode coding share, customer exposure, travel, seniority, quota and feedback before applying.
- [ ] My compensation research uses dated, sourced, level-matched data only.
- [ ] I keep a target list with research notes and a weekly routine.

## Key takeaways

- **The FDE title spans builder roles, sales roles and senior architect roles.** Read the signals.
- **Company types differ in what they value:** AI labs, AI-native startups, enterprise software, platforms, cloud, services, and India's GCCs.
- **Real postings vary widely:** 2+ to 15+ years; INR 20–80 LPA in one Bengaluru posting; $185K–$300K plus equity at OpenAI SF.
- **Postings churn:** at least 6 of 16 links were already gone. Save them, and verify on the company's own page.
- **Find roles through company ATS boards, investor boards, Indian portals and referrals,** in that order of signal.
- **Research pay with dated, sourced, level-matched data.** Pay-transparency laws make some ranges public, and nothing replaces a stated band for your level.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Classify the five postings in §3 yourself using the §5 signals before comparing with the table.

## What's next

Chapter 47 covers the portfolio and proof of work: turning the projects you've built with this book (P1–P3) into evidence hiring managers trust, without customer data, and presenting it on GitHub, in writing, and in interviews.

## Sources

- [OpenAI, "Forward Deployed Engineer (FDE) - SF"](https://openai.com/careers/forward-deployed-engineer-(fde)-sf-san-francisco/): location and hybrid model, 5+ years, $185K–$300K + equity, travel up to 50%, production code, field feedback. Read this session (1 Dec 2026).
- [Built In copy of Anthropic, "Forward Deployed Engineer, Applied AI"](https://builtin.com/job/forward-deployed-engineer/7698230): $200,000–$300,000; in-office; ~25% travel; 3+ years; production applications; insights back to Product and Engineering; removed 18 Jun 2026. Read this session.
- [Weekday client posting, "Forward Deployment Engineer" (Bengaluru)](https://apply.workable.com/weekday-1/jobs/view/9EB532529D.md): on-site, 2+ years, INR 20–80 LPA, posted 29 Sep 2026. Read this session.
- [GlobalLogic, "Forward Deployed Engineer IRC300053"](https://www.globallogic.com/careers/forward-deployed-engineer-irc300053/): seven Indian cities, hybrid, 10–15 vs 15+ years, writing code, client embedding; published 10 Aug 2026. Read this session.
- [IFS, "Forward Deployment Engineer" (Pune; via a TA Associates job board)](https://careers.ta.com/companies/ifs/jobs/74872272-forward-deployment-engineer): 2–5 years, platform integration, roadmap feedback; closed. Read this session.
- Links that failed or had been removed this session: YC/HackerRank (404), two Weekday listings (404), Bayt (410 Gone), The Muse/Cornerstone (403), Hirist (no description rendered), Anthropic Greenhouse IDs (listing page only), Palantir's Lever filter (no postings shown), Sierra's careers page (no FDE-titled posting).
- Nasscom–Zinnov GCC figures (2,117 GCCs, 3,728 units, ~$98.4B revenue, ~2.36M employees, FY26): via [YourStory (May 2026)](https://yourstory.com/enterprise-story/2026/05/gccs-number-touch-2117-in-india-revenue-just-short-of-100-billion) and the [Zinnov report page](https://zinnov.com/centers-of-excellence/zinnov-nasscom-india-gcc-landscape-2026-report/). ⚠ unverified link (found via search; summaries only).
- California SB 1162 pay-scale disclosure (effective 1 Jan 2023; 15+ employees; remote roles fillable from California): via law-firm summaries, e.g. [SHRM](https://www.shrm.org/topics-tools/employment-law-compliance/california-releases-guidance-pay-transparency-law). ⚠ unverified link (found via search; the Labor Commissioner FAQ wasn't read).
- Chapter 01 for Bloomberry's classification and statistics, Analytics India Magazine's India growth report, and the First Round and *Pragmatic Engineer* sources.
- levels.fyi, Glassdoor, AmbitionBox, Naukri, Instahyre, Cutshort, YC Work at a Startup: named as sources to check; not read this session ⚠ Verify.
