---
name: baoyu-skills
description: 当需要处理飞书生态相关任务时，使用此技能套件。包含飞书文档智能处理、消息管理、会议纪要等核心功能。
user-invocable: true
metadata:
  clawdbot:
    emoji: 🌧️
    category: ecosystem
    tags:
      - feishu
      - lark
      - document-processing
      - messaging
      - meeting-notes
    source: https://clawhub.ai/skills/baoyu-skills
    author: baoyu
    install: "npx clawhub@latest install baoyu-skills"
---

# Baoyu Skills - 飞书生态增强套件

## 概述

飞书生态的强力扩展套件，提供文档智能处理、消息管理、会议纪要生成等功能。将飞书从沟通工具升级为智能协作平台。

## 核心功能

- **飞书文档处理**: 智能解析、结构化提取、格式转换
- **消息管理**: 智能回复、消息摘要、重要信息提取
- **会议纪要**: 自动生成会议记录、待办事项追踪
- **多维表格增强**: 数据分析、自动化填充

## 使用场景

### 场景示例

**用户**: "把这个飞书文档转成适合公众号发布的Markdown格式。"

**OpenClaw**: 解析文档结构、保留格式、转换图片链接、输出可直接发布的Markdown。

**用户**: "整理今天的群聊重点。"

**OpenClaw**: 提取关键讨论、决策点、待办事项，生成结构化摘要。

## 为什么必装

如果你的团队在使用飞书，这个技能能让OpenClaw深度融入你的工作流。

## 安装命令

```bash
npx clawhub@latest install baoyu-skills
```

## 配置

```json
{
  "feishu": {
    "app_id": "your-app-id",
    "app_secret": "your-app-secret"
  }
}
```

## 来源

- ClawHub: https://clawhub.ai/skills/baoyu-skills
- 作者: baoyu
- 推荐指数: ⭐⭐⭐⭐
