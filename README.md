# YTBot

YTBot turns a source YouTube video into a narrated, storyboarded short that is re-uploaded to your own channel. The pipeline mirrors the stages described in the original prototype: transcript retrieval, LLM planning, voice synthesis, image generation, scene assembly, and final upload.

## Features

- **Transcript retrieval** with [`youtube-transcript-api`](https://pypi.org/project/youtube-transcript-api/) and automatic language fallback.
- **LLM storyboarding** powered by OpenAI Structured Outputs for deterministic scene plans.
- **Narration synthesis** through the ElevenLabs text-to-speech API with per-scene files.
- **Image generation** via Stability AI (default) or OpenAI image APIs.
- **Scene rendering** that stitches narration, imagery, and subtitles together with FFmpeg.
- **YouTube upload** using the YouTube Data API v3.

All functionality is exposed as a Python package under `src/pipeline/` with a CLI entry point for end-to-end execution.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install youtube-transcript-api openai requests google-api-python-client oauth2client elevenlabs ffmpeg-python
```

FFmpeg must be available on your system `PATH`. On macOS you can install it with `brew install ffmpeg`, and on Ubuntu with `apt install ffmpeg`.

## Environment configuration

Create a `.env` or export the following variables before running the pipeline:

| Variable | Description |
| --- | --- |
| `OPENAI_API_KEY` | API key for OpenAI text and image models. |
| `ELEVENLABS_API_KEY` | API key for ElevenLabs text-to-speech. |
| `YTBOT_ELEVENLABS_VOICE` | Voice ID to use for narration. |
| `STABILITY_API_KEY` | Stability AI key (required when `YTBOT_IMAGE_PROVIDER=stability`). |
| `YTBOT_IMAGE_PROVIDER` | Either `stability` (default) or `openai`. |
| `YTBOT_IMAGE_MODEL` | Optional override for the image model. |
| `YTBOT_LLM_MODEL` | OpenAI model to use for storyboarding (defaults to `gpt-4o-mini`). |
| `YTBOT_TTS_MODEL` | ElevenLabs TTS model (defaults to `eleven_multilingual_v2`). |
| `YTBOT_FRAME_RATE` | Output frame rate (defaults to `30`). |
| `YTBOT_TRANSCRIPT_LANGUAGES` | Comma-separated language codes to try for transcripts. |
| `YTBOT_WORKSPACE` | Directory used for temporary assets and final renders. |
| `YTBOT_OUTPUT_FILENAME` | Name of the final MP4 file (defaults to `rendered_video.mp4`). |
| `YTBOT_YOUTUBE_CREDENTIALS` | Path to a Google OAuth client secret JSON for uploads. |

The helper in `pipeline.config.load_config()` validates that required keys are present and prepares the workspace.

## CLI usage

Once dependencies and environment variables are configured you can run the full pipeline via the CLI entry point:

```bash
python -m pipeline.cli "https://www.youtube.com/watch?v=dQw4w9WgXcQ" \
  --title "My AI generated short" \
  --description "Created automatically by YTBot"
```

Add `--no-upload` to skip the YouTube upload step and keep the rendered video locally. The script prints the location of the rendered MP4 and, when uploads are enabled, the resulting YouTube video ID.

### Prerequisites for upload

1. Create a Google Cloud project with the YouTube Data API enabled.
2. Generate an OAuth client secret (desktop application) and point `YTBOT_YOUTUBE_CREDENTIALS` to the downloaded JSON file.
3. On first run you will be prompted to authorise the application in your browser; credentials are cached alongside the client secret for subsequent runs.

### Temporary storage and assets

Assets are written beneath the directory specified by `YTBOT_WORKSPACE`. The utilities in `pipeline.utils` handle deterministic file naming, temporary directories, and subtitle assembly. Generated narration, subtitles, and image assets are preserved for inspection until the process completes.

## Programmatic usage

The package exposes `pipeline.run_pipeline()` for integration in other applications:

```python
from pipeline import run_pipeline

result = run_pipeline("https://youtu.be/dQw4w9WgXcQ", upload=False)
print(result["video_path"])  # Path to the rendered MP4
```

When `upload=True` (the default) the dictionary also includes `youtube_video_id` with the uploaded video identifier.

