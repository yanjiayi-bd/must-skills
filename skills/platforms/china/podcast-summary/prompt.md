---
name: podcast-summary
version: 2.0.0
description: "播客内容智能总结：获取原文稿→生成图文融合大纲（文字+飞书画板）→写入飞书文档。当用户需要总结播客、生成播客大纲、播客内容整理时使用。"
metadata:
  requires:
    bins: ["lark-cli"]
  skills:
    - lark-whiteboard
---

# 播客内容智能总结 v2

将小宇宙播客内容转换为**图文融合**的详细大纲，文字与画板交织嵌入飞书文档。

## ⛔ 核心红线：禁止无原文稿生成总结

**必须先获取完整的原文稿（Article模式的外部文稿 或 Audio模式的Whisper转录文本），然后基于原文稿生成大纲。**

严禁以下行为：
- ❌ 仅基于 shownotes / 时间线标题 + 通用知识推演生成大纲
- ❌ 把时间线标题展开为"看起来合理但未经验证"的内容
- ❌ 跳过步骤1（获取原文稿）直接进入步骤2（生成大纲）

如果步骤1的三级优先级均失败（Article失败、Audio失败、Shownotes也不可用），必须**明确告知用户无法获取原文稿，无法生成可靠总结**，而非用通用知识凑内容。

Shownotes模式仅用于提取节目元信息（标题、嘉宾、时长），**不能作为大纲内容来源**。

## 触发场景

- 用户提到"根据播客链接生成文章"
- 用户要求"总结播客内容"
- 用户要求"生成播客大纲"
- 用户要求"整理播客笔记"

---

## 整体流程总览

```
步骤1: 获取原文稿（三级优先级）
  ↓
步骤2: 生成文字大纲 + 识别画图点
  ↓
步骤3: 为每个画图点创建飞书画板（SVG路径）
  ↓
步骤4: 组装图文融合文档，写入飞书
  ↓
步骤5: 保存本地缓存
```

---

## 步骤1：获取播客内容（三级优先级）

### 优先级说明

| 优先级 | 模式 | 说明 | 耗时 |
|--------|------|------|------|
| 1 | Article | 搜索微信公众号等平台的现成文稿 | 秒级 |
| 2 | Audio | 使用Whisper模型转录播客音频 | 10-30分钟 |
| 3 | Shownotes | 使用小宇宙页面的节目简介 | 秒级 |

**自动模式**：按顺序尝试，失败则回退到下一级。

### 情况A：已有缓存文件

```bash
# 查看缓存目录
ls web/cache/*.json

# 读取缓存文件
Read web/cache/{cache_key}.json
```

缓存文件格式：
```json
{
  "url": "https://www.xiaoyuzhoufm.com/episode/xxx",
  "created_at": "2026-04-23T...",
  "data": {
    "source": "audio_whisper | external | shownotes",
    "title": "播客标题",
    "content": "文本内容...",
    "method": "whisper | external"
  }
}
```

### 情况B：用户提供小宇宙链接

**方式1：通过Web API（推荐）**

```bash
# 1. 启动Web服务
cd web && python app.py

# 2. 调用转录API（自动执行三级优先级）
POST http://127.0.0.1:5000/api/transcribe
{
  "url": "https://www.xiaoyuzhoufm.com/episode/xxx"
}

# 3. 轮询任务状态
GET http://127.0.0.1:5000/api/task/{task_id}
```

**方式2：通过CLI工具**

```bash
# 智能模式（默认）：先搜索外部文稿，找不到再转录
python transcribe_podcast.py "https://www.xiaoyuzhoufm.com/episode/xxx"

# 跳过外部搜索，直接转录音频
python transcribe_podcast.py "https://www.xiaoyuzhoufm.com/episode/xxx" --skip-search

# 使用更大的Whisper模型
python transcribe_podcast.py "https://www.xiaoyuzhoufm.com/episode/xxx" --model large
```

