"""Register loading, validation, search and checklist construction."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Any, Iterable

ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
URL_RE = re.compile(r"^https://\S+$")

STATUSES = (
    "final",
    "proposed",
    "strategy",
    "closed_consultation",
    "announced",
)
LEGAL_EFFECTS = (
    "binding_law",
    "subsidiary_legislation",
    "regulatory_guidance",
    "voluntary_guidance",
    "proposed_law",
    "proposed_guidance",
    "national_policy",
    "non_binding_statement",
)
CATEGORIES = (
    "statute",
    "commencement_notice",
    "regulation",
    "guideline",
    "circular",
    "consultation_paper",
    "feedback_statement",
    "bill_consultation",
    "strategy",
    "roadmap",
    "standard",
    "institution",
)
DATE_PRECISIONS = ("day", "month", "year")
LEVELS = ("required", "recommended")
JURISDICTIONS = ("MY", "ASEAN")

INSTRUMENT_REQUIRED = (
    "id",
    "title",
    "short_title",
    "issuer",
    "jurisdiction",
    "status",
    "legal_effect",
    "category",
    "ai_specific",
    "applies_in_malaysia",
    "issued",
    "date_precision",
    "summary",
    "why_it_matters",
    "key_points",
    "sources",
    "tags",
    "last_verified",
)
OBLIGATION_REQUIRED = (
    "id",
    "instrument_id",
    "title",
    "level",
    "legal_basis",
    "requirement",
    "applies_when",
    "checklist",
)
PROPOSED_EFFECTS = ("proposed_law", "proposed_guidance")


def register_path() -> Path:
    return Path(__file__).with_name("register.json")


def load_register(path: str | Path | None = None) -> dict[str, Any]:
    source = Path(path) if path is not None else register_path()
    with source.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("register root must be a JSON object")
    return data


def _valid_iso_date(value: str, precision: str) -> bool:
    if not isinstance(value, str):
        return False
    try:
        if precision == "day":
            date.fromisoformat(value)
            return len(value) == 10
        if precision == "month":
            date.fromisoformat(value + "-01")
            return len(value) == 7
        if precision == "year":
            return bool(re.fullmatch(r"20\d{2}", value))
    except ValueError:
        return False
    return False


def _validate_condition(node: Any, triggers: set[str], where: str, errors: list[str]) -> None:
    if isinstance(node, str):
        if node not in triggers:
            errors.append(f"{where}: unknown trigger {node!r}")
        return
    if not isinstance(node, dict):
        errors.append(f"{where}: condition must be a trigger string, an 'all' or an 'any' node")
        return
    keys = set(node)
    if keys == {"all"} or keys == {"any"}:
        key = next(iter(keys))
        children = node[key]
        if not isinstance(children, list) or not children:
            errors.append(f"{where}: {key!r} must be a non-empty list")
            return
        for index, child in enumerate(children):
            _validate_condition(child, triggers, f"{where}.{key}[{index}]", errors)
        return
    errors.append(f"{where}: condition must contain exactly one of 'all' or 'any'")


def _validate_sources(sources: Any, where: str, errors: list[str]) -> None:
    if not isinstance(sources, list) or not sources:
        errors.append(f"{where}: sources must be a non-empty list")
        return
    seen: set[str] = set()
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append(f"{where}.sources[{index}]: must be an object")
            continue
        label = source.get("label")
        url = source.get("url")
        if not isinstance(label, str) or not label.strip():
            errors.append(f"{where}.sources[{index}]: missing label")
        if not isinstance(url, str) or not URL_RE.match(url):
            errors.append(f"{where}.sources[{index}]: url must start with https://")
        elif url in seen:
            errors.append(f"{where}.sources[{index}]: duplicate url {url}")
        else:
            seen.add(url)


def validate_register(register: dict[str, Any]) -> list[str]:
    """Return a list of human-readable schema and consistency errors."""
    errors: list[str] = []
    if not isinstance(register, dict):
        return ["register: root must be an object"]

    for field in ("schema_version", "as_of", "title", "disclaimer", "instruments", "obligations"):
        if field not in register:
            errors.append(f"register: missing {field!r}")
    if register.get("schema_version") != "1.0":
        errors.append("register.schema_version: expected '1.0'")
    if not isinstance(register.get("disclaimer"), str) or "not legal advice" not in register.get("disclaimer", "").lower():
        errors.append("register.disclaimer: must state that this is not legal advice")
    as_of = register.get("as_of")
    if not isinstance(as_of, str) or not _valid_iso_date(as_of, "day"):
        errors.append("register.as_of: expected YYYY-MM-DD")

    raw_triggers = register.get("triggers")
    triggers: set[str] = set()
    if not isinstance(raw_triggers, dict) or not raw_triggers:
        errors.append("register.triggers: must be a non-empty object")
    else:
        for name, description in raw_triggers.items():
            if not isinstance(name, str) or not ID_RE.match(name):
                errors.append(f"register.triggers: invalid trigger name {name!r}")
            if not isinstance(description, str) or not description.strip():
                errors.append(f"register.triggers.{name}: missing description")
        triggers = {name for name in raw_triggers if isinstance(name, str)}

    instruments = register.get("instruments")
    instrument_ids: set[str] = set()
    if not isinstance(instruments, list) or not instruments:
        errors.append("register.instruments: must be a non-empty list")
        instruments = []
    for index, item in enumerate(instruments):
        where = f"instruments[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{where}: must be an object")
            continue
        for field in INSTRUMENT_REQUIRED:
            if field not in item:
                errors.append(f"{where}: missing {field!r}")
        instrument_id = item.get("id")
        if not isinstance(instrument_id, str) or not ID_RE.match(instrument_id):
            errors.append(f"{where}.id: invalid id {instrument_id!r}")
        elif instrument_id in instrument_ids:
            errors.append(f"{where}.id: duplicate id {instrument_id!r}")
        else:
            instrument_ids.add(instrument_id)
            where = f"instrument {instrument_id}"
        if item.get("status") not in STATUSES:
            errors.append(f"{where}.status: invalid value {item.get('status')!r}")
        if item.get("legal_effect") not in LEGAL_EFFECTS:
            errors.append(f"{where}.legal_effect: invalid value {item.get('legal_effect')!r}")
        if item.get("category") not in CATEGORIES:
            errors.append(f"{where}.category: invalid value {item.get('category')!r}")
        if item.get("jurisdiction") not in JURISDICTIONS:
            errors.append(f"{where}.jurisdiction: invalid value {item.get('jurisdiction')!r}")
        if not isinstance(item.get("ai_specific"), bool):
            errors.append(f"{where}.ai_specific: must be true or false")
        if item.get("applies_in_malaysia") not in ("direct", "context_only"):
            errors.append(f"{where}.applies_in_malaysia: must be 'direct' or 'context_only'")
        if item.get("status") == "proposed" and item.get("legal_effect") not in PROPOSED_EFFECTS:
            errors.append(f"{where}: proposed instruments must use a proposed legal effect")
        if item.get("status") == "closed_consultation" and item.get("legal_effect") not in PROPOSED_EFFECTS:
            errors.append(f"{where}: closed consultations must use a proposed legal effect")
        if item.get("status") == "announced" and item.get("legal_effect") in ("binding_law", "subsidiary_legislation"):
            errors.append(f"{where}: announced instruments cannot be binding law")
        precision = item.get("date_precision")
        if precision not in DATE_PRECISIONS:
            errors.append(f"{where}.date_precision: invalid value {precision!r}")
        else:
            for field in ("issued", "effective"):
                value = item.get(field)
                if value is None and field == "effective":
                    continue
                if not isinstance(value, str) or not _valid_iso_date(value, precision):
                    errors.append(f"{where}.{field}: {value!r} does not match precision {precision!r}")
        if "last_verified" in item and not _valid_iso_date(item.get("last_verified", ""), "day"):
            errors.append(f"{where}.last_verified: expected YYYY-MM-DD")
        if "consultation_closed" in item:
            closed = item.get("consultation_closed")
            if not isinstance(closed, str) or not _valid_iso_date(closed, "day"):
                errors.append(f"{where}.consultation_closed: expected YYYY-MM-DD")
            elif isinstance(item.get("issued"), str) and item.get("date_precision") == "day" and closed < item["issued"]:
                errors.append(f"{where}.consultation_closed: earlier than issued date")
        _validate_sources(item.get("sources"), where, errors)
        for field in ("key_points", "tags"):
            value = item.get(field)
            if not isinstance(value, list) or not value or not all(isinstance(entry, str) and entry.strip() for entry in value):
                errors.append(f"{where}.{field}: must be a non-empty list of strings")
        for field in ("title", "short_title", "issuer", "summary", "why_it_matters"):
            if field in item and (not isinstance(item[field], str) or not item[field].strip()):
                errors.append(f"{where}.{field}: must be a non-empty string")
        if "relevance" in item:
            _validate_condition(item["relevance"], triggers, f"{where}.relevance", errors)

    obligations = register.get("obligations")
    obligation_ids: set[str] = set()
    if not isinstance(obligations, list) or not obligations:
        errors.append("register.obligations: must be a non-empty list")
        obligations = []
    by_id = {item.get("id"): item for item in instruments if isinstance(item, dict)}
    for index, item in enumerate(obligations):
        where = f"obligations[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{where}: must be an object")
            continue
        for field in OBLIGATION_REQUIRED:
            if field not in item:
                errors.append(f"{where}: missing {field!r}")
        obligation_id = item.get("id")
        if not isinstance(obligation_id, str) or not ID_RE.match(obligation_id):
            errors.append(f"{where}.id: invalid id {obligation_id!r}")
        elif obligation_id in obligation_ids:
            errors.append(f"{where}.id: duplicate id {obligation_id!r}")
        else:
            obligation_ids.add(obligation_id)
            where = f"obligation {obligation_id}"
        if item.get("level") not in LEVELS:
            errors.append(f"{where}.level: invalid value {item.get('level')!r}")
        instrument_id = item.get("instrument_id")
        if instrument_id not in by_id:
            errors.append(f"{where}.instrument_id: unknown instrument {instrument_id!r}")
        elif by_id[instrument_id].get("status") != "final":
            errors.append(f"{where}: obligations must reference a final instrument, not {instrument_id!r}")
        if "applies_when" in item:
            _validate_condition(item["applies_when"], triggers, f"{where}.applies_when", errors)
        checklist = item.get("checklist")
        if not isinstance(checklist, list) or not checklist or not all(isinstance(step, str) and step.strip() for step in checklist):
            errors.append(f"{where}.checklist: must be a non-empty list of strings")
        for field in ("title", "legal_basis", "requirement"):
            if field in item and (not isinstance(item[field], str) or not item[field].strip()):
                errors.append(f"{where}.{field}: must be a non-empty string")

    profiles = register.get("profiles")
    if not isinstance(profiles, dict) or not profiles:
        errors.append("register.profiles: must be a non-empty object")
    else:
        for name, profile in profiles.items():
            if not isinstance(name, str) or not ID_RE.match(name):
                errors.append(f"register.profiles: invalid profile name {name!r}")
            if not isinstance(profile, dict) or not isinstance(profile.get("description"), str):
                errors.append(f"register.profiles.{name}: missing description")
                continue
            selected = profile.get("triggers")
            if not isinstance(selected, list) or not selected:
                errors.append(f"register.profiles.{name}.triggers: must be a non-empty list")
            else:
                for trigger in selected:
                    if trigger not in triggers:
                        errors.append(f"register.profiles.{name}.triggers: unknown trigger {trigger!r}")

    return errors


def eval_condition(node: Any, active: set[str]) -> bool:
    """Evaluate an 'all'/'any' trigger expression against active triggers."""
    if isinstance(node, str):
        return node in active
    if isinstance(node, dict):
        keys = set(node)
        if keys == {"all"}:
            return all(eval_condition(child, active) for child in node["all"])
        if keys == {"any"}:
            return any(eval_condition(child, active) for child in node["any"])
    raise ValueError(f"invalid condition: {node!r}")


def resolve_triggers(register: dict[str, Any], profile: str | None = None, extra: Iterable[str] = ()) -> set[str]:
    # Every instrument in the register is framed through the AI lens, so uses_ai
    # is always active; explicit triggers then add organisation-specific facts.
    triggers: set[str] = {"uses_ai"}
    profiles = register.get("profiles", {})
    if profile is not None:
        if profile not in profiles:
            known = ", ".join(sorted(profiles))
            raise ValueError(f"unknown profile {profile!r}; choose one of: {known}")
        triggers.update(profiles[profile]["triggers"])
    known_triggers = set(register.get("triggers", {}))
    for trigger in extra:
        if trigger not in known_triggers:
            raise ValueError(f"unknown trigger {trigger!r}; run 'myai-policy profiles' for the list")
        triggers.add(trigger)
    return triggers


def _instrument_link(instrument: dict[str, Any]) -> str:
    sources = instrument.get("sources") or []
    return sources[0]["url"] if sources else ""


def search_instruments(
    register: dict[str, Any],
    query: str | None = None,
    status: str | None = None,
    category: str | None = None,
    legal_effect: str | None = None,
    ai_specific: bool | None = None,
) -> list[dict[str, Any]]:
    terms = [part for part in (query or "").casefold().split() if part]
    results: list[dict[str, Any]] = []
    for item in register["instruments"]:
        if status is not None and item["status"] != status:
            continue
        if category is not None and item["category"] != category:
            continue
        if legal_effect is not None and item["legal_effect"] != legal_effect:
            continue
        if ai_specific is not None and item["ai_specific"] is not ai_specific:
            continue
        if terms:
            haystack = " ".join(
                [
                    item["id"],
                    item["title"],
                    item.get("short_title", ""),
                    item.get("issuer", ""),
                    item.get("summary", ""),
                    item.get("why_it_matters", ""),
                    " ".join(item.get("key_points", [])),
                    " ".join(item.get("tags", [])),
                ]
            ).casefold()
            if not all(term in haystack for term in terms):
                continue
        results.append(item)
    return results


def get_instrument(register: dict[str, Any], instrument_id: str) -> dict[str, Any] | None:
    for item in register["instruments"]:
        if item["id"] == instrument_id:
            return item
    return None


def is_watchlist(item: dict[str, Any]) -> bool:
    return item["status"] in ("proposed", "closed_consultation", "announced") or item["legal_effect"] in PROPOSED_EFFECTS


def build_checklist(
    register: dict[str, Any],
    profile: str | None = None,
    extra_triggers: Iterable[str] = (),
) -> dict[str, Any]:
    """Build a triggered compliance checklist from a profile and/or explicit triggers."""
    extras = list(extra_triggers)
    if profile is None and not extras:
        raise ValueError("select a profile or at least one trigger")
    triggers = resolve_triggers(register, profile=profile, extra=extras)
    if not triggers:
        raise ValueError("select a profile or at least one trigger")

    active_instruments: list[dict[str, Any]] = []
    watchlist: list[dict[str, Any]] = []
    for item in register["instruments"]:
        relevance = item.get("relevance", "uses_ai")
        if not eval_condition(relevance, triggers):
            continue
        summary = {
            "id": item["id"],
            "title": item["title"],
            "status": item["status"],
            "legal_effect": item["legal_effect"],
            "issued": item["issued"],
            "ai_specific": item["ai_specific"],
            "source": _instrument_link(item),
        }
        active_instruments.append(summary)
        if is_watchlist(item):
            watchlist.append({**summary, "status_note": item.get("status_note", "")})

    by_id = {item["id"]: item for item in register["instruments"]}
    required: list[dict[str, Any]] = []
    recommended: list[dict[str, Any]] = []
    for obligation in register["obligations"]:
        if not eval_condition(obligation["applies_when"], triggers):
            continue
        instrument = by_id[obligation["instrument_id"]]
        if instrument["status"] != "final":
            continue
        entry = {
            "id": obligation["id"],
            "title": obligation["title"],
            "level": obligation["level"],
            "instrument_id": instrument["id"],
            "instrument_title": instrument["short_title"],
            "legal_basis": obligation["legal_basis"],
            "requirement": obligation["requirement"],
            "checklist": obligation["checklist"],
            "source": _instrument_link(instrument),
            "source_label": (instrument.get("sources") or [{}])[0].get("label", ""),
        }
        (required if obligation["level"] == "required" else recommended).append(entry)

    return {
        "as_of": register["as_of"],
        "disclaimer": register["disclaimer"],
        "profile": profile,
        "triggers": sorted(triggers),
        "active_instruments": active_instruments,
        "required": required,
        "recommended": recommended,
        "watchlist": watchlist,
    }
