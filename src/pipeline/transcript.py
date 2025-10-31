"""Transcript retrieval logic."""

from __future__ import annotations

from typing import Iterable, List, Sequence

from .utils import extract_video_id


class TranscriptSegment(dict):
    """A dictionary representing transcript data."""

    start: float
    duration: float
    text: str


def fetch_transcript(youtube_url: str, languages: Sequence[str]) -> List[TranscriptSegment]:
    """Fetch a transcript for *youtube_url* in one of *languages*."""

    video_id = extract_video_id(youtube_url)
    from youtube_transcript_api import YouTubeTranscriptApi

    transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=languages)
    return [TranscriptSegment(item) for item in transcript]
