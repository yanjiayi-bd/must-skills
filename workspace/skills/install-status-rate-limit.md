# 技能安装限流检查报告

**检查时间:** 2026-03-08 00:26 AM (Asia/Shanghai)

## 限流状态

**GitHub API 核心限流已用完**
- 限制: 60 请求/小时
- 已用: 60
- 剩余: 0
- **重置时间:** 2026-03-08 00:48:50 (约 22 分钟后)

## 待安装技能

以下技能源代码已存在于 `/workspace/projects/workspace/skills/`，但二进制文件依赖 GitHub API 下载：

| 技能 | 状态 | 依赖 | 备注 |
|------|------|------|------|
| sonoscli | ⏳ 等待限流解除 | `sonos` 二进制 | 需从 GitHub releases 下载 |
| trello | ✅ 可用 | `jq` (已安装) | 仅需配置 API Key |
| tavily-search | ✅ 可用 | Python 脚本 (已存在) | 仅需配置 `TAVILY_API_KEY` |
| wacli | ⏳ 等待限流解除 | `wacli` 二进制 | 需从 GitHub releases 下载 |
| gog | ⏳ 等待限流解除 | `gog` 二进制 | 需从 GitHub releases 下载 |
| answeroverflow | ✅ 可用 | 无需二进制 | 纯文档技能 |

## 建议操作

1. **限流解除后 (00:48:50 之后)** 重新运行安装命令
2. 或直接下载二进制文件到 `$PATH`:
   - https://github.com/steipete/sonoscli/releases
   - https://github.com/steipete/wacli/releases  
   - https://github.com/steipete/gogcli/releases

3. 配置环境变量:
   - `TRELLO_API_KEY` + `TRELLO_TOKEN` (trello)
   - `TAVILY_API_KEY` (tavily-search)
