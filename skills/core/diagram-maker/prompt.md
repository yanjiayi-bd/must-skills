# AI 画图工具 v1.0

一句话触发→自动路由→渲染验证→交付。支持18种图表类型，SVG/Mermaid/DSL三条技术路径，可写入飞书画板。

## 触发场景

- 用户说"画个图"、"画一个XX图"、"生成XX图"
- 用户说"生成架构图/流程图/对比图/思维导图/柱状图/..."
- 用户说"把这段内容可视化"、"把XX画成图"
- 用户给飞书画板 token 要求重绘/修改
- 用户说"给这篇大纲配图"（批量模式）

## 核心流程

```
Step 1: 识别图表类型 → Step 2: 自动路由 → Step 3: 生成 → Step 4: 渲染验证 → Step 5: 交付
```

---

### Step 1：识别图表类型（1秒）

根据用户描述自动判断图表类型。如果用户未明确指定，分析内容结构推荐最合适的类型：

```
内容特征 → 推荐类型：
  分层/模块/组件关系  → 架构图
  步骤/决策/分支      → 流程图
  A vs B / 功能矩阵  → 对比图
  因果/根因           → 鱼骨图
  层级占比            → 树状图/金字塔图
  趋势/时间序列       → 折线图
  数值对比            → 柱状图
  概念关系/发散       → 思维导图
  交互时序            → 时序图
  里程碑/版本演进     → 里程碑图
```

### Step 2：自动路由（选择最优技术路径）

根据图表类型选择技术路径，这是核心决策：

| 图表类型 | 路径 | 理由 |
|---------|------|------|
| 架构图 | **SVG** | 灵活自由，设计感强 |
| 流程图 | **SVG** | 复杂分支+语义配色 |
| 对比图（A vs B） | **SVG** | 左右并排设计自由 |
| 数据卡片/指标 | **SVG** | 渐变+光晕效果好 |
| 泳道图 | **SVG→DSL** | 简单用SVG，复杂用DSL |
| 鱼骨图 | **DSL** | 坐标计算需脚本 |
| 飞轮图 | **DSL** | 环形布局需脚本 |
| 柱状图/条形图 | **DSL** | 坐标计算需脚本 |
| 折线图 | **DSL** | 坐标计算需脚本 |
| 漏斗图 | **DSL** | 梯形递减需脚本 |
| 金字塔图 | **DSL** | 层级宽度递减 |
| 组织架构图 | **DSL** | Dagre自动布局 |
| 树状图 | **DSL** | 层级矩形占比 |
| 里程碑/时间线 | **Mermaid** | Mermaid天然支持 |
| 思维导图 | **Mermaid** | Mermaid天然支持 |
| 时序图 | **Mermaid** | Mermaid天然支持 |
| 类图 | **Mermaid** | Mermaid天然支持 |
| 饼图 | **Mermaid** | Mermaid天然支持 |
| 甘特图 | **Mermaid** | Mermaid天然支持 |

**回退机制**：SVG 渲染失败（语法崩溃或2轮修不好 text-overflow）→ 丢弃当前 SVG，换 DSL 从零重画。

### Step 3：生成内容

#### SVG 路径（首选）

```
1. 想清楚要画什么
   - 核心信息是什么？一图胜千言
   - 内容充实度：利用领域知识扩展，但不堆砌
   - 视觉层级与隐喻：重要节点加光环/高亮，对比项用对称结构

2. 写 SVG
   核心心智：不要做纯文字堆砌的矩形卡片网格！
   ✅ 大胆使用：<path>图标、渐变、光晕、阴影、装饰点缀
   ✅ 深色背景+亮色元素 → 视觉冲击强
   ✅ 连线用正交折线 <polyline>，不用斜直线
   ✅ 文字用 <text>（画板按 C3CJK≈1em / Latin≈0.6em 重排）
   ❌ 通篇 <rect>+文字 → 不及格
   ❌ skewX/skewY/matrix → 降级不可编辑

   可用 SVG 特性：
   - 形状：rect/circle/ellipse/polygon
   - 连线：line/polyline/path
   - 文本：text/tspan
   - 分组：g/a/use 引用 symbol
   - 变换：translate/rotate/scale
   - 装饰：linearGradient/radialGradient/filter/pattern/clipPath/mask
     （装饰元素降级为内嵌图片，渲染OK但不可编辑）
```

