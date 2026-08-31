---
name: video-maker
version: 1.2.0
description: "制作视频：从脚本撰写到视频合成的一站式流程。支持中文旁白、Pexels免费素材库、信息图生成、FFmpeg合成。适用技术讲解、产品介绍、儿童学习等各类视频。当用户需要制作视频时使用。"
metadata:
  requires:
    bins: ["ffmpeg", "python3", "curl"]
    python_packages: ["matplotlib", "edge-tts"]
    env_vars: ["PEXELS_API_KEY"]
---

# Video Maker — 技术深度讲解视频制作

从主题到成品的完整视频制作流程，专为技术深度内容设计。

## 触发场景

- 用户说"制作一个关于 XX 的视频"
- 用户说"做一个讲解视频"
- 用户说"把 XX 做成视频介绍"
- 用户说"生成视频"

---

## 整体流程

```
1. 确认需求 → 2. 撰写脚本 → 3. 场景分镜 → 4. 生成资产 → 5. 合成视频 → 6. 交付
```

---

## 步骤1：确认需求

必须和用户确认以下信息，缺省项使用默认值：

| 项目 | 说明 | 默认值 |
|------|------|--------|
| 主题 | 视频讲解的主题 | 必填 |
| 时长 | 目标时长（秒） | 60 |
| 深度 | 入门/中阶/高阶 | 中阶 |
| 语言 | 旁白语言 | 中文 |
| 语音 | 旁白音色 | zh-CN-YunxiNeural（男） |
| 分辨率 | 输出分辨率 | 1920x1080 |
| 风格 | 视觉风格 | dark_tech（暗色科技风） |

**必问**：主题、目标时长。其余可使用默认值。

---

## 步骤2：撰写脚本

### 脚本结构

按 60 秒视频标准，分为 5 段：

| 段落 | 时长占比 | 作用 | 叙事节奏 |
|------|---------|------|---------|
| Hook | ~10% | 抓住注意力 | 反常识/数据冲击 |
| 核心内容1 | ~25% | 第一层深度 | 层层递进 |
| 核心内容2 | ~25% | 第二层深度 | 技术深入 |
| 核心内容3 | ~25% | 第三层深度 | 难点/洞察 |
| Landing | ~15% | 收束总结 | 上扬/号召 |

### 脚本写作要求

1. **中高阶深度**：不用解释基础概念，直接讲机制和原理
2. **具体不抽象**：用数字、比例、时间约束等具体指标，不用"很多""很快"
3. **节奏感**：短句+长句交替，关键数字重读，段末有停顿
4. **中文旁白**：自然口语，不是书面语。避免"首先其次最后"
5. **speaker_direction**：每段标注语音方向（语速、重音、情绪）

### 脚本输出格式

保存为 `{project_dir}/artifacts/script.json`：

```json
{
  "title": "视频标题",
  "target_duration": 60,
  "language": "zh-CN",
  "tone": "professional_deep",
  "sections": [
    {
      "id": "hook",
      "duration": 6,
      "narration": "旁白文本",
      "speaker_direction": "语音方向说明",
      "visual": "视觉描述",
      "enhancement_cue": "特效提示"
    }
  ]
}
```

---

## 步骤3：场景分镜

根据脚本规划每个场景的视觉呈现。

### 可用视觉类型

| 类型 | 说明 | 适合场景 |
|------|------|---------|
| hero_title | 大标题+副标题+背景图 | 开场/收束 |
| stat_card | 数据卡片（数值+标签+子标签） | 数据展示 |
| text_card | 文字列表卡片 | 要点罗列 |
| comparison | 左右对比 | 对立概念/前后对比 |
| diagram | matplotlib 生成的信息图 | 流程/架构/关系 |
| timeline | 时间线 | 演进/发展 |

### 场景分镜输出格式

保存为 `{project_dir}/artifacts/scene_plan.json`：

