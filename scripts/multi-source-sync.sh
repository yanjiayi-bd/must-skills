#!/bin/bash
# Multi-Source Skills Auto Sync Script
# 从 10 个主流 Skills 市场/平台自动同步热门技能
#
# 用法:
#   ./scripts/multi-source-sync.sh              # 同步所有数据源
#   ./scripts/multi-source-sync.sh tencent_skillhub  # 仅同步腾讯 SkillHub
#   ./scripts/multi-source-sync.sh clawhub,cocoloop  # 同步指定数据源

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
LOG_FILE="/tmp/multi-source-sync.log"
PYTHON_SCRIPT="$SCRIPT_DIR/multi_source_sync.py"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 日志函数
log() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    case $level in
        INFO)
            echo -e "${GREEN}[${timestamp}] INFO:${NC} ${message}"
            ;;
        WARNING)
            echo -e "${YELLOW}[${timestamp}] WARNING:${NC} ${message}"
            ;;
        ERROR)
            echo -e "${RED}[${timestamp}] ERROR:${NC} ${message}"
            ;;
        *)
            echo -e "[${timestamp}] ${level}: ${message}"
            ;;
    esac
    
    echo "[${timestamp}] ${level}: ${message}" >> "$LOG_FILE"
}

# 显示 Banner
show_banner() {
    echo ""
    echo -e "${CYAN}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║          Multi-Source Skills Auto Sync Manager            ║${NC}"
    echo -e "${CYAN}║                    Version 2.1.0                           ║${NC}"
    echo -e "${CYAN}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

# 显示数据源列表
show_sources() {
    echo -e "${BLUE}📡 可用数据源:${NC}"
    echo ""
    echo -e "  ${CYAN}1. ClawHub${NC}           - AI Agent 的「App Store」，10,322+ Skill"
    echo -e "  ${CYAN}2. CocoLoop${NC}         - 国内最大 OpenClaw Skills 商店，5,074+ Skill"
    echo -e "  ${CYAN}3. Tencent SkillHub${NC} - 腾讯官方 Skills 平台，企业级"
    echo -e "  ${CYAN}4. skills.sh${NC}        - Vercel Labs 维护的开源平台"
    echo -e "  ${CYAN}5. Anthropic${NC}        - Anthropic 官方出品"
    echo -e "  ${CYAN}6. Marketing${NC}        - 营销专用 Skills (coreyhaines31)"
    echo -e "  ${CYAN}7. Baoyu${NC}            - 中文友好型 Skills (jimliu)"
    echo -e "  ${CYAN}8. ClawHub Category${NC} - ClawHub 细分领域榜单"
    echo -e "  ${CYAN}9. GitHub Community${NC} - 开源社区 Skills"
    echo -e "  ${CYAN}10. Vercel Labs${NC}     - Vercel 官方工具"
    echo ""
}

# 检查依赖
check_dependencies() {
    log INFO "检查依赖..."
    
    if ! command -v python3 &> /dev/null; then
        log ERROR "Python3 未安装"
        exit 1
    fi
    
    if ! command -v git &> /dev/null; then
        log ERROR "Git 未安装"
        exit 1
    fi
    
    log INFO "✓ 依赖检查通过"
}

# 运行同步
run_sync() {
    local sources="$1"
    
    cd "$PROJECT_DIR"
    
    if [ -n "$sources" ]; then
        log INFO "开始同步指定数据源: $sources"
        python3 "$PYTHON_SCRIPT" --sources "$sources"
    else
        log INFO "开始同步所有启用数据源"
        python3 "$PYTHON_SCRIPT"
    fi
}

# Git 推送
git_push() {
    cd "$PROJECT_DIR"
    
    if git diff --quiet && git diff --cached --quiet; then
        log INFO "没有变更需要提交"
        return 0
    fi
    
    log INFO "提交变更..."
    
    git config user.email "auto-sync@openclaw.local"
    git config user.name "Multi-Source Sync Bot"
    
    local date_str=$(date '+%Y-%m-%d')
    
    git add -A
    git commit -m "auto-sync: Multi-source skills update - $date_str

数据源: ClawHub, CocoLoop, Tencent SkillHub, skills.sh, Anthropic, Marketing, Baoyu, GitHub Community, Vercel Labs

详见 SYNC_REPORT.md"
    
    git push origin master
    
    log INFO "✓ 已推送到 GitHub"
}

# 显示统计
show_stats() {
    cd "$PROJECT_DIR"
    
    local total=$(find . -name "skill.json" | wc -l)
    local categories=$(ls -d */ 2>/dev/null | wc -l)
    
    echo ""
    echo -e "${GREEN}📊 同步统计:${NC}"
    echo ""
    echo -e "  总技能数: ${CYAN}${total}${NC}"
    echo -e "  分类数:   ${CYAN}${categories}${NC}"
    echo -e "  日志文件: ${CYAN}${LOG_FILE}${NC}"
    echo ""
}

# 主函数
main() {
    show_banner
    show_sources
    check_dependencies
    
    local sources="${1:-}"
    
    if [ -n "$sources" ]; then
        run_sync "$sources"
    else
        run_sync
    fi
    
    git_push
    show_stats
    
    echo -e "${GREEN}✓ 多数据源技能同步完成!${NC}"
}

# 运行
main "$@"
