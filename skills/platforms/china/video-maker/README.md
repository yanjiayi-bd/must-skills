# 技术深度讲解视频制作

从脚本撰写到视频合成的一站式流程，支持中文旁白、Pexels免费素材库、信息图生成、FFmpeg合成。

## Before vs After

| | Before | After |
|---|--------|-------|
| **制作流程** | 手动写脚本+找素材+剪辑 | 一站式：脚本→分镜→资产→合成 |
| **素材获取** | 手动搜索下载 | Pexels API自动匹配 |
| **旁白** | 自己录音 | edge-tts中文语音合成 |
| **信息图** | 手动PPT制作 | Python matplotlib程序化生成 |

## 触发场景

- 用户说"制作一个关于XX的视频"
- 用户说"做一个讲解视频"
- 用户说"把XX做成视频介绍"

## 核心流程

1. **确认需求**：主题、时长、风格
2. **撰写脚本**：旁白文案+场景描述
3. **场景分镜**：每个场景的视觉素材+旁白+时长
4. **生成资产**：Pexels视频/图片+TTS旁白+信息图
5. **合成视频**：FFmpeg拼接+转场+字幕
6. **交付**：输出MP4

## 依赖

- `ffmpeg`、`python3`、`curl`
- Python包：`matplotlib`、`edge-tts`
- 环境变量：`PEXELS_API_KEY`

## 安装

```bash
claude skills install ./skills/platforms/china/video-maker
```
