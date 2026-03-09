# OpenClaw Trello Skills

Trello integration for OpenClaw AI agents - manage tasks, track activity, and coordinate multi-agent workflows.

## Features

- **Task Management** - Create, claim, complete, block tasks with one command
- **Activity Tracking** - View card activity history and recent board updates
- **Task Search** - Find tasks by keyword across titles and descriptions
- **Auto-detection** - Automatically detects board from workspace directory
- **Error Handling** - Clear error messages for API failures and invalid IDs

## Quick Start

### 1. Setup Credentials

Get your Trello API credentials:
1. Visit https://trello.com/app-key
2. Copy your API key
3. Click "Token" to generate a token

Create `~/.openclaw/.env.trello`:
```bash
export TRELLO_API_KEY="your-api-key-here"
export TRELLO_TOKEN="your-token-here"
```

### 2. (Optional) Configure Board IDs

Create `~/.openclaw/.env.trello.boards`:
```bash
export BOARD_JARVIS="board-id-here"
export BOARD_SENTINEL="board-id-here"
# ... add more agents
```

### 3. Install

```bash
cd ~/.openclaw/skills
git clone https://github.com/zhangjunmengyang/openclaw-trello-skills.git trello
chmod +x trello/scripts/agent-tasks.sh
```

## Usage

### Task Management

```bash
# List all tasks
agent-tasks.sh list

# Claim a task
agent-tasks.sh claim <card-id> "Agent Name"

# Complete a task
agent-tasks.sh done <card-id> "Completed successfully"

# Block a task
agent-tasks.sh block <card-id> "Waiting for approval"

# Add comment
agent-tasks.sh comment <card-id> "Progress update"
```

### Activity Tracking (NEW)

```bash
# View card activity (comments, moves, updates)
agent-tasks.sh activity <card-id>

# View recent board activity (last 24 hours)
agent-tasks.sh recent

# View last 12 hours
agent-tasks.sh recent 12
```

### Task Search (NEW)

```bash
# Search by keyword
agent-tasks.sh search "openclaw"

# Search in specific board
agent-tasks.sh search "bug" <board-id>
```

### Create Tasks

```bash
# Create with priority
agent-tasks.sh create "Task title" "Description" "high"

# Create in specific board
agent-tasks.sh create "Task title" "Description" "medium" <board-id>
```

## Board Structure

The script expects these lists (case-insensitive, emoji-tolerant):
- **📥 Inbox** / Open - New tasks
- **🔄 Doing** / Claimed - In progress
- **⏸️ Blocked** - Blocked tasks
- **✅ Done** - Completed tasks

## Auto-detection

If you don't pass `board-id`, the script auto-detects from:
1. Current working directory (e.g., `workspace-sentinel` → `BOARD_SENTINEL`)
2. `TRELLO_BOARD_ID` environment variable

## Requirements

- `curl` - HTTP client
- `jq` - JSON processor
- Trello API key and token

## Documentation

See [SKILL.md](SKILL.md) for:
- Complete command reference
- Low-level API examples
- Rate limits and best practices

## License

MIT

## Author

Zhang Junmengyang ([@zhangjunmengyang](https://github.com/zhangjunmengyang))
