# Changelog

All notable changes to this project are documented in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-23

First public release.

### Added

- Machine-readable register of 23 Malaysian AI governance instruments as of 2026-12-23, each with a primary source link and verification date.
- 19 obligations linked only to final instruments, 5 organisation profiles, and 12 trigger conditions.
- `myai-policy` CLI with `list`, `show`, `profiles`, `checklist`, `validate`, `verify`, and `mcp` commands.
- Zero-dependency stdio MCP server with `search_instruments`, `get_instrument`, `build_checklist`, and `list_triggers` tools.
- Triggered compliance checklist in plain text, Markdown, and JSON, with proposed and closed consultations kept on a separate watchlist.
- Register validator and test suite covering register invariants, CLI behaviour, MCP protocol handling, and source verification classification.
- Continuous integration on Python 3.11, 3.12, and 3.13.
- Trust and contribution documentation: MIT license, security policy, code of conduct, data/source policy, citation metadata, issue templates, and release checklist.
- Published to PyPI as `myai-policy`.

[Unreleased]: https://github.com/Adeeb5/myai-policy/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Adeeb5/myai-policy/releases/tag/v0.1.0
