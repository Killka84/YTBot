"""Temporary storage utilities."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Iterator


@contextmanager
def workspace_tempdir(base: Path) -> Iterator[Path]:
    """Yield a temporary directory located inside *base*."""

    base.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=base) as tmp:
        yield Path(tmp)
