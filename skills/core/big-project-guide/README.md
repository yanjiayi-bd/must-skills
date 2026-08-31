# 大项目 Claude Code 长对话优化指南

把上下文里的知识持久化到文件，让每次对话从文件恢复而非从对话历史回看。

## Before vs After

| | Before | After |
|---|--------|-------|
| **上下文管理** | 关键信息留在对话里，compact后丢失 | CLAUDE.md+Plan文件+Notes持久化 |
| **并行开发** | 串行等待 | Agent子代理并行，worktree隔离 |
| **合并冲突** | 存活2周，一次性解10+冲突 | 小MR快合入+定期rebase，冲突最少 |
| **Session衔接** | 每次重新分析 | "按plan第N步继续"，秒级恢复 |

## 核心手段（六大优化）

1. **CLAUDE.md**：项目长期记忆，每次对话自动加载
2. **Plan文件**：任务蓝图，`.claude/plans/` 目录
3. **Notes即时写入**：关键发现立即写文件，别留对话里
4. **Agent子代理并行**：独立模块并行执行，主对话只做协调
5. **适时compact**：完成一个模块→compact→开始下一个
6. **减少回看**：用文件引用代替对话回看

## 安装

```bash
claude skills install ./skills/core/big-project-guide
```
