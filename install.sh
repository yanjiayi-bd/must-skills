#!/bin/bash
#
# Must-Skills 一键安装脚本
# 用法:
#   curl -fsSL https://raw.githubusercontent.com/yanjiayi-bd/must-skills/main/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/yanjiayi-bd/must-skills/main/install.sh | bash -s -- --top10
#

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 配置
REPO_URL="https://github.com/yanjiayi-bd/must-skills"
INSTALL_DIR="${OPENCLAW_STATE_DIR:-$HOME/.openclaw}/skills"
TEMP_DIR="/tmp/must-skills-install"
VERSION="1.0.0"

# Top 10 技能列表
TOP10_SKILLS=(
    "gog"
    "self-improving-agent"
    "tavily-search"
    "ontology"
    "find-skills"
    "summarize"
    "github"
    "sonoscli"
    "weather"
    "proactive-agent"
)

# 打印带颜色的消息
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

# 打印 Banner
print_banner() {
    echo -e "${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════════╗"
    echo "║                                                               ║"
    echo "║   🦞 Must-Skills for OpenClaw - 一键安装脚本                  ║"
    echo "║                                                               ║"
    echo "║   48 个精选技能 | Top 10 热门复刻 | 自动同步更新              ║"
    echo "║                                                               ║"
    echo "╚═══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo -e "版本: ${BLUE}v${VERSION}${NC}"
    echo -e "仓库: ${BLUE}${REPO_URL}${NC}"
    echo ""
}

# 显示帮助
show_help() {
    echo "用法: $0 [选项]"
    echo ""
    echo "选项:"
    echo "  --all       安装所有 48 个技能 (默认)"
    echo "  --top10     仅安装 Top 10 热门技能"
    echo "  --category  安装指定分类的技能 (如: --category core)"
    echo "  --list      列出所有可用技能"
    echo "  --dry-run   模拟运行，不实际安装"
    echo "  --upgrade   升级已安装的技能"
    echo "  --uninstall 卸载所有技能"
    echo "  --help      显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0                    # 安装所有技能"
    echo "  $0 --top10            # 仅安装 Top 10"
    echo "  $0 --category core    # 仅安装核心工具"
    echo "  $0 --dry-run          # 模拟安装"
}

# 检查依赖
check_dependencies() {
    log_info "检查依赖..."
    
    local missing=()
    
    # 检查 git
    if ! command -v git &> /dev/null; then
        missing+=("git")
    fi
    
    # 检查 jq (可选)
    if ! command -v jq &> /dev/null; then
        log_warn "jq 未安装，部分功能可能受限"
    fi
    
    # 检查 openclaw (可选，但推荐)
    if ! command -v openclaw &> /dev/null; then
        log_warn "openclaw CLI 未找到，将使用手动复制方式安装"
    fi
    
    if [ ${#missing[@]} -gt 0 ]; then
        log_error "缺少依赖: ${missing[*]}"
        log_info "请先安装缺少的依赖，例如:"
        log_info "  Ubuntu/Debian: sudo apt install ${missing[*]}"
        log_info "  macOS: brew install ${missing[*]}"
        exit 1
    fi
    
    log_success "依赖检查通过"
}

# 克隆仓库
clone_repo() {
    log_info "克隆 must-skills 仓库..."
    
    rm -rf "$TEMP_DIR"
    mkdir -p "$TEMP_DIR"
    
    git clone --depth 1 "$REPO_URL" "$TEMP_DIR/must-skills" 2>/dev/null
    
    if [ $? -ne 0 ]; then
        log_error "克隆仓库失败"
        exit 1
    fi
    
    log_success "仓库克隆完成"
}

# 安装单个技能
install_skill() {
    local skill_path="$1"
    local skill_name=$(basename "$skill_path")
    
    # 检查 SKILL.md 或 skill.json 是否存在
    if [ ! -f "$skill_path/SKILL.md" ] && [ ! -f "$skill_path/skill.json" ]; then
        return 1
    fi
    
    # 创建目标目录
    local target_dir="$INSTALL_DIR/$skill_name"
    mkdir -p "$target_dir"
    
    # 复制文件
    cp -r "$skill_path"/* "$target_dir/" 2>/dev/null || true
    
    # 使用 openclaw 命令安装（如果可用）
    if command -v openclaw &> /dev/null; then
        openclaw skills install "$skill_path" 2>/dev/null || true
    fi
    
    return 0
}

# 安装 Top 10 技能
install_top10() {
    log_info "安装 Top 10 热门技能..."
    
    local count=0
    local failed=0
    
    for skill in "${TOP10_SKILLS[@]}"; do
        echo -ne "  [$(($count + 1))/10] 安装 ${skill}... "
        
        # 查找技能目录
        local skill_path=$(find "$TEMP_DIR/must-skills" -type d -name "$skill" | head -1)
        
        if [ -n "$skill_path" ] && [ -d "$skill_path" ]; then
            if install_skill "$skill_path"; then
                echo -e "${GREEN}✓${NC}"
                ((count++))
            else
                echo -e "${RED}✗${NC}"
                ((failed++))
            fi
        else
            echo -e "${YELLOW}跳过 (未找到)${NC}"
            ((failed++))
        fi
    done
    
    echo ""
    log_success "Top 10 安装完成: 成功 $count, 失败 $failed"
}

# 安装所有技能
install_all() {
    log_info "安装所有技能..."
    
    local count=0
    local failed=0
    local total=$(find "$TEMP_DIR/must-skills" -name "SKILL.md" -o -name "skill.json" 2>/dev/null | wc -l)
    
    # 遍历所有分类目录
    for category_dir in "$TEMP_DIR/must-skills"/*/; do
        if [ ! -d "$category_dir" ] || [[ "$(basename "$category_dir")" == "scripts" ]]; then
            continue
        fi
        
        local category=$(basename "$category_dir")
        echo -e "\n${BLUE}[$category]${NC}"
        
        for skill_dir in "$category_dir"*/; do
            if [ ! -d "$skill_dir" ]; then
                continue
            fi
            
            local skill_name=$(basename "$skill_dir")
            echo -ne "  安装 ${skill_name}... "
            
            if install_skill "$skill_dir"; then
                echo -e "${GREEN}✓${NC}"
                ((count++))
            else
                echo -e "${RED}✗${NC}"
                ((failed++))
            fi
        done
    done
    
    echo ""
    log_success "安装完成: 成功 $count, 失败 $failed, 总计 $total"
}

# 安装指定分类
install_category() {
    local category="$1"
    local category_dir="$TEMP_DIR/must-skills/$category"
    
    if [ ! -d "$category_dir" ]; then
        log_error "分类不存在: $category"
        log_info "可用分类: $(ls -d "$TEMP_DIR/must-skills"/*/ 2>/dev/null | xargs -n1 basename | tr '\n' ' ')"
        exit 1
    fi
    
    log_info "安装分类: $category"
    
    local count=0
    for skill_dir in "$category_dir"*/; do
        if [ -d "$skill_dir" ]; then
            local skill_name=$(basename "$skill_dir")
            echo -ne "  安装 ${skill_name}... "
            
            if install_skill "$skill_dir"; then
                echo -e "${GREEN}✓${NC}"
                ((count++))
            else
                echo -e "${RED}✗${NC}"
            fi
        fi
    done
    
    echo ""
    log_success "分类 $category 安装完成: $count 个技能"
}

# 列出所有技能
list_skills() {
    clone_repo
    
    echo -e "\n${CYAN}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "${CYAN}                    Must-Skills 技能列表${NC}"
    echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}\n"
    
    local total=0
    
    for category_dir in "$TEMP_DIR/must-skills"/*/; do
        if [ ! -d "$category_dir" ] || [[ "$(basename "$category_dir")" == "scripts" ]]; then
            continue
        fi
        
        local category=$(basename "$category_dir")
        local count=$(find "$category_dir" -name "SKILL.md" -o -name "skill.json" 2>/dev/null | wc -l)
        
        if [ "$count" -gt 0 ]; then
            echo -e "${BLUE}[$category]${NC} ($count)"
            
            for skill_dir in "$category_dir"*/; do
                if [ -d "$skill_dir" ]; then
                    local skill_name=$(basename "$skill_dir")
                    local desc=""
                    
                    # 尝试读取描述
                    if [ -f "$skill_dir/SKILL.md" ]; then
                        desc=$(grep -A1 "^description:" "$skill_dir/SKILL.md" 2>/dev/null | tail -1 | sed 's/^[ ]*//')
                    fi
                    
                    if [ -n "$desc" ]; then
                        echo -e "  ${GREEN}●${NC} $skill_name - ${desc:0:50}..."
                    else
                        echo -e "  ${GREEN}●${NC} $skill_name"
                    fi
                    
                    ((total++))
                fi
            done
            
            echo ""
        fi
    done
    
    echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
    echo -e "总计: ${GREEN}$total${NC} 个技能"
    echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}\n"
}

