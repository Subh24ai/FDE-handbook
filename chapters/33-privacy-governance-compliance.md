# Chapter 33: Data Privacy, Governance and Compliance

> **In one minute:** In regulated industries, the FDE who understands data protection is the one who gets to ship. This chapter gives you a working knowledge of India's **Digital Personal Data Protection Act 2023** and the **DPDP Rules 2025**, which were notified on 14 November 2025 with an 18-month phased compliance period. It also covers sector regulators (IRDAI for insurance, RBI for banking), international frameworks you'll meet (GDPR, the EU AI Act, SOC 2, ISO 27001), and the engineering that turns principles into evidence: a data inventory and data-flow diagram, minimisation in prompts, logs and evals, residency, retention and **deletion that actually works**, vendor terms, and audit logs. Our experiment shows why the last part is hard. A pilot's personal data spread across **seven stores** (the claims database, the vector store, an answer cache, debug logs, the eval set, spreadsheet exports and backups). Deleting from the system of record and the vector store left copies in **five** of them. A lineage register cleared every live store, but backups remained until they expired. And **embeddings are personal data**: with the text removed, a vector search for a person's name found their record **40 out of 40 times**. *This chapter is engineering guidance, not legal advice. Every conclusion about a specific customer goes through their counsel and compliance officer.*

**You will be able to:**
- Explain the DPDP Act's roles, principles, rights and penalties, and what the 2025 Rules add, from primary sources.
- Recognise when sector regulators (IRDAI, RBI) add stricter requirements, and know which international frameworks customers will ask about.
- Build a data inventory and data-flow diagram for an LLM system, including the stores people forget.
- Apply minimisation, residency and retention to prompts, logs, caches, eval sets and vector stores.
- Implement and test deletion with a lineage register, and handle backups honestly.
- Review provider data-use terms and prepare the evidence pack for a compliance sign-off.

**Key terms:**
- **Data Fiduciary:** "An entity that decides why and how personal data is processed, either alone or with others" (DPDP, as summarised by PIB).
- **Data Processor:** "Any entity that processes personal data on behalf of a Data Fiduciary."
- **Data Principal:** "The individual to whom the personal data relates."
- **Consent Manager:** a platform through which a Data Principal can "give, manage, review or withdraw consent". Under the Rules, these "must be companies based in India."
- **Significant Data Fiduciary (SDF):** a fiduciary with stronger duties ("independent audits", "impact assessments").
- **Purpose limitation / data minimisation / storage limitation:** use data only for the stated purpose, collect only what's needed, keep it only as long as needed.
- **Data residency / localisation:** where data is stored and processed; localisation rules require it to stay in a country.
- **Retention schedule:** how long each category of data is kept, and why.
- **Lineage register:** a record of every place each person's data was written, so it can be found, exported or deleted.
- **DPA (data processing agreement):** the contract terms under which a processor handles a fiduciary's data.
- **Zero data retention (ZDR):** a provider arrangement under which inputs and outputs aren't stored, subject to approval and scope.

## Mind map

```mermaid
mindmap
  root((Privacy and compliance))
    India
      DPDP Act 2023
      DPDP Rules 2025
      Fiduciary processor principal
      Rights within 90 days
      Breach notice
      Penalties
    Sector regulators
      IRDAI cyber guidelines
      RBI payment data
      RBI FREE AI
    International
      GDPR principles
      EU AI Act
      SOC 2 and ISO 27001
      HIPAA awareness
    Engineering
      Data inventory
      Data flow diagram
      Minimisation
      Residency
      Retention schedule
      Deletion with lineage
      Audit logs
    LLM specifics
      Prompts to providers
      Embeddings are personal data
      Caches and logs
      Eval sets
      Fine tuning data
    Vendors
      DPA
      Provider data use
      Abuse monitoring
      Zero data retention
    Sign off
      Evidence pack
      DPIA
      Open risks
```

## Why this matters for an FDE

AI systems are data-hungry by design. A RAG assistant copies documents into a vector store. An agent puts customer records into prompts sent to a model provider. Telemetry captures queries. Eval sets are built from production traffic. Every one of those is a new copy of personal data, with its own storage location, retention and access, and each one is something the customer's compliance officer must be able to account for.

