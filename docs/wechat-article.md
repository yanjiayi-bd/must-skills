# 别再用裸奔的 AI 了！OpenClaw 必装 48 个神技合集

> 想让 AI 助手真正变成生产力工具？这 48 个技能你必须拥有。

---

## 开篇：你的 AI 助手还"裸奔"吗？

很多人装了 OpenClaw，却只是把它当聊天机器人用。

**太浪费了！**

OpenClaw 真正的强大之处在于 **技能系统** —— 装上技能，它就能：
- 自动管理你的 Google 日历
- 帮你总结任何网页、PDF、视频
- 控制 Sonos 音箱播放音乐
- 连接 100+ API 做自动化
- ...

但问题来了：ClawHub 上有 **5700+ 技能**，你怎么知道装哪些？

我花了 2 周，整理了这份 **Must-Skills 必装技能合集**。

---

## 一、Top 10 热门技能（必装）

这些是 ClawHub 下载量最高的技能，装了不亏：

### 1. gog - Google Workspace 命令行神器 🥇

**功能**：一行命令操作 Gmail、日历、云端硬盘、通讯录

**场景**：
```bash
gog gmail list --limit 10          # 查看最近 10 封邮件
gog calendar add "会议" --start "14:00"  # 添加日程
gog drive upload report.pdf        # 上传文件
```

**安装**：`openclaw skills install gog`

---

### 2. self-improving-agent - AI 自我进化 🥈

**功能**：让 AI 记录学习心得、错误与修正，推动持续改进

**场景**：每次对话后，AI 会自动反思"我哪里做得好？哪里可以改进？"

**安装**：`openclaw skills install self-improving-agent`

---

### 3. tavily-search - AI 优化的搜索引擎 🥉

**功能**：搜索结果精准无广告，AI 直接帮你提炼重点

**场景**：
```bash
tavily-search --query "OpenClaw 最新功能" --depth advanced
```

**安装**：`openclaw skills install tavily-search`

---

### 4. ontology - 知识图谱构建

**功能**：为你的 AI 构建结构化记忆

**场景**：让 AI 真正"理解"你的业务领域，而不是每次都从头解释

**安装**：`openclaw skills install ontology`

---

### 5. find-skills - 技能发现器

**功能**：告诉它你需要什么，它帮你推荐最合适的技能

**场景**：
```
用户：我需要处理 PDF 文档
AI：推荐安装 nano-pdf 技能，支持 PDF 合并、拆分、转换
```

**安装**：`openclaw skills install find-skills`

---

### 6. summarize - 万能内容总结

**功能**：总结任何网页、PDF、图片、音频、YouTube 视频

**场景**：
```bash
summarize --source "https://xxx.com/article" --length medium
```

**安装**：`openclaw skills install summarize`

---

### 7. github - GitHub 命令行交互

**功能**：不离开终端就能管理 PR、Issue、仓库

**场景**：
```bash
github pr list
github issue create --title "Bug" --label bug
```

**安装**：`openclaw skills install github`

---

### 8. sonoscli - Sonos 音箱控制

**功能**：语音控制或命令行控制 Sonos

**场景**：
```bash
sonoscli --room "客厅" --action play --playlist "轻音乐"
```

**安装**：`openclaw skills install sonoscli`

---

### 9. weather - 免费天气查询

**功能**：实时天气 + 未来几天预报，无需 API 密钥

**场景**：
```bash
weather --location "北京" --days 3
```

**安装**：`openclaw skills install weather`

---

### 10. proactive-agent - 主动式 AI 代理

**功能**：AI 从被动响应变为主动规划

**场景**：
```
用户：帮我做一份学习计划
AI：已规划：1) 调研主流框架 2) 完成小项目 3) 每周代码评审...
```

**安装**：`openclaw skills install proactive-agent`

---

## 二、飞书用户必装

如果你的团队在用飞书，这 4 个技能能让 AI 深度融入工作流：

| 技能 | 功能 |
|------|------|
| feishu/doc | 飞书云文档协作 |
| feishu/drive | 飞书云盘文件操作 |
| feishu/wiki | 飞书知识库管理 |
| feishu/perm | 飞书权限控制 |

**一键安装**：
```bash
for skill in doc drive wiki perm; do
  openclaw skills install feishu/$skill
done
```

---

## 三、开发者必装

| 技能 | 功能 |
|------|------|
| github | GitHub CLI 交互 |
| code-reviewer | 代码审查助手 |
| api-tester | API 接口测试 |
| log-analyzer | 日志分析 |
| api-gateway | 连接 100+ API |

---

## 四、一键安装所有技能

我写了一个安装脚本，一键装完全部 48 个技能：

```bash
curl -fsSL https://raw.githubusercontent.com/yanjiayi-bd/must-skills/main/install.sh | bash
```

**仅安装 Top 10**：
```bash
curl -fsSL https://raw.githubusercontent.com/yanjiayi-bd/must-skills/main/install.sh | bash -s -- --top10
```

---

## 五、自动更新机制

这个技能仓库有个特点：**每周自动同步 ClawHub Top 10**。

意思是：新出的热门技能，会自动添加进来，你不用操心。

---

## 六、项目地址

GitHub：https://github.com/yanjiayi-bd/must-skills

欢迎 Star ⭐

---

## 总结

| 分类 | 技能数 |
|------|--------|
| 核心工具 | 7 |
| 生产力工具 | 11 |
| 开发运维 | 10 |
| 飞书生态 | 4 |
| 多媒体 | 6 |
| 其他 | 10 |
| **总计** | **48** |

**装上这些技能，你的 AI 助手才真正"武装"起来。**

---

> 本文技能来源：ClawHub 官方热门榜单
> 
> 整理者：yanjiayi-bd
> 
> 项目地址：https://github.com/yanjiayi-bd/must-skills
