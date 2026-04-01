---
name: proactive-agent
description: 当用户给出一个复杂目标需要拆解执行时，使用此技能。让AI从被动响应转变为主动规划，自动拆解步骤、安排执行顺序、迭代优化。
user-invocable: true
metadata:
  clawdbot:
    emoji: 🚀
    category: productivity
    tags:
      - planning
      - automation
      - task-management
      - proactive
    source: https://clawhub.ai/skills/proactive-agent
    author: openclaw
    install: "npx clawhub@latest install proactive-agent"
---

# Proactive Agent - 主动规划代理

## 概述

让 OpenClaw 具备任务规划能力。你只需要告诉它最终目标，它会自己拆解步骤、安排执行顺序、迭代优化。从"你推它动"升级为"它主动想"。

## 核心功能

- **任务规划**: 自动将复杂目标拆解为可执行步骤
- **Working Buffer**: 维护持久化任务工作区，跨对话保持上下文
- **自主 Cron 任务**: Agent 可以自己设定定时任务并执行
- **迭代优化**: 根据执行结果自动调整策略

## 使用场景

### 场景示例

**用户**: "帮我做一份下季度个人学习计划，聚焦AI应用开发。"

**以前的AI**: "请告诉我具体要学什么、时间安排、资源来源。"

**装上proactive-agent后**: "已规划：1）用3天调研主流AI开发框架；2）用1周完成一个小项目实践；3）每周安排2次代码评审……这是详细甘特图和资源清单。"

## 为什么必装

这是AI智能程度的质变。从"执行工具"升级为"思考伙伴"。

## 安装命令

```bash
npx clawhub@latest install proactive-agent
```

## 配置

```yaml
proactive:
  check_interval: "30m"
  triggers:
    - calendar_event_coming_up
    - new_email_received
    - task_completed
  output_channels: ["webchat", "telegram"]
```

## 来源

- ClawHub: https://clawhub.ai/skills/proactive-agent
- 推荐指数: ⭐⭐⭐⭐⭐
