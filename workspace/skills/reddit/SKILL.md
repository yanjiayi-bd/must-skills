# Reddit Skill

Reddit API integration for OpenClaw.

## Setup

1. Create Reddit app: https://www.reddit.com/prefs/apps
2. Get client_id and client_secret
3. Set environment variables:
```bash
export REDDIT_CLIENT_ID="your-client-id"
export REDDIT_CLIENT_SECRET="your-client-secret"
export REDDIT_USERNAME="your-username"
export REDDIT_PASSWORD="your-password"
export REDDIT_USER_AGENT="OpenClawBot/1.0"
```

## Usage

### Get subreddit posts
```bash
python3 /workspace/projects/workspace/skills/reddit/scripts/reddit_cli.py subreddit \
  --name "technology" --limit 10 --sort hot
```

### Search Reddit
```bash
python3 /workspace/projects/workspace/skills/reddit/scripts/reddit_cli.py search \
  --query "OpenClaw" --limit 10
```

### Get user profile
```bash
python3 /workspace/projects/workspace/skills/reddit/scripts/reddit_cli.py user \
  --username "spez"
```
