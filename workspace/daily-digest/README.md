# Daily Digest - 内容追踪系统
# awesome-openclaw-usecases 用例2

## 目标
自动追踪 YouTube 频道和 Reddit 社区，每日生成内容摘要推送

## 架构设计

```
订阅列表 → 内容抓取 → 去重检测 → AI摘要 → 定时推送
   ↓           ↓           ↓          ↓         ↓
 config    youtube/    哈希比对    summarize   feishu
           reddit技能                       消息
```

## 核心组件

### 1. 订阅管理 (subscriptions.yaml)
```yaml
youtube:
  - channel: "@OpenAI"
    name: "OpenAI"
    max_items: 5
  - channel: "@GoogleDeepMind" 
    name: "DeepMind"
    max_items: 5

reddit:
  - subreddit: "r/MachineLearning"
    name: "MachineLearning"
    max_items: 10
  - subreddit: "r/OpenClaw"
    name: "OpenClaw"
    max_items: 10

schedule: "0 9 * * *"  # 每天9点
output:
  format: markdown
  channel: feishu
  target: "ou_fbf438905d269be8fd239e779829d16f"
```

### 2. 内容存储 (content.db)
- 已处理内容ID (去重)
- 内容元数据 (标题、URL、时间)
- 摘要缓存

### 3. 处理流程

```python
# 1. 读取订阅列表
subscriptions = load_subscriptions()

# 2. 抓取新内容
new_items = []
for sub in subscriptions.youtube:
    items = youtube.get_channel_videos(sub.channel, max_results=sub.max_items)
    new_items.extend(filter_new(items))

# 3. 生成摘要
for item in new_items:
    if item.type == 'youtube':
        content = youtube.get_transcript(item.url)
    summary = summarize(content, length='short')
    item.summary = summary

# 4. 推送
send_digest(new_items, channel='feishu')

# 5. 标记已处理
mark_processed([item.id for item in new_items])
```

## MVP 实现步骤

### Phase 1: 基础框架 (20分钟)
- [ ] 创建目录结构
- [ ] 实现订阅配置读取
- [ ] 实现内容去重逻辑

### Phase 2: YouTube 集成 (15分钟)
- [ ] 使用 youtube 技能获取视频列表
- [ ] 提取视频信息 (标题、描述、URL)
- [ ] 简单摘要生成

### Phase 3: Reddit 集成 (15分钟)
- [ ] 使用 reddit 技能获取帖子
- [ ] 提取热门帖子
- [ ] 生成摘要

### Phase 4: 推送与定时 (10分钟)
- [ ] 格式化为 Markdown
- [ ] 推送到飞书
- [ ] 配置 cron 定时任务

## 预期输出格式

```markdown
📰 **Daily Digest** - 2026-03-06

## 🎥 YouTube

### OpenAI
- **GPT-5 最新进展** | [观看](https://...)
  - 摘要: OpenAI 发布了 GPT-5 的技术报告，重点介绍了...

### DeepMind
- **AlphaFold 3 预测能力突破** | [观看](https://...)
  - 摘要: 新版本可以预测蛋白质-DNA-RNA相互作用...

## 📱 Reddit

### r/MachineLearning
- **论 LLM 的涌现能力** (234赞)
  - 核心观点: 涌现能力是否真的存在...

### r/OpenClaw
- **技能分享: 自动周报生成** (89赞)
  - 作者分享了自己用 OpenClaw 自动生成周报的流程
```

## 文件结构

```
/workspace/projects/workspace/daily-digest/
├── config/
│   └── subscriptions.yaml
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── fetcher.py
│   ├── dedup.py
│   ├── summarizer.py
│   └── notifier.py
├── data/
│   └── processed.json
├── digest.py          # CLI入口
└── requirements.txt
```

## 关键技术点

1. **去重策略**
   - 使用 URL 哈希作为唯一ID
   - 存储已处理内容到 JSON
   - 定期清理旧数据(30天)

2. **摘要生成**
   - 优先使用 summarize 技能
   - 备选: 提取前3句作为摘要
   - 控制长度在100字以内

3. **错误处理**
   - API失败时记录错误，不中断流程
   - 失败内容下次重试
   - 发送部分成功报告

## 实施计划

当前时间: 15:03
预计完成: 15:50 (47分钟)

准备开始实施... 🦞
