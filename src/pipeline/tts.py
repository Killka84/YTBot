"""ElevenLabs text-to-speech helpers with timestamp alignment."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence

import requests

from .config import PipelineConfig
from .utils import create_asset_path, save_binary
from .storyboard import StoryboardScene


@dataclass
class NarrationSegment:
    scene: StoryboardScene
    audio_path: Path


ELEVENLABS_TTS_URL = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"


def synthesize_narration(
    scenes: Sequence[StoryboardScene],
    config: PipelineConfig,
    output_dir: Path,
) -> List[NarrationSegment]:
    """Create narration audio for each storyboard scene."""

    headers = {
        "xi-api-key": config.api.elevenlabs_api_key,
        "Content-Type": "application/json",
    }

    segments: List[NarrationSegment] = []
    for scene in scenes:
        payload = {
            "text": scene.narration,
            "model_id": config.models.tts_model,
            "voice_settings": {"stability": 0.4, "similarity_boost": 0.8},
        }
        response = requests.post(
            ELEVENLABS_TTS_URL.format(voice_id=config.models.voice_id),
            headers=headers,
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        audio_path = create_asset_path(output_dir, f"scene_{scene.index}", ".mp3")
        save_binary(audio_path, response.content)
        segments.append(NarrationSegment(scene=scene, audio_path=audio_path))
    return segments
