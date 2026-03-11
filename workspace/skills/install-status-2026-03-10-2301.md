# ClawHub 技能安装状态报告

**检查时间:** 2026-03-10 11:01 PM (Asia/Shanghai)  
**任务:** 检查限流状态并继续安装剩余技能

---

## GitHub API 限流状态

**✅ 限流已解除**
- GitHub releases 下载链接返回 HTTP 302，说明限流已解除
- 直接下载仍然超时，可能是网络连接问题

---

## 技能安装结果

| 技能 | 状态 | 二进制/依赖 | 备注 |
|------|------|-------------|------|
| **sonoscli** | ⚠️ 部分安装 | 需 `sonos` 二进制 | 技能文档已下载，二进制未安装 |
| **trello** | ✅ 已可用 | `jq` ✅ 已安装 | 脚本已就绪，需配置 API Key/Token |
| **tavily-search** | ✅ 已可用 | Node.js ✅ | 脚本已就绪，需配置 `TAVILY_API_KEY` |
| **wacli** | ❌ 无法安装 | 无 Linux 版本 | 仅支持 macOS |
| **gog** | ⚠️ 部分安装 | 需 `gog` 二进制 | 技能文档已下载，二进制未安装 |
| **answeroverflow** | ✅ 已可用 | 无需二进制 | 纯文档技能，可直接使用 |

---

## 安装详情

### 成功可用 (4/6)

1. **trello** 📋
   - 依赖: `jq` ✅ 已安装
   - 脚本: `/workspace/projects/workspace/skills/trello/scripts/agent-tasks.sh`
   - 需配置: `TRELLO_API_KEY` 和 `TRELLO_TOKEN`
   - 配置路径: `~/.openclaw/.env.trello`

2. **tavily-search** 🔍
   - 脚本: `/workspace/projects/workspace/skills/tavily-search/scripts/search.mjs`
   - 需配置: `TAVILY_API_KEY`
   - 使用: `node scripts/search.mjs "query"`

3. **answeroverflow** 💬
   - 纯文档技能，无需二进制
   - 使用方式: `web_search "site:answeroverflow.com <query>"`

4. **wacli** ❌ (无法安装)
   - **原因:** 仅提供 macOS 版本，无 Linux 二进制

### 需继续安装二进制 (2/6)

1. **sonoscli** 🔊
   - 技能文档: ✅ 已下载
   - 二进制: ❌ 未安装 (`/usr/local/bin/sonos`)
   - 安装方式: `go install github.com/steipete/sonoscli/cmd/sonos@latest`
   - 或直接下载: https://github.com/steipete/sonoscli/releases

2. **gog** 🎮
   - 技能文档: ✅ 已下载
   - 二进制: ❌ 未安装 (`/usr/local/bin/gog`)
   - 安装方式: 需从源码编译或下载 releases
   - 下载地址: https://github.com/steipete/gogcli/releases

---

## 待配置项

以下技能需要配置环境变量才能使用：

| 技能 | 环境变量 | 获取方式 |
|------|----------|----------|
| trello | `TRELLO_API_KEY`, `TRELLO_TOKEN` | https://trello.com/app-key |
| tavily-search | `TAVILY_API_KEY` | https://tavily.com |
| gog | OAuth 凭据 | `gog auth credentials` (需先安装二进制) |

---

## 总结

- **技能文档已下载:** 6/6 技能 (100%)
- **立即可用:** 3/6 技能 (trello, tavily-search, answeroverflow)
- **需配置:** 2 个技能需 API 密钥
- **需安装二进制:** 2 个技能 (sonoscli, gog)
- **无法安装:** 1 个技能 (wacli - 无 Linux 支持)

**下一步行动:**
1. 配置 trello 和 tavily-search 的 API 密钥即可使用
2. sonoscli 和 gog 需要安装二进制文件（可尝试手动下载或使用其他方式安装）
3. wacli 无法在 Linux 上使用
