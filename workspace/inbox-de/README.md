# Inbox De-clutter - 邮件自动摘要系统
# awesome-openclaw-usecases 用例1

## 目标
自动抓取未读邮件，AI生成摘要，优先级分类，定时推送到飞书

## 核心功能

### 1. 邮件筛选
- 排除垃圾邮件 (noreply, newsletter)
- 按发件人优先级分类
- 识别紧急/截止日期关键词

### 2. 摘要生成
- 发件人、主题
- 关键信息提取
- 行动项识别 (Action Items)

### 3. 优先级分类
```
🔴 高: 老板邮件、含"urgent/deadline"关键词
🟡 中: 团队邮件、项目相关
🟢 低: 通知、Newsletter
```

### 4. 推送格式
```markdown
📧 **邮件摘要** - 2026-03-06 08:00

## 🔴 高优先级 (2封)
1. **Re: 项目进度汇报** - 老板 <boss@company.com>
   - 摘要: 要求今天下班前提交Q1总结...
   - 行动项: 提交Q1总结报告

2. **紧急: 服务器故障** - 运维 <ops@company.com>
   - 摘要: 生产环境出现异常，需要立即处理...
   - 行动项: 联系运维排查问题

## 🟡 中优先级 (3封)
...

## 🟢 低优先级 (5封)
...
```

## 技术实现

### 依赖
- email 技能 (IMAP读取)
- summarize 技能 (摘要生成)
- feishu 消息推送

### 配置文件
```yaml
# inbox-config.yaml
imap:
  server: imap.gmail.com
  username: ${EMAIL_USERNAME}
  password: ${EMAIL_PASSWORD}

filters:
  exclude_senders:
    - noreply@
    - no-reply@
    - newsletter@
  priority_rules:
    high:
      senders: [boss@, urgent]
      keywords: [deadline, urgent, asap, 紧急]
    medium:
      senders: [team@, project@]
      keywords: [meeting, review, 会议]

schedule: "0 8 * * *"  # 每天早上8点
output:
  max_emails: 20
  channel: feishu
```

## MVP 范围
1. 读取未读邮件
2. 简单文本摘要（取前3句）
3. 按发件人分类优先级
4. 生成Markdown报告
5. 推送到飞书

## 文件结构
```
/workspace/projects/workspace/inbox-de/
├── config/
│   └── inbox-config.yaml
├── src/
│   ├── fetcher.py    # 邮件获取
│   ├── classifier.py # 优先级分类
│   ├── summarizer.py # 摘要生成
│   └── notifier.py   # 推送
├── inbox.py          # CLI入口
└── requirements.txt
```

## 实施步骤 (20分钟)
1. [ ] 创建目录结构 (2分钟)
2. [ ] 实现邮件获取 (5分钟)
3. [ ] 实现分类逻辑 (5分钟)
4. [ ] 实现摘要生成 (3分钟)
5. [ ] 实现推送 (3分钟)
6. [ ] 测试运行 (2分钟)

准备开始... 🦞
