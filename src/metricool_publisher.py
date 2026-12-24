"""Metricool REST API publishing adapter.

This adapter only schedules posts when the explicit environment switch
METRICOOL_AUTO_PUBLISH=true is set. Keep the API token in GitHub Secrets.
"""
from __future__ import annotations

import os
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

BASE_URL = "https://app.metricool.com/api/v2/scheduler/posts"


def schedule_video(
    *,
    publication_time: datetime,
    timezone: str,
    caption: str,
    media_url: str,
    networks: list[str],
    youtube_title: str | None = None,
    youtube_type: str | None = None,
    instagram_type: str = "REEL",
    facebook_type: str = "REEL",
    tiktok_privacy: str = "PUBLIC_TO_EVERYONE",
) -> dict:
    """Create one Metricool scheduled post for selected connected networks."""
    if os.getenv("METRICOOL_AUTO_PUBLISH", "false").lower() != "true":
        raise RuntimeError("Publishing is disabled. Set METRICOOL_AUTO_PUBLISH=true only after test approval.")

    token = os.getenv("METRICOOL_USER_TOKEN")
    user_id = os.getenv("METRICOOL_USER_ID")
    blog_id = os.getenv("METRICOOL_BLOG_ID")
    if not all((token, user_id, blog_id)):
        raise RuntimeError("Missing Metricool API credentials or brand identifiers.")

    if publication_time.tzinfo is None:
        publication_time = publication_time.replace(tzinfo=ZoneInfo(timezone))
    if publication_time <= datetime.now(publication_time.tzinfo):
        raise ValueError("Publication time must be in the future.")
    if not media_url.startswith("https://"):
        raise ValueError("Metricool media URL must be a public HTTPS URL.")

    providers = [{"network": name.lower()} for name in networks]
    payload = {
        "publicationDate": {
            "dateTime": publication_time.strftime("%Y-%m-%dT%H:%M:%S"),
            "timezone": timezone,
        },
        "text": caption,
        "providers": providers,
        "media": [media_url],
        "saveExternalMediaFiles": True,
        "autoPublish": True,
    }
    if "instagram" in networks:
        payload["instagramData"] = {"type": instagram_type}
    if "facebook" in networks:
        payload["facebookData"] = {"type": facebook_type}
    if "youtube" in networks:
        if not youtube_title or not youtube_type:
            raise ValueError("YouTube posts require a title and type (short or video).")
        payload["youtubeData"] = {"type": youtube_type, "title": youtube_title}
    if "tiktok" in networks:
        payload["tiktokData"] = {"privacyOption": tiktok_privacy}

    response = requests.post(
        BASE_URL,
        params={"blogId": blog_id, "userId": user_id},
        headers={"X-Mc-Auth": token, "Content-Type": "application/json"},
        json=payload,
        timeout=90,
    )
    response.raise_for_status()
    return response.json()
