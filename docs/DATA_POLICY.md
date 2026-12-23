# Source and data policy

`myai-policy` exists to make Malaysian AI governance easier to inspect and verify. That requires clear rules about what is included, how it is sourced, and what the project does **not** claim.

## Primary sources and provenance

- Every instrument in `src/myai_policy/register.json` has at least one HTTPS source URL and a `last_verified` date.
- Official government, regulator, gazette, ministry, and official programme publications are preferred. Secondary sources may be used only to locate a primary source or for clearly labelled context.
- `myai-policy verify` checks all unique source URLs. During the 2026-12-23 verification, 42 unique URLs were checked: 39 were reachable, 3 were bot-blocked (`HTTP 403` on BNM pages), and 0 were broken.
- Bot protection (`HTTP 401`, `403`, or `429`) is reported separately and is **not** treated as a broken link. Connection failures, TLS failures, timeouts, and `404` responses are treated as failures.

## No redistribution of source documents

The project does not redistribute copies of copyrighted regulator, government, or third-party documents. The register contains:

- bibliographic metadata and links;
- short factual summaries and key points written for this project;
- short attributed quotations where needed;
- status and legal-effect classifications.

The source documents remain subject to their own copyright and terms. Always open the primary source before relying on a summary.

## Status and legal effect

The register separates **publication status** from **legal effect**:

- `status` describes whether an instrument is final, proposed, a closed consultation, or announced.
- `legal_effect` distinguishes binding law, subsidiary legislation, regulatory guidance, voluntary guidance, proposed law or guidance, national policy, and non-binding statements.

Only instruments with a final status can carry obligations. Proposed instruments, closed consultations, and announcements are kept in the watchlist. This distinction is enforced by the validator and tests.

## Accuracy, corrections, and disputes

- Instruments marked `proposed`, `closed_consultation`, or `announced` are **not law** and must not be read as current legal requirements.
- Dates with `month` or `year` precision are intentionally not converted into exact days.
- Entries describe the register **as of** the date recorded at the top of the register and in each `last_verified` field. Rules and links change.
- If an entry is wrong or out of date, open an issue using the **Data correction** template with the primary source URL and the relevant date. Corrections are welcome.
- Legal-effect disagreements are resolved against the primary source and, where wording is ambiguous, recorded conservatively.

## Not legal advice

This project is a navigator and readiness aid. It summarises public sources and does not replace the instruments, their guidelines, or advice from qualified Malaysian counsel. Checklist output is a prompt for review, not a legal opinion, certification, or compliance determination.

## Licensing

The project code and the structured register data are released under the MIT License. The policy above explains how third-party source material is treated; it does not grant rights to third-party documents.
