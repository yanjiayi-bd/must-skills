---
name: trello
description: Manage Trello boards, lists, and cards via the Trello REST API.
homepage: https://developer.atlassian.com/cloud/trello/rest/
metadata: {"clawdbot":{"emoji":"📋","requires":{"bins":["jq"],"env":["TRELLO_API_KEY","TRELLO_TOKEN"]}}}
---

# Trello Skill

Manage Trello boards, lists, and cards directly from Clawdbot.

## Setup

1. Get your API key: https://trello.com/app-key
2. Generate a token (click "Token" link on that page)
3. Set environment variables in `~/.openclaw/.env.trello`:
   ```bash
   export TRELLO_API_KEY="your-api-key"
   export TRELLO_TOKEN="your-token"
   ```
4. (Optional) Set per-agent board IDs in `~/.openclaw/.env.trello.boards`:
   ```bash
   export BOARD_JARVIS="board-id-here"
   export BOARD_SENTINEL="board-id-here"
   # ... etc
   ```

## Agent Tasks Script

High-level wrapper for common Agent task management workflows.

**Location**: `~/.openclaw/skills/trello/scripts/agent-tasks.sh`

### Commands

#### List tasks
```bash
agent-tasks.sh list [board-id] [status]
# status: open|claimed|done|blocked|all (default: all)
```

#### Claim a task
```bash
agent-tasks.sh claim <card-id> <agent-name>
# Moves to Doing/Claimed and adds comment
```

#### Complete a task
```bash
agent-tasks.sh done <card-id> [comment]
# Moves to Done and adds optional comment
```

#### Block a task
```bash
agent-tasks.sh block <card-id> <reason>
# Moves to Blocked and adds reason comment
```

#### Add comment
```bash
agent-tasks.sh comment <card-id> <text>
```

#### View card activity (NEW)
```bash
agent-tasks.sh activity <card-id>
# Shows all comments, moves, and updates for a card
```

#### View recent board activity (NEW)
```bash
agent-tasks.sh recent [board-id] [hours]
# Shows all activity in the last N hours (default: 24)
# Example: agent-tasks.sh recent 12  # last 12 hours
```

#### Search tasks (NEW)
```bash
agent-tasks.sh search <keyword> [board-id]
# Searches card titles and descriptions (case-insensitive)
```

#### Create a task
```bash
agent-tasks.sh create <title> [description] [priority] [board-id]
# priority: urgent|high|medium|low (default: medium)
```

#### View agent's tasks
```bash
agent-tasks.sh my-tasks <agent-name> [board-id]
# Shows tasks where agent is mentioned in comments
```

#### Get board URL
```bash
agent-tasks.sh board [board-id]
```

### Auto-detection

If you don't pass `board-id`, the script will try to detect it from:
1. Current working directory (e.g., `workspace-sentinel` → `BOARD_SENTINEL`)
2. `TRELLO_BOARD_ID` environment variable

### Board Structure

The script expects these lists (case-insensitive, emoji-tolerant):
- **Inbox** / Open / 📥 - New tasks
- **Doing** / Claimed / 🔄 - In progress
- **Blocked** / ⏸️ - Blocked tasks
- **Done** / ✅ - Completed tasks

## Low-level API Usage

### List boards
```bash
curl -s "https://api.trello.com/1/members/me/boards?key=$TRELLO_API_KEY&token=$TRELLO_TOKEN" | jq '.[] | {name, id}'
```

### List lists in a board
```bash
curl -s "https://api.trello.com/1/boards/{boardId}/lists?key=$TRELLO_API_KEY&token=$TRELLO_TOKEN" | jq '.[] | {name, id}'
```

### List cards in a list
```bash
curl -s "https://api.trello.com/1/lists/{listId}/cards?key=$TRELLO_API_KEY&token=$TRELLO_TOKEN" | jq '.[] | {name, id, desc}'
```

### Create a card
```bash
curl -s -X POST "https://api.trello.com/1/cards?key=$TRELLO_API_KEY&token=$TRELLO_TOKEN" \
  -d "idList={listId}" \
  -d "name=Card Title" \
  -d "desc=Card description"
```

### Move a card to another list
```bash
curl -s -X PUT "https://api.trello.com/1/cards/{cardId}?key=$TRELLO_API_KEY&token=$TRELLO_TOKEN" \
  -d "idList={newListId}"
```

### Add a comment to a card
```bash
curl -s -X POST "https://api.trello.com/1/cards/{cardId}/actions/comments?key=$TRELLO_API_KEY&token=$TRELLO_TOKEN" \
  -d "text=Your comment here"
```

### Get card activity
```bash
curl -s "https://api.trello.com/1/cards/{cardId}/actions?key=$TRELLO_API_KEY&token=$TRELLO_TOKEN" | jq
```

### Archive a card
```bash
curl -s -X PUT "https://api.trello.com/1/cards/{cardId}?key=$TRELLO_API_KEY&token=$TRELLO_TOKEN" \
  -d "closed=true"
```

## Notes

- Board/List/Card IDs can be found in the Trello URL or via the list commands
- The API key and token provide full access to your Trello account - keep them secret!
- Rate limits: 300 requests per 10 seconds per API key; 100 requests per 10 seconds per token; `/1/members` endpoints are limited to 100 requests per 900 seconds
- The `agent-tasks.sh` script includes error handling for invalid board IDs and API failures