```json
{
  "project": "project-name",
  "total_duration": 60,
  "render_runtime": "ffmpeg",
  "resolution": "1920x1080",
  "scenes": [
    {
      "id": "scene_01_hook",
      "type": "hero_title",
      "duration": 6,
      "title": "标题",
      "visual": "视觉描述",
      "required_assets": ["bg_01.png", "narration_01.wav"]
    }
  ]
}
```

---

## 步骤4：生成资产

### 4.1 生成旁白音频（edge-tts）

使用微软 Edge TTS，免费、支持中文、质量好。

```python
import asyncio, edge_tts

async def generate_narration(text, output_path, voice="zh-CN-YunxiNeural", rate="+5%"):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(output_path)

asyncio.run(generate_narration("旁白文本", "output.mp3"))
```

**中文语音选择：**

| 语音ID | 性别 | 风格 |
|--------|------|------|
| zh-CN-YunxiNeural | 男 | 沉稳专业，推荐默认 |
| zh-CN-YunjianNeural | 男 | 新闻播报感 |
| zh-CN-XiaoxiaoNeural | 女 | 活泼亲切 |
| zh-CN-XiaoyiNeural | 女 | 温柔知性 |

**英文语音选择：**

| 语音ID | 风格 |
|--------|------|
| en-US-GuyNeural | 男，沉稳 |
| en-US-AriaNeural | 女，专业 |

### 4.2 从 Pexels 搜索下载真实照片（推荐）

Pexels 是最稳定的免费素材源，300万+高质量图片，API 可靠。

**API Key 配置**：在 OpenMontage `.env` 中设置 `PEXELS_API_KEY`（免费注册 https://www.pexels.com/api/）

**搜索并下载照片**（用 curl，Python 直接下载会被 CDN 拦截 403）：

```bash
# 搜索照片（返回 JSON，含图片 URL）
curl -s -H "Authorization: $PEXELS_API_KEY" \
  "https://api.pexels.com/v1/search?query=red+apple&per_page=1&orientation=landscape"

# 提取 landscape 尺寸图片 URL
curl -s -H "Authorization: $PEXELS_API_KEY" \
  "https://api.pexels.com/v1/search?query=red+apple&per_page=1&orientation=landscape" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['photos'][0]['src']['landscape'])"

# 下载图片（必须用 curl -L，不能直接用 Python urllib）
curl -s -L -o "output.jpg" "图片URL"
```

**搜索参数**：
- `query`：搜索关键词，用 `+` 连接多个词（如 `red+apple`、`baby+shoe`）
- `per_page`：返回数量（1-80）
- `orientation`：`landscape`（横版）/ `portrait`（竖版）
- `size`：`large` / `medium` / `small`
- `color`：按颜色筛选（`red`/`blue`/`yellow`/`green`/`orange`/`purple`/`white`/`black`）

**按颜色搜索**（对宝宝学颜色视频特别有用）：
```bash
# 搜索红色物品
curl -s -H "Authorization: $PEXELS_API_KEY" \
  "https://api.pexels.com/v1/search?query=fruit&color=red&per_page=3&orientation=landscape"

# 搜索蓝色物品
curl -s -H "Authorization: $PEXELS_API_KEY" \
  "https://api.pexels.com/v1/search?query=cup+mug&color=blue&per_page=3&orientation=landscape"
```

**搜索视频素材**：
```bash
curl -s -H "Authorization: $PEXELS_API_KEY" \
  "https://api.pexels.com/videos/search?query=baby+playing&per_page=3&orientation=landscape"
```

**注意事项**：
- Python `urllib` 下载图片会被 Pexels CDN 拦截返回 403，必须用 `curl -L`
- 每月 20000 次请求免费额度，足够日常使用
- 图片需署名（标注 Pexels 和摄影师）

### 4.2b 从 Pixabay 搜索下载图片/插画/矢量图

Pixabay 既有真实照片，也有插画和矢量图，特别适合儿童内容。

