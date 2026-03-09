#!/bin/bash
# Agent 任务管理脚本 - Trello API 封装（支持每个 Agent 独立看板）
#
# 关键特性：
# - 自动从当前工作目录推断 board（workspace-sentinel / workspace-scholar ...）
# - 也可显式传入 boardId：`agent-tasks.sh list <boardId> [status]`
# - claim/done/block 会自动根据 card 所属 board 动态解析列表 ID（不再硬编码旧 board/list）

set -euo pipefail

# 加载凭证
[ -f ~/.openclaw/.env.trello ] && source ~/.openclaw/.env.trello
# 可选：每个 Agent 的 board id
[ -f ~/.openclaw/.env.trello.boards ] && source ~/.openclaw/.env.trello.boards

API_BASE="https://api.trello.com/1"
AUTH="key=${TRELLO_API_KEY:-}&token=${TRELLO_TOKEN:-}"

if [[ -z "${TRELLO_API_KEY:-}" || -z "${TRELLO_TOKEN:-}" ]]; then
  echo "Trello 凭证缺失：请检查 ~/.openclaw/.env.trello" >&2
  exit 1
fi

# 颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

usage() {
  cat << 'EOF'
Agent 任务管理 - Trello 封装

用法:
  agent-tasks.sh list [board-id] [status]
      列出任务
      status: open|claimed|done|blocked|all (默认 all)

  agent-tasks.sh claim <card-id> <agent-name>
      认领任务（移动到 Doing/Claimed 并分配）

  agent-tasks.sh done <card-id> [comment]
      完成任务（移动到 Done 并添加备注）

  agent-tasks.sh block <card-id> <reason>
      阻塞任务（移动到 Blocked 并说明原因）

  agent-tasks.sh comment <card-id> <text>
      添加评论

  agent-tasks.sh activity <card-id>
      查看卡片活动记录（评论 + 移动 + 更新）

  agent-tasks.sh recent [board-id] [hours]
      查看看板最近活动（默认 24 小时）

  agent-tasks.sh search <keyword> [board-id]
      搜索任务（标题或描述包含关键词）

  agent-tasks.sh create <title> [description] [priority] [board-id]
      创建新任务到 Inbox/Open
      priority: urgent|high|medium|low (默认 medium)

  agent-tasks.sh my-tasks <agent-name> [board-id]
      查看某个 Agent 的任务（基于评论/认领记录的朴素匹配）

  agent-tasks.sh board [board-id]
      输出 Board URL

提示:
  - 不传 board-id 时，会尝试根据当前目录（workspace-sentinel 等）自动选择该 Agent 的 board。
EOF
  exit 1
}

is_hex24() {
  [[ "$1" =~ ^[0-9a-f]{24}$ ]]
}

# 从 cwd 推断 board id（尽量不猜，能推断就推断）
detect_board_from_cwd() {
  local cwd
  cwd="$(pwd)"

  if [[ "$cwd" == *"workspace-sentinel"* && -n "${BOARD_SENTINEL:-}" ]]; then echo "$BOARD_SENTINEL"; return 0; fi
  if [[ "$cwd" == *"workspace-scholar"* && -n "${BOARD_SCHOLAR:-}" ]]; then echo "$BOARD_SCHOLAR"; return 0; fi
  if [[ "$cwd" == *"workspace-librarian"* && -n "${BOARD_LIBRARIAN:-}" ]]; then echo "$BOARD_LIBRARIAN"; return 0; fi
  if [[ "$cwd" == *"workspace-linus"* && -n "${BOARD_LINUS:-}" ]]; then echo "$BOARD_LINUS"; return 0; fi
  if [[ "$cwd" == *"workspace-julia"* && -n "${BOARD_JULIA:-}" ]]; then echo "$BOARD_JULIA"; return 0; fi
  if [[ "$cwd" == *"workspace-jobs"* && -n "${BOARD_JOBS:-}" ]]; then echo "$BOARD_JOBS"; return 0; fi
  if [[ "$cwd" == *"workspace-dobby"* && -n "${BOARD_DOBBY:-}" ]]; then echo "$BOARD_DOBBY"; return 0; fi
  if [[ "$cwd" == *"workspace-archon"* && -n "${BOARD_ARCHON:-}" ]]; then echo "$BOARD_ARCHON"; return 0; fi
  if [[ "$cwd" == *"workspace"* && -n "${BOARD_JARVIS:-}" ]]; then echo "$BOARD_JARVIS"; return 0; fi

  return 1
}