### ⚠️ Whisper 转录注意事项

本地 Whisper 必须用包含 `torch` 的虚拟环境运行：

```bash
# 正确：使用 venv_whisper（包含 torch + whisper）
./venv_whisper/bin/python3 transcribe_podcast.py <URL> --skip-search --model base

# 错误：默认 venv 缺少 torch
./venv/bin/python3 transcribe_podcast.py <URL>  # ❌ 会报 "未安装Whisper"
```

115 分钟音频 + CPU + tiny 模型约需 40-50 分钟。建议后台运行并定时检查：
```bash
nohup ./venv_whisper/bin/python3 transcribe_podcast.py <URL> --skip-search --model tiny > /tmp/transcribe.log 2>&1 &
# 监控：grep -E "(转录完成|字符|Error)" /tmp/transcribe.log
```

### Article模式详情（第一优先级）

自动搜索以下平台：
- 微信公众号
- 今日头条
- 搜狐等

搜索策略：
1. 用播客完整标题搜索
2. 标题 + 嘉宾名字
3. 关键话题组合

### Audio模式详情（第二优先级）

当Article模式失败时自动触发：

```bash
# 1. 下载音频文件
# 2. 使用Whisper转录（默认base模型）
# 3. 保存转录结果
```

参数说明：
- `--model tiny/base/small/medium/large`：模型大小，越大越准确但越慢
- `--use-api`：使用OpenAI API而非本地Whisper

### Shownotes模式详情（第三优先级）

保底方案，使用小宇宙页面上的节目简介。

---

## 步骤2：生成文字大纲 + 挑战性问题导读 + 识别画图点

### 2.1 挑战性问题导读（必做，文档开头）

阅读原文稿时，**必须识别节目中讨论的核心挑战性问题**，生成导读表格放在文档最开头。

**什么是"挑战性问题"？**
- 嘉宾/主播明确提出的有难度、有争议、未完全解决的问题
- 节目中花较多篇幅讨论的技术难点、工程瓶颈、方向性争论
- 听众最可能好奇、最想先了解的问题

**识别规则**：
1. 从原文稿中提取，不要凭通用知识编造
2. 每个问题必须包含：问题本身、讨论者、节目中给出的解法/观点
3. 通常筛选 5-8 个最具代表性的问题
4. 如果节目没有明确列出"top N"，从讨论深度和时长推断最核心的挑战
5. 导读表格放在文档标题之后、正文之前，帮助读者快速抓重点

**导读表格模板**：

```markdown
## 🔥 导读：核心挑战性问题

| # | 挑战性问题 | 讨论者 | 解法/观点 |
|---|-----------|--------|----------|
| 1 | {问题描述} | {嘉宾名} | {一句话解法} |
| 2 | ... | ... | ... |
```

### 2.2 文字大纲生成原则

核心原则：**结论 + 原因说明**

每个要点必须包含：
1. **结论**：核心观点（加粗）
2. **原因说明**：为什么得出这个结论
3. **具体案例/数据**：支撑论据

### 2.3 画图点识别（关键新增）

阅读原文稿时，**同步识别适合可视化的内容**。以下内容类型必须画图：

| 内容类型 | 图表类型 | 路径 | 示例 |
|---------|---------|------|------|
| 架构/层次结构 | 架构图 | SVG | "K3的93层由KDA和MLA交替组成" |
| 流程/步骤 | 流程图 | SVG | "Article→Audio→Shownotes 三级优先级" |
| 对比（A vs B） | 对比图 | SVG | "线性注意力 vs 全局注意力" |
| 比例/构成 | 饼图/条形图 | Mermaid | "896选16，仅1.8%激活" |
| 时间线/演变 | 时间线图 | SVG | "Transformer部件替换史" |
| 概念关系 | 思维导图 | Mermaid | "K3涉及的核心技术概念" |
| 数据/指标 | 数据卡片 | SVG | "54MB vs 27GB vs 6.3×加速" |

