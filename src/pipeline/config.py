"""Configuration helpers for the YTBot pipeline."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class APIConfig:
    """Holds API credentials required by the pipeline."""

    openai_api_key: str
    elevenlabs_api_key: str
    stability_api_key: Optional[str] = None
    youtube_credentials_file: Optional[Path] = None


@dataclass
class ModelConfig:
    """Holds model and asset selection preferences."""

    llm_model: str
    voice_id: str
    tts_model: str = "eleven_multilingual_v2"
    image_provider: str = "stability"
    image_model: Optional[str] = None
    render_frame_rate: int = 30


@dataclass
class PipelineConfig:
    """Aggregate pipeline configuration object."""

    api: APIConfig
    models: ModelConfig
    workspace: Path
    transcript_languages: List[str] = field(default_factory=lambda: ["en"])
    output_filename: str = "rendered_video.mp4"

    @property
    def output_path(self) -> Path:
        return self.workspace / self.output_filename


def _get_env_list(name: str, default: Iterable[str]) -> List[str]:
    value = os.environ.get(name)
    if not value:
        return list(default)
    return [item.strip() for item in value.split(",") if item.strip()]


def load_config() -> PipelineConfig:
    """Create a :class:`PipelineConfig` from environment variables."""

    workspace = Path(os.environ.get("YTBOT_WORKSPACE", "./workspace")).resolve()
    workspace.mkdir(parents=True, exist_ok=True)

    youtube_credentials_file = os.environ.get("YTBOT_YOUTUBE_CREDENTIALS")

    config = PipelineConfig(
        api=APIConfig(
            openai_api_key=os.environ.get("OPENAI_API_KEY", ""),
            elevenlabs_api_key=os.environ.get("ELEVENLABS_API_KEY", ""),
            stability_api_key=os.environ.get("STABILITY_API_KEY"),
            youtube_credentials_file=Path(youtube_credentials_file).expanduser().resolve()
            if youtube_credentials_file
            else None,
        ),
        models=ModelConfig(
            llm_model=os.environ.get("YTBOT_LLM_MODEL", "gpt-4o-mini"),
            voice_id=os.environ.get("YTBOT_ELEVENLABS_VOICE", ""),
            tts_model=os.environ.get("YTBOT_TTS_MODEL", "eleven_multilingual_v2"),
            image_provider=os.environ.get("YTBOT_IMAGE_PROVIDER", "stability"),
            image_model=os.environ.get("YTBOT_IMAGE_MODEL"),
            render_frame_rate=int(os.environ.get("YTBOT_FRAME_RATE", "30")),
        ),
        workspace=workspace,
        transcript_languages=_get_env_list("YTBOT_TRANSCRIPT_LANGUAGES", ["en"]),
        output_filename=os.environ.get("YTBOT_OUTPUT_FILENAME", "rendered_video.mp4"),
    )

    _validate_config(config)
    return config


def _validate_config(config: PipelineConfig) -> None:
    if not config.api.openai_api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is required. Set it in the environment or secrets store."
        )
    if not config.api.elevenlabs_api_key:
        raise RuntimeError(
            "ELEVENLABS_API_KEY is required. Set it in the environment or secrets store."
        )
    if not config.models.voice_id:
        raise RuntimeError(
            "YTBOT_ELEVENLABS_VOICE is required to select a voice for narration."
        )
    if (
        config.models.image_provider == "stability"
        and not config.api.stability_api_key
    ):
        raise RuntimeError(
            "STABILITY_API_KEY is required when using the Stability image provider."
        )
    if (
        config.api.youtube_credentials_file
        and not config.api.youtube_credentials_file.exists()
    ):
        raise FileNotFoundError(
            f"YouTube credentials file not found: {config.api.youtube_credentials_file}"
        )