# board-id 选择优先级：显式参数 > 环境变量 > cwd 推断
pick_board_id() {
  local explicit="${1:-}"
  if [[ -n "$explicit" ]]; then
    echo "$explicit"; return 0
  fi
  if [[ -n "${TRELLO_BOARD_ID:-}" ]]; then
    echo "$TRELLO_BOARD_ID"; return 0
  fi
  if detect_board_from_cwd >/dev/null; then
    detect_board_from_cwd; return 0
  fi
  echo ""
}

# 动态解析列表 ID（各 Agent board 的 list id 不同，不能硬编码）
# 约定：
# - open  ~ Inbox / Open
# - claimed ~ Doing / Claimed
# - blocked ~ Blocked
# - done ~ Done
resolve_lists_for_board() {
  local board_id="$1"

  local lists_json
  lists_json=$(curl -s "$API_BASE/boards/$board_id/lists?$AUTH&fields=name")

  # 检查 API 响应是否有效（是否为 JSON 数组）
  if ! echo "$lists_json" | jq -e 'type == "array"' >/dev/null 2>&1; then
    echo "❌ Trello API 错误：无法获取 board 列表" >&2
    echo "Board ID: $board_id" >&2
    echo "API 响应: $lists_json" >&2
    exit 1
  fi

  LIST_OPEN=$(echo "$lists_json" | jq -r '.[] | select(.name|test("Inbox|OPEN|📥";"i")) | .id' | head -n 1)
  LIST_CLAIMED=$(echo "$lists_json" | jq -r '.[] | select(.name|test("Doing|CLAIMED|🔄";"i")) | .id' | head -n 1)
  LIST_BLOCKED=$(echo "$lists_json" | jq -r '.[] | select(.name|test("Blocked|⏸|阻塞";"i")) | .id' | head -n 1)
  LIST_DONE=$(echo "$lists_json" | jq -r '.[] | select(.name|test("Done|✅|完成";"i")) | .id' | head -n 1)

  if [[ -z "${LIST_OPEN:-}" || -z "${LIST_CLAIMED:-}" || -z "${LIST_BLOCKED:-}" || -z "${LIST_DONE:-}" ]]; then
    echo "无法解析列表 ID：请确认该 board 里存在 Inbox/Doing/Blocked/Done（或使用对应关键词/emoji 命名）。" >&2
    echo "boardId=$board_id" >&2
    echo "lists:" >&2
    echo "$lists_json" | jq -r '.[] | "- \(.name) (\(.id))"' >&2
    exit 1
  fi
}

get_card_board() {
  local card_id="$1"
  local resp
  resp=$(curl -s "$API_BASE/cards/$card_id?$AUTH&fields=idBoard")
  
  # 检查响应是否有效
  if ! echo "$resp" | jq -e '.idBoard' >/dev/null 2>&1; then
    echo "❌ Trello API 错误：无法获取卡片所属 board" >&2
    echo "Card ID: $card_id" >&2
    echo "API 响应: $resp" >&2
    exit 1
  fi
  
  echo "$resp" | jq -r '.idBoard'
}

# 优先级颜色映射
get_priority_label() {
  local priority=$1
  case $priority in
    urgent) echo "red" ;;
    high) echo "orange" ;;
    medium) echo "yellow" ;;
    low) echo "green" ;;
    *) echo "yellow" ;;
  esac
}

create_task() {
  local title=$1
  local desc=${2:-""}
  local priority=${3:-"medium"}
  local board_id=${4:-""}

  board_id=$(pick_board_id "$board_id")
  if [[ -z "$board_id" ]]; then
    echo "未指定 board-id，且无法从 cwd 推断。用法：agent-tasks.sh create <title> [desc] [priority] [board-id]" >&2
    exit 1
  fi

  resolve_lists_for_board "$board_id"

  local label_color
  label_color=$(get_priority_label "$priority")

  local resp
  resp=$(curl -s -X POST "$API_BASE/cards?$AUTH" \
    -d "idList=$LIST_OPEN" \
    -d "name=$title" \
    -d "desc=$desc")
  
  # 检查响应是否有效
  if ! echo "$resp" | jq -e '.id' >/dev/null 2>&1; then
    echo "❌ Trello API 错误：创建卡片失败" >&2
    echo "API 响应: $resp" >&2
    exit 1
  fi
  
  local card_id
  card_id=$(echo "$resp" | jq -r '.id')

  curl -s -X POST "$API_BASE/cards/$card_id/labels?$AUTH" \
    -d "color=$label_color" \
    -d "name=$priority" > /dev/null

  echo -e "${GREEN}✅ 任务已创建${NC}"
  echo "ID: $card_id"
  echo "URL: https://trello.com/c/$card_id"
}

