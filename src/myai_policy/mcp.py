"""Zero-dependency MCP server over stdio (newline-delimited JSON-RPC 2.0)."""

from __future__ import annotations

import copy
import json
import sys
from typing import Any, TextIO

from . import __version__
from .model import (
    CATEGORIES,
    LEGAL_EFFECTS,
    STATUSES,
    build_checklist,
    get_instrument,
    search_instruments,
)

SERVER_NAME = "myai-policy"
DEFAULT_PROTOCOL = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "search_instruments",
        "description": (
            "Search Malaysia's AI-governance register by keyword and filters. Returns source-linked "
            "instrument records with status, legal effect, dates and summaries."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keyword(s), e.g. 'DPO', 'dpia', 'financial ai'."},
                "status": {"type": "string", "enum": list(STATUSES)},
                "category": {"type": "string", "enum": list(CATEGORIES)},
                "legal_effect": {"type": "string", "enum": list(LEGAL_EFFECTS)},
                "ai_specific": {"type": "boolean"},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "get_instrument",
        "description": "Get one instrument record by id, with key points and source URLs.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "description": "Instrument id from search_instruments."}},
            "required": ["id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "build_checklist",
        "description": (
            "Build a triggered compliance checklist for an organisation profile and/or explicit "
            "triggers. Separates required steps, recommended steps and watchlist-only proposals. "
            "A navigator and readiness aid, not legal advice."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "profile": {
                    "type": "string",
                    "enum": ["startup", "enterprise", "fintech", "capital_market", "board"],
                    "description": "Preset organisation profile. Optional if triggers are supplied.",
                },
                "triggers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Additional or explicit triggers, e.g. 'automated_decisions'.",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "list_triggers",
        "description": "List available checklist triggers and profiles with descriptions.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]


def _tools(register: dict[str, Any]) -> list[dict[str, Any]]:
    tools = copy.deepcopy(TOOLS)
    for tool in tools:
        properties = tool["inputSchema"].get("properties", {})
        if tool["name"] == "build_checklist":
            properties["profile"]["enum"] = sorted(register["profiles"])
            properties["triggers"]["items"]["enum"] = sorted(register["triggers"])
    return tools


def _result(request_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def _error(request_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def _tool_result(payload: Any, is_error: bool = False) -> dict[str, Any]:
    result = {
        "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}],
        "isError": is_error,
    }
    return result


def _call_tool(register: dict[str, Any], name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    args = arguments or {}
    if name == "search_instruments":
        allowed = {"query", "status", "category", "legal_effect", "ai_specific"}
        unknown = set(args) - allowed
        if unknown:
            raise ValueError(f"unknown arguments: {', '.join(sorted(unknown))}")
        results = search_instruments(
            register,
            query=args.get("query"),
            status=args.get("status"),
            category=args.get("category"),
            legal_effect=args.get("legal_effect"),
            ai_specific=args.get("ai_specific"),
        )
        return _tool_result({"as_of": register["as_of"], "count": len(results), "instruments": results})
    if name == "get_instrument":
        instrument_id = args.get("id")
        if not isinstance(instrument_id, str) or not instrument_id:
            raise ValueError("'id' is required")
        instrument = get_instrument(register, instrument_id)
        if instrument is None:
            return _tool_result({"error": f"unknown instrument id {instrument_id!r}"}, is_error=True)
        return _tool_result(instrument)
    if name == "build_checklist":
        profile = args.get("profile")
        triggers = args.get("triggers") or []
        if profile is not None and not isinstance(profile, str):
            raise ValueError("'profile' must be a string")
        if not isinstance(triggers, list) or not all(isinstance(item, str) for item in triggers):
            raise ValueError("'triggers' must be an array of strings")
        if not profile and not triggers:
            raise ValueError("provide 'profile', 'triggers', or both")
        return _tool_result(build_checklist(register, profile=profile, extra_triggers=triggers))
    if name == "list_triggers":
        if args:
            raise ValueError("list_triggers takes no arguments")
        return _tool_result(
            {
                "profiles": register["profiles"],
                "triggers": register["triggers"],
                "usage": "Pass a profile and/or trigger names to build_checklist.",
            }
        )
    raise ValueError(f"unknown tool {name!r}")


def handle_request(register: dict[str, Any], request: Any) -> dict[str, Any] | None:
    """Handle one JSON-RPC message. Returns None for notifications."""
    if not isinstance(request, dict):
        return _error(None, -32600, "Invalid Request")
    request_id = request.get("id")
    method = request.get("method")
    if not isinstance(method, str):
        return _error(request_id, -32600, "Invalid Request")
    is_notification = "id" not in request
    params = request.get("params") or {}

    if method == "initialize":
        requested = params.get("protocolVersion") if isinstance(params, dict) else None
        protocol = requested if isinstance(requested, str) and requested else DEFAULT_PROTOCOL
        response = _result(
            request_id,
            {
                "protocolVersion": protocol,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"listChanged": False, "subscribe": False},
                    "prompts": {"listChanged": False},
                },
                "serverInfo": {"name": SERVER_NAME, "version": __version__},
                "instructions": (
                    "Source-linked register of Malaysia's AI governance instruments (as of "
                    f"{register['as_of']}). Use build_checklist for obligations and watchlist; "
                    "use search_instruments to inspect sources. Not legal advice."
                ),
            },
        )
        return None if is_notification else response
    if method in ("notifications/initialized", "notifications/cancelled"):
        return None
    if method == "ping":
        return None if is_notification else _result(request_id, {})
    if method == "tools/list":
        payload = {"tools": _tools(register)}
        return None if is_notification else _result(request_id, payload)
    if method == "resources/list":
        payload = {"resources": []}
        return None if is_notification else _result(request_id, payload)
    if method == "prompts/list":
        payload = {"prompts": []}
        return None if is_notification else _result(request_id, payload)
    if method == "tools/call":
        if not isinstance(params, dict):
            return _error(request_id, -32602, "Invalid params")
        name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(name, str) or not isinstance(arguments, dict):
            return _error(request_id, -32602, "Invalid params")
        try:
            result = _call_tool(register, name, arguments)
        except ValueError as exc:
            response = _error(request_id, -32602, str(exc))
            return None if is_notification else response
        except Exception as exc:  # pragma: no cover - defensive boundary
            response = _error(request_id, -32603, f"internal error: {exc}")
            return None if is_notification else response
        return None if is_notification else _result(request_id, result)

    response = _error(request_id, -32601, f"Method not found: {method}")
    return None if is_notification else response


def serve(register: dict[str, Any], stdin: TextIO | None = None, stdout: TextIO | None = None) -> int:
    """Serve newline-delimited JSON-RPC until stdin closes."""
    reader = stdin or sys.stdin
    writer = stdout or sys.stdout
    for raw_line in reader:
        line = raw_line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            response = _error(None, -32700, "Parse error")
        else:
            response = handle_request(register, request)
        if response is None:
            continue
        writer.write(json.dumps(response, ensure_ascii=False) + "\n")
        writer.flush()
    return 0
