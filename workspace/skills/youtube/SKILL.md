# YouTube Skill

YouTube Data API integration for OpenClaw.

## Setup

1. Get API key from Google Cloud Console: https://console.cloud.google.com/
2. Enable YouTube Data API v3
3. Set environment variable:
```bash
export YOUTUBE_API_KEY="your-api-key"
```

## Usage

### Search videos
```bash
python3 /workspace/projects/workspace/skills/youtube/scripts/youtube_cli.py search \
  --query "OpenClaw tutorial" --max-results 10
```

### Get channel videos
```bash
python3 /workspace/projects/workspace/skills/youtube/scripts/youtube_cli.py channel \
  --channel-id "UC..." --max-results 10
```

### Get video details
```bash
python3 /workspace/projects/workspace/skills/youtube/scripts/youtube_cli.py video \
  --video-id "dQw4w9WgXcQ"
```

### List channel uploads (newest first)
```bash
python3 /workspace/projects/workspace/skills/youtube/scripts/youtube_cli.py uploads \
  --channel-id "UC..." --max-results 5
```
