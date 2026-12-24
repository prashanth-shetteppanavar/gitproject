"""Transparent creative-potential ranking; not a virality predictor.

Scores are editorial heuristics based on format fit, hook potential, story arc,
emotion, editability and source evidence. They must never override rights checks.
"""
from __future__ import annotations


def score_candidate(item: dict) -> dict:
    path = (item.get("path") or "").lower()
    title = (item.get("title") or path).lower()
    reason = (item.get("reason") or "").lower()
    score = 0
    signals: list[str] = []

    if "biscuit" in title or "biscuit" in path or "stray dog" in reason:
        score += 25
        signals.append("recognizable emotional animal-hero premise")
    if "9:16" in reason or "vertical" in reason or "biscuit" in path:
        score += 20
        signals.append("vertical-first short-form suitability")
    if any(word in title + " " + path for word in ("script", "narration", "scenes", "prompts")):
        score += 15
        signals.append("editable source materials enable original localized storytelling")
    if any(word in title + " " + path for word in ("sally", "chadwick", "hero", "rescue", "strong")):
        score += 10
        signals.append("character/action hook potential")
    if item.get("declared_licence") or item.get("licence"):
        score += 10
        signals.append("licence evidence is documented but still requires verification")
    if item.get("size_bytes") and item["size_bytes"] > 0:
        score += 5
        signals.append("GitHub reports a media/file object")
    if item.get("rights_status") in {"manual_review_required", "priority_manual_review"}:
        score = min(score, 65)
        signals.append("held from publishing until manual rights review")

    return {
        **item,
        "creative_potential_score": min(score, 100),
        "creative_potential_signals": signals,
        "score_disclaimer": "Editorial prioritization only; no view or virality guarantee.",
    }
