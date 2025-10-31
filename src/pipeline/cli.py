"""Command-line interface for running the YTBot pipeline."""

from __future__ import annotations

import argparse
import sys

from .config import load_config
from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate and upload a narrated video from a YouTube link."
    )
    parser.add_argument("youtube_url", help="Source YouTube URL to summarise")
    parser.add_argument(
        "--no-upload",
        action="store_true",
        help="Generate the video without uploading it to YouTube.",
    )
    parser.add_argument("--title", help="Custom YouTube title", default=None)
    parser.add_argument("--description", help="Custom YouTube description", default=None)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config = load_config()

    result = run_pipeline(
        args.youtube_url,
        config=config,
        upload=not args.no_upload,
        title=args.title,
        description=args.description,
    )

    print(f"Video created at: {result['video_path']}")
    if result.get("youtube_video_id"):
        print(f"Uploaded to YouTube with ID: {result['youtube_video_id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
