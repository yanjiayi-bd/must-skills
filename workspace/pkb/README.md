# PKB RAG 实现方案
# Personal Knowledge Base with Retrieval-Augmented Generation

## 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                     PKB RAG System                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌─────────────┐   │
│  │  Document    │───▶│   Parser     │───▶│  Chunker    │   │
│  │  Watcher     │    │  (coze-web)  │    │  (Text)     │   │
│  └──────────────┘    └──────────────┘    └──────┬──────┘   │
│                                                  │          │
│  ┌───────────────────────────────────────────────▼──────┐   │
│  │              Embedding Generator                      │   │
│  │         (OpenAI / Local / Coze Embedding)            │   │
│  └───────────────────────────────────────────────┬───────┘   │
│                                                  │          │
│  ┌───────────────────────────────────────────────▼──────┐   │
│  │              Vector Store (ChromaDB)                  │   │
│  │         ┌─────────────┐    ┌──────────────────┐     │   │
│  │         │  Embeddings │    │  Metadata        │     │   │
│  │         │  (vectors)  │    │  (source, time)  │     │   │
│  │         └─────────────┘    └──────────────────┘     │   │
│  └──────────────────────────────────────────────────────┘   │
│                            │                                │
│  ┌─────────────────────────▼────────────────────────────┐   │
│  │                   Query Interface                     │   │
│  │     ┌──────────┐    ┌──────────┐    ┌─────────┐    │   │
│  │     │  Natural │───▶│  Similar │───▶│   LLM   │    │   │
│  │     │  Query   │    │  Search  │    │  Answer │    │   │
│  │     └──────────┘    └──────────┘    └─────────┘    │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 技术选型

| 组件 | 选型 | 理由 |
|------|------|------|
| 向量数据库 | **ChromaDB** | 本地运行、Python原生、无需服务器 |
| Embedding | **本地 SimpleEmbedder** | 无需API Key、免费、隐私安全 |
| 文档解析 | **coze-web-fetch** | 已集成，支持多格式 |
| 文本分块 | **自定义 Chunker** | 按段落+重叠窗口，保持上下文 |
| 存储格式 | **ChromaDB 持久化** | 轻量、高效检索 |

## 目录结构

```
/workspace/projects/workspace/pkb/
├── config.yaml           # 配置：监控目录、模型参数
├── documents/            # 原始文档
│   ├── papers/
│   ├── articles/
│   └── notes/
├── processed/            # 解析后的文本
├── embeddings/           # 向量数据库
│   └── chroma/
├── src/
│   ├── __init__.py
│   ├── watcher.py        # 文件监控
│   ├── parser.py         # 文档解析
│   ├── chunker.py        # 文本分块
│   ├── embedder.py       # 向量生成
│   ├── store.py          # 向量存储
│   └── query.py          # 查询接口
├── cli.py                # 命令行入口
└── requirements.txt
```

## 核心功能模块

### 1. 文档监控 (watcher.py)
```python
监控指定目录的新增/修改/删除
支持的格式: .pdf, .md, .txt, .docx, .html, .epub
自动触发解析流程
```

### 2. 文档解析 (parser.py)
```python
利用 coze-web-fetch 解析各种格式
输出: 纯文本 + 元数据（标题、URL、时间戳）
```

### 3. 文本分块 (chunker.py)
```python
分块策略:
- 按段落（自然边界）
- 按token数（如512 tokens）
- 重叠窗口（保持上下文）

配置参数:
- chunk_size: 512
- chunk_overlap: 50
```

### 4. 向量生成 (embedder.py)
```python
使用 OpenAI Embedding API
模型: text-embedding-3-small
维度: 1536
成本: ~$0.02 / 1M tokens
```

### 5. 向量存储 (store.py)
```python
ChromaDB 持久化存储
集合: "knowledge_base"
元数据: source, chunk_index, timestamp
```

### 6. 查询接口 (query.py)
```python
语义搜索:
- 查询向量化
- 相似度检索 (Top-K)
- 返回相关文本块

RAG回答:
- 检索相关上下文
- 构建 Prompt
- 调用 LLM 生成答案
```