**API Key 配置**：在 OpenMontage `.env` 中设置 `PIXABAY_API_KEY`（免费注册 https://pixabay.com/api/docs/）

**搜索并下载图片**：

```bash
# 搜索照片/插画（返回 JSON，含图片 URL）
curl -s "https://pixabay.com/api/?key=$PIXABAY_API_KEY&q=red+apple&per_page=3&orientation=horizontal"

# 只搜索插画（适合儿童内容）
curl -s "https://pixabay.com/api/?key=$PIXABAY_API_KEY&q=red+apple&per_page=3&image_type=illustration"

# 提取图片下载 URL
curl -s "https://pixabay.com/api/?key=$PIXABAY_API_KEY&q=red+apple&per_page=1&orientation=horizontal" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['hits'][0]['largeImageURL'])"

# 下载图片
curl -s -L -o "output.jpg" "图片URL"
```

**搜索参数**：
- `q`：搜索关键词，用 `+` 连接多个词
- `per_page`：返回数量（1-200，默认 20）
- `orientation`：`horizontal`（横版）/ `vertical`（竖版）
- `image_type`：`photo` / `illustration` / `vector`（可逗号组合如 `photo,illustration`）
- `category`：`animals`/`food`/`nature`/`people`/`education` 等
- `colors`：按颜色筛选（`red`/`blue`/`yellow`/`green`/`orange`/`purple`/`white`/`black`）
- `min_width` / `min_height`：最小尺寸过滤
- `safesearch`：`true`（默认开启，适合儿童内容）

**搜索视频素材**：
```bash
curl -s "https://pixabay.com/api/videos/?key=$PIXABAY_API_KEY&q=baby+playing&per_page=3&orientation=horizontal"
```

**注意事项**：
- 每小时 5000 次请求免费额度
- Pixabay 的插画和矢量图非常适合儿童学习视频
- 图片无需署名（Pixabay License 允许免费商用）

### 4.2c AI 生图（Together.ai / FLUX）

当素材库找不到合适的图片时，可用 AI 生成。推荐 Together.ai 的 FLUX.1-schnell 模型（$5 免费额度，生成速度快）。

**API Key 配置**：在 OpenMontage `.env` 中设置 `TOGETHER_API_KEY`（注册 https://api.together.xyz/ 领取 $5 免费额度）

**生成图片**：

```bash
# 用 curl 调用 Together.ai FLUX.1-schnell
curl -s -X POST "https://api.together.xyz/v1/images/generations" \
  -H "Authorization: Bearer $TOGETHER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "black-forest-labs/FLUX.1-schnell",
    "prompt": "A cute cartoon red apple on white background, children illustration style, simple and colorful",
    "width": 1024,
    "height": 768,
    "n": 1
  }' | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['data'][0]['url'])"

# 下载生成的图片
curl -s -L -o "ai_generated.jpg" "返回的URL"
```

**也可用 Python**：

```python
import requests, json

resp = requests.post(
    "https://api.together.xyz/v1/images/generations",
    headers={"Authorization": f"Bearer {TOGETHER_API_KEY}"},
    json={
        "model": "black-forest-labs/FLUX.1-schnell",
        "prompt": "描述文字，建议包含风格关键词",
        "width": 1024,
        "height": 768,
        "n": 1
    }
)
image_url = resp.json()["data"][0]["url"]
```

**Prompt 技巧**：
- 儿童内容：加 `children illustration style, simple and colorful, cute`
- 真实感：加 `photorealistic, high quality, 4K`
- 简洁背景：加 `on white background` 或 `on solid color background`（方便 FFmpeg 合成）
- 风格统一：每个场景用相同风格前缀

**其他 AI 生图选项**：
- `fal.ai` FLUX（需 FAL_KEY，已配置在 .env）
- OpenAI DALL-E（需 OPENAI_API_KEY）
- xAI Grok（需 XAI_API_KEY）

### 4.2d AI 生图（HuggingFace Inference API / FLUX）— 免费

