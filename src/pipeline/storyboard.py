"""Storyboarding via OpenAI structured outputs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Sequence

from .config import PipelineConfig
from .transcript import TranscriptSegment


@dataclass
class StoryboardScene:
    index: int
    prompt: str
    narration: str
    start: float
    end: float


def _build_prompt(transcript: Sequence[TranscriptSegment]) -> str:
    transcript_text = "\n".join(
        f"[{segment['start']:.2f}] {segment['text']}" for segment in transcript
    )
    return (
        "You are an assistant that plans short-form educational videos. "
        "Generate concise scene descriptions and voiceover narration."\
        "\n\nTranscript:\n" + transcript_text
    )


def generate_storyboard(
    transcript: Sequence[TranscriptSegment], config: PipelineConfig
) -> List[StoryboardScene]:
    """Use the OpenAI API to build a structured storyboard."""

    from openai import OpenAI

    client = OpenAI(api_key=config.api.openai_api_key)
    response = client.responses.create(
        model=config.models.llm_model,
        input=_build_prompt(transcript),
        temperature=0.7,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "storyboard",
                "schema": {
                    "type": "object",
                    "properties": {
                        "scenes": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "prompt": {"type": "string"},
                                    "narration": {"type": "string"},
                                    "start": {"type": "number"},
                                    "end": {"type": "number"},
                                },
                                "required": [
                                    "prompt",
                                    "narration",
                                    "start",
                                    "end",
                                ],
                            },
                        }
                    },
                    "required": ["scenes"],
                },
            },
        },
    )

    payload = response.output[0].content[0].text
    import json

    data = json.loads(payload)
    scenes = []
    for idx, raw_scene in enumerate(data["scenes"], start=1):
        scenes.append(
            StoryboardScene(
                index=idx,
                prompt=raw_scene["prompt"],
                narration=raw_scene["narration"],
                start=float(raw_scene["start"]),
                end=float(raw_scene["end"]),
            )
        )
    return scenes