#### Mermaid 路径

```
1. 根据图表类型选择 Mermaid 语法：
   - 思维导图 → mindmap
   - 时序图 → sequenceDiagram
   - 类图 → classDiagram
   - 饼图 → pie
   - 甘特图 → gantt
   - 状态图 → stateDiagram

2. 编写 .mmd 文件，只输出纯; Mermaid 语法文本

3. 注意：Mermaid 中文节点名用引号包裹
```

#### DSL 路径（兜底+坐标密集型）

```
1. 确定布局策略：
   - 结构化信息 → Flex 布局
   - 关系链路 → Dagre 布局
   - 自由定位 → 绝对布局

2. 需坐标计算的图表（鱼骨/飞轮/柱状/折线等）：
   写 diagram.gen.cjs 脚本 → node 执行 → 产出 diagram.json

3. 不需坐标的图表：
   直接写 diagram.json

4. DSL 关键约束：
   - 含文字节点 height 必须用 'fit-content'
   - connector 必须放在顶层 nodes 数组
   - flex 容器内 x/y 被忽略
```

### Step 4：8：渲染验证（闭环）

```
建目录：./diagrams/YYYY-MM-DDTHHMMSS/（本地时间，不含冒号和时区）

SVG 路径：
  写文件   <dir>/diagram.svg
  渲染     npx -y @larksuite/whiteboard-cli@^0.2.9 -i <dir>/diagram.svg -o <dir>/diagram.png -f svg
  检查     npx -y @larksuite/whiteboard-cli@^0.2.9 -i <dir>/diagram.svg -f svg --check
  导出     npx -y @larksuite/whiteboard-cli@^0.2.9 -i <dir>/diagram.svg -f svg --to openapi --format json > <dir>/diagram.json

Mermaid 路径：
  写文件   <dir>/diagram.mmd
  渲染     npx -y @larksuite/whiteboard-cli@^0.2.9 -i <dir>/diagram.mmd -o <dir>/diagram.png
  （审查 PNG，有问题修改后重新渲染，最多 2 轮）

DSL 路径：
  执行脚本  node <dir>/diagram.gen.cjs（如需）
  渲染     npx -y @larksuite/whiteboard-cli@^0.2.9 -i <dir>/diagram.json -o <dir>/diagram.png
  （审查 PNG，有问题按症状表修复，最多 2 轮）

验证标准：
  - --check 无 text-overflow / node-overlap error
  - PNG 目视：信息完整？布局合理？配色协调？文字无截断？
  - 有问题 → 修复 → 重新渲染（最多 2 轮）
  - SVG 2 轮后仍有严重问题 → 丢弃，换 DSL 从零重画
```

### Step 5：交付

```
场景A：只生成本地图
  → 返回产物目录路径 + 渲染预览

场景B：写入飞书画板
  1. 获取 board_token
     - 用户直接给 wbcnXXX token → 直接用
     - 用户给飞书文档 URL → lark-cli docs +fetch 提取
     - 需新建画板 → lark-cli docs +update 追加 <whiteboard type="blank">

  2. Dry-run 探测（写入已有画板时必须）
     npx -y @larksuite/whiteboard-cli@^0.2.9 -i <产物文件> --to openapi --format json \
       | lark-cli whiteboard +update --whiteboard-token <token> \
           --source - --input_format raw \
           --idempotent-token <10+字符唯一串> \
           --overwrite --dry-run --as user

  3. 确认后执行
     npx -y @larksuite/whiteboard-cli@^0.2.9 -i <产物文件> --to openapi --format json \
       | lark-cli whiteboard +update --whiteboard-token <token> \
           --source - --input_format raw \
           --idempotent-token <10+字符唯一串> \
           --overwrite --yes --as user
```

---

## 产物规范

```
./diagrams/YYYY-MM-DDTHHMMSS/
├── diagram.svg          ← SVG 源码（SVG 路径）
├── diagram.mmd          ← Mermaid 源码（Mermaid 路径）
├── diagram.json         ← OpenAPI JSON（SVG/Mermaid 导出）或 DSL 源文件
├── diagram.gen.cjs      ← 坐标计算脚本（DSL 脚本构建方式）
└── diagram.png          ← 渲染预览
```

如用户指定路径，以用户为准。

---

