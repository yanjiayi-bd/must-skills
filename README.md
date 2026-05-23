# Agent Skills Collection

[![Skills](https://img.shields.io/badge/skills-60-blue)](./skills)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-compatible-orange)](https://claude.ai/code)
[![Codex](https://img.shields.io/badge/Codex-compatible-green)](https://github.com/features/copilot)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-compatible-purple)](https://openclaw.ai)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> **Universal Agent Skills** - 跨平台 AI Agent 技能集合，支持 Claude Code、GitHub Copilot (Codex)、OpenClaw 等主流 Agent 框架

## 特性

- **跨平台兼容** - 一份技能定义，多处使用
- **60+ 精选技能** - 覆盖开发、运维、内容、数据处理等场景
- **标准化格式** - 统一的 skill.json 元数据规范
- **Claude Code 原生支持** - 每个技能包含 CLAUDE.md 上下文文件
- **完整文档** - 每个技能包含详细的使用说明和示例

## 支持的 Agent 平台

| 平台 | 状态 | 使用方式 |
|------|------|----------|
| **Claude Code** | 完整支持 | 读取 `claude-code/CLAUDE.md` |
| **GitHub Copilot (Codex)** | 兼容 | 读取 `prompt.md` |
| **OpenClaw** | 兼容 | 读取 `prompt.md` |
| **Cursor** | 兼容 | 读取 `prompt.md` |

## 快速开始

### Claude Code

```bash
# 在项目中使用技能
claude skills install ./skills/coding/code-reviewer

# 或直接读取 CLAUDE.md
cat skills/coding/code-reviewer/claude-code/CLAUDE.md
```

### GitHub Copilot / Codex

```bash
# 在 .github/copilot-instructions.md 中引用
echo "- Include: skills/coding/code-reviewer/prompt.md" >> .github/copilot-instructions.md
```

### OpenClaw

```bash
# 安装技能
openclaw skills install ./skills/productivity/notion

# 使用技能
openclaw run notion --help
```

## 技能列表

### Coding (12)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [code-reviewer](./skills/coding/code-reviewer) | 自动化代码审查 | | | |
| [frontend-design](./skills/coding/frontend-design) | 前端界面设计 | | | |
| [git-helper](./skills/coding/git-helper) | Git 操作辅助 | | | |
| [github-assistant](./skills/coding/github-assistant) | GitHub 自动化 | | | |
| [api-tester](./skills/coding/api-tester) | API 接口测试 | | | |
| [diagnose](./skills/coding/diagnose) | 系统化 Bug 诊断 | | | |
| [systematic-debugging](./skills/coding/systematic-debugging) | 系统化调试流程 | | | |
| [tdd](./skills/coding/tdd) | 测试驱动开发 | | | |
| [test-driven-development](./skills/coding/test-driven-development) | TDD 完整流程 | | | |
| [receiving-code-review](./skills/coding/receiving-code-review) | 处理代码审查反馈 | | | |
| [requesting-code-review](./skills/coding/requesting-code-review) | 请求代码审查 | | | |
| [anysearch](./skills/coding/anysearch) | 实时搜索引擎 | | | |

### Productivity (14)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [doc-generator](./skills/productivity/doc-generator) | 文档生成器 | | | |
| [file-manager](./skills/productivity/file-manager) | 文件管理 | | | |
| [memory-manager](./skills/productivity/memory-manager) | 记忆管理 | | | |
| [nano-pdf](./skills/productivity/nano-pdf) | PDF 处理 | | | |
| [notion](./skills/productivity/notion) | Notion 集成 | | | |
| [obsidian](./skills/productivity/obsidian) | Obsidian 集成 | | | |
| [task-planner](./skills/productivity/task-planner) | 任务规划 | | | |
| [brainstorming](./skills/productivity/brainstorming) | 头脑风暴 | | | |
| [handoff](./skills/productivity/handoff) | 会话交接 | | | |
| [writing-plans](./skills/productivity/writing-plans) | 编写计划 | | | |
| [grill-me](./skills/productivity/grill-me) | 计划质询 | | | |
| [grill-with-docs](./skills/productivity/grill-with-docs) | 文档驱动质询 | | | |
| [zoom-out](./skills/productivity/zoom-out) | 全局视角 | | | |
| [verification-before-completion](./skills/productivity/verification-before-completion) | 完成前验证 | | | |

### Infra (5)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [1password](./skills/infra/1password) | 密码管理器 | | | |
| [api-gateway](./skills/infra/api-gateway) | API 网关 | | | |
| [auto-updater](./skills/infra/auto-updater) | 自动更新 | | | |
| [healthcheck](./skills/infra/healthcheck) | 健康检查 | | | |
| [log-analyzer](./skills/infra/log-analyzer) | 日志分析 | | | |

### Media (5)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [media-creator](./skills/media/media-creator) | 多媒体创作 | | | |
| [nano-banana-pro](./skills/media/nano-banana-pro) | AI 图像生成 | | | |
| [video-frames](./skills/media/video-frames) | 视频转图片 | | | |
| [whisper](./skills/media/whisper) | 语音转文字 | | | |
| [youtube-watcher](./skills/media/youtube-watcher) | YouTube 监控 | | | |

### Content (2)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [geo-writer](./skills/content/geo-writer) | 地理写作助手 | | | |
| [humanizer](./skills/content/humanizer) | 文本人性化 | | | |

### Agent Core (9)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [skill-auditor](./skills/agent-core/skill-auditor) | 技能安全审计 | | | |
| [skill-evaluator](./skills/agent-core/skill-evaluator) | 技能效果评估 | | | |
| [using-superpowers](./skills/agent-core/using-superpowers) | 使用技能系统 | | | |
| [write-a-skill](./skills/agent-core/write-a-skill) | 创建新技能 | | | |
| [writing-skills](./skills/agent-core/writing-skills) | 编辑验证技能 | | | |
| [subagent-driven-development](./skills/agent-core/subagent-driven-development) | 子代理开发 | | | |
| [dispatching-parallel-agents](./skills/agent-core/dispatching-parallel-agents) | 并行代理调度 | | | |
| [executing-plans](./skills/agent-core/executing-plans) | 执行计划 | | | |
| [caveman](./skills/agent-core/caveman) | 精简通信模式 | | | |

### Data (1)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [map-visualization](./skills/data/map-visualization) | 地图可视化 | | | |

### Education (2)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [ai-learning-roadmap](./skills/education/ai-learning-roadmap) | AI 学习路径 | | | |
| [history-courseware](./skills/education/history-courseware) | 历史课件生成 | | | |

### Social (2)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [xiaohongshu](./skills/social/xiaohongshu) | 小红书内容分析 | | | |
| [linkedin](./skills/social/linkedin) | LinkedIn 内容分析 | | | |

### Workflow (8)

| 技能 | 描述 | Claude Code | Codex | OpenClaw |
|------|------|-------------|-------|----------|
| [triage](./skills/workflow/triage) | Issue 分类处理 | | | |
| [to-issues](./skills/workflow/to-issues) | 计划转 Issues | | | |
| [to-prd](./skills/workflow/to-prd) | 生成 PRD | | | |
| [finishing-a-development-branch](./skills/workflow/finishing-a-development-branch) | 完成开发分支 | | | |
| [using-git-worktrees](./skills/workflow/using-git-worktrees) | 使用 Git Worktree | | | |
| [improve-codebase-architecture](./skills/workflow/improve-codebase-architecture) | 改进代码架构 | | | |
| [prototype](./skills/workflow/prototype) | 原型构建 | | | |
| [setup-matt-pocock-skills](./skills/workflow/setup-matt-pocock-skills) | 配置技能系统 | | | |

## 技能格式规范

每个技能目录包含：

```
skills/category/skill-name/
├── skill.json              # 技能元数据
├── prompt.md               # 主要提示词（通用格式）
└── claude-code/
    └── CLAUDE.md           # Claude Code 专用上下文
```

### skill.json 结构

```json
{
  "name": "skill-name",
  "version": "1.0.0",
  "description": "技能描述",
  "category": "coding",
  "tags": ["coding", "frontend"],
  "agents": {
    "claude-code": {
      "compatible": true,
      "entry": "claude-code/CLAUDE.md"
    },
    "codex": {
      "compatible": true,
      "entry": "prompt.md"
    },
    "openclaw": {
      "compatible": true,
      "entry": "prompt.md"
    }
  }
}
```

## 贡献指南

欢迎贡献新的技能！

### 添加新技能

1. Fork 仓库
2. 在 `skills/{category}/` 下创建新目录
3. 添加 `skill.json`、`prompt.md` 和 `claude-code/CLAUDE.md`
4. 提交 PR

### 技能要求

- `skill.json` 必须包含完整的 `agents` 兼容性声明
- `prompt.md` 应包含清晰的角色定义和使用说明
- `claude-code/CLAUDE.md` 应针对 Claude Code 优化格式

## 许可证

[MIT License](LICENSE)

---

<p align="center">
  <b> 如果这个项目对你有帮助，请给一个 Star！</b>
</p>