list_tasks() {
  local maybe_board=${1:-""}
  local status=${2:-"all"}

  local board_id=""
  if [[ -n "$maybe_board" && $(is_hex24 "$maybe_board" && echo yes || echo no) == "yes" ]]; then
    board_id="$maybe_board"
  else
    # 第一参数不是 board-id，则它其实是 status
    status=${1:-"all"}
    board_id=$(pick_board_id "")
  fi

  if [[ -z "$board_id" ]]; then
    echo "未指定 board-id，且无法从 cwd 推断。用法：agent-tasks.sh list [board-id] [status]" >&2
    exit 1
  fi

  resolve_lists_for_board "$board_id"

  case $status in
    open|claimed|done|blocked|all) ;;
    *) echo "无效状态"; exit 1 ;;
  esac

  if [[ "$status" == "all" ]]; then
    curl -s "$API_BASE/boards/$board_id/cards?$AUTH&fields=name,idList,labels" | \
      jq -r '.[] | [.id, .name, .idList] | @tsv' | \
      while IFS=$'\t' read -r id name list; do
        local status_emoji=""
        case $list in
          $LIST_OPEN) status_emoji="📥" ;;
          $LIST_CLAIMED) status_emoji="🔄" ;;
          $LIST_DONE) status_emoji="✅" ;;
          $LIST_BLOCKED) status_emoji="🚫" ;;
          *) status_emoji="•" ;;
        esac
        echo -e "$status_emoji $name"
        echo "   ID: $id"
      done
  else
    local list_id=""
    case $status in
      open) list_id=$LIST_OPEN ;;
      claimed) list_id=$LIST_CLAIMED ;;
      done) list_id=$LIST_DONE ;;
      blocked) list_id=$LIST_BLOCKED ;;
    esac

    curl -s "$API_BASE/lists/$list_id/cards?$AUTH&fields=name,labels" | \
      jq -r '.[] | [.id, .name, (.labels[0].name // "")] | @tsv' | \
      while IFS=$'\t' read -r id name priority; do
        echo -e "${BLUE}$name${NC}"
        echo "   ID: $id"
        [[ -n "$priority" ]] && echo "   优先级: $priority"
      done
  fi
}

claim_task() {
  local card_id=$1
  local agent_name=$2

  local board_id
  board_id=$(get_card_board "$card_id")
  resolve_lists_for_board "$board_id"

  local resp
  resp=$(curl -s -X PUT "$API_BASE/cards/$card_id?$AUTH" -d "idList=$LIST_CLAIMED")

  # 若 board 已归档，会返回纯文本错误
  if echo "$resp" | grep -qi "Closed boards cannot be edited"; then
    echo -e "${RED}🚫 无法认领：该 Trello board 已关闭/归档（Closed）${NC}" >&2
    exit 1
  fi

  curl -s -X POST "$API_BASE/cards/$card_id/actions/comments?$AUTH" \
    -d "text=✋ $agent_name 已认领此任务" > /dev/null

  echo -e "${GREEN}✅ 任务已认领${NC}"
}

done_task() {
  local card_id=$1
  local comment=${2:-"已完成"}

  local board_id
  board_id=$(get_card_board "$card_id")
  resolve_lists_for_board "$board_id"

  local resp
  resp=$(curl -s -X PUT "$API_BASE/cards/$card_id?$AUTH" -d "idList=$LIST_DONE")

  if echo "$resp" | grep -qi "Closed boards cannot be edited"; then
    echo -e "${RED}🚫 无法完成：该 Trello board 已关闭/归档（Closed）${NC}" >&2
    exit 1
  fi

  curl -s -X POST "$API_BASE/cards/$card_id/actions/comments?$AUTH" \
    -d "text=✅ $comment" > /dev/null

  echo -e "${GREEN}✅ 任务已完成${NC}"
}

block_task() {
  local card_id=$1
  local reason=$2

  local board_id
  board_id=$(get_card_board "$card_id")
  resolve_lists_for_board "$board_id"

  local resp
  resp=$(curl -s -X PUT "$API_BASE/cards/$card_id?$AUTH" -d "idList=$LIST_BLOCKED")

  if echo "$resp" | grep -qi "Closed boards cannot be edited"; then
    echo -e "${RED}🚫 无法阻塞：该 Trello board 已关闭/归档（Closed）${NC}" >&2
    exit 1
  fi

  curl -s -X POST "$API_BASE/cards/$card_id/actions/comments?$AUTH" \
    -d "text=🚫 阻塞原因: $reason" > /dev/null

  echo -e "${RED}🚫 任务已标记为阻塞${NC}"
}

