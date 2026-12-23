# Malaysia AI compliance checklist

Register as of **2026-12-23**. Profile: **fintech**.

Triggers: `automated_decisions, cross_border, financial, large_scale, personal_data, uses_ai`

> **Not legal advice.** This register is a navigator and readiness aid, not legal advice. It summarizes public sources and does not replace the instruments themselves or advice from qualified Malaysian counsel. Entries marked proposed, closed_consultation or announced are not law.

## Required (10)

### 1. Establish a lawful basis and limit processing to notified purposes

- **Instrument:** PDPA 2010 (`pdpa-2010`)
- **Legal basis:** ss.6, 7 and 40
- **Requirement:** Identify the purpose of processing personal data and ensure it is lawful, directly related, adequate and not excessive. Process sensitive personal data only with explicit consent or another statutory condition.
- **Source:** [JPDP: Personal Data Protection Act 2010](https://www.pdp.gov.my/en/akta/pdp-act-2010-en/)

Checklist:

- [ ] Map each AI use case to the personal data it processes and its purpose.
- [ ] Record whether processing relies on consent or another basis under the PDPA.
- [ ] Check whether sensitive personal data is involved and, if so, obtain explicit consent or identify the applicable statutory condition.
- [ ] Review whether using a vendor's AI model reuses customer data for any purpose beyond the notified processing.

### 2. Give clear privacy notices covering AI-driven processing

- **Instrument:** PDPA 2010 (`pdpa-2010`)
- **Legal basis:** s.7; ADMP Guideline para 10.2.3
- **Requirement:** Provide clear and accessible written notice of the purposes for which personal data is collected and used. Where AI supports automated decision-making or profiling, explain the use of AI in concise terms and how the outcome affects the individual.
- **Source:** [JPDP: Personal Data Protection Act 2010](https://www.pdp.gov.my/en/akta/pdp-act-2010-en/)

Checklist:

- [ ] Review your notice for whether it mentions AI, automated decision-making, profiling, recommendations or personalised outputs.
- [ ] List the categories of personal data used and the third parties or AI service providers involved.
- [ ] Update the notice before deploying a new AI purpose not covered by the existing notice.
- [ ] Make the notice easy to find and understand, without excessive technical detail.

### 3. Apply security safeguards to personal data and cover processors

- **Instrument:** PDPA Amendment 2024 (`pdpa-amendment-2024`)
- **Legal basis:** ss.5(1a), 9 (as amended)
- **Requirement:** Take practical steps to protect personal data from unauthorised access, use, modification, loss or disclosure. Data processors must also comply with the Security Principle, so contracts and vendor controls need to reflect that duty.
- **Source:** [Act A1727 (PDF)](https://pdp.gov.my/wp-content/uploads/2024/11/Act-A1727.pdf)

Checklist:

- [ ] Include data-security terms in contracts with AI vendors, processors and cloud providers.
- [ ] Apply access controls, encryption and logging to data used for training, fine-tuning, prompts and retrieval.
- [ ] Prevent staff from submitting personal data to unauthorised external AI tools or APIs.
- [ ] Test security measures and maintain incident-response procedures.

### 4. Retain personal data only as long as necessary

- **Instrument:** PDPA 2010 (`pdpa-2010`)
- **Legal basis:** s.10
- **Requirement:** Do not keep personal data longer than necessary for the purpose or as required by law, and take reasonable steps to destroy or permanently delete it when no longer needed.
- **Source:** [JPDP: Personal Data Protection Act 2010](https://www.pdp.gov.my/en/akta/pdp-act-2010-en/)

Checklist:

- [ ] Set retention periods for prompts, logs, training data, evaluation data and model outputs.
- [ ] Check whether vendors retain data for model training, abuse monitoring or backups and whether that can be configured.
- [ ] Document and operate deletion or anonymisation procedures, including for backups and caches.
- [ ] Ensure contracts state retention periods and return or disposal obligations.

### 5. Operate data-subject access, correction and objection processes

- **Instrument:** PDPA 2010 (`pdpa-2010`)
- **Legal basis:** Part II of Act 709.
- **Requirement:** Handle data-access, correction and related requests under the PDPA, including where personal data is used or generated through AI systems.
- **Source:** [JPDP: Personal Data Protection Act 2010](https://www.pdp.gov.my/en/akta/pdp-act-2010-en/)

Checklist:

- [ ] Provide a clear channel for access, correction and other data-subject requests.
- [ ] Check whether you can locate personal data derived from prompts, outputs, logs or retrieved context.
- [ ] Verify and correct inaccurate personal data and address recurring sources of inaccuracy.
- [ ] Train staff and vendors to escalate AI-related requests.

### 6. Appoint a Data Protection Officer where thresholds are met

- **Instrument:** PDPA Amendment 2024 (`pdpa-amendment-2024`)
- **Legal basis:** s.12A (in force 1 June 2025); DPO Guideline (25 February 2025), para 4.2
- **Requirement:** Appoint one or more DPOs if processing involves personal data of more than 20,000 data subjects, sensitive personal data (including financial information) of more than 10,000 data subjects, or regular and systematic monitoring of personal data.
- **Source:** [Act A1727 (PDF)](https://pdp.gov.my/wp-content/uploads/2024/11/Act-A1727.pdf)

Checklist:

- [ ] Count data subjects across systems, not per database, to test the 20,000 and 10,000 thresholds.
- [ ] Check whether sensitive personal data, including financial information, is processed for more than 10,000 data subjects.
- [ ] Assess whether AI monitoring, analytics or tracking amounts to regular and systematic monitoring.
- [ ] If a DPO is required, appoint one, publish contact details, give them access to senior management and involve them in AI projects and DPIAs.

### 7. Prepare for data-portability requests

- **Instrument:** PDPA Amendment 2024 (`pdpa-amendment-2024`)
- **Legal basis:** s.43a (in force 1 June 2025)
- **Requirement:** A data subject may, by written electronic notice, request transmission of their personal data to another data controller, subject to technical feasibility and compatibility of data format. Transmission must be completed within the prescribed period.
- **Source:** [Act A1727 (PDF)](https://pdp.gov.my/wp-content/uploads/2024/11/Act-A1727.pdf)

Checklist:

- [ ] Identify machine-readable export formats for data held in AI-adjacent systems.
- [ ] Assess technical feasibility and format compatibility before responding to a request.
- [ ] Set an internal process for receiving electronic requests and completing transmissions within the applicable period.
- [ ] Protect the security, confidentiality and integrity of exported data.

### 8. Notify personal data breaches and keep a breach register

- **Instrument:** PDPA Amendment 2024 (`pdpa-amendment-2024`)
- **Legal basis:** s.12B (in force 1 June 2025); DBN Guideline (25 February 2025), paras 7.1, 9.1, 14.1
- **Requirement:** Notify the Commissioner within 72 hours after becoming aware of a notifiable personal data breach, notify affected individuals no later than 7 days after that notification, and keep breach records for at least two years.
- **Source:** [Act A1727 (PDF)](https://pdp.gov.my/wp-content/uploads/2024/11/Act-A1727.pdf)

Checklist:

- [ ] Update incident-response playbooks to include AI-specific scenarios such as data leakage through prompts, retrieval or vendor systems.
- [ ] Ensure vendors and processors must notify you promptly so the 72-hour clock can be met.
- [ ] Prepare notification templates for the Commissioner and affected individuals.
- [ ] Keep a breach register, including non-notifiable incidents, for at least two years.

### 9. Assess and safeguard cross-border transfers

- **Instrument:** PDPA 2010 (`pdpa-2010`)
- **Legal basis:** s.129; CBPDT Guideline (29 April 2025)
- **Requirement:** Ensure any transfer of personal data outside Malaysia satisfies a section 129 condition, with due diligence on the recipient and appropriate safeguards and records.
- **Source:** [JPDP: Personal Data Protection Act 2010](https://www.pdp.gov.my/en/akta/pdp-act-2010-en/)

Checklist:

- [ ] Map where AI vendors store and process data, including remote access from outside Malaysia.
- [ ] Identify the section 129 basis for each transfer and record it.
- [ ] Conduct due diligence on the recipient and jurisdiction and put contractual safeguards and transfer terms in place.
- [ ] Cover onward transfers and review them when the vendor or subprocessor changes.

### 10. Carry out and maintain a DPIA for high-risk processing

- **Instrument:** DPIA Guideline 2026 (`pdpa-dpia-guideline-2026`)
- **Legal basis:** DPIA Guideline (30 April 2026), paras 7.5-7.6, 11.2 and 12.1; ADMP Guideline para 6.1
- **Requirement:** Carry out a DPIA where processing is likely to result in high risk, including quantitative thresholds or qualitative factors such as automated decision-making and profiling. Report results to senior management, implement mitigations, refresh the DPIA after two years and retain records for at least two years after processing ceases.
- **Source:** [DPIA Guideline (PDF)](https://www.pdp.gov.my/wp-content/uploads/2026/04/Data-Protection-Impact-Assessment-Guideline-DPIA.pdf)

Checklist:

- [ ] Screen each AI use case for the 20,000 personal-data and 10,000 sensitive-data thresholds.
- [ ] Screen qualitative factors, including automated decision-making or profiling that may significantly affect individuals.
- [ ] Run a DPIA using the JPDP template or DEICA methodology and document risks and mitigations.
- [ ] Get senior management sign-off, track mitigation actions and schedule review at least every two years or on material change.
- [ ] Retain the DPIA and supporting records for at least two years after the processing ends.

## Recommended (6)

### 1. Embed data protection by design in AI systems

- **Instrument:** Data Protection by Design Guideline 2026 (`pdpa-dpbd-guideline-2026`)
- **Legal basis:** DPbD Guideline (30 April 2026)
- **Requirement:** Build data-protection safeguards into the design of systems and AI features, including minimisation, access control and retention by default.
- **Source:** [DPbD Guideline (PDF)](https://www.pdp.gov.my/wp-content/uploads/2026/04/Data-Protection-By-Design-Guideline-DpbD.pdf)

Checklist:

- [ ] Include privacy requirements in design reviews and AI use-case approval.
- [ ] Collect and prompt with the minimum personal data needed for the purpose.
- [ ] Set secure defaults for logging, retention and sharing.
- [ ] Document design decisions and link them to the DPIA.

### 2. Govern automated decision-making and profiling involving individuals

- **Instrument:** ADMP Guideline 2026 (`pdpa-admp-guideline-2026`)
- **Legal basis:** ADMP Guideline (30 April 2026), paras 5-7 and 10.2
- **Requirement:** Where automated decision-making or profiling may have legal or significant effects on individuals, involve the DPO, carry out a DPIA, explain AI use in privacy notices, mitigate over-reliance, train staff and provide competent human reviewers. AI must not be the sole factor in decisions concerning a data subject.
- **Source:** [ADMP Guideline (PDF)](https://www.pdp.gov.my/wp-content/uploads/2026/04/Automated-Decision-Making-And-Profiling-Guideline-ADMP.pdf)

Checklist:

- [ ] Inventory automated decisions and profiling, including credit, hiring, pricing, access to services and content decisions.
- [ ] Assess whether each meets the ADMP threshold of legal or significant effects.
- [ ] Involve the DPO and carry out a DPIA.
- [ ] Disclose AI use in the privacy notice and explain how individuals can exercise their rights.
- [ ] Assign trained human reviewers and ensure AI is not the sole factor in decisions about individuals.
- [ ] Train relevant personnel on risk assessment, compliance and the limitations of the AI system.

### 3. Apply the AIGE seven principles and governance practices

- **Instrument:** AIGE 2024 (`aige-2024`)
- **Legal basis:** AIGE (20 September 2024)
- **Requirement:** Use AIGE as a voluntary baseline for responsible AI governance, covering principles, human oversight, risk management and stakeholder engagement.
- **Source:** [AIGE overview and principles (AI Malaysia Berhad)](https://ai.gov.my/governance/)

Checklist:

- [ ] Map your AI use cases against the seven AIGE principles.
- [ ] Assign accountable owners and human-oversight arrangements for each AI system.
- [ ] Include AI risks in enterprise risk management and internal policies.
- [ ] Record how stakeholder concerns and affected groups are considered.

### 4. Use AICE to operationalise ethical AI practices

- **Instrument:** AI Code of Ethics (AICE) (`aice-2026`)
- **Legal basis:** AICE (July 2026)
- **Requirement:** Apply the voluntary AICE across the AI lifecycle to translate AIGE principles into practical, consistent and accountable practices.
- **Source:** [AICE page and download form](https://ai.gov.my/governance/ai-code-of-ethics-aice)

Checklist:

- [ ] Adopt AICE internally or map existing AI ethics practices to it.
- [ ] Cover design, development, deployment and use of AI systems.
- [ ] Review AICE periodically as it is updated.
- [ ] Keep voluntary adoption separate from mandatory legal compliance.

### 5. Apply existing BNM expectations to AI use

- **Instrument:** BNM AI Feedback Statement 2026 (`bnm-ai-feedback-statement-2026`)
- **Legal basis:** BNM AI Feedback Statement (19 November 2026); existing BNM technology risk, outsourcing, governance and consumer-protection expectations
- **Requirement:** BNM is not introducing AI-specific regulation at this stage. Financial institutions should apply existing governance, technology-risk, outsourcing, data and consumer-protection expectations to AI, and monitor further BNM clarity.
- **Source:** [BNM: feedback statement announcement](https://www.bnm.gov.my/news/feedback-statement-artificial-intelligence-ai-in-the-malaysian-financial-sector/)

Checklist:

- [ ] Cover AI in board-approved technology and operational risk frameworks.
- [ ] Include AI vendors in outsourcing and third-party risk management.
- [ ] Assess customer-outcome risks such as unfair treatment, errors and lack of explainability.
- [ ] Maintain AI inventory, validation, monitoring and incident-response records.
- [ ] Track future BNM publications for progressive clarity.

### 6. Consider the ASEAN AI Governance and Ethics Guide for regional alignment

- **Instrument:** ASEAN AI Governance Guide (`asean-ai-governance-guide-2024`)
- **Legal basis:** ASEAN Guide on AI Governance and Ethics (1st Edition, 2 February 2024)
- **Requirement:** Use the voluntary regional guide to align AI policies across ASEAN operations, while continuing to comply with Malaysian law.
- **Source:** [ASEAN Guide on AI Governance and Ethics (PDF, 1st edition)](https://asean.org/wp-content/uploads/2024/02/ASEAN-Guide-on-AI-Governance-and-Ethics_beautified_201223_v2.pdf)

Checklist:

- [ ] Compare group AI policies with the ASEAN guide's principles and implementation guidance.
- [ ] Identify where other ASEAN markets impose additional requirements.
- [ ] Treat the guide as context, not as a substitute for Malaysian law.

## Watchlist — proposed, not law (3)

- **Public Consultation Paper No. 1/2026: Artificial Intelligence (AI) and Personal Data Protection Framework** — `closed_consultation` / `proposed_guidance` (2026-10-05). [Source](https://pdp.gov.my/ppdpv1/wp-content/uploads/2026/10/Public_Consultation_Paper_No_1_2026_Personal_Data_Protection_Framework.pdf)
- **Proposed AI Governance Bill (public consultation)** — `proposed` / `proposed_law` (2026-07-10). [Source](https://upc.mpc.gov.my/view-consultation/264)
  - Not tabled in Parliament as of 23 December 2026. The government has signalled a target to table it in the first quarter of 2027; timing can change.
- **Discussion Paper on Artificial Intelligence in the Malaysian Financial Sector** — `closed_consultation` / `proposed_guidance` (2025-08-05). [Source](https://www.bnm.gov.my/news/discussion-paper-on-artificial-intelligence-in-the-malaysian-financial-sector/)

---

A navigator and readiness aid, not legal advice. Verify sources before relying on an entry.
