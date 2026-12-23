"""Plain-text and Markdown rendering for checklists."""

from __future__ import annotations

import textwrap
from typing import Any


def _wrap(text: str, width: int, indent: str = "") -> str:
    return textwrap.fill(text, width=width, initial_indent=indent, subsequent_indent=indent)


def render_text(result: dict[str, Any], width: int = 98) -> str:
    lines: list[str] = []
    lines.append(f"Malaysia AI compliance checklist (register as of {result['as_of']})")
    lines.append("=" * min(width, 98))
    lines.append(f"Profile: {result['profile'] or '(custom triggers)'}")
    lines.append(f"Triggers: {', '.join(result['triggers'])}")
    lines.append("")
    lines.append(_wrap("NOT LEGAL ADVICE. " + result["disclaimer"], width))
    lines.append("")

    for heading, key in (("REQUIRED", "required"), ("RECOMMENDED", "recommended")):
        items = result[key]
        lines.append(f"{heading} ({len(items)})")
        lines.append("-" * len(f"{heading} ({len(items)})"))
        if not items:
            lines.append("(none for this profile)")
            lines.append("")
            continue
        for index, item in enumerate(items, 1):
            lines.append(f"{index}. {item['title']}")
            lines.append(f"   Instrument: {item['instrument_title']} ({item['instrument_id']})")
            lines.append(f"   Legal basis: {item['legal_basis']}")
            lines.append(_wrap("Requirement: " + item["requirement"], width, "   "))
            lines.append("   Do:")
            for step in item["checklist"]:
                lines.append(_wrap("- " + step, width, "     "))
            lines.append(f"   Source: {item['source']}")
            lines.append("")
        lines.append("")

    watchlist = result["watchlist"]
    lines.append(f"WATCHLIST — proposed, not law ({len(watchlist)})")
    lines.append("-" * len(f"WATCHLIST — proposed, not law ({len(watchlist)})"))
    if not watchlist:
        lines.append("(none)")
    for item in watchlist:
        lines.append(f"- {item['title']} ({item['id']}) — {item['status']} / {item['legal_effect']} ({item['issued']})")
        if item.get("status_note"):
            lines.append(_wrap(item["status_note"], width, "  "))
        lines.append(f"  {item['source']}")
    lines.append("")
    lines.append("Verify sources before relying on an entry. Dates and statuses are only current to the register 'as of' date.")
    return "\n".join(lines)


def render_markdown(result: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Malaysia AI compliance checklist")
    lines.append("")
    lines.append(f"Register as of **{result['as_of']}**. Profile: **{result['profile'] or 'custom triggers'}**.")
    lines.append("")
    lines.append(f"Triggers: `{', '.join(result['triggers'])}`")
    lines.append("")
    lines.append(f"> **Not legal advice.** {result['disclaimer']}")
    lines.append("")
    for heading, key in (("Required", "required"), ("Recommended", "recommended")):
        items = result[key]
        lines.append(f"## {heading} ({len(items)})")
        lines.append("")
        if not items:
            lines.append("_None for this profile._")
            lines.append("")
            continue
        for index, item in enumerate(items, 1):
            lines.append(f"### {index}. {item['title']}")
            lines.append("")
            lines.append(f"- **Instrument:** {item['instrument_title']} (`{item['instrument_id']}`)")
            lines.append(f"- **Legal basis:** {item['legal_basis']}")
            lines.append(f"- **Requirement:** {item['requirement']}")
            lines.append(f"- **Source:** [{item['source_label']}]({item['source']})")
            lines.append("")
            lines.append("Checklist:")
            lines.append("")
            for step in item["checklist"]:
                lines.append(f"- [ ] {step}")
            lines.append("")
    lines.append(f"## Watchlist — proposed, not law ({len(result['watchlist'])})")
    lines.append("")
    if not result["watchlist"]:
        lines.append("_None for this profile._")
    for item in result["watchlist"]:
        lines.append(f"- **{item['title']}** — `{item['status']}` / `{item['legal_effect']}` ({item['issued']}). [Source]({item['source']})")
        if item.get("status_note"):
            lines.append(f"  - {item['status_note']}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("A navigator and readiness aid, not legal advice. Verify sources before relying on an entry.")
    return "\n".join(lines)
