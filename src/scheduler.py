"""PeakReel command-line entry point. Discovery does not publish content."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETTINGS_PATH = ROOT / "config" / "settings.example.json"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def check() -> int:
    settings = load_json(SETTINGS_PATH)
    print("PeakReel AutoPublisher configuration check")
    print(f"Timezone: {settings.get('timezone')}")
    print(f"Daily post target: {settings.get('daily_post_target')}")
    print(f"Schedule: {', '.join(settings.get('schedule_ist', []))} IST")
    print(f"Publishing enabled: {settings.get('publishing', {}).get('enabled', False)}")
    print("No videos are uploaded by this check.")
    return 0


def discover() -> int:
    from src.github_discovery import discover_candidates
    from src.rights_gate import assess

    from src.content_ranker import score_candidate

    candidates = discover_candidates()
    for item in candidates:
        eligible, note = assess(item)
        item["rights_gate_passed_to_review"] = eligible
        item["rights_review_note"] = note
    candidates = [score_candidate(item) for item in candidates]
    candidates.sort(key=lambda item: item.get("creative_potential_score", 0), reverse=True)

    output = ROOT / "queue" / "candidates.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"candidates": candidates}, indent=2), encoding="utf-8")
    curated = sum(1 for item in candidates if item.get("rights_gate_passed_to_review"))
    review = len(candidates) - curated
    print(f"Found {len(candidates)} video candidates; {curated} have curated licence evidence; {review} require manual review.")
    print("Discovery only: no media downloaded and no social posts published.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="PeakReel GitHub video discovery")
    parser.add_argument("--check", action="store_true", help="Validate project settings")
    parser.add_argument("--discover", action="store_true", help="Discover GitHub video candidates")
    args = parser.parse_args()
    if args.check:
        return check()
    if args.discover:
        return discover()
    parser.error("Choose --check or --discover. Publishing is not enabled in this build.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