**画图点识别规则**：
1. 凡是能用一张图说清楚的，就不要只用文字
2. 每个主要章节（一、二、三...）至少配 1 张图
3. 对比类内容必须用左右并排图
4. 架构类内容必须用层级图
5. 数据密集的段落用表格+图搭配

### 2.4 画图点规划模板

生成大纲的同时，输出画图计划：

```
📋 画图计划：
  图1 [SVG]  K3整体架构：3层KDA+1层MLA+MoE → 插入章节"二、架构创新"
  图2 [SVG]  线性注意力 vs 全局注意力对比 → 插入章节"二、架构创新/5"
  图3 [SVG]  忒修斯之船部件替换表 → 插入章节"二、架构创新/1"
  图4 [Mermaid] K3核心技术思维导图 → 插入"总结"章节
```

---

## 步骤3：创建飞书画板

> 📖 详细操作参考 `lark-whiteboard` 技能，此处仅列出与本 skill 集成的核心流程。

### 3.1 SVG 画图流程（首选）

```
对每个画图点：
  1. 设计 SVG（遵循 lark-whiteboard/routes/svg.md 的设计原则）
  2. 保存到 ./diagrams/YYYY-MM-DDTHHMMSS/diagram{N}.svg
  3. 渲染验证：npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram{N}.svg -o diagram{N}.png -f svg
  4. 质量检查：npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram{N}.svg -f svg --check
  5. 如有 text-overflow error → 修改 SVG → 重新渲染检查（最多2轮）
  6. 导出 OpenAPI JSON：npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram{N}.svg -f svg --to openapi --format json > diagram{N}.json
```

### 3.2 Mermaid 画图流程（思维导图/饼图）

```
对每个 Mermaid 画图点：
  1. 编写 .mmd 文件（遵循 lark-whiteboard/scenes/mermaid.md）
  2. 保存到 ./diagrams/YYYY-MM-DDTHHMMSS/diagram{N}.mmd
  3. 渲染验证：npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram{N}.mmd -o diagram{N}.png
  4. 审查 PNG，有问题修改后重新渲染（最多2轮）
```

### 3.3 SVG 设计原则

- **不要做纯文字堆砌的矩形卡片网格**——要有设计感、视觉张力
- 大胆使用颜色渐变、光晕、阴影、图标路径
- 文字用 `<text>`（不是 `<path>`），容器宽度留够
- 连线使用正交折线（`<polyline>`），不用斜直线
- 深色背景 + 亮色元素的配色风格视觉冲击更强
- 中文文字约 1em 宽度，Latin 约 0.6em——容器要留余量避免 text-overflow

---

## 步骤4：组装图文融合文档，写入飞书

### 4.1 文档结构模板

```markdown
# 播客内容大纲：{标题}

**来源**：小宇宙播客 | 转录时间：{日期}

---

## 🔥 导读：核心挑战性问题

| # | 挑战性问题 | 讨论者 | 解法 |
|---|-----------|--------|------|
| 1 | ... | ... | ... |

---

## 一、{主要话题}

{文字内容：结论+原因+案例}

### 📊 {画板标题}

<whiteboard type="blank"></whiteboard>

{继续文字内容，引用画板中的关键信息}

### 1. {子话题}
...

## 二、{下一话题}

{文字内容}

### 📊 {画板标题}

<whiteboard type="blank"></whiteboard>

{继续文字内容}

...

## 总结

### 📊 核心技术思维导图

<whiteboard type="blank"></whiteboard>

<b>核心结论</b>：{一句话总结}
<b>关键洞察</b>：{最重要的3个要点}
```

**关键规则**：
- 画板紧跟在对应的文字章节之后，而非集中在文末
- 画板前用 `### 📊 {标题}` 标注，画板后用简短文字解读图中要点
- 导读表格放在文档最开头，帮助读者快速抓重点

### 4.2 创建文档 + 获取画板 token

