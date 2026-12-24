"""Transparent editorial ranking for short-form video candidates.

This is a prioritization heuristic, not a view forecast. Rights approval is a
separate mandatory gate and must always run before any download or publication.
"""
from __future__ import annotations

from pathlib import PurePosixPath


def _text(item: dict, *keys: str) -> str:
    return " ".join(str(item.get(key) or "") for key in keys).lower()


def score_candidate(item: dict) -> dict:
    path = str(item.get("path") or "")
    text = _text(item, "title", "description", "reason", "creative_notes", "path")
    score = 0
    signals: list[str] = []

    # Format fit: prioritize vertical-first and short-form assets.
    if any(term in text for term in ("9:16", "vertical", "shorts", "reel", "portrait")):
        score += 18
        signals.append("vertical-first format signal")
    duration = item.get("duration_seconds")
    if isinstance(duration, (int, float)):
        if 15 <= duration <= 60:
            score += 12
            signals.append("duration fits a concise short-form story")
        elif 60 < duration <= 180:
            score += 7
            signals.append("duration may fit an extended short")
        elif duration > 180:
            score -= 5
            signals.append("long source will need a purposeful short edit")

    # Narrative / emotional hook potential.
    hook_terms = {
        "surprise": ("twist", "unexpected", "secret", "reveal", "surprise"),
        "emotion": ("love", "friendship", "rescue", "stray", "family", "hope", "loss"),
        "comedy": ("comedy", "funny", "humor", "humour", "prank", "awkward"),
        "transformation": ("transformation", "before and after", "journey", "hero", "change"),
        "action": ("chase", "adventure", "fight", "race", "mission", "escape"),
    }
    matched = [label for label, terms in hook_terms.items() if any(term in text for term in terms)]
    if matched:
        score += min(24, 8 * len(matched))
        signals.append("story-hook signals: " + ", ".join(matched))

    # Originality/editability signals.
    editable_terms = ("script", "narration", "voice", "scene", "stems", "project", "source files")
    if any(term in text for term in editable_terms):
        score += 12
        signals.append("source materials may support a genuinely original localized edit")
    if any(term in text for term in ("kannada", "india", "local", "regional")):
        score += 6
        signals.append("regional localization opportunity")

    # Basic technical clues. Actual FFprobe inspection is still required.
    suffix = PurePosixPath(path).suffix.lower()
    if suffix in {".mp4", ".mov", ".m4v", ".webm"}:
        score += 5
        signals.append("supported video container")
    size = item.get("size_bytes")
    if isinstance(size, int) and 0 < size <= 250 * 1024 * 1024:
        score += 4
        signals.append("practical source-file size")
    elif isinstance(size, int) and size > 1_000 * 1024 * 1024:
        score -= 3
        signals.append("large source file may increase processing cost")

    # Rights evidence is only a discovery signal, never legal clearance.
    rights = str(item.get("rights_status") or "")
    if rights in {"allowlisted_source_needs_asset_review", "priority_manual_review"}:
        score += 3
        signals.append("source has a documented review trail; exact asset still needs clearance")
    if rights in {"manual_review_required", "priority_manual_review"}:
        score = min(score, 59)
        signals.append("review-only: blocked from publishing pending rights and quality checks")

    score = max(0, min(score, 100))
    return {
        **item,
        "creative_potential_score": score,
        "creative_potential_signals": signals,
        "score_disclaimer": "Editorial prioritization only; not a prediction of views, retention, or virality.",
    }
