"""YouTube Data API uploader."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from oauth2client.file import Storage
from oauth2client.tools import run_flow
from oauth2client.client import flow_from_clientsecrets

from .config import PipelineConfig

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def upload_video(
    video_path: Path,
    title: str,
    description: str,
    config: PipelineConfig,
    thumbnail: Optional[Path] = None,
) -> str:
    """Upload *video_path* to YouTube and return the video ID."""

    if not config.api.youtube_credentials_file:
        raise RuntimeError(
            "YTBOT_YOUTUBE_CREDENTIALS must be set to upload videos to YouTube."
        )

    storage = Storage(config.api.youtube_credentials_file.with_suffix(".storage"))
    credentials = storage.get()
    if credentials is None or credentials.invalid:
        flow = flow_from_clientsecrets(
            config.api.youtube_credentials_file,
            scope=SCOPES,
            message="Set up a Google Cloud OAuth client for the YouTube Data API.",
        )
        credentials = run_flow(flow, storage)

    youtube = build("youtube", "v3", credentials=credentials)

    body = {
        "snippet": {"title": title, "description": description},
        "status": {"privacyStatus": "private"},
    }

    media = MediaFileUpload(video_path.as_posix(), chunksize=-1, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        _, response = request.next_chunk()
    video_id = response["id"]

    if thumbnail:
        youtube.thumbnails().set(videoId=video_id, media_body=thumbnail.as_posix()).execute()

    return video_id
