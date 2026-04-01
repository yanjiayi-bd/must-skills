---
name: ontology
description: 当用户需要AI记住跨对话的关键信息、项目进度、个人偏好时，使用此技能。构建结构化长期记忆系统，让AI从"金鱼脑"变成真正的伙伴。
user-invocable: true
metadata:
  clawdbot:
    emoji: 🧠
    category: memory
    tags:
      - memory
      - knowledge-graph
      - long-term-memory
    source: https://clawhub.ai/skills/ontology
    author: openclaw
    install: "npx clawhub@latest install ontology"
---

# Ontology - 结构化长期记忆

## 概述

为 OpenClaw 搭建一套长期记忆系统。让它能跨对话记住关键信息：你的工作项目、常用工具、个人偏好、甚至上次聊天时你提到的那个"下周要见的重要客户"。

## 核心功能

- **跨对话记忆**: 在不同会话间保持信息连贯
- **结构化存储**: 将信息组织成实体、关系和属性
- **知识图谱**: 构建个人知识网络
- **智能检索**: 根据上下文自动召回相关信息

## 使用场景

### 场景示例

**用户**: "上次说的那个跨境电商项目，进展怎么样了？"

**以前的AI**: "什么项目？请详细描述。"

**装上ontology后**: "你指的是'东南亚跨境物流系统'项目。根据上次记录，技术选型已定，下周进入开发阶段。需要我帮你联系对应的技术负责人吗？"

## 为什么必装

这是让AI从"工具"升级为"伙伴"的核心。没有记忆的AI，每次都是陌生人。

## 安装命令

```bash
npx clawhub@latest install ontology
```

## 配置

安装后无需额外配置，系统会自动创建记忆存储。

## 来源

- ClawHub: https://clawhub.ai/skills/ontology
- 推荐指数: ⭐⭐⭐⭐⭐