```bash
# 创建文档（包含 <whiteboard type="blank"></whiteboard> 占位符）
lark-cli docs +create --title "播客大纲：{标题}" --markdown - <<'MD'
{包含 whiteboard 占位符的完整 Markdown}
MD

# 响应中会返回 board_tokens 数组，按出现顺序一一对应
```

### 4.3 写入画板

```bash
TIMESTAMP=$(date +%s)

# SVG 路径
npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram{N}.svg -f svg --to openapi --format json \
  | lark-cli whiteboard +update \
    --whiteboard-token {board_token} \
    --source - --input_format raw \
    --idempotent-token "${TIMESTAMP}-board{N}" \
    --overwrite --yes --as user

# Mermaid 路径
npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram{N}.mmd --to openapi --format json \
  | lark-cli whiteboard +update \
    --whiteboard-token {board_token} \
    --source - --input_format raw \
    --idempotent-token "${TIMESTAMP}-board{N}" \
    --yes --as user
```

### 4.4 更新已有文档

```bash
lark-cli docs +update --doc "{doc_id}" --mode overwrite --markdown - <<'MD'
{更新后的完整 Markdown}
MD
```

### 4.5 Lark-flavored Markdown 语法

| 元素 | 语法 |
|------|------|
| 高亮块 | `<callout emoji="💡" background-color="light-blue">内容</callout>` |
| 表格 | 标准Markdown表格 |
| 加粗 | `<b>文字</b>` 或 `**文字**` |
| 分栏 | `<grid cols="2"><column>左</column><column>右</column></grid>` |
| 画板 | `<whiteboard type="blank"></whiteboard>` |

---

## 步骤5：保存本地缓存

```bash
# 大纲文件命名：{cache_key}_outline.md
Write web/cache/{cache_key}_outline.md

# 转录原文稿保存（如果通过Audio模式获取）
cp /tmp/transcription.txt web/cache/{cache_key}_transcript.md
```

---

## 转录文本纠正

**重要**：Whisper转录可能存在品牌名识别错误，在生成大纲时需要根据上下文智能纠正。

常见纠正示例：
- "Dipsyck" / "为四" → "DeepSeek"
- "Open AI" → "OpenAI"
- "Claude" 音译错误 → "Claude"
- "Kimi" / "可以三" → "Kimi"
- "Llama" 音译错误 → "Llama"
- "ChatGPT" 音译错误 → "ChatGPT"
- "GPT-4" 音译错误 → "GPT-4"
- "MTP" 音译错误 → "MTP"（Multi-Token Prediction）
- "MoE" / "moe" → "MoE"（Mixture of Experts）
- "KDA" / "可以低A" → "KDA"（Kimi Delta Attention）
- "MLA" / "MIA" → "MLA"（Multi-head Latent Attention）
- "Muon" / "没有用" → "Muon"（优化器名称）
- "SGLang" / "SG浪" → "SGLang"
- "Transformer" / "穿泡漫" / "穿Sformer" → "Transformer"

纠正原则：
1. 根据上下文判断是否为品牌名/专有名词
2. 利用AI领域知识识别专有名词
3. 人名、公司名同样需要纠正（如"赵晨阳"/"曾致远"/"杨松林"等）
4. Whisper 对中文人名和术语的识别尤其差，需要格外注意

---

## 完整示例

### 用户输入

> 总结播客 https://www.xiaoyuzhoufm.com/episode/xxx

### 执行流程

