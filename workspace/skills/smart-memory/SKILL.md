---
name: smart-memory
description: Semantic memory system with vector search and auto-extraction for OpenClaw agents.
homepage: https://github.com/openclaw/smart-memory
metadata: {"clawdbot":{"emoji":"🧠","requires":{"bins":["python3"]}}}
---

# Smart Memory 🧠

智能记忆系统 - 向量检索 + 自动记忆提取

## 功能特性

1. **语义记忆存储** - SQLite 存储 + 向量表示
2. **智能检索** - 基于余弦相似度的记忆召回
3. **自动提取** - 从对话中自动提取关键信息
4. **轻量设计** - 无需外部模型，纯 Python 实现

## 安装

无需额外安装，已内置依赖：
- Python 3.8+
- SQLite3

## 使用方法

### 1. 添加记忆

```bash
cd /workspace/projects/workspace/skills/smart-memory

# 手动添加记忆
python3 manage.py add "Jesse 喜欢喝咖啡" -c preference
python3 manage.py add "每周五生成周报" -c task
python3 manage.py add "Jesse 在北京工作" -c fact
```

### 2. 语义搜索

```bash
# 搜索相关记忆
python3 search.py "Jesse 喜欢什么"
python3 search.py "工作相关" -c fact
python3 search.py "待办事项" -c task -n 3
```

### 3. 自动提取（对话后调用）

```bash
# 从文本提取记忆
python3 extract.py --text "Jesse 说他不喜欢开会，明天下午要参加评审"

# 从文件提取并保存到向量数据库
python3 extract.py --input /tmp/conversation.txt --db

# 提取并同时保存到 markdown
python3 extract.py --text "..." --db --output /workspace/projects/workspace/memory/auto-extracted.md
```

### 4. 管理记忆

```bash
# 查看统计
python3 manage.py stats

# 列出记忆
python3 manage.py list
python3 manage.py list -c preference -n 10

# 删除记忆
python3 manage.py delete <memory_id>
```

### 5. Python API

```python
from smart_memory import MemoryStore

store = MemoryStore()

# 添加记忆
store.add("Jesse 喜欢喝咖啡", category="preference", source="manual")

# 搜索记忆
results = store.search("Jesse 喜欢什么饮料", top_k=3)
for r in results:
    print(f"[{r['similarity']:.3f}] {r['content']}")

# 获取统计
print(store.get_stats())

store.close()
```

## 数据结构

### 记忆类别 (category)
- `fact` - 事实信息 📌
- `preference` - 偏好/喜好 💚
- `task` - 任务/待办 📋
- `event` - 事件 📅

### 存储位置
- **向量数据库**: `/workspace/projects/workspace/memory/vector.db`
- **提取记录**: `/workspace/projects/workspace/memory/auto-extracted.md`

### 记忆字段
| 字段 | 说明 |
|------|------|
| memory_id | 唯一ID |
| content | 记忆内容 |
| embedding | 向量表示 (JSON) |
| category | 类别 |
| source | 来源 (manual/extracted) |
| created_at | 创建时间 |
| importance | 重要度 |

## 技术原理

### 向量化
使用字符级 n-gram 哈希生成向量：
- 维度: 128
- 方法: 3-gram 字符哈希 + TF 归一化
- 相似度: 余弦相似度

### 自动提取规则
- **事实**: "X 是 Y", "X 在 Y" 模式
- **偏好**: "X 喜欢 Y", "X 不喜欢 Y" 模式
- **任务**: 时间关键词 + 动作

## 与原有记忆系统的集成

```
┌─────────────────────────────────────────────────────────┐
│                    OpenClaw Agent                       │
└─────────────────────────────────────────────────────────┘
                           │
           ┌───────────────┼───────────────┐
           ▼               ▼               ▼
    ┌────────────┐  ┌────────────┐  ┌────────────┐
    │ MEMORY.md  │  │  Daily MD  │  │ Smart Mem  │
    │ (精选长期)  │  │ (每日日志)  │  │ (向量检索) │
    └────────────┘  └────────────┘  └────────────┘
           │               │               │
           └───────────────┴───────────────┘
                           │
                    ┌──────▼──────┐
                    │  memory/    │
                    │  目录       │
                    └─────────────┘
```

## 待优化项

- [ ] 使用 sentence-transformers 替代简单 n-gram
- [ ] 记忆去重（相似记忆合并）
- [ ] 记忆过期机制
- [ ] 与 MEMORY.md 双向同步
- [ ] 对话后自动触发提取

## 测试运行

```bash
cd /workspace/projects/workspace/skills/smart-memory
python3 smart_memory.py  # 运行测试
```

## 状态

✅ 基础向量存储
✅ 语义搜索
✅ 自动提取
✅ 管理工具
⏳ 高级 Embedding 模型
⏳ 记忆去重
