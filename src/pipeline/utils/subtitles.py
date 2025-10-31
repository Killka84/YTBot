"""Helpers for generating subtitle files."""

from __future__ import annotations

from datetime import timedelta
from typing import Iterable, Sequence


class SubtitleSegment(dict):
    """A lightweight mapping used when building SRT files."""

    start: float
    end: float
    text: str


def _format_timestamp(seconds: float) -> str:
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    milliseconds = int((td.total_seconds() - total_seconds) * 1000)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"


def segments_to_srt(segments: Sequence[SubtitleSegment]) -> str:
    """Convert a sequence of subtitle segments into SRT format."""

    lines = []
    for index, segment in enumerate(segments, start=1):
        start = _format_timestamp(segment["start"])
        end = _format_timestamp(segment["end"])
        text = segment["text"].strip()
        lines.append(f"{index}")
        lines.append(f"{start} --> {end}")
        lines.append(text)
        lines.append("")
    return "\n".join(lines)
