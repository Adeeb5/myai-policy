"""Command-line interface for myai-policy."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Sequence

from . import __version__
from .checklist import render_markdown, render_text
from .mcp import serve
from .model import (
    CATEGORIES,
    LEGAL_EFFECTS,
    STATUSES,
    build_checklist,
    get_instrument,
    load_register,
    search_instruments,
    validate_register,
)
from .verify import verify_sources


def _print_json(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="myai-policy",
        description=(
            "Source-linked register of Malaysia's AI governance instruments, with a triggered "
            "compliance checklist and an MCP server. Not legal advice."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    list_parser = sub.add_parser("list", help="List or filter register instruments")
    list_parser.add_argument("--status", choices=STATUSES)
    list_parser.add_argument("--category", choices=CATEGORIES)
    list_parser.add_argument("--effect", dest="legal_effect", choices=LEGAL_EFFECTS)
    list_parser.add_argument("--ai-only", action="store_true", help="Only AI-specific instruments")
    list_parser.add_argument("--query", "-q")
    list_parser.add_argument("--json", action="store_true")

    show_parser = sub.add_parser("show", help="Show one instrument in full")
    show_parser.add_argument("id")
    show_parser.add_argument("--json", action="store_true")

    checklist_parser = sub.add_parser("checklist", help="Build a triggered compliance checklist")
    checklist_parser.add_argument("--profile", default="startup")
    checklist_parser.add_argument("--trigger", action="append", default=[], help="Add a trigger; repeatable")
    output = checklist_parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--markdown", action="store_true")

    profiles_parser = sub.add_parser("profiles", help="List profiles and triggers")
    profiles_parser.add_argument("--json", action="store_true")

    validate_parser = sub.add_parser("validate", help="Validate the bundled register")
    validate_parser.add_argument("--json", action="store_true")

    verify_parser = sub.add_parser("verify", help="Check source URLs over the network")
    verify_parser.add_argument("--timeout", type=float, default=15.0)
    verify_parser.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run the MCP server over stdio")
    return parser


def _cmd_list(register: dict[str, Any], args: argparse.Namespace) -> int:
    results = search_instruments(
        register,
        query=args.query,
        status=args.status,
        category=args.category,
        legal_effect=args.legal_effect,
        ai_specific=True if args.ai_only else None,
    )
    if args.json:
        _print_json({"as_of": register["as_of"], "count": len(results), "instruments": results})
        return 0
    if not results:
        print("No instruments match those filters.")
        return 0
    print(f"Malaysia AI governance register — {len(results)} of {len(register['instruments'])} instruments (as of {register['as_of']})")
    print(f"{'id':38} {'status':18} {'legal effect':22} {'issued':10}  title")
    print("-" * 110)
    for item in results:
        print(f"{item['id']:38} {item['status']:18} {item['legal_effect']:22} {item['issued']:10}  {item['short_title']}")
    return 0


def _cmd_show(register: dict[str, Any], args: argparse.Namespace) -> int:
    item = get_instrument(register, args.id)
    if item is None:
        print(f"error: unknown instrument id {args.id!r}", file=sys.stderr)
        return 2
    if args.json:
        _print_json(item)
        return 0
    print(f"{item['title']} ({item['id']})")
    print("=" * 78)
    print(f"Issuer:              {item['issuer']}")
    print(f"Jurisdiction:        {item['jurisdiction']} ({item['applies_in_malaysia']})")
    print(f"Status:              {item['status']}")
    print(f"Legal effect:        {item['legal_effect']}")
    print(f"Category:            {item['category']}")
    print(f"AI-specific:         {'yes' if item['ai_specific'] else 'no'}")
    print(f"Issued:              {item['issued']} ({item['date_precision']} precision)")
    if item.get("effective"):
        print(f"Effective:           {item['effective']}")
    if item.get("effective_note"):
        print(f"Commencement note:   {item['effective_note']}")
    if item.get("consultation_closed"):
        print(f"Consultation closed: {item['consultation_closed']}")
    if item.get("status_note"):
        print(f"Status note:         {item['status_note']}")
    print()
    print("Summary")
    print(item["summary"])
    print()
    print("Why it matters")
    print(item["why_it_matters"])
    print()
    print("Key points")
    for point in item["key_points"]:
        print(f"- {point}")
    print()
    print("Sources")
    for source in item["sources"]:
        print(f"- {source['label']}: {source['url']}")
    print()
    print(f"Last verified: {item['last_verified']}   Tags: {', '.join(item['tags'])}")
    return 0


def _cmd_checklist(register: dict[str, Any], args: argparse.Namespace) -> int:
    result = build_checklist(register, profile=args.profile, extra_triggers=args.trigger)
    if args.json:
        _print_json(result)
    elif args.markdown:
        print(render_markdown(result))
    else:
        print(render_text(result))
    return 0


def _cmd_profiles(register: dict[str, Any], args: argparse.Namespace) -> int:
    payload = {"profiles": register["profiles"], "triggers": register["triggers"]}
    if args.json:
        _print_json(payload)
        return 0
    print("Profiles")
    print("--------")
    for name, profile in register["profiles"].items():
        print(f"{name}: {profile['description']}")
        print(f"  triggers: {', '.join(profile['triggers'])}")
    print()
    print("Triggers")
    print("--------")
    for name, description in register["triggers"].items():
        print(f"{name}: {description}")
    return 0


def _cmd_validate(register: dict[str, Any], args: argparse.Namespace) -> int:
    errors = validate_register(register)
    if args.json:
        _print_json({"valid": not errors, "errors": errors, "instruments": len(register.get("instruments", [])), "obligations": len(register.get("obligations", []))})
    elif errors:
        print(f"INVALID: {len(errors)} error(s)", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
    else:
        print(f"OK: register {register['schema_version']} valid as of {register['as_of']} — {len(register['instruments'])} instruments, {len(register['obligations'])} obligations, {len(register['profiles'])} profiles")
    return 1 if errors else 0


def _cmd_verify(register: dict[str, Any], args: argparse.Namespace) -> int:
    report = verify_sources(register, timeout=args.timeout)
    if args.json:
        _print_json(report)
    else:
        print(f"Checked {report['checked']} unique source URLs: {report['ok']} reachable, {report['blocked']} bot-blocked, {report['failed']} failed")
        for entry in report["results"]:
            if entry.get("blocked"):
                print(f"- BLOCKED {entry['url']} ({entry.get('error', 'unknown')})")
            elif not entry["ok"]:
                print(f"- FAIL {entry['url']} ({entry.get('error', 'unknown')}) [{', '.join(entry['instruments'])}]")
    return 1 if report["failed"] else 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        register = load_register()
    except Exception as exc:
        print(f"error: could not load register: {exc}", file=sys.stderr)
        return 2
    try:
        if args.command == "list":
            return _cmd_list(register, args)
        if args.command == "show":
            return _cmd_show(register, args)
        if args.command == "checklist":
            return _cmd_checklist(register, args)
        if args.command == "profiles":
            return _cmd_profiles(register, args)
        if args.command == "validate":
            return _cmd_validate(register, args)
        if args.command == "verify":
            return _cmd_verify(register, args)
        if args.command == "mcp":
            return serve(register)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
