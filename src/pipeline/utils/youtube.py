"""YouTube-specific helpers."""

from __future__ import annotations

from urllib.parse import parse_qs, urlparse


def extract_video_id(url: str) -> str:
    """Extract a YouTube video ID from a URL or return the ID if already provided."""

    if "".join(url.split()).isalnum() and len(url) == 11:
        return url

    parsed = urlparse(url)
    if parsed.hostname in {"youtu.be"}:
        return parsed.path.lstrip("/")
    if parsed.hostname and parsed.hostname.endswith("youtube.com"):
        if parsed.path == "/watch":
            query = parse_qs(parsed.query)
            video_id = query.get("v", [""])[0]
            if video_id:
                return video_id
        if parsed.path.startswith("/shorts/"):
            return parsed.path.split("/")[2]
    raise ValueError(f"Could not extract a YouTube video ID from: {url}")