add_comment() {
  local card_id=$1
  local text=$2

  curl -s -X POST "$API_BASE/cards/$card_id/actions/comments?$AUTH" \
    -d "text=$text" > /dev/null

  echo -e "${GREEN}✅ 评论已添加${NC}"
}

my_tasks() {
  local agent_name=$1
  local board_id=${2:-""}

  board_id=$(pick_board_id "$board_id")
  if [[ -z "$board_id" ]]; then
    echo "未指定 board-id，且无法从 cwd 推断。用法：agent-tasks.sh my-tasks <agent-name> [board-id]" >&2
    exit 1
  fi

  resolve_lists_for_board "$board_id"

  echo -e "${BLUE}=== ${agent_name} 的任务（board=${board_id}）===${NC}"
  echo ""

  # 朴素匹配：卡片评论里包含 agent_name
  curl -s "$API_BASE/boards/$board_id/cards?$AUTH&fields=name,idList&actions=commentCard&action_fields=data" | \
    jq -r --arg agent "$agent_name" '
      .[]
      | select([.actions[]?.data?.text?] | join("\n") | contains($agent))
      | [.idList, .name, .id] | @tsv
    ' | \
    while IFS=$'\t' read -r list name id; do
      local status=""
      case $list in
        $LIST_OPEN) status="📥 OPEN" ;;
        $LIST_CLAIMED) status="🔄 DOING" ;;
        $LIST_DONE) status="✅ DONE" ;;
        $LIST_BLOCKED) status="🚫 BLOCKED" ;;
        *) status="•" ;;
      esac
      echo -e "$status: $name"
      echo "   ID: $id"
    done
}

open_board() {
  local board_id=${1:-""}
  board_id=$(pick_board_id "$board_id")
  if [[ -z "$board_id" ]]; then
    echo "未指定 board-id，且无法从 cwd 推断。用法：agent-tasks.sh board [board-id]" >&2
    exit 1
  fi
  echo "https://trello.com/b/$board_id"
}

# 查看卡片活动（评论 + 移动 + 更新等）
show_activity() {
  local card_id=$1
  
  echo -e "${BLUE}=== 卡片活动记录 ===${NC}"
  
  local resp
  resp=$(curl -s "$API_BASE/cards/$card_id/actions?$AUTH")
  
  # 检查响应是否有效
  if ! echo "$resp" | jq -e 'type == "array"' >/dev/null 2>&1; then
    echo "❌ Trello API 错误：无法获取卡片活动" >&2
    echo "Card ID: $card_id" >&2
    echo "API 响应: $resp" >&2
    exit 1
  fi
  
  echo "$resp" | jq -r '
    .[] | 
    {
      date: .date,
      type: .type,
      member: .memberCreator.fullName,
      text: (if .data.text then .data.text else "" end),
      listAfter: (if .data.listAfter then .data.listAfter.name else "" end)
    } |
    if .type == "commentCard" then
      "💬 \(.date[5:16] | gsub("T"; " ")) \(.member): \(.text)"
    elif .type == "updateCard" and .listAfter != "" then
      "📋 \(.date[5:16] | gsub("T"; " ")) \(.member): 移动到 \(.listAfter)"
    elif .type == "createCard" then
      "➕ \(.date[5:16] | gsub("T"; " ")) \(.member): 创建卡片"
    elif .type == "updateCard" then
      "✏️  \(.date[5:16] | gsub("T"; " ")) \(.member): 更新卡片"
    else
      "• \(.date[5:16] | gsub("T"; " ")) \(.member): \(.type)"
    end
  '
}

