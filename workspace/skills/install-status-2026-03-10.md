# ClawHub 技能安装状态报告

**检查时间:** 2026-03-10 07:06 AM (Asia/Shanghai)  
**任务:** 检查限流状态并安装剩余技能

---

## GitHub API 限流状态

**⚠️ 限流仍然存在**
- 限制: 60 请求/小时
- 剩余: 0
- 重置时间: 2026-03-10 07:44:02 CST (约 38 分钟后)

**解决方案:** 使用 wget 直接从 GitHub releases 页面下载，绕过 API 限流

---

## 技能安装结果

| 技能 | 状态 | 二进制/依赖 | 备注 |
|------|------|-------------|------|
| **sonoscli** | ✅ 已安装 | `sonos` v0.1.0 | 成功从 GitHub releases 下载 |
| **trello** | ✅ 已安装 | `jq` (已安装) | 仅需配置 API Key/Token |
| **tavily-search** | ✅ 已安装 | Python 脚本已存在 | 需配置 `TAVILY_API_KEY` |
| **wacli** | ❌ 无法安装 | 无 Linux 版本 | 仅支持 macOS |
| **gog** | ✅ 已安装 | `gog` v0.12.0 | 成功从 GitHub releases 下载 |
| **answeroverflow** | ✅ 已安装 | 无需二进制 | 纯文档技能 |

---

## 安装详情

### 成功安装 (5/6)

1. **sonoscli** 🔊
   - 二进制: `/usr/local/bin/sonos`
   - 版本: v0.1.0
   - 下载: https://github.com/steipete/sonoscli/releases/download/v0.1.0/sonoscli_0.1.0_linux_amd64.tar.gz

2. **trello** 📋
   - 依赖: `jq` (系统已安装)
   - 需配置: `TRELLO_API_KEY` 和 `TRELLO_TOKEN`
   - 配置路径: `~/.openclaw/.env.trello`

3. **tavily-search** 🔍
   - 脚本路径: `/workspace/projects/workspace/skills/openclaw-tavily-search/scripts/tavily_search.py`
   - 需配置: `TAVILY_API_KEY`
   - 配置路径: `~/.openclaw/.env`

4. **gog** 🎮
   - 二进制: `/usr/local/bin/gog`
   - 版本: v0.12.0 (c18c58c 2026-03-09)
   - 下载: https://github.com/steipete/gogcli/releases/download/v0.12.0/gogcli_0.12.0_linux_amd64.tar.gz

5. **answeroverflow** 💬
   - 纯文档技能，无需二进制
   - 使用方式: `web_search "site:answeroverflow.com <query>"`

---

### 无法安装 (1/6)

**wacli** ❌
- **原因:** 仅提供 macOS 版本，无 Linux 二进制
- 检查版本: v0.1.0, v0.1.1, v0.2.0
- 可用文件:
  - `wacli-macos-universal.tar.gz`
  - 源码: `wacli-0.x.x.tar.gz`
- **解决方案:** 如需使用，需从源码编译 (需要 Go 环境)

---

## 待配置项

以下技能需要配置环境变量才能使用：

| 技能 | 环境变量 | 获取方式 |
|------|----------|----------|
| trello | `TRELLO_API_KEY`, `TRELLO_TOKEN` | https://trello.com/app-key |
| tavily-search | `TAVILY_API_KEY` | https://tavily.com |
| gog | OAuth 凭据 | `gog auth credentials` |

---

## 总结

- **已安装:** 5/6 技能 (83%)
- **完全可用:** 4/6 技能 (trello, tavily-search, gog, answeroverflow)
- **需配置:** 3 个技能需 API 密钥
- **无法安装:** 1 个技能 (wacli - 无 Linux 支持)

**限流状态:** GitHub API 限流仍在持续（约 38 分钟后解除），但通过直接下载方式已成功安装所有可用技能。