## CLI 命令设计

```bash
# 初始化知识库
pkb init

# 添加文档目录
pkb add /path/to/documents

# 手动索引文档
pkb index document.pdf

# 查询知识库
pkb query "How does OpenClaw handle memory?"

# 启动监控（自动索引新文件）
pkb watch

# 查看统计
pkb stats

# 导出数据
pkb export --format json
```

## 与 OpenClaw 集成

### 作为 Skill
```yaml
# pkb.skill
name: pkb
commands:
  - pkb query "..."
  - pkb index "..."
```

### 自动回答问题
当 Jesse 提问时，自动检索 PKB 提供上下文：
```
Jesse: "我之前记的某个配置在哪？"
Agent: 检索 PKB → 找到相关文档 → 回答
```

## 实施步骤

### Phase 1: MVP (2-3天)
- [ ] 搭建 ChromaDB
- [ ] 实现基础解析 + 分块
- [ ] 集成 OpenAI Embedding
- [ ] CLI: init, index, query

### Phase 2: 完善 (1周)
- [ ] 文件监控 (watch)
- [ ] 增量更新
- [ ] 统计/管理命令
- [ ] 错误处理

### Phase 3: 集成 (2-3天)
- [ ] OpenClaw Skill 封装
- [ ] 自动回答增强
- [ ] 性能优化

## 预期收益

| 场景 | 效果 |
|------|------|
| 查找历史配置 | 自然语言查询，秒级响应 |
| 跨文档关联 | 自动发现相关内容 |
| 新知识录入 | 自动索引，无需手动整理 |
| 问答支持 | 基于私有知识的准确回答 |

## ✅ MVP 已完成！

### 已实现功能

```bash
# 1. 初始化知识库
cd /workspace/projects/workspace/pkb
python3 pkb.py init

# 2. 索引文档目录
python3 pkb.py index ../memory/
# 输出: Indexed 23 files, 69 chunks

# 3. 语义查询
python3 pkb.py query "今天的任务是什么" --results 3

# 4. 查看统计
python3 pkb.py stats
# 输出: Total documents: 69
```

### 示例查询

| 查询 | 结果示例 |
|------|----------|
| "PKB RAG是什么" | 返回架构设计文档 |
| "今天的任务" | 返回 daily report |
| "技能学习" | 返回 skill-learning 相关文档 |

### 特性

- ✅ **无需 API Key** - 本地 embedding，免费使用
- ✅ **语义搜索** - 基于向量相似度，非关键词匹配
- ✅ **自动分块** - 大文档自动切分，保持上下文
- ✅ **持久化存储** - ChromaDB 本地存储
- ✅ **CLI 工具** - 简单易用的命令行接口

### 与 Coze/OpenAI 对比

| 方案 | 成本 | 隐私 | 质量 | 适用场景 |
|------|------|------|------|----------|
| **当前方案** | 免费 | 本地 | ⭐⭐⭐ 中等 | 个人知识库 |
| OpenAI | $0.02/1M | 上传云端 | ⭐⭐⭐⭐⭐ | 生产环境 |
| Coze | 免费额度 | 上传云端 | ⭐⭐⭐⭐ | 国内应用 |

### 下一步优化

1. **文件监控** - `pkb watch` 自动索引新文件
2. **RAG 回答** - 结合 LLM 生成完整答案
3. **OpenClaw Skill** - 封装为技能直接调用
4. **多格式支持** - PDF、Word 等文档解析

### 使用建议

当前 SimpleEmbedder 适合：
- 个人笔记、日志检索
- 中小规模文档库 (<10k chunks)
- 快速原型验证

如需更高精度，可替换为：
- `sentence-transformers/all-MiniLM-L6-v2` (本地)
- OpenAI `text-embedding-3-small` (API)

---

🦞 **PKB RAG MVP 已完成！** 69 个文档 chunks 已可语义检索。
