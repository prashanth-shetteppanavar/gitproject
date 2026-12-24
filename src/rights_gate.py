"""Rights gate: public availability is never treated as a reuse licence."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES_PATH = ROOT / "sources" / "github_sources.json"


def approved_asset_records() -> dict[tuple[str, str], dict]:
    data = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    records = {}
    for source in data["sources"]:
        for asset in source["asset_paths"]:
            records[(source["repository"], asset["path"])] = asset
    return records


def assess(candidate: dict) -> tuple[bool, str]:
    """Return eligible-for-human-rights-review, reason.

    This does not make a final legal determination. It verifies that the
    exact repository/file has a curated official licence reference.
    """
    record = approved_asset_records().get((candidate.get("repository"), candidate.get("path")))
    if not record:
        return False, "Not in the exact asset allowlist; manual review required."
    if not record.get("licence_url") or not record.get("attribution"):
        return False, "Missing official licence URL or attribution."
    if candidate.get("licence_url") != record["licence_url"]:
        return False, "Licence metadata differs from the curated record."
    return True, "Curated licence evidence found; verify current upstream terms before publishing."
