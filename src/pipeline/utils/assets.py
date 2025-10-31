"""Utilities for managing pipeline assets."""

from __future__ import annotations

from pathlib import Path
from typing import Optional


def ensure_directory(path: Path) -> Path:
    """Ensure that *path* exists as a directory."""

    path.mkdir(parents=True, exist_ok=True)
    return path


def create_asset_path(base_dir: Path, filename: str, suffix: str = "") -> Path:
    """Create a deterministic asset path under *base_dir*."""

    ensure_directory(base_dir)
    final_name = filename + suffix
    return base_dir / final_name


def save_binary(path: Path, data: bytes) -> Path:
    """Write binary *data* to *path*."""

    ensure_directory(path.parent)
    path.write_bytes(data)
    return path


def save_text(path: Path, data: str, encoding: str = "utf-8") -> Path:
    """Write textual *data* to *path*."""

    ensure_directory(path.parent)
    path.write_text(data, encoding=encoding)
    return path