HuggingFace Inference API 提供免费的 FLUX.1-schnell 图片生成，无需额外注册（用 HF_TOKEN 即可）。

**API Key 配置**：在 OpenMontage `.env` 中设置 `HF_TOKEN`（注册 https://huggingface.co/settings/tokens 获取）

**生成图片**（注意必须用 `router.huggingface.co` 域名，`api-inference.huggingface.co` 可能无法解析）：

```bash
# 用 curl 调用 HuggingFace FLUX.1-schnell（免费）
curl -s -X POST "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell" \
  -H "Authorization: Bearer $HF_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"inputs":"A cute cartoon red apple on white background, children illustration style"}' \
  -o "output.jpg"

# 验证图片
file output.jpg
```

**也可用 Python**：

```python
import requests

resp = requests.post(
    "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell",
    headers={"Authorization": f"Bearer {HF_TOKEN}"},
    json={"inputs": "描述文字，建议包含风格关键词"}
)
with open("output.jpg", "wb") as f:
    f.write(resp.content)
```

**Prompt 技巧**：同 Together.ai 的技巧（风格前缀、简洁背景等）

**优势**：完全免费、无需额外注册、已配置 HF_TOKEN 即可使用
**限制**：高峰期可能排队等待、单次生成 1024x1024

### 4.3 生成信息图（matplotlib）

暗色科技风主题配置：

```python
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['font.family'] = ['PingFang SC', 'STHeiti', 'sans-serif']
matplotlib.rcParams['axes.unicode_minus'] = False

# 暗色主题色板
BG = '#0a0e1a'      # 深色背景
BLUE = '#4fc3f7'    # 主色
PURPLE = '#b388ff'  # 辅色
CYAN = '#00e5ff'    # 强调
ORANGE = '#ff9800'  # 警示/关键数据
GREEN = '#69f0ae'   # 正向
WHITE = '#e0e0e0'   # 文字
GRAY = '#607d8b'    # 次要文字
```

**常用图表模式：**

- **漏斗图**：三层架构/逐步筛选 → 用梯形 Polygon
- **时间线**：算法演进/历史发展 → 用 plot + markers
- **对比图**：左右分栏 → 用 FancyBboxPatch
- **飞轮图**：循环机制 → 用圆 + 箭头
- **架构图**：层次关系 → 用嵌套 box + 连线

**输出规格**：`figsize=(19.2, 10.8)`, `dpi=100` → 1920x1080

保存到 `{project_dir}/assets/images/`

### 4.3 获取音频时长

每段音频生成后，用 ffprobe 获取精确时长：

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 narration_01.mp3
```

---

## 步骤5：合成视频

### 5.1 逐场景合成

每个场景单独合成为 MP4，确保音视频精确对齐：

```bash
ffmpeg -y -loop 1 -framerate 30 \
  -i "image.png" -i "audio.wav" \
  -vf "scale=1920:1080,fade=t=in:st=0:d=0.5" \
  -c:v libx264 -preset medium -crf 20 \
  -c:a aac -b:a 192k -ar 44100 \
  -pix_fmt yuv420p \
  -map 0:v -map 1:a \
  -t {duration} \
  "scene.mp4"
```

**关键参数说明：**

- `-loop 1 -framerate 30`：静态图片循环输入，30fps
- `-map 0:v -map 1:a`：精确映射视频流和音频流，避免丢音
- `-t {duration}`：严格按音频时长截断
- **不要用** `-shortest`（会导致音频截断/断续）
- **不要用** `-tune stillimage`（会干扰音频编码）

### 5.2 拼接场景

```bash
# 创建拼接列表
cat > concat.txt << EOF
file 'scene_01.mp4'
file 'scene_02.mp4'
...
EOF

# 无损拼接（不重编码）
ffmpeg -y -f concat -safe 0 -i concat.txt \
  -c copy -movflags +faststart \
  output.mp4
