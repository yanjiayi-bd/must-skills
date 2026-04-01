---
name: data-analysis
description: 当用户有Excel、CSV等数据需要分析时，使用此技能。自动识别模式、趋势、异常值，生成可视化图表和洞察报告。
user-invocable: true
metadata:
  clawdbot:
    emoji: 📊
    category: productivity
    tags:
      - data-analysis
      - excel
      - csv
      - visualization
      - statistics
    source: https://clawhub.ai/skills/data-analysis
    author: openclaw
    install: "npx clawhub@latest install data-analysis"
---

# Data Analysis - 数据分析与洞察

## 概述

自动分析结构化数据，识别模式、趋势、异常值，并生成可视化建议和洞察报告。数据驱动决策的门槛降低器。

## 核心功能

- **数据清洗**: 处理缺失值、异常值、重复数据
- **统计分析**: 描述性统计、相关性分析、趋势检测
- **可视化**: 自动生成图表（折线图、柱状图、散点图等）
- **洞察报告**: 生成包含行动建议的分析报告

## 使用场景

### 场景示例

**用户**: "这是过去三个月公众号的阅读数据CSV，分析哪些因素最影响打开率，给出下个月的内容策略建议。"

**OpenClaw**: 执行统计分析、生成图表、输出带具体行动项的报告：
- 标题包含数字的文章打开率高23%
- 周二上午10点发布效果最佳
- 建议增加"教程类"内容比例

## 支持格式

- Excel (.xlsx, .xls)
- CSV
- JSON
- TSV

## 安装命令

```bash
npx clawhub@latest install data-analysis
```

## 为什么必装

让非专业人士也能做专业分析。从数字到决策，一键完成。

## 来源

- ClawHub: https://clawhub.ai/skills/data-analysis
- 推荐指数: ⭐⭐⭐⭐
