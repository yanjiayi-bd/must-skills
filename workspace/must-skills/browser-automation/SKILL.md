---
name: browser-automation
description: 当需要自动化浏览器操作时，使用此技能。自动执行网页操作：登录、点击、填表、截图、数据抓取。
user-invocable: true
metadata:
  clawdbot:
    emoji: 🌐
    category: automation
    tags:
      - browser
      - automation
      - web-scraping
      - playwright
      - puppeteer
    source: https://clawhub.ai/skills/browser-automation
    author: openclaw
    install: "npx clawhub@latest install browser-automation"
---

# Browser Automation - 浏览器自动化

## 概述

让 OpenClaw 操作浏览器。自动执行登录、点击、填表、截图、数据抓取等操作，解放重复性网页操作。

## 核心功能

- **页面操作**: 点击、输入、滚动、等待
- **数据提取**: 结构化抓取网页内容
- **截图录屏**: 页面截图、操作录制
- **表单自动填写**: 智能识别并填写表单
- **登录态保持**: 复用已有登录状态

## 使用场景

### 场景示例

**用户**: "帮我在这个网站注册账号，信息在文件里。"

**OpenClaw**: 自动打开注册页面、填写信息、提交表单、截图确认。

**用户**: "每周一抓取这个页面的数据并汇总到飞书表格。"

**OpenClaw**: 设置定时任务，自动抓取、解析、写入飞书多维表格。

**用户**: "批量下载这些页面的PDF。"

**OpenClaw**: 遍历链接列表，自动点击下载按钮，保存到指定目录。

## 技术基础

基于 Playwright/Puppeteer，支持：
- Chrome / Firefox / Safari
- Headless / Headful 模式
- 移动端模拟

## 安装命令

```bash
npx clawhub@latest install browser-automation
```

## 为什么必装

浏览器自动化是RPA（机器人流程自动化）的核心。装上它，OpenClaw能做的事指数级扩展。

## 注意事项

- 遵守目标网站的 robots.txt
- 注意频率限制，避免被封
- 某些网站可能需要处理验证码

## 来源

- ClawHub: https://clawhub.ai/skills/browser-automation
- 推荐指数: ⭐⭐⭐⭐⭐