The FDE is usually the only person who knows where all the copies are. That makes you either the person who unblocks the deployment ("here's the data-flow diagram, the inventory, the retention schedule and a tested deletion process") or the person whose system becomes the compliance risk. Knowing the law at a working level, and knowing exactly what your system does with data, is how you become the first kind.

> **Common misconception:** "We delete the customer's record from the database, so erasure is handled." → In our experiment, deleting from the claims database and the vector store left the person's data in the answer cache, debug logs, eval set, spreadsheet exports and backups: **five of seven stores**. And even "anonymous" vectors weren't anonymous: a name search over vectors alone found the right person **40 of 40** times.

## 1. India's DPDP Act 2023 and Rules 2025

**Core idea:** the DPDP framework applies to digital personal data processed in India (and to some processing outside India). It sets duties for those who decide how data is processed, rights for individuals, and significant penalties. It is now in force in phases.

**Facts from the Government of India's PIB explainer** ("DPDP Rules, 2025 Notified", 17 Nov 2025, read this session):
- **Dates:** Parliament "enacted the Digital Personal Data Protection Act on 11 August 2023." The government "notified the Digital Personal Data Protection (DPDP) Rules, 2025 on 14 November 2025." "The Rules introduce an eighteen-month period for phased compliance." Legal analyses place the main obligations around May 2027 ⚠ Verify the exact commencement of each rule in the gazette notification.
- **Principles:** "consent and transparency, purpose limitation, data minimisation, accuracy, storage limitation, security safeguards and accountability."
- **Consent:** "Every Data Fiduciary must issue a separate consent notice that is clear and easy to understand," explaining "the specific purpose for which personal data is collected and used." Individuals "may withdraw their consent at any time." For children, "verifiable consent from a parent or guardian is required" (with exceptions for essential services such as healthcare).
- **Rights:** access, correction, updating, erasure ("in certain situations") and nominating someone else. "Data Fiduciaries must respond to such requests within ninety days."
- **Breaches:** "the Data Fiduciary must inform all affected individuals without delay", in plain language, covering what happened, the impact, the steps taken and a contact. The Act also requires notifying the Data Protection Board ⚠ Verify the Board-notification timeline in the Rules' text.
- **Significant Data Fiduciaries:** "must conduct independent audits and carry out impact assessments," "follow stricter checks while using new or sensitive technologies," and "In some cases… follow government directions on restricted categories of data, including local storage where needed."
- **Penalties:** "The highest penalty up to ₹250 crore applies to failure of a Data Fiduciary to maintain reasonable security safeguards." Breach-notification and children's-data failures carry up to ₹200 crore each, and other violations up to ₹50 crore.

**What we couldn't verify directly:** the Act's own text (the official PDFs returned "403 Forbidden" to our fetcher), including the exact wording of the cross-border transfer provision, which legal commentary describes as permitting transfers except to countries the government restricts ⚠ Verify against the Act. Sector rules can be stricter than the DPDP baseline, so check them too (§2).

**What it means for an LLM deployment (engineering reading, to be confirmed by counsel):**
- **The purpose must cover the AI use.** If policyholders consented to "claims processing", does AI-assisted triage fall within it? That's a question for the fiduciary's counsel, and it affects consent notices.
- **Rights requests reach every copy,** including vector stores, caches, logs and eval sets (§5).
- **"Reasonable security safeguards"** carry the highest penalty, so access control, encryption, redaction and vendor controls (Chapters 08, 28 and 30) are compliance controls, not just good practice.
- **Roles follow the contract.** Typically the customer (Sahyadri) is the Data Fiduciary, and your company and the model provider act as processors on its behalf. The DPA makes this explicit.

## 2. Sector regulators and international frameworks