```
1. 检查缓存
   └─ web/cache/{cache_key}.json 存在？
       ├─ 是 → 直接读取内容
       └─ 否 → 进入转录流程

2. 转录（三级优先级）
   ├─ Article模式：搜索外部文稿
   │   ├─ 成功 → 返回文稿内容
   │   └─ 失败 → 进入下一级
   ├─ Audio模式：Whisper转录
   │   ├─ 成功 → 返回转录内容
   │   └─ 失败 → 进入下一级
   └─ Shownotes模式：仅提取元信息

3. 生成大纲 + 画图计划
   ├─ 分析原文稿，提取关键话题
   ├─ 每个结论补充原因说明
   ├─ 识别画图点（架构→SVG，对比→SVG，思维导图→Mermaid）
   └─ 输出：文字大纲 + 画图计划列表

4. 创建画板
   ├─ 逐个设计 SVG / Mermaid
   ├─ 渲染 → 检查 → 修复 → 导出 JSON
   └─ 产物保存到 ./diagrams/

5. 组装图文文档
   ├─ 将 <whiteboard> 占位符插入大纲对应位置
   ├─ lark-cli docs +create → 获取 board_tokens
   └─ 逐个写入画板 → lark-cli whiteboard +update

6. 保存缓存
   └─ Write web/cache/{cache_key}_outline.md

7. 返回结果
   └─ 飞书文档链接
```

---

## 质量检查清单

### 内容质量
- [ ] 优先尝试Article模式获取文稿
- [ ] 基于原文稿生成（非shownotes推演）
- [ ] 每个结论都有原因说明
- [ ] 包含了具体案例或数据
- [ ] 纠正了转录文本中的品牌名/术语错误
- [ ] 导读表格（挑战性问题）放在文档开头
- [ ] 导读问题来自原文稿（非通用知识编造）
- [ ] 导读包含问题+讨论者+解法三列

### 图文融合
- [ ] 每个主要章节至少配1张画板
- [ ] 架构类内容有层级图
- [ ] 对比类内容有左右并排图
- [ ] 画板紧跟对应文字章节（非集中在文末）
- [ ] 画板前有 `### 📊` 标题，画板后有简短解读
- [ ] SVG 无 text-overflow error
- [ ] 画板视觉效果有设计感（非纯白底矩形网格）

### 格式规范
- [ ] 使用了表格进行对比分析
- [ ] 关键信息使用了Callout高亮
- [ ] 结构清晰，层级不超过4层

---

## 快速命令参考

```bash
# === 转录相关 ===
# 查看所有缓存
ls -la web/cache/

# CLI转录（智能模式）— 必须用 venv_whisper
./venv_whisper/bin/python3 transcribe_podcast.py <URL> --skip-search --model tiny

# === 飞书文档 ===
# 创建文档（含画板占位符）
lark-cli docs +create --title "标题" --markdown - <<'MD'
内容 <whiteboard type="blank"></whiteboard> 更多内容
MD

# 更新飞书文档
lark-cli docs +update --doc "doc_id" --mode overwrite --markdown "内容"

# === 飞书画板 ===
# SVG 渲染+检查+导出
npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram.svg -o diagram.png -f svg
npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram.svg -f svg --check
npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram.svg -f svg --to openapi --format json > diagram.json

# 写入画板
npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram.json \
  | lark-cli whiteboard +update --whiteboard-token <token> \
    --source - --input_format raw \
    --idempotent-token "$(date +%s)-board1" \
    --overwrite --yes --as user

# Mermaid 渲染+写入
npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram.mmd -o diagram.png
npx -y @larksuite/whiteboard-cli@^0.2.9 -i diagram.mmd --to openapi --format json \
  | lark-cli whiteboard +update --whiteboard-token <token> \
    --source - --input_format raw --idempotent-token "$(date +%s)-board1" --yes --as user
```

---

## 依赖

- **lark-cli**：飞书文档 + 画板操作
- **lark-whiteboard skill**：画板创作工作流（SVG/Mermaid设计→渲染→写入）
- **Web服务**：web/app.py（三级优先级获取内容）
- **CLI工具**：transcribe_podcast.py（转录，需 venv_whisper 环境）
- **whiteboard-cli**：`@larksuite/whiteboard-cli`（SVG/Mermaid 渲染和格式转换）
- **缓存结构**：web/cache/*.json
