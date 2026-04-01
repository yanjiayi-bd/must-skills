---
name: find-skills
description: 当用户需要某种能力但不知道该装什么技能时，使用此技能。智能搜索ClawHub等技能市场，筛选推荐最适合的技能并一键安装。
user-invocable: true
metadata:
  clawdbot:
    emoji: 🔍
    category: meta
    tags:
      - skill-discovery
      - search
      - installation
      - recommendations
    source: https://clawhub.ai/skills/find-skills
    author: openclaw
    install: "npx clawhub@latest install find-skills"
---

# Find Skills - 技能发现器

## 概述

OpenClaw 的"元技能"。它能理解你的需求，主动去 ClawHub 等技能市场搜索、筛选、推荐最适合你的技能，并帮你一键安装。解决"不知道装什么"的核心痛点。

## 核心功能

- **需求理解**: 分析用户需求，识别所需能力类型
- **智能搜索**: 在 ClawHub、GitHub 等平台搜索相关技能
- **评分筛选**: 根据下载量、评分、更新频率筛选高质量技能
- **一键安装**: 推荐后可直接安装，无需手动操作

## 使用场景

### 场景示例

**用户**: "我经常需要处理英文技术文档，有什么技能能帮到我？"

**OpenClaw（通过find-skills）**: "推荐安装：
1. 专业术语翻译增强包
2. 技术文档结构化解析器
3. 多语言摘要对比工具
已为您自动安装完成。"

## 为什么必装

OpenClaw 社区有 5700+ 个技能，你怎么知道哪个适合你？一个个试？这个技能就是你的专属技能推荐官。

## 安装命令

```bash
npx clawhub@latest install find-skills
```

## 配置

```json
{
  "search_sources": ["clawhub", "github"],
  "auto_install": false,
  "max_results": 5
}
```

## 来源

- ClawHub: https://clawhub.ai/skills/find-skills
- 推荐指数: ⭐⭐⭐⭐⭐
