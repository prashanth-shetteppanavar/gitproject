"""Safe starter scheduler: validates setup without uploading anything."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETTINGS_PATH = ROOT / "config" / "settings.example.json"
MANIFEST_PATH = ROOT / "queue" / "manifest.example.json"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def check() -> int:
    settings = load_json(SETTINGS_PATH)
    manifest = load_json(MANIFEST_PATH)
    items = manifest.get("items", [])
    print("PeakReel AutoPublisher configuration check")
    print(f"Timezone: {settings.get('timezone')}")
    print(f"Daily target: {settings.get('daily_upload_target')}")
    print(f"Queue records: {len(items)}")
    print("Publishing: DISABLED (setup and private test required)")

    problems = []
    for index, item in enumerate(items, start=1):
        for field in ("id", "file_uri", "title", "source_url", "rights_basis", "license_name", "permission_evidence"):
            value = str(item.get(field, "")).strip()
            if not value or value.startswith("REPLACE_WITH"):
                problems.append(f"Queue item {index}: set a valid {field}")
        if item.get("rights_basis") not in {
            "owner_created_or_written_permission_or_verified_license"
        }:
            problems.append(f"Queue item {index}: rights_basis must be reviewed and explicit")

    if problems:
        print("\nSetup items to complete:")
        for problem in problems:
            print(f"- {problem}")
    else:
        print("Example queue structure is complete. This check does not verify legal rights.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Validate starter configuration only")
    args = parser.parse_args()
    if args.check:
        return check()
    parser.error("No publishing command is enabled yet. Complete OAuth, storage, and private testing first.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