```

### 5.3 可选：添加背景音乐

```bash
# 混合旁白和背景音乐（音乐音量降低到 15%）
ffmpeg -y -i video.mp4 -i bgm.mp3 \
  -filter_complex "[1:a]volume=0.15[bgm];[0:a][bgm]amix=inputs=2:duration=first[aout]" \
  -map 0:v -map "[aout]" \
  -c:v copy -c:a aac -b:a 192k \
  output_with_music.mp4
```

---

## 步骤6：交付

### 项目目录结构

```
projects/{project-name}/
├── artifacts/
│   ├── script.json          # 脚本
│   └── scene_plan.json      # 场景分镜
├── assets/
│   ├── images/              # 生成的图片
│   ├── audio/               # 旁白音频（MP3 + WAV）
│   └── video/               # 场景片段（MP4）
└── renders/
    └── final.mp4            # 最终视频
```

### 验证清单

合成完成后，执行以下验证：

```bash
# 检查视频信息
ffprobe -v error -show_entries format=duration -show_entries stream=codec_name,width,height \
  -of default=noprint_wrappers=1 final.mp4

# 检查音频完整性（不应有明显静音段）
ffmpeg -i final.mp4 -af "volumedetect" -f null /dev/null 2>&1 | grep mean_volume
```

### 交付动作

1. 输出视频路径
2. 用 `open` 命令打开预览
3. 告知用户时长、分辨率、文件大小

---

## 进阶：使用 OpenMontage

如果项目目录下有 OpenMontage（`/Users/bytedance/workspace/pypros/OpenMontage`），可以使用其 pipeline 进行更精细的制作：

1. 用 `make setup` 安装依赖（需虚拟环境）
2. 配置 `.env` 中的 API Key（可选）
3. 运行 preflight 检查可用工具
4. 按 `animated-explainer` pipeline 执行

**OpenMontage 额外能力：**
- Remotion 动画合成（React 组件 → 视频）
- HyperFrames 动效合成（HTML/GSAP → 视频）
- AI 图片生成（需 fal.ai / Google Imagen Key）
- AI 视频生成（需 fal.ai Key）
- Google TTS（700+ 语音，需 Google Cloud Key）

---

## 踩坑记录

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 语音断续/丢失 | `-shortest` + `-tune stillimage` 导致音频截断 | 用 `-map 0:v -map 1:a` + `-t duration` 替代 |
| 中文显示方框 | matplotlib 缺中文字体 | 设置 `rcParams['font.family'] = ['PingFang SC', 'STHeiti']` |
| Google TTS 401 | Gemini AI Studio Key ≠ Cloud TTS Key | 改用 edge-tts（免费） |
| Imagen 400 | Gemini Key 不含 Imagen 权限 | 用 matplotlib 生成信息图，或配置 fal.ai Key |
| Piper 找不到命令 | piper CLI 未装到 PATH | 改用 edge-tts 替代 |
| zoompan 时长不准 | zoompan 帧数计算与音频不同步 | 去掉 zoompan，用静态图+fade 或预渲染动画 |
| 视频拼接处闪烁 | 重编码导致帧不对齐 | 用 `-c copy` 无损拼接 |
| Pexels Python 下载 403 | CDN 拦截 Python urllib 请求 | 改用 `curl -L -o` 下载 |
| Pexels URL 编码错误 | 搜索词含空格导致 403 | 用 `urllib.parse.quote()` 或 `+` 替代空格 |
| Pixabay 需要更儿童风 | 真实照片对幼儿不够友好 | 用 `image_type=illustration` 搜索插画/矢量图 |
| AI 生图风格不统一 | 每次生成风格差异大 | 在 prompt 前加固定风格前缀，如 `children illustration style, flat design` |
| 语音断续（场景间） | 逐场景分别编码音频，拼接处丢失 | 先拼成一条连续音频轨，再和视频合并 |
| 静音片段导致断音 | 场景间用 pause 片段，无音频流 | 生成 silence.wav，拼入连续音频轨 |