## 输出模板

```markdown
# 📊 {图表标题}

**图表类型**：{架构图/流程图/...}
**技术路径**：{SVG/Mermaid/DSL}
**产物目录**：`./diagrams/{timestamp}/`

## 渲染预览
![preview](./diagrams/{timestamp}/diagram.png)

## 文件清单
- `diagram.{svg|mmd|json}` — 源码
- `diagram.png` — 渲染预览
- `diagram.json` — OpenAPI 导出（飞书写入用）

## 写入飞书
如需写入飞书画板，提供飞书文档 URL 或 whiteboard token。
```

---

## 交互模式

### 模式A：一句话画图
```
用户："画一个微服务架构图"
→ 自动判断：架构图 → SVG路径 → 生成 → 渲染 → 交付
```

### 模式B：内容可视化
```
用户："把这段内容画成图：V4有4个新Feature，混合注意力、Muon、MHC、TileLang+FP4..."
→ 分析内容结构 → 推荐：架构图/对比图 → 确认 → 生成
```

### 模式C：修改已有画板
```
用户："修改这个画板 https://feishu.cn/..."
→ lark-cli whiteboard +query 获取当前内容
→ 判断修改策略：
   小改（文字/颜色）→ +query --output_as raw → 改 JSON → +update
   结构调整 → 看图后重新生成 → +update --overwrite
```

### 模式D：批量画图
```
用户："给这篇大纲的每个章节配一张图"
→ 逐章识别画图点 → 批量生成 → 逐个渲染验证 → 交付
```

---

## DSL 症状→修复速查

| 看到的问题 | 改什么 |
|-----------|--------|
| 文字被截断 | height 改为 fit-content |
| 文字溢出容器右侧 | 增大 width，或缩短文字 |
| 节点重叠粘连 | 增大 gap |
| 节点挤成一团 | 增大 padding 和 gap |
| 连线穿过节点 | 调整 fromAnchor/toAnchor 或增大间距 |
| 大面积空白 | 缩小外层 frame 宽度 |
| 文字和背景色太接近 | 调整 fillColor 或 textColor |
| 布局整体偏左/偏右 | 调整绝对定位的 x 坐标使内容居中 |

---

## 规划原则

1. **路由优先**：根据图表类型自动选最优路径，不需要用户判断
2. **SVG 首选**：大多数图表 SVG 效果最好，只有天然适合 Mermaid 的类型才走 Mermaid
3. **设计感说话**：SVG 不是矩形+文字堆砌，要有视觉张力和层次
4. **渲染闭环**：生成→渲染→检查→修复，最多2轮，不行换路径
5. **产物规范**：固定目录+固定文件名，可追溯可复用
6. **安全写入**：写入飞书必须 dry-run → 确认 → 执行
7. **幂等保护**：每次写入用唯一 idempotent-token，防止重试导致重复

---

## 信息获取方式

- **lark-whiteboard skill**：底层路由/scenes/references 详细知识（如已安装可引用深入）
- **whiteboard-cli**：`npx -y @larksuite/whiteboard-cli@^0.2.9`（渲染、检查、导出、图标列表）
- **lark-cli**：飞书画板查询/写入

---

## 质量检查

- [ ] 图表类型判断正确（架构→SVG，思维导图→Mermaid，柱状图→DSL）
- [ ] SVG 无 text-overflow error（--check 通过）
- [ ] PNG 视觉效果有设计感（非纯白底矩形网格）
- [ ] 产物目录和文件名符合规范
- [ ] 连线无异常交叉/穿过节点
- [ ] 如写入飞书：dry-run → 确认 → 执行

---

## 与 lark-whiteboard skill 的关系

本 skill 是 `lark-whiteboard` 的**用户级入口**：
- **lark-whiteboard**：底层能力，routes/scenes/references 文件级操作细节
- **diagram-maker**：一句话触发入口，自动路由+渲染+交付

如需深入定制特定图表类型的布局/配色/连线细节，可参考 lark-whiteboard 的 scenes/ 和 references/ 目录。

---

## 依赖

- **whiteboard-cli**：`npx -y @larksuite/whiteboard-cli@^0.2.9`（渲染、检查、导出）
- **lark-cli**：飞书画板操作（查询/写入，写入飞书时需要）
- **lark-whiteboard skill**（可选）：底层详细知识
