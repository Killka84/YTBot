"""Video rendering utilities using FFmpeg."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List, Sequence

from .config import PipelineConfig
from .images import SceneImage
from .tts import NarrationSegment
from .utils import create_asset_path, save_text, segments_to_srt


class RenderingError(RuntimeError):
    """Raised when FFmpeg fails to render the final video."""


def _build_concat_file(
    audio_segments: Sequence[NarrationSegment],
    workspace: Path,
) -> Path:
    entries = []
    for segment in audio_segments:
        entries.append(f"file '{segment.audio_path.as_posix()}'")
    concat_file = create_asset_path(workspace, "narration_concat", ".txt")
    save_text(concat_file, "\n".join(entries))
    return concat_file


def combine_audio(audio_segments: Sequence[NarrationSegment], workspace: Path) -> Path:
    concat_file = _build_concat_file(audio_segments, workspace)
    output_path = create_asset_path(workspace, "narration", ".mp3")
    command = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
        "-c",
        "copy",
        str(output_path),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RenderingError(result.stderr)
    return output_path


def build_subtitles(audio_segments: Sequence[NarrationSegment], workspace: Path) -> Path:
    segments = []
    for segment in audio_segments:
        segments.append(
            {
                "start": segment.scene.start,
                "end": segment.scene.end,
                "text": segment.scene.narration,
            }
        )
    srt = segments_to_srt(segments)
    subtitle_path = create_asset_path(workspace, "captions", ".srt")
    save_text(subtitle_path, srt)
    return subtitle_path


def render_video(
    images: Sequence[SceneImage],
    audio_path: Path,
    subtitles: Path,
    config: PipelineConfig,
    workspace: Path,
) -> Path:
    image_list = create_asset_path(workspace, "images", ".txt")
    entries = []
    duration = 0.0
    for image in images:
        scene_duration = max(image.scene.end - image.scene.start, 0.5)
        entries.append(f"file '{image.image_path.as_posix()}'")
        entries.append(f"duration {scene_duration:.2f}")
        duration += scene_duration
    save_text(image_list, "\n".join(entries))

    staged_video = create_asset_path(workspace, "staged", ".mp4")
    command = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(image_list),
        "-vsync",
        "vfr",
        str(staged_video),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RenderingError(result.stderr)

    final_video = config.output_path
    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(staged_video),
        "-i",
        str(audio_path),
        "-vf",
        f"subtitles={subtitles.as_posix()}",
        "-r",
        str(config.models.render_frame_rate),
        str(final_video),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RenderingError(result.stderr)
    return final_video
