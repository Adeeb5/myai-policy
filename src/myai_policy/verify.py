"""Opt-in live source-link checker (network is never used by other commands)."""

from __future__ import annotations

import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

USER_AGENT = "myai-policy/0.1 (source-link check; +https://github.com/Adeeb5/myai-policy)"


def check_url(url: str, timeout: float = 15.0) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = getattr(response, "status", 200)
            response.read(1024)
        return {"url": url, "status": status, "ok": 200 <= status < 400}
    except urllib.error.HTTPError as exc:
        blocked = exc.code in (401, 403, 429)
        return {
            "url": url,
            "status": exc.code,
            "ok": False,
            "blocked": blocked,
            "error": f"HTTP {exc.code}" + (" (bot protection; not treated as broken)" if blocked else ""),
        }
    except Exception as exc:  # network and TLS errors are expected on some government sites
        return {"url": url, "status": None, "ok": False, "blocked": False, "error": str(exc)}


def verify_sources(register: dict[str, Any], timeout: float = 15.0, workers: int = 8) -> dict[str, Any]:
    owners: dict[str, list[str]] = {}
    for instrument in register["instruments"]:
        for source in instrument.get("sources", []):
            owners.setdefault(source["url"], []).append(instrument["id"])

    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {pool.submit(check_url, url, timeout): url for url in owners}
        for future in as_completed(futures):
            entry = future.result()
            entry["instruments"] = sorted(owners[futures[future]])
            results.append(entry)
    results.sort(key=lambda entry: entry["url"])
    ok = sum(1 for entry in results if entry["ok"])
    blocked = sum(1 for entry in results if entry.get("blocked"))
    failed = len(results) - ok - blocked
    return {
        "checked": len(results),
        "ok": ok,
        "blocked": blocked,
        "failed": failed,
        "results": results,
    }