# 查看看板最近活动
show_recent() {
  local maybe_board=${1:-""}
  local hours=${2:-24}
  
  local board_id=""
  if [[ -n "$maybe_board" && $(is_hex24 "$maybe_board" && echo yes || echo no) == "yes" ]]; then
    board_id="$maybe_board"
  else
    # 第一参数不是 board-id，则它其实是 hours
    hours=${1:-24}
    board_id=$(pick_board_id "")
  fi
  
  if [[ -z "$board_id" ]]; then
    echo "未指定 board-id，且无法从 cwd 推断。用法：agent-tasks.sh recent [board-id] [hours]" >&2
    exit 1
  fi
  
  echo -e "${BLUE}=== 看板最近 ${hours}h 活动 ===${NC}"
  
  # 计算时间戳（macOS 和 Linux 兼容）
  local since_date
  if date -v-${hours}H >/dev/null 2>&1; then
    # macOS
    since_date=$(date -u -v-${hours}H +%Y-%m-%dT%H:%M:%S.000Z)
  else
    # Linux
    since_date=$(date -u -d "${hours} hours ago" +%Y-%m-%dT%H:%M:%S.000Z)
  fi
  
  local resp
  resp=$(curl -s "$API_BASE/boards/$board_id/actions?$AUTH&since=$since_date&limit=100")
  
  # 检查响应是否有效
  if ! echo "$resp" | jq -e 'type == "array"' >/dev/null 2>&1; then
    echo "❌ Trello API 错误：无法获取看板活动" >&2
    echo "Board ID: $board_id" >&2
    echo "API 响应: $resp" >&2
    exit 1
  fi
  
  local count
  count=$(echo "$resp" | jq 'length')
  echo -e "${GREEN}共 $count 条活动${NC}"
  echo ""
  
  echo "$resp" | jq -r '
    .[] | 
    {
      date: .date,
      type: .type,
      member: .memberCreator.fullName,
      card: (if .data.card then .data.card.name else "" end),
      text: (if .data.text then .data.text else "" end),
      listAfter: (if .data.listAfter then .data.listAfter.name else "" end)
    } |
    if .type == "commentCard" then
      "💬 \(.date[5:16] | gsub("T"; " ")) [\(.card[0:30])] \(.member): \(.text[0:40])..."
    elif .type == "updateCard" and .listAfter != "" then
      "📋 \(.date[5:16] | gsub("T"; " ")) [\(.card[0:30])] 移动到 \(.listAfter)"
    elif .type == "createCard" then
      "➕ \(.date[5:16] | gsub("T"; " ")) 创建: \(.card[0:40])"
    elif .type == "updateCard" then
      "✏️  \(.date[5:16] | gsub("T"; " ")) [\(.card[0:30])] 更新"
    else
      empty
    end
  '
}

# 搜索任务
search_tasks() {
  local keyword=$1
  local board_id=${2:-""}
  
  board_id=$(pick_board_id "$board_id")
  if [[ -z "$board_id" ]]; then
    echo "未指定 board-id，且无法从 cwd 推断。用法：agent-tasks.sh search <keyword> [board-id]" >&2
    exit 1
  fi
  
  echo -e "${BLUE}=== 搜索结果: \"$keyword\" ===${NC}"
  
  resolve_lists_for_board "$board_id"
  
  curl -s "$API_BASE/boards/$board_id/cards?$AUTH&fields=name,desc,idList" | \
    jq -r --arg kw "$keyword" '
      .[] | 
      select((.name | ascii_downcase | contains($kw | ascii_downcase)) or 
             (.desc | ascii_downcase | contains($kw | ascii_downcase))) |
      [.idList, .name, .id] | @tsv
    ' | \
    while IFS=$'\t' read -r list name id; do
      local status=""
      case $list in
        $LIST_OPEN) status="📥" ;;
        $LIST_CLAIMED) status="🔄" ;;
        $LIST_DONE) status="✅" ;;
        $LIST_BLOCKED) status="🚫" ;;
        *) status="•" ;;
      esac
      echo -e "$status $name"
      echo "   ID: $id"
      echo "   URL: https://trello.com/c/$id"
      echo ""
    done
}

case ${1:-} in
  create)
    [[ $# -lt 2 ]] && usage
    create_task "$2" "${3:-}" "${4:-medium}" "${5:-}"
    ;;
  list)
    # list [board-id] [status]
    list_tasks "${2:-}" "${3:-all}"
    ;;
  claim)
    [[ $# -lt 3 ]] && usage
    claim_task "$2" "$3"
    ;;
  done)
    [[ $# -lt 2 ]] && usage
    done_task "$2" "${3:-已完成}"
    ;;
  block)
    [[ $# -lt 3 ]] && usage
    block_task "$2" "$3"
    ;;
  comment)
    [[ $# -lt 3 ]] && usage
    add_comment "$2" "$3"
    ;;
  activity)
    [[ $# -lt 2 ]] && usage
    show_activity "$2"
    ;;
  recent)
    show_recent "${2:-}" "${3:-24}"
    ;;
  search)
    [[ $# -lt 2 ]] && usage
    search_tasks "$2" "${3:-}"
    ;;
  my-tasks)
    [[ $# -lt 2 ]] && usage
    my_tasks "$2" "${3:-}"
    ;;
  board)
    open_board "${2:-}"
    ;;
  *)
    usage
    ;;
esac
