# 🦞 Must-Skills for OpenClaw

[![GitHub stars](https://img.shields.io/github/stars/yanjiayi-bd/must-skills?style=social)](https://github.com/yanjiayi-bd/must-skills/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/yanjiayi-bd/must-skills?style=social)](https://github.com/yanjiayi-bd/must-skills/network/members)
[![GitHub license](https://img.shields.io/github/license/yanjiayi-bd/must-skills)](https://github.com/yanjiayi-bd/must-skills/blob/main/LICENSE)
[![Skills Count](https://img.shields.io/badge/skills-113-blue)](https://github.com/yanjiayi-bd/must-skills)
[![Auto Sync](https://img.shields.io/badge/auto--sync-10%20sources-green)](https://github.com/yanjiayi-bd/must-skills)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-compatible-orange)](https://openclaw.ai)

> 🎯 **精选 OpenClaw 高价值技能集合** - 包含 113 个技能，从 10 个主流 Skills 市场/平台自动同步，覆盖核心工具、飞书生态、开发运维、多媒体处理等场景

---

## 📑 目录

- [✨ 特性](#-特性)
- [🚀 一键安装](#-一键安装)
- [🔥 ClawHub Top 10 热门技能](#-clawhub-top-10-热门技能)
- [📊 完整技能列表](#-完整技能列表)
- [📁 目录结构](#-目录结构)
- [🎯 使用场景](#-使用场景)
- [🔧 配置指南](#-配置指南)
- [🔄 自动同步系统](#-自动同步系统)
- [🤝 贡献指南](#-贡献指南)
- [📄 许可证](#-许可证)

---

## ✨ 特性

| 特性 | 说明 |
|------|------|
| 🎯 **精选技能** | 113 个高价值技能，按功能分类组织 |
| 📡 **多数据源** | 10 个主流 Skills 市场自动同步 |
| 🔥 **Top Skills** | ClawHub/CocoLoop/Tencent 热门榜单一键安装 |
| 🔄 **自动同步** | 每周一自动更新 Top Skills |
| ⚡ **一键安装** | 单行命令安装所有技能 |
| 📊 **完整性检查** | 自动检测技能完整性并生成报告 |
| 🔐 **安全审计** | 内置技能安全审计工具 |

---

## 🚀 一键安装

### 快速安装（推荐）

```bash
# 安装所有 113 个技能
curl -fsSL https://raw.githubusercontent.com/yanjiayi-bd/must-skills/main/install.sh | bash
```

### 仅安装 Top 10 热门技能

```bash
# 安装 ClawHub Top 10
curl -fsSL https://raw.githubusercontent.com/yanjiayi-bd/must-skills/main/install.sh | bash -s -- --top10
```

### 手动安装

```bash
# 克隆仓库
git clone https://github.com/yanjiayi-bd/must-skills.git
cd must-skills

# 安装单个技能
openclaw skills install ./core/ontology

# 批量安装
for dir in */*/; do openclaw skills install "./$dir" 2>/dev/null; done
```

---

## 🔥 ClawHub Top 10 热门技能

> 复刻自 [ClawHub](https://clawhub.ai) 官方热门榜单，按下载量排序

| # | 技能 | 分类 | 描述 | 安装 |
|---|------|------|------|------|
| 1 | 🥇 **gog** | productivity | Google Workspace 命令行工具 (Gmail/日历/云端硬盘) | `openclaw skills install gog` |
| 2 | 🥈 **self-improving-agent** | core | 自我进化代理，记录学习心得与持续改进 | `openclaw skills install self-improving-agent` |
| 3 | 🥉 **tavily-search** | productivity | AI 优化的网络搜索，精准无广告 | `openclaw skills install tavily-search` |
| 4 | **ontology** | core | 类型化知识图谱，结构化智能体记忆 | `openclaw skills install ontology` |
| 5 | **find-skills** | core | 技能发现元技能，智能推荐安装 | `openclaw skills install find-skills` |
| 6 | **summarize** | productivity | 多格式内容总结（网页/PDF/视频） | `openclaw skills install summarize` |
| 7 | **github** | devops | GitHub CLI 交互，PR/Issue 管理 | `openclaw skills install github` |
| 8 | **sonoscli** | media | Sonos 音箱控制 | `openclaw skills install sonoscli` |
| 9 | **weather** | utils | 实时天气查询，无需 API 密钥 | `openclaw skills install weather` |
| 10 | **proactive-agent** | core | 主动式 AI 代理，预见需求 | `openclaw skills install proactive-agent` |

---

## 📊 完整技能列表

### 🧠 核心工具 (core)

| 技能 | 描述 | 状态 |
|------|------|------|
| self-improving-agent | 自我改进代理，持续学习优化 | ⭐ Top 10 |
| ontology | 知识图谱构建 | ⭐ Top 10 |
| find-skills | 技能发现与推荐 | ⭐ Top 10 |
| proactive-agent | 主动式 AI 代理 | ⭐ Top 10 |
| skill-auditor | 技能安全审计 | ✅ 完整 |
| skill-evaluator | 技能效果评估 | ✅ 完整 |
| openclaw-evaluator | OpenClaw 系统评估 | ✅ 完整 |

### 🛠 生产力工具 (productivity)

| 技能 | 描述 | 状态 |
|------|------|------|
| gog | Google Workspace CLI | ⭐ Top 10 |
| tavily-search | AI 网络搜索 | ⭐ Top 10 |
| summarize | 内容总结工具 | ⭐ Top 10 |
| notion | Notion 笔记集成 | ✅ 可用 |
| obsidian | Obsidian 笔记集成 | ✅ 可用 |
| nano-pdf | PDF 处理工具 | ✅ 可用 |
| task-planner | 任务规划器 | ✅ 可用 |
| doc-generator | 文档生成器 | ✅ 可用 |
| file-manager | 文件管理器 | ✅ 可用 |
| memory-manager | 记忆管理 | ✅ 可用 |
| web-search | 网页搜索 | ✅ 可用 |

### 🔧 开发运维 (devops)

| 技能 | 描述 | 状态 |
|------|------|------|
| github | GitHub CLI 交互 | ⭐ Top 10 |
| api-gateway | API 网关 (100+ API) | ⭐ Top 10 |
| 1password | 密码管理器集成 | ✅ 可用 |
| code-reviewer | 代码审查助手 | ✅ 可用 |
| git-helper | Git 操作辅助 | ✅ 可用 |
| api-tester | API 接口测试 | ✅ 可用 |
| healthcheck | 系统健康检查 | ✅ 可用 |
| log-analyzer | 日志分析工具 | ✅ 可用 |
| github-assistant | GitHub 自动化助手 | ✅ 可用 |
| auto-updater | 自动更新工具 | ✅ 可用 |

### 📱 飞书生态 (feishu)

| 技能 | 描述 | 状态 |
|------|------|------|
| doc | 飞书云文档协作 | ✅ 完整 |
| drive | 飞书云盘文件操作 | ✅ 完整 |
| wiki | 飞书知识库管理 | ✅ 完整 |
| perm | 飞书权限与安全控制 | ✅ 完整 |

### 🎬 多媒体处理 (media)

| 技能 | 描述 | 状态 |
|------|------|------|
| sonoscli | Sonos 音箱控制 | ⭐ Top 10 |
| whisper | 语音转文字 | ✅ 可用 |
| media-creator | 多媒体创作工具 | ✅ 可用 |
| youtube-watcher | YouTube 监控 | ✅ 可用 |
| nano-banana-pro | AI 图像生成 | ✅ 可用 |
| video-frames | 视频转图片 | ✅ 可用 |

### 🎓 教育学习 (education)

| 技能 | 描述 | 状态 |
|------|------|------|
| ai-learning-roadmap | AI 学习路径规划 | ✅ 可用 |
| history-courseware | 历史课件生成 | ✅ 可用 |

### 💰 金融理财 (finance)

| 技能 | 描述 | 状态 |
|------|------|------|
| polymarket | 预测市场数据 | ✅ 可用 |

### 📱 社交媒体 (social)

| 技能 | 描述 | 状态 |
|------|------|------|
| xiaohongshu | 小红书内容分析 | ✅ 可用 |

### 📝 内容创作 (content)

| 技能 | 描述 | 状态 |
|------|------|------|
| geo-writer | 地理写作助手 | ✅ 可用 |
| humanizer | 文本人性化工具 | ✅ 可用 |

### 🛠 基础工具 (utils)

| 技能 | 描述 | 状态 |
|------|------|------|
| weather | 天气查询 | ⭐ Top 10 |
| skill-creator | 技能创建器 | ✅ 完整 |

### 💻 开发工具 (dev)

| 技能 | 描述 | 状态 |
|------|------|------|
| frontend-design | 前端设计助手 | ✅ 可用 |

### 📊 数据处理 (data)

| 技能 | 描述 | 状态 |
|------|------|------|
| map-visualization | 地图可视化 | ✅ 可用 |

---

## 📁 目录结构

```
must-skills/
├── install.sh              # ⚡ 一键安装脚本
├── README.md               # 📖 项目文档
├── INTEGRITY_REPORT.md     # 📊 完整性检查报告
├── AUTO_SYNC.md            # 🔄 自动同步文档
├── scripts/                # 🔧 自动化脚本
│   ├── clawhub_sync.py     # 同步管理器
│   └── clawhub-sync.sh     # Shell 版本
├── core/                   # 🧠 核心工具 (7)
├── productivity/           # 🛠 生产力工具 (11)
├── devops/                 # 🔧 开发运维 (10)
├── feishu/                 # 📱 飞书生态 (4)
├── media/                  # 🎬 多媒体处理 (6)
├── education/              # 🎓 教育学习 (2)
├── finance/                # 💰 金融理财 (1)
├── social/                 # 📱 社交媒体 (1)
├── content/                # 📝 内容创作 (2)
├── utils/                  # 🛠 基础工具 (2)
├── dev/                    # 💻 开发工具 (1)
└── data/                   # 📊 数据处理 (1)
```

---

## 🎯 使用场景

### 场景 1: 智能办公自动化

```bash
# 搜索资料 → 总结内容 → 创建文档 → 发送邮件
openclaw run tavily-search --query "AI 行业趋势 2025" | \
openclaw run summarize --length long | \
openclaw run gog docs create --title "AI趋势报告" | \
openclaw run gog gmail send --to "boss@company.com"
```

### 场景 2: 开发工作流

```bash
# 代码审查 → 创建 PR → 运行测试
openclaw run code-reviewer --path ./src | \
openclaw run github pr create --title "Feature: xxx" | \
openclaw run api-tester --run
```

### 场景 3: 智能家居

```bash
# 天气查询 → 调整音箱
openclaw run weather --location "上海" | \
openclaw run sonoscli --room "客厅" --playlist "轻音乐"
```

### 场景 4: 飞书协作

```bash
# 创建文档 → 同步到知识库 → 分享给团队
openclaw run feishu/doc create --title "项目方案" | \
openclaw run feishu/wiki add --space "产品文档" | \
openclaw run feishu/perm share --users "team@company.com"
```

---

## 🔧 配置指南

### Google Workspace (gog)

```bash
gcloud auth application-default login
```

### Tavily Search

```bash
export TAVILY_API_KEY="tvly-xxxxx"
```

### GitHub

```bash
gh auth login
```

### Sonos

```bash
sonoscli discover
```

### 飞书

在 `openclaw.json` 中配置：

```json
{
  "channels": {
    "feishu": {
      "appId": "cli_xxx",
      "appSecret": "xxx"
    }
  }
}
```

---

## 🔄 自动同步系统

本项目配备完整的多数据源自动化系统，从 **10 个主流 Skills 市场/平台** 聚合热门技能：

### 📡 数据源（按优先级排序）

| 优先级 | 数据源 | 技能数量 | 描述 |
|--------|--------|----------|------|
| #1 | **ClawHub** | 10,322+ | AI Agent 的「App Store」，全球最大 |
| #2 | **CocoLoop** | 5,074+ | 国内最大 OpenClaw Skills 商店，合规友好 |
| #3 | **Tencent SkillHub** | 企业级 | 腾讯官方 Skills 平台，高质量 Skill |
| #4 | **skills.sh** | 未知 | Vercel Labs 维护的开源平台 |
| #5 | **Anthropic** | 官方 | Anthropic 官方出品，高质量 |
| #6 | **Marketing** | 23 | coreyhaines31 营销专用 Skills |
| #7 | **Baoyu** | 中文 | jimliu 中文友好型 Skills |
| #8 | **ClawHub Category** | 各领域 Top | ClawHub 细分领域榜单 |
| #9 | **GitHub Community** | 社区 | 开源社区 OpenClaw Skills |
| #10 | **Vercel Labs** | 官方 | Vercel 官方开发者工具 |

### ⏰ 自动化任务

| 功能 | 说明 | 调度时间 |
|------|------|---------|
| 多源同步 | 从 10 个数据源聚合 Top Skills | 每周一 09:00 (北京时间) |
| 完整性检查 | 检测技能完整性 | 每次同步时 |
| 版本追踪 | 记录技能版本变化 | 实时 |
| GitHub 推送 | 自动提交变更 | 每次同步后 |

### 🚀 手动同步

```bash
# 同步所有数据源
python3 scripts/multi_source_sync.py

# 或使用 Shell 脚本
./scripts/multi-source-sync.sh

# 仅同步指定数据源
./scripts/multi-source-sync.sh clawhub,tencent_skillhub,cocoloop

# 查看追踪状态
cat .skill-track.json | jq '.stats'

# 查看同步报告
cat SYNC_REPORT.md
```

---

## 🤝 贡献指南

欢迎贡献新技能！

### 添加新技能

```bash
# 1. Fork 仓库
git clone https://github.com/YOUR_USERNAME/must-skills.git

# 2. 创建技能目录
mkdir -p category/my-skill

# 3. 添加技能文件
# - SKILL.md (必需)
# - skill.json (可选)
# - prompt.md (可选)

# 4. 提交 PR
git add category/my-skill/
git commit -m "feat: add my-skill"
git push origin main
```

### 技能规范

1. `SKILL.md` 必须包含 `metadata.clawdbot.emoji`
2. 复刻技能必须标注原始作者
3. Top 10 技能应有完整的 inputs/outputs 定义
4. `prompt.md` 应包含详细的使用说明

---

## 📄 许可证

[MIT License](LICENSE)

---

## 🙏 致谢

- [ClawHub](https://clawhub.ai) - 官方技能市场
- [OpenClaw](https://openclaw.ai) - AI Agent 框架
- 所有技能原作者

---

<p align="center">
  <b>⭐ 如果这个项目对你有帮助，请给一个 Star！</b>
</p>

<p align="center">
  <a href="https://github.com/yanjiayi-bd/must-skills">GitHub</a> •
  <a href="https://github.com/yanjiayi-bd/must-skills/issues">反馈问题</a> •
  <a href="https://github.com/yanjiayi-bd/must-skills/pulls">提交 PR</a>
</p>
