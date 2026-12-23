# myai-policy

[![tests](https://github.com/Adeeb5/myai-policy/actions/workflows/ci.yml/badge.svg)](https://github.com/Adeeb5/myai-policy/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/myai-policy.svg)](https://pypi.org/project/myai-policy/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A machine-readable, source-linked register of **Malaysia's AI governance instruments**, with:

- a small CLI for searching instruments and building an obligation checklist;
- a zero-dependency **MCP server** so assistants can answer with sourced Malaysian AI-governance context;
- a proposed/closed-consultation watchlist that is kept separate from final obligations.

**Register as of 2026-12-23:** 23 instruments, 19 obligations, 5 organisation profiles, 12 triggers.

> **Not legal advice.** This is a navigator and readiness aid. It summarises public sources and does not replace the instruments, their guidelines, or advice from qualified Malaysian counsel. Always open the source link before relying on an entry. Instruments marked `proposed`, `closed_consultation` or `announced` are **not law**.

## Why this exists

Malaysia's AI rules are spread across the PDPA (as amended by Act A1727), JPDP guidelines and consultation papers, Bank Negara Malaysia and Securities Commission materials, AI Malaysia Berhad / Ministry of Digital guidance, and a proposed AI Governance Bill. Most of it is not consolidated into one current, machine-readable view.

`myai-policy` provides a small, auditable dataset:

- every entry has a **source URL** and a `last_verified` date;
- **proposed instruments never appear as obligations** — they go to a watchlist;
- checklist questions are triggered by plain facts about your organisation (for example `automated_decisions`, `cross_border`, `financial`);
- there are **no runtime dependencies** — Python 3.11+ standard library only.

## Trust and provenance

- **Open source:** MIT licensed; no runtime dependencies; Python 3.11+ standard library only.
- **Sourced and dated:** every register entry has a primary source URL and a `last_verified` date. The 2026-12-23 check found 42 unique source URLs: 39 reachable, 3 bot-blocked (not broken), 0 broken.
- **Proposed is not law:** proposed instruments and closed consultations stay on a watchlist and can never carry obligations; the validator and tests enforce this.
- **No redistribution:** the project links to and summarises public documents rather than redistributing copyrighted source texts. See the [source and data policy](docs/DATA_POLICY.md).
- **Tested and reviewed:** CI runs on Python 3.11, 3.12 and 3.13; report vulnerabilities through the [security policy](SECURITY.md); corrections are welcome through the issue templates.
- **Not legal advice:** checklist output is a review prompt, not a legal opinion or certification.

## Quickstart

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install myai-policy
myai-policy validate
myai-policy list
myai-policy show pdpa-dpo-guideline-2025
myai-policy checklist --profile startup
```

From a source checkout, install in editable mode instead: `pip install -e .`

Example: a fintech startup building credit-assessment AI gets a checklist that adds the DPO, DPIA, ADMP and BNM sections:

```bash
myai-policy checklist --profile fintech --trigger automated_decisions --markdown
```

Without installing the package:

```bash
PYTHONPATH=src python3 -m myai_policy validate
PYTHONPATH=src python3 -m myai_policy list
```

## CLI

| Command | What it does |
|---|---|
| `myai-policy list` | List all instruments; filter with `--status`, `--category`, `--effect`, `--ai-only`, `--query` |
| `myai-policy show ID` | Show one instrument in full, including key points and sources |
| `myai-policy profiles` | List profiles and triggers |
| `myai-policy checklist --profile fintech --trigger automated_decisions` | Build a text checklist (or `--markdown` / `--json`) |
| `myai-policy validate` | Validate register schema, links, dates and references |
| `myai-policy verify` | Opt-in: check all source URLs over the network (`403`/`429` are reported as bot-blocked, not broken) |
| `myai-policy mcp` | Start the MCP server over stdio |

Add `--json` to `list`, `show`, `profiles`, `checklist`, `validate` and `verify` for machine output.

### Profiles and triggers

`uses_ai` is always active because every instrument is presented through the AI lens. Profiles add contextual triggers:

| Profile | Triggers |
|---|---|
| `startup` | `uses_ai`, `personal_data` |
| `enterprise` | `uses_ai`, `personal_data`, `large_scale`, `cross_border` |
| `fintech` | `uses_ai`, `personal_data`, `large_scale`, `cross_border`, `financial` |
| `capital_market` | `uses_ai`, `personal_data`, `cross_border`, `capital_market` |
| `board` | `uses_ai`, `personal_data`, `public_company` |

Available triggers: `uses_ai`, `personal_data`, `sensitive_data`, `large_scale`, `sensitive_scale`, `regular_monitoring`, `automated_decisions`, `cross_border`, `financial`, `capital_market`, `public_company`, `high_risk_processing`.

Profiles are a starting point, not a compliance determination. Use `--trigger` to add facts as they become true.

## Install from source

```bash
git clone https://github.com/Adeeb5/myai-policy.git
cd myai-policy
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
```

## MCP server

The MCP server speaks newline-delimited JSON-RPC 2.0 over stdio and has four tools:

- `search_instruments` — keyword and filter search;
- `get_instrument` — full record for one id;
- `build_checklist` — required steps, recommended steps and watchlist;
- `list_triggers` — available profiles and triggers.

Example configuration for clients that use an `mcpServers` map:

```json
{
  "mcpServers": {
    "myai-policy": {
      "command": "myai-policy",
      "args": ["mcp"]
    }
  }
}
```

If your MCP client does not inherit your shell `PATH`, use the absolute path to the installed executable instead (for example `/path/to/venv/bin/myai-policy`) or use `python -m myai_policy` with argument `mcp`.

Claude Code:

```bash
claude mcp add myai-policy -- myai-policy mcp
```

Codex CLI (`~/.codex/config.toml`):

```toml
[mcp_servers.myai-policy]
command = "myai-policy"
args = ["mcp"]
```

The server does not call the network, store data, or modify anything. It only reads the bundled register.

## What is in the register

| Status | Meaning |
|---|---|
| `final` | Published and in force or operative (includes voluntary guidance and non-binding statements — check `legal_effect`) |
| `proposed` | Published draft or proposed law awaiting a decision |
| `closed_consultation` | Consultation closed; outcome not yet finalised |
| `strategy` | Reserved for strategy-only entries |
| `announced` | Announced but not yet published in detail |

`legal_effect` distinguishes `binding_law`, `subsidiary_legislation`, `regulatory_guidance`, `voluntary_guidance`, `proposed_law`, `proposed_guidance`, `national_policy` and `non_binding_statement`.

### Instruments (as of 2026-12-23)

| id | Instrument | Status | Legal effect | Issued |
|---|---|---|---|---|
| `pdpa-2010` | PDPA 2010 | final | binding_law | 2010-06-10 |
| `pdpa-amendment-2024` | PDPA Amendment 2024 | final | binding_law | 2024-10-17 |
| `pdpa-commencement-2024` | PDPA commencement notice 2024 | final | subsidiary_legislation | 2024-12-24 |
| `pdpa-regulations-2013` | PDPA Regulations 2013 | final | subsidiary_legislation | 2013-11-14 |
| `pdpa-standard-2015` | PDPA Standard 2015 | final | regulatory_guidance | 2015-12-23 |
| `pdpa-dpo-guideline-2025` | DPO Guideline 2025 | final | regulatory_guidance | 2025-02-25 |
| `pdpa-dbn-guideline-2025` | Data Breach Notification Guideline 2025 | final | regulatory_guidance | 2025-02-25 |
| `pdpa-cbpdt-guideline-2025` | Cross-Border Transfer Guideline 2025 | final | regulatory_guidance | 2025-04-29 |
| `pdpa-dpia-guideline-2026` | DPIA Guideline 2026 | final | regulatory_guidance | 2026-04-30 |
| `pdpa-dpbd-guideline-2026` | Data Protection by Design Guideline 2026 | final | voluntary_guidance | 2026-04-30 |
| `pdpa-admp-guideline-2026` | ADMP Guideline 2026 | final | regulatory_guidance | 2026-04-30 |
| `jpdp-ai-pdp-framework-consultation-2026` | Draft AI and Personal Data Protection Framework | closed_consultation | proposed_guidance | 2026-10-05 |
| `aige-2024` | AIGE 2024 | final | voluntary_guidance | 2024-09-20 |
| `aice-2026` | AI Code of Ethics (AICE) | final | voluntary_guidance | 2026-07 |
| `boardroom-primer-2026` | Boardroom Primer | final | voluntary_guidance | 2026-07 |
| `national-ai-action-plan-2026-2030` | National AI Action Plan 2026-2030 | final | national_policy | 2026-07-28 |
| `ai-malaysia-berhad-2026` | AI Malaysia Berhad | final | national_policy | 2026-07-28 |
| `ai-governance-bill-2026` | AI Governance Bill (proposed) | proposed | proposed_law | 2026-07-10 |
| `bnm-ai-discussion-paper-2025` | BNM AI Discussion Paper 2025 | closed_consultation | proposed_guidance | 2025-08-05 |
| `bnm-ai-feedback-statement-2026` | BNM AI Feedback Statement 2026 | final | non_binding_statement | 2026-11-19 |
| `sc-technology-risk-management-2024` | SC Technology Risk Management Guidelines 2024 | final | regulatory_guidance | 2024-08-19 |
| `asean-ai-governance-guide-2024` | ASEAN AI Governance Guide | final | voluntary_guidance | 2024-02-02 |
| `online-safety-act-2025` | Online Safety Act 2025 | final | binding_law | 2025-05-22 |

### Source-link check

`myai-policy verify` checks every unique URL. At the 2026-12-23 verification:

- 42 unique source URLs;
- 39 reachable;
- 3 bot-blocked (`HTTP 403` on BNM pages, which are real pages that reject non-browser clients);
- 0 broken.

Government sites change URLs and sometimes block automated clients. Re-run `verify` before relying on a link, and update the register with a pull request.

## Register format

The data lives in `src/myai_policy/register.json` and is validated by `myai_policy.model.validate_register`. It contains:

- `as_of`, `title`, `disclaimer`, `schema_version`;
- `triggers` and `profiles`;
- `instruments`: each with `id`, `title`, `issuer`, `jurisdiction`, `status`, `legal_effect`, `category`, `ai_specific`, `applies_in_malaysia`, `issued`, `date_precision` (`day`, `month` or `year`), optional `effective`, `summary`, `why_it_matters`, `key_points`, `sources`, `tags`, `last_verified`, and an optional `relevance` trigger expression;
- `obligations`: each linked to a **final** instrument and a non-empty checklist.

Trigger expressions are a trigger name, `{"all": [...]}` or `{"any": [...]}`, nested as needed.

## Contributing

Corrections and new sources are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the full workflow and [docs/DATA_POLICY.md](docs/DATA_POLICY.md) for source rules. In short:

1. Edit `src/myai_policy/register.json` and add a primary source URL.
2. Mark `proposed`/`closed_consultation` entries as `proposed_*`, never as binding law, and do not attach obligations to them.
3. Update `last_verified` only for entries you actually checked.
4. Run `myai-policy validate` and `python -m unittest discover -s tests -v`.

Do not paste or redistribute copyrighted source documents. Links, bibliographic metadata, short attributed excerpts and your own summaries are fine. By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Limits

- Not every Malaysian regulator has AI-specific instruments; this register records the current picture and flags where existing rules apply.
- Dates with `month` or `year` precision are not exact days.
- Checklist output is a prompt for review, not a legal opinion or a certification.
- `verify` cannot distinguish a soft 404 on a site that returns HTTP 200.

## License

[MIT](LICENSE). Code and the structured register data are released under MIT; third-party source documents remain subject to their own terms.

## Changelog and citation

- [CHANGELOG.md](CHANGELOG.md) records releases.
- [CITATION.cff](CITATION.cff) provides citation metadata.
- [SECURITY.md](SECURITY.md) explains how to report vulnerabilities privately.
- PyPI: <https://pypi.org/project/myai-policy/>