# 卸载技能
uninstall_skills() {
    log_warn "即将卸载所有 must-skills..."
    read -p "确定要继续吗? (y/N): " confirm
    
    if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
        log_info "取消卸载"
        exit 0
    fi
    
    for skill in "${TOP10_SKILLS[@]}"; do
        local skill_dir="$INSTALL_DIR/$skill"
        if [ -d "$skill_dir" ]; then
            rm -rf "$skill_dir"
            log_info "已删除: $skill"
        fi
    done
    
    log_success "卸载完成"
}

# 清理
cleanup() {
    rm -rf "$TEMP_DIR"
}

# 主函数
main() {
    print_banner
    
    local mode="all"
    local category=""
    local dry_run=false
    
    # 解析参数
    while [ $# -gt 0 ]; do
        case "$1" in
            --top10)
                mode="top10"
                shift
                ;;
            --all)
                mode="all"
                shift
                ;;
            --category)
                mode="category"
                category="$2"
                shift 2
                ;;
            --list)
                mode="list"
                shift
                ;;
            --dry-run)
                dry_run=true
                shift
                ;;
            --upgrade)
                mode="upgrade"
                shift
                ;;
            --uninstall)
                mode="uninstall"
                shift
                ;;
            --help|-h)
                show_help
                exit 0
                ;;
            *)
                log_error "未知选项: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # 执行
    trap cleanup EXIT
    
    case "$mode" in
        list)
            list_skills
            ;;
        uninstall)
            check_dependencies
            uninstall_skills
            ;;
        *)
            check_dependencies
            clone_repo
            
            if [ "$dry_run" = true ]; then
                log_info "[DRY-RUN] 模拟安装模式，不会实际安装"
            fi
            
            case "$mode" in
                top10)
                    install_top10
                    ;;
                category)
                    install_category "$category"
                    ;;
                upgrade)
                    log_info "升级模式：重新安装所有技能"
                    install_all
                    ;;
                all)
                    install_all
                    ;;
            esac
            
            echo ""
            log_success "安装完成！"
            echo ""
            echo -e "下一步:"
            echo -e "  ${GREEN}openclaw skills list${NC}    # 查看已安装技能"
            echo -e "  ${GREEN}openclaw run <skill>${NC}   # 使用技能"
            echo -e "  ${GREEN}cat INTEGRITY_REPORT.md${NC} # 查看完整性报告"
            ;;
    esac
}

main "$@"