**Insurance (IRDAI).** IRDAI's Information and Cyber Security Guidelines (2023, with a 2026 version listed on irdai.gov.in, Chapter 29) set security obligations for insurers. Professional summaries report requirements such as retaining ICT and application logs "for a rolling period of 180 days," keeping logs within Indian jurisdiction, and short incident-reporting deadlines (a "six-hour" rule appears in several summaries) ([Deloitte summary](https://www.deloitte.com/in/en/services/consulting/services/risk-regulatory-forensic/irdai-tightens-cyber-net.html); [Lexplosion](https://lexplosion.in/?p=137774)). ⚠ Verify every one of these against the current IRDAI text with the customer's compliance team. Summaries disagree on scope and timing, and the 2026 guidelines may supersede the 2023 ones.

**Banking (RBI).** RBI's April 2018 circular "Storage of Payment System Data" requires payment system operators to store payment data only in India. Per RBI's FAQ, if processing happens abroad, the data "should be deleted from the systems abroad and brought back to India not later than the one business day or 24 hours from payment processing" ([RBI notification](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=11244); [RBI FAQ](https://rbi.org.in/commonman/English/scripts/FAQs.aspx?Id=2995)). ⚠ unverified link (found via search; check for later directions). RBI's FREE-AI framework (Aug 2025, Chapter 29) sets AI-specific expectations for regulated entities.

**International frameworks you'll be asked about:**

| Framework | What it is (from sources read) | When it matters |
|---|---|---|
| **GDPR Article 5** | Principles: "lawfulness, fairness and transparency," "purpose limitation," "data minimisation," "accuracy," "storage limitation," "integrity and confidentiality," and "accountability" (the controller must "be able to demonstrate compliance") ([gdpr-info.eu, Art. 5](https://gdpr-info.eu/art-5-gdpr/)) | EU customers or EU residents' data. Its principles closely mirror DPDP's |
| **EU AI Act** | Entered into force on 1 Aug 2024; prohibitions applied from 2 Feb 2025, general-purpose AI model rules from 2 Aug 2025, and "the remainder" from 2 Aug 2026, with some high-risk obligations dated 2027–2028 ([implementation timeline](https://artificialintelligenceact.eu/implementation-timeline/), updated Aug 2026) | AI systems placed on the EU market or used in the EU. Know your customer's exposure |
| **SOC 2** | An AICPA attestation over controls "Relevant to Security, Availability, Processing Integrity, Confidentiality, or Privacy" ([AICPA SOC suite](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2)) | Enterprise buyers ask for your company's SOC 2 report. AICPA has proposed 2027 criteria ⚠ Verify |
| **ISO/IEC 27001** | An information security management system standard ⚠ Verify (not read this session) | Customers often require vendors to hold certification |
| **HIPAA** | US health-information law ⚠ Verify scope | Only for US health-data engagements: awareness level |
| **NIST AI RMF, ISO/IEC 42001** | AI risk and management frameworks (Chapter 29) | AI governance programmes |

## 3. The data inventory and data-flow diagram

**Core idea:** you can't protect, minimise, retain or delete what you haven't listed. Draw every place personal data goes, including derived and temporary copies.

```mermaid
flowchart LR
    subgraph Sources
      CP["Claims portal<br/>(system of record)"]
      SP["SharePoint policy docs"]
      BILL["Bills and discharge summaries"]
    end
    subgraph AI["AI system (Sahyadri tenant, South India)"]
      OCR["OCR + extraction"]
      VS["Vector store<br/>(chunks + embeddings)"]
      CACHE["Caches<br/>(retrieval, OCR by hash)"]
      AG["Triage agent + Q&A"]
      LOG["Telemetry<br/>(redacted, Chapter 28)"]
      EV["Eval and red-team sets<br/>(masked)"]
      BK["Backups / snapshots"]
    end
    subgraph Ext["Processors"]
      LLM["Model endpoint<br/>(provider terms, region)"]
      OCRV["OCR service (if hosted)"]
    end
    BILL --> OCR --> VS
    SP --> VS
    CP --> AG
    VS --> AG
    AG -- "minimised prompt" --> LLM
    OCR -. "if hosted" .-> OCRV
    AG --> LOG
    LOG -- "triage, masked" --> EV
    VS --> BK
    AG --> CACHE
    AG --> CP
```

**For each store in the inventory, record:**
- the data categories (identifiers, health, financial);
- the purpose;
- the location and region;
- who can access it (Chapter 09's roles);
- encryption;
- the retention period and its reason;
- how deletion works;
- whether it leaves the tenant (and under which contract).

The stores teams forget are caches, debug logs, eval sets built from production, spreadsheet exports for reviewers, fine-tuning datasets (Chapter 19), and backups.

## 4. Minimisation and residency in LLM systems

**Minimise at every hop:**
- **Prompts:** send the fields the task needs. Claims triage needs the diagnosis, amounts and dates, not the phone number or address. Pseudonymise identifiers that the model only needs to keep track of ("Patient A").
- **Retrieval:** permission-filtered (Chapter 17), so an adjuster's assistant retrieves only their region's claims.
- **Telemetry:** metadata plus redacted text, with content capture off by default (Chapter 28's tested redaction).
- **Eval and red-team sets:** masked before they leave production (Chapter 27), with labels kept separate from identities.
- **Fine-tuning data:** de-identified, with provenance recorded. Remember that a model trained on personal data can't easily "forget" one person (Chapter 19).

**Residency.** Chapter 08 established Sahyadri's constraint: processing in an Indian region, inside its own tenant, with no public endpoints. For hosted models, that means a regional deployment where the model is actually available (Chapter 08 found South India for some models, and Central India not listed ⚠ Verify). The self-hosted fallback (Chapters 20 and 32) keeps data inside the tenant by design. Sector rules may add their own localisation requirements (§2).

## 5. Retention and deletion, tested

**Core idea:** a retention schedule says how long each copy lives. A deletion process proves that a person's data can be removed from every live copy. Both need testing, because copies multiply silently.

**The experiment.** We created 40 fictional policyholders with names, policy numbers, phone numbers and diagnoses, and populated the stores a typical pilot accumulates: a claims database, a vector store (text plus embeddings), an answer cache, a week of debug-mode telemetry with unredacted queries, an eval set built from production questions, a reviewer's spreadsheet export, and a nightly vector-store backup. Then we processed 10 erasure requests for people who appeared in several stores.

| Store | Copies before (10 people) | After **naive** deletion (5 people) | After **lineage** deletion (5 people) |
|---|---|---|---|
| Claims DB | 10 | 0 | 0 |
| Vector store | 10 | 0 | 0 |
| Answer cache | 20 | **10** | 0 |
| Telemetry logs | 10 | **5** | 0 |
| Eval set | 10 | **5** | 0 |
| Spreadsheet exports | 10 | **5** | 0 |
| Vector backup | 10 | **5** | **5** |

(Naive deletion means deleting from the system of record and the vector store. Lineage deletion means every write was registered against the person's ID, and deletion walked that register. Residual copies were counted by searching each store for the person's name, policy number or phone number.)

**What this shows:**
- **Naive deletion left the person's data in five stores.** None of them was exotic. They're the normal by-products of building and running an AI system.
- **A lineage register cleared every live store,** because each write recorded where it went. Build it from the start: retrofitting lineage after six months of pilot data is miserable.
- **Backups remain.** Immutable backups can't usually be edited. The common practice is to put the data beyond use, never restore it into live systems without re-applying deletions, and let it expire on a short, documented schedule ⚠ Verify the acceptable approach with counsel.
- **Fix the sources as well as the deletions:** debug-mode logging with raw queries shouldn't exist in production (Chapter 28). Eval sets should be masked at creation. Reviewer exports should expire.

**Embeddings are personal data.** We removed all the text from the vector store, leaving only vectors with random IDs, then searched by name:

| Query (vectors only, 40 people) | Correct person's record ranked first |
|---|---|
| "claim note for {full name}" | **40/40** |
| "{full name}" | **40/40** |
| "{first name} admitted for {diagnosis}" | 35/40 |

A vector index of personal records, with no text attached, still identifies people. So vectors fall under access control, rights requests and deletion, exactly like the source text. *(Our test: 40 short synthetic notes, multilingual-e5-large. With more people and similar names, accuracy will be lower, but the point stands.)*

**A retention schedule for Sahyadri** (illustrative; the periods are the customer's decision, set with counsel and sector rules):

| Data | Retention | Basis | Deletion mechanism |
|---|---|---|---|
| Claim documents and extracted fields | Per Sahyadri's records policy | Claims and regulatory requirements | Lineage-driven, from the system of record outward |
| Vector store chunks | Same as the source document; re-indexed on change | Purpose: retrieval | By doc ID, via lineage |
| Telemetry (metadata, redacted text) | Per the security-log requirements (§2) ⚠ Verify | Security and operations | Time-based expiry |
| Full content traces (if enabled) | Short (days) | Debugging, approved cases only | Time-based expiry |
| Eval sets | While in use; masked | Quality assurance | Versioned; removal on request via lineage |
| Caches | Hours to days | Performance | TTL, plus invalidation on deletion |
| Backups | Short rotation | Recovery | Expiry; deletions re-applied on restore |

## 6. Vendors, model providers and audit logs

**Provider data terms (read this session; verify each customer's actual contract):**
- **Azure (Foundry / Azure OpenAI):** prompts and completions "are NOT used by providers of Models sold by Azure to improve their models or services." Customers "may apply to modify abuse monitoring," but "For models made available on or after November 1, 2026, Modified Abuse Monitoring will no longer be available" ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/responsible-ai/openai/data-privacy), updated Jun 2026). Check what that means for a model you plan to deploy.
- **OpenAI API:** "data sent to the OpenAI API is not used to train or improve OpenAI models"; "abuse monitoring logs are generated for all API feature usage and retained for up to 30 days"; zero data retention is "subject to prior approval" ([OpenAI](https://developers.openai.com/api/docs/guides/your-data)).
- **Anthropic API:** "For Anthropic API users, we automatically delete inputs and outputs on our backend within 30 days of receipt or generation," with listed exceptions. ZDR is available "subject to Anthropic's approval" and "reviewed and applied on a per-organization basis" ([privacy.claude.com, retention](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data); [ZDR](https://privacy.claude.com/en/articles/8956058-i-have-a-zero-data-retention-agreement-with-anthropic-what-products-does-it-apply-to)).

**What to check in every vendor review:** whether data is used for training (default and opt-outs); retention, including abuse monitoring; processing regions; sub-processors; security certifications (SOC 2, ISO 27001); breach notification terms; deletion on contract end; and the DPA's allocation of fiduciary and processor roles.

**Audit logs** answer "who accessed which person's data, when, and why". Log access to claims and retrieval of personal records by user identity (Chapter 09), keep these logs separate from debug telemetry, protect them from tampering, and retain them per the security requirements. For agents, log which tool accessed which record on whose behalf (Chapter 25).

## 7. Governance: assessments and the sign-off pack

**Impact assessment.** Significant Data Fiduciaries must "carry out impact assessments". Many organisations run them for any new AI processing anyway. Whether or not your customer is designated an SDF (the government designates them ⚠ Verify Sahyadri's status), a short assessment structures the conversation: purpose, necessity, data categories, flows, risks to individuals (wrong decisions, leaks, bias, Chapter 29), mitigations, residual risk, and the owner.

**The compliance sign-off pack:**
1. The data-flow diagram and data inventory (§3).
2. The purpose and legal-basis analysis (from counsel), with consent-notice changes if needed.
3. The minimisation design per hop (§4).
4. The residency design and provider terms (§§4 and 6).
5. The retention schedule and deletion process, with **test evidence** (§5).
6. Rights-request handling within 90 days: access, correction, erasure, including vectors.
7. The breach runbook (who notifies whom, how fast; Chapter 32's incident process).
8. Audit logging.
9. AI governance: the system card, guardrails and human oversight (Chapter 29); security review results (Chapter 30).
10. Open risks with owners and dates.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Deletion design | **A lineage register from day one** | Find-and-delete by search later | Always | Never | Copies left in 5 of 7 stores |
| Vector stores | **Treat embeddings as personal data** | Treat vectors as anonymous | Always | Never | 40/40 re-identification by name |
| Prompts | **Minimised, pseudonymised fields** | Whole records | Most tasks | Tasks that genuinely need identity (e.g. a letter to the customer) | Unnecessary disclosure to processors |
| Telemetry content | **Redacted metadata by default** | Full content | Default | Approved debugging with short retention | Raw PII in logs |
| Provider | **Regional deployment with reviewed terms (or self-hosted)** | Global endpoint | Regulated data, localisation rules | Non-personal, non-regulated data | Residency breach |
| Legal interpretation | **Counsel decides; FDE provides facts** | FDE interprets the law | Always | Never | Confident engineering answers to legal questions |

## Sahyadri Mutual: Farah's sign-off meeting

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 8, alongside Vikram's security review (Chapter 30) and ahead of the G3 gate. Farah Shaikh, the Chief Compliance Officer, has asked for a 90-minute session with Sahyadri's legal counsel, Vikram (CISO), Deepak and you. She opens: "Show me where every policyholder's data goes, how long it stays, and how we'd delete it."

**What you walk through:**
- **The data-flow diagram** (§3) with an inventory of 11 stores, including two your team found only while preparing: a reviewer spreadsheet export from the pilot and a debug log from week 4. Both have since been deleted, and the debug mode was removed.
- **Minimisation per hop:** triage prompts carry pseudonymised IDs, diagnosis codes, amounts and dates, and no phone numbers or addresses. A test asserts that no identifier patterns appear in model requests.
- **Residency and terms:** the hosted model runs in South India under Sahyadri's Azure agreement. The self-hosted fallback stays in-tenant (Chapter 32). Counsel takes an action to confirm the abuse-monitoring position for the deployed model, given the change in Microsoft's terms.
- **A live deletion demonstration:** you file a test erasure request for a seeded fictional policyholder. The lineage-driven process removes them from the claims mirror, vector store, caches, eval set and logs, and the verification scan shows zero live copies. Backups expire within the documented rotation and are never restored without replaying deletions.
- **The embeddings finding:** Farah hadn't expected vectors to count as personal data. After seeing the name search, she adds the vector store to the rights-request procedure.

**Farah's decisions:** consent-notice wording to be reviewed by counsel for AI-assisted claims processing, with rollout gated on it; rights requests to include the AI stores within the 90-day window; an impact assessment filed for the triage workflow; a quarterly deletion test, with a report to her. She signs off on the data-protection design with those conditions. Her other G3 condition, the guardrail rates, comes to the week-9 review (Chapter 29).

## Build spec: A compliance checklist and data-flow diagram for your deployment

- **Goal:** produce the evidence a compliance officer needs for your Chapter 16–32 system, including a tested deletion process.
- **Stack:** your system; Python 3.12; Mermaid for diagrams; your Chapter 28 telemetry; a lineage table (Postgres or SQLite).
- **Requirements:**
  1. A data inventory (YAML or a spreadsheet): every store, its categories, purpose, region, access, encryption, retention, deletion mechanism, and whether it leaves the tenant.
  2. A data-flow diagram (Mermaid) with trust boundaries and processors.
  3. A lineage register: every write of personal data records (subject_id, store, key).
  4. Erasure and access workflows: export everything about a subject, and delete everything about a subject, with a verification scan across all stores (including vectors) and a report.
  5. Minimisation tests: no identifier patterns in model requests or telemetry.
  6. A vendor review sheet for your model provider (training use, retention, regions, ZDR, sub-processors, certifications), with links and the dates read.
  7. A compliance checklist mapping each DPDP principle (and the relevant sector rules) to your controls and evidence.
- **Acceptance criteria:**
  - [ ] The inventory covers caches, logs, eval sets, exports and backups
  - [ ] An erasure test on seeded subjects shows zero residual copies in live stores; backups handled by a documented policy
  - [ ] Vector identifiability tested and documented
  - [ ] Minimisation tests in CI
  - [ ] A checklist with an owner for every open item, and the "confirm with counsel" items flagged
- **Stretch:** an automated quarterly deletion drill; a retention job that expires data per the schedule and reports what it removed.

**Hand this to your coding agent:**
```text
Add privacy/ to my AI system (Python 3.12). lineage.py: a table lineage(subject_id, store, key, written_at) and a
record(subject_id, store, key) helper called by every writer (claims mirror, vector upsert, cache set, eval-case export,
reviewer export, any log that holds identifiers). subject_ops.py: export(subject_id) gathers all records via lineage;
erase(subject_id) deletes per store (SQL rows, vector IDs, cache keys, eval cases, export rows) and writes an audit entry;
verify(subject_id, identifiers) scans every store's text fields for name/policy/phone patterns and reports residual counts.
tests/: seed 20 fake subjects across all stores, erase 5, assert verify() == 0 for live stores; assert that model requests
and telemetry contain no identifier patterns (regex) for a sample run. inventory.yaml template (store, categories, purpose,
region, access, encryption, retention, deletion, leaves_tenant). docs/dfd.md with a Mermaid data-flow diagram.
```

## Mental game

Compliance conversations go best when you neither minimise the law nor pretend to be a lawyer. Bring facts: where data goes, what you minimise, how deletion is tested. Mark clearly the questions that need counsel. Compliance officers spend their days with teams who can't answer "where are all the copies?". The FDE who can, with a diagram and a test report, becomes the person they want on every AI project.

## Interview corner

1. **"How do you handle PII in an LLM system for an Indian bank?"**
   *Testing:* law plus engineering.
   *Outline:* DPDP roles (the bank is the fiduciary; you and the provider are processors under DPAs); purpose and consent reviewed by counsel; RBI requirements (payment data stored in India per the 2018 circular; FREE-AI expectations; verify the current directions); a data inventory and flow diagram; minimised and pseudonymised prompts; a regional or self-hosted model; redacted telemetry; permission-filtered retrieval; embeddings treated as personal data; lineage-based deletion and 90-day rights handling; audit logs; vendor terms (training use, retention, ZDR); a breach runbook.

2. **"A customer asks you to delete all their data. What does your system need to do?"**
   *Testing:* deletion realism.
   *Outline:* find every copy via a lineage register (system of record, vectors, caches, logs, eval sets, exports, fine-tune data); delete and verify with a scan; handle backups by policy (beyond use, expiry, re-apply on restore); record an audit entry; respond within the required period (90 days under the DPDP Rules). Ours: naive deletion missed 5 of 7 stores.

3. **"Are embeddings personal data?"**
   *Testing:* LLM-specific privacy.
   *Outline:* if they're derived from personal data and can be linked back to a person, treat them as such; our test re-identified 40/40 from vectors alone by name query; apply access control, rights and deletion to vector stores.

4. **"What do you check in a model provider's terms?"**
   *Testing:* vendor diligence.
   *Outline:* training use (default and opt-outs), retention including abuse monitoring (e.g. up to 30 days at some providers), ZDR availability and scope, regions, sub-processors, certifications, breach terms, deletion at contract end, the DPA; read and date them, because they change (e.g. Microsoft's Nov 2026 modified-abuse-monitoring change).

5. **"What's the difference between a Data Fiduciary and a Data Processor?"**
   *Testing:* fundamentals.
   *Outline:* the fiduciary decides why and how data is processed; the processor processes on its behalf; obligations differ, and the contract (DPA) records the roles; in a typical FDE engagement, the customer is the fiduciary.

6. **"What would you put in front of a compliance officer before go-live?"**
   *Testing:* the evidence pack.
   *Outline:* the data-flow diagram and inventory, the purpose and consent analysis from counsel, minimisation, residency and provider terms, the retention schedule, deletion test evidence, rights handling, the breach runbook, audit logs, AI governance artefacts, and open risks with owners.

## Checklist

- [ ] I can state the DPDP basics (roles, principles, rights within 90 days, breach notice, penalties, phased Rules) from primary sources.
- [ ] I check sector rules (IRDAI, RBI) with the customer's compliance team rather than assuming.
- [ ] My inventory and data-flow diagram include caches, logs, eval sets, exports and backups.
- [ ] Prompts, telemetry and eval sets are minimised and tested for identifiers.
- [ ] A lineage register drives export and deletion, and deletion is verified by a scan, including vectors.
- [ ] Provider terms are reviewed, dated and linked; DPAs record the roles.
- [ ] Legal interpretations are flagged for counsel.

## Key takeaways

- **The DPDP Act (2023) and Rules (notified 14 Nov 2025, 18-month phased compliance)** set roles, principles, rights (90-day responses), breach notification and penalties of up to ₹250 crore.
- **Sector regulators add requirements** (IRDAI security and log rules, RBI's payment-data localisation). Verify them against primary texts with the customer.
- **AI systems multiply copies of personal data.** Inventory every store, including the forgotten ones.
- **Naive deletion fails:** 5 of 7 stores still held the data. Lineage from day one fixes the live stores, and backups need a policy.
- **Embeddings are personal data:** 40/40 re-identification from vectors alone.
- **Minimise at every hop,** keep data in-region (or in-tenant), and read and date provider terms.
- **Bring facts, flag legal questions,** and arrive at sign-off with test evidence.

## Answers to "Pause and think"

This chapter's checks are in the Interview corner. Try question 2 aloud for your own system: list every store before reading the outline.

## What's next

Part IV ends here. Part V starts with Chapter 34, the AI system design framework: a repeatable way to design an AI system end to end, from requirements and constraints through architecture, evaluation, safety, cost and operations, bringing together everything in Parts II–IV.

## Sources

- [PIB, "DPDP Rules, 2025 Notified: A Citizen-Centric Framework for Privacy Protection and Responsible Data Use" (17 Nov 2025)](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf): notification date, enactment date, 18-month phasing, principles, definitions, consent, rights and the 90-day response, breach notice, SDF duties, penalties. Read this session (PDF text extracted locally).
- DPDP Act 2023 official text (MeitY / India Code): ⚠ unverified link (the official PDFs returned 403 this session; the PIB document lists the MeitY URL `meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf`).
- [Deloitte, "IRDAI tightens cyber net"](https://www.deloitte.com/in/en/services/consulting/services/risk-regulatory-forensic/irdai-tightens-cyber-net.html) and [Lexplosion](https://lexplosion.in/?p=137774): summaries of IRDAI log-retention and localisation provisions. ⚠ unverified link (found via search; summaries, not the IRDAI text).
- [RBI, "Storage of Payment System Data" (Apr 2018)](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=11244) and [RBI FAQ](https://rbi.org.in/commonman/English/scripts/FAQs.aspx?Id=2995): payment data stored in India; deletion abroad within one business day or 24 hours. ⚠ unverified link (found via search).
- [Microsoft Learn, "Data, privacy, and security for Azure OpenAI / Foundry"](https://learn.microsoft.com/en-us/azure/ai-foundry/responsible-ai/openai/data-privacy): no training use; modified abuse monitoring and its Nov 2026 change. Read this session (updated Jun 2026).
- [OpenAI, "Your data"](https://developers.openai.com/api/docs/guides/your-data): no training by default; abuse-monitoring logs up to 30 days; ZDR by approval. Read this session.
- [Anthropic Privacy Center, data retention](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data) and [ZDR](https://privacy.claude.com/en/articles/8956058-i-have-a-zero-data-retention-agreement-with-anthropic-what-products-does-it-apply-to): API deletion within 30 days; ZDR per organisation. Read this session.
- [GDPR Article 5 (gdpr-info.eu)](https://gdpr-info.eu/art-5-gdpr/): the principles and accountability. Read this session (third-party mirror).
- [EU AI Act implementation timeline](https://artificialintelligenceact.eu/implementation-timeline/): entry into force and application dates. Read this session (updated Aug 2026; a non-official site).
- [AICPA, SOC suite of services](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2): SOC and the five trust services categories; the proposed 2027 criteria. Read this session.
- **Measurements (this session, Apple M4):** 40 synthetic fictional policyholders across seven stores (SQLite claims table, vector store with e5 embeddings and text, answer cache, debug telemetry, eval set, reviewer export, backup snapshot); 10 erasure requests (5 naive, 5 lineage-driven); residual copies counted by regex on name, policy number and phone. Identifiability: text removed, vectors kept with random IDs, top-1 retrieval for three query forms using multilingual-e5-large.
