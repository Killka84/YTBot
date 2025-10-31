"""Image generation for storyboard scenes."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Sequence

import requests

from .config import PipelineConfig
from .storyboard import StoryboardScene
from .utils import create_asset_path, save_binary


@dataclass
class SceneImage:
    scene: StoryboardScene
    image_path: Path


STABILITY_URL = "https://api.stability.ai/v2beta/stable-image/generate/core"
OPENAI_IMAGE_URL = "https://api.openai.com/v1/images"


def generate_images(
    scenes: Sequence[StoryboardScene],
    config: PipelineConfig,
    output_dir: Path,
) -> List[SceneImage]:
    """Generate images for each storyboard scene using the configured provider."""

    if config.models.image_provider == "stability":
        return _generate_with_stability(scenes, config, output_dir)
    if config.models.image_provider == "openai":
        return _generate_with_openai(scenes, config, output_dir)
    raise ValueError(f"Unsupported image provider: {config.models.image_provider}")


def _generate_with_stability(
    scenes: Sequence[StoryboardScene],
    config: PipelineConfig,
    output_dir: Path,
) -> List[SceneImage]:
    headers = {
        "Authorization": f"Bearer {config.api.stability_api_key}",
        "Accept": "image/png",
    }
    images: List[SceneImage] = []
    for scene in scenes:
        payload = {
            "prompt": scene.prompt,
            "output_format": "png",
            "model": config.models.image_model or "sd3-medium",
        }
        response = requests.post(
            STABILITY_URL,
            headers=headers,
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        image_path = create_asset_path(output_dir, f"scene_{scene.index}", ".png")
        save_binary(image_path, response.content)
        images.append(SceneImage(scene=scene, image_path=image_path))
    return images


def _generate_with_openai(
    scenes: Sequence[StoryboardScene],
    config: PipelineConfig,
    output_dir: Path,
) -> List[SceneImage]:
    headers = {
        "Authorization": f"Bearer {config.api.openai_api_key}",
    }
    images: List[SceneImage] = []
    for scene in scenes:
        payload = {
            "model": config.models.image_model or "gpt-image-1",
            "prompt": scene.prompt,
            "size": "1024x1024",
        }
        response = requests.post(
            f"{OPENAI_IMAGE_URL}/generations",
            headers=headers,
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()["data"][0]
        image_bytes = requests.get(data["url"], timeout=60).content
        image_path = create_asset_path(output_dir, f"scene_{scene.index}", ".png")
        save_binary(image_path, image_bytes)
        images.append(SceneImage(scene=scene, image_path=image_path))
    return images
