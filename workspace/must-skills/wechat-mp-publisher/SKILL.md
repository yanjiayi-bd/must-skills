---
name: wechat-mp-publisher
description: 当需要将内容发布到微信公众号时，使用此技能。自动处理图片上传、格式转换、草稿保存、一键发布。
user-invocable: true
metadata:
  clawdbot:
    emoji: 📱
    category: publishing
    tags:
      - wechat
      - weixin
      - public-account
      - publishing
      - content-management
    source: https://clawhub.ai/skills/wechat-mp-publisher
    author: openclaw
    install: "npx clawhub@latest install wechat-mp-publisher"
---

# WeChat MP Publisher - 微信公众号发布助手

## 概述

一键发布内容到微信公众号。自动处理图片上传、格式转换、草稿保存和定时发布，降低公众号运营的操作门槛。

## 核心功能

- **格式转换**: Markdown → 微信编辑器格式
- **图片处理**: 自动上传图片到微信素材库
- **草稿管理**: 保存草稿、预览、定时发布
- **多账号**: 支持管理多个公众号

## 使用场景

### 场景示例

**用户**: "把这篇文章发布到我的公众号，今晚8点。"

**OpenClaw**: 
1. 转换Markdown为微信格式
2. 上传图片到素材库
3. 创建草稿
4. 设置定时发布

**用户**: "预览一下效果。"

**OpenClaw**: 发送预览链接到你的微信。

## 为什么必装

公众号运营是很多创作者的刚需。这个技能打通了内容创作到发布的最后一公里。

## 安装命令

```bash
npx clawhub@latest install wechat-mp-publisher
```

## 配置

```json
{
  "wechat_mp": {
    "app_id": "your-app-id",
    "app_secret": "your-app-secret",
    "default_author": "作者名"
  }
}
```

## 来源

- ClawHub: https://clawhub.ai/skills/wechat-mp-publisher
- 推荐指数: ⭐⭐⭐⭐
