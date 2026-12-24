"""Discover public GitHub video assets and label them by source trust.

Public GitHub search is discovery, not permission. Only exact assets in the
curated source manifest can advance to the rights-review stage.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
SOURCES_PATH = ROOT / "sources" / "github_sources.json"
API = "https://api.github.com"
VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
SEARCH_QUERIES = [
    '"open movie" animation video assets',
    '"public domain" video collection mp4',
    '"creative commons" animation short film video',
]


def headers() -> dict[str, str]:
    result = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        result["Authorization"] = f"Bearer {token}"
    return result


def get_json(url: str, params: dict[str, Any] | None = None) -> Any:
    response = requests.get(url, headers=headers(), params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def curated_asset_map() -> dict[str, dict[str, dict[str, Any]]]:
    data = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    return {
        source["repository"]: {asset["path"]: asset for asset in source["asset_paths"]}
        for source in data["sources"]
    }


def search_candidate_repositories() -> list[dict[str, Any]]:
    """Search GitHub repositories. These results are never auto-approved."""
    found: dict[str, dict[str, Any]] = {}
    for query in SEARCH_QUERIES:
        payload = get_json(f"{API}/search/repositories", {"q": query, "sort": "updated", "per_page": 10})
        for repo in payload.get("items", []):
            full_name = repo.get("full_name")
            if full_name:
                found[full_name] = {
                    "repository": full_name,
                    "repository_url": repo.get("html_url"),
                    "description": repo.get("description"),
                    "default_branch": repo.get("default_branch"),
                    "stars": repo.get("stargazers_count", 0),
                    "rights_status": "manual_review_required",
                    "reason": "Public GitHub search result; inspect exact asset and upstream licence before use.",
                }
    return list(found.values())


def scan_curated_repositories() -> list[dict[str, Any]]:
    data = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    allowlist = curated_asset_map()
    candidates: list[dict[str, Any]] = []

    for source in data["sources"]:
        repo = source["repository"]
        branch = source["default_branch"]
        tree = get_json(f"{API}/repos/{repo}/git/trees/{branch}", {"recursive": "1"})
        entries = tree.get("tree", [])
        for entry in entries:
            path = entry.get("path", "")
            if Path(path).suffix.lower() not in VIDEO_EXTENSIONS:
                continue
            asset = allowlist.get(repo, {}).get(path)
            download_url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
            if asset:
                candidates.append({
                    "repository": repo,
                    "repository_url": f"https://github.com/{repo}",
                    "path": path,
                    "download_url": download_url,
                    "title": asset["title"],
                    "creator": asset["creator"],
                    "licence": asset["licence"],
                    "licence_url": asset["licence_url"],
                    "attribution": asset["attribution"],
                    "rights_status": "allowlisted_source_needs_asset_review",
                    "whole_film_credit_requirement": asset.get("whole_film_credit_requirement", ""),
                    "sha": entry.get("sha"),
                    "size_bytes": entry.get("size"),
                })
            else:
                candidates.append({
                    "repository": repo,
                    "repository_url": f"https://github.com/{repo}",
                    "path": path,
                    "download_url": download_url,
                    "rights_status": "manual_review_required",
                    "reason": "Video file is not an exact path in the curated asset allowlist.",
                    "sha": entry.get("sha"),
                    "size_bytes": entry.get("size"),
                })
    return candidates


def discover_candidates() -> list[dict[str, Any]]:
    """Combine curated repository scans with broad GitHub discovery results."""
    candidates = scan_curated_repositories()
    curated_names = {item["repository"] for item in candidates}
    for repo in search_candidate_repositories():
        if repo["repository"] not in curated_names:
            candidates.append(repo)
    return candidates
