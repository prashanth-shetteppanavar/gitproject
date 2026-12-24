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


def scan_repo_for_video_files(repo: dict[str, Any]) -> list[dict[str, Any]]:
    """Enumerate video paths in a candidate repo; all are review-only."""
    full_name = repo.get("full_name")
    branch = repo.get("default_branch")
    if not full_name or not branch:
        return []
    try:
        tree = get_json(f"{API}/repos/{full_name}/git/trees/{branch}", {"recursive": "1"})
    except requests.RequestException as exc:
        return [{
            "repository": full_name,
            "repository_url": repo.get("html_url"),
            "rights_status": "manual_review_required",
            "reason": f"Could not inspect repository tree: {exc}",
        }]
    assets = []
    for entry in tree.get("tree", []):
        path = entry.get("path", "")
        if Path(path).suffix.lower() not in VIDEO_EXTENSIONS:
            continue
        assets.append({
            "repository": full_name,
            "repository_url": repo.get("html_url"),
            "path": path,
            "download_url": f"https://raw.githubusercontent.com/{full_name}/{branch}/{path}",
            "size_bytes": entry.get("size"),
            "sha": entry.get("sha"),
            "rights_status": "manual_review_required",
            "reason": "Found a video file, but this repository/file has not passed the exact-asset licence allowlist.",
        })
    return assets


def search_candidate_repositories() -> list[dict[str, Any]]:
    """Search public repositories, then inspect candidate trees for video files.

    Results are always review-only; no broad search result is auto-approved.
    """
    found: dict[str, dict[str, Any]] = {}
    for query in SEARCH_QUERIES:
        payload = get_json(f"{API}/search/repositories", {"q": query, "sort": "updated", "per_page": 10})
        for repo in payload.get("items", []):
            full_name = repo.get("full_name")
            if full_name:
                found[full_name] = repo
    results: list[dict[str, Any]] = []
    for repo in found.values():
        results.extend(scan_repo_for_video_files(repo))
    return results


def scan_review_sources() -> list[dict[str, Any]]:
    """Scan hand-picked promising repositories, but keep all assets review-only."""
    data = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    candidates: list[dict[str, Any]] = []
    for source in data.get("review_sources", []):
        repo = source["repository"]
        branch = source["default_branch"]
        try:
            tree = get_json(f"{API}/repos/{repo}/git/trees/{branch}", {"recursive": "1"})
        except requests.RequestException as exc:
            candidates.append({
                "repository": repo,
                "rights_status": "manual_review_required",
                "reason": f"Could not inspect priority review source: {exc}",
            })
            continue
        wanted = set(source.get("asset_paths", []))
        for entry in tree.get("tree", []):
            path = entry.get("path", "")
            if path not in wanted:
                continue
            candidates.append({
                "repository": repo,
                "repository_url": f"https://github.com/{repo}",
                "path": path,
                "download_url": f"https://raw.githubusercontent.com/{repo}/{branch}/{path}",
                "declared_licence": source.get("declared_licence"),
                "licence_file": source.get("licence_file"),
                "declared_credit": source.get("declared_credit"),
                "source_creator": source.get("source_creator"),
                "rights_status": "priority_manual_review",
                "reason": source.get("review_reason"),
                "sha": entry.get("sha"),
                "size_bytes": entry.get("size"),
            })
    return candidates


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
    """Combine curated repository scans with broad GitHub video-file discovery."""
    curated = scan_curated_repositories()
    priority = scan_review_sources()
    curated_keys = {(item.get("repository"), item.get("path")) for item in curated + priority}
    other = search_candidate_repositories()
    for item in other:
        if (item.get("repository"), item.get("path")) not in curated_keys:
            curated.append(item)
    return curated + priority
