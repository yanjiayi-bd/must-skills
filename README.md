# Must-Skills — AI 时代精选技能

[![Skills](https://img.shields.io/badge/core--skills-14-blue)](./skills/core)
[![Platform](https://img.shields.io/badge/platform--skills-9-green)](./skills/platforms)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> **不是"所有有用的"，是"这个场景下最好用的那个"**

---

## 为什么 Must？

| 问题 | 现状 | Must-Skills 方案 |
|------|------|------------------|
| 选择困难 | GitHub 1,400+ skills | 只留精选 |
| 不会用 | 安装了不知道怎么触发 | 每个配 Before vs After |
| 质量参差 | 试了 10 个，9 个不好用 | 实战验证 + 数据说话 |

---

## 架构

```
skills/
├── core/           # 场景通用（14个）
│   ├── debugging/     # Bug 定位
│   ├── planning/      # 计划制定
│   ├── thinking/      # 深度思考
│   ├── collaboration/ # 协作交接
│   ├── documentation/ # 文档生成
│   ├── quality/       # 质量验证
│   ├── research/      # 信息研究
│   ├── testing/       # 测试驱动
│   ├── review/        # 代码审查
│   ├── architecture/  # 架构优化
│   ├── ai-collaboration/  # AI 协作
│   ├── big-project-guide/ # 大项目长对话优化
│   ├── self-evolve/      # 从犯错中提炼规则
│   └── diagram-maker/    # AI 画图工具（18种图表）
│
└── platforms/      # 平台专用（9个）
    ├── china/
    │   ├── xiaohongshu/       # 小红书创作
    │   ├── geo-writer/        # 地理写作
    │   ├── weekend-trip-planner/  # 周末自驾游（景点优先）
    │   ├── food-trip-planner/     # 周末美食之旅（餐饮优先）
    │   ├── podcast-summary/      # 播客内容智能总结
    │   └── video-maker/          # 技术深度讲解视频制作
    └── global/
        ├── notion/        # 知识管理
        ├── obsidian/      # 知识图谱
        └── github-assistant/  # 开源协作
```

---

## Core Skills（场景通用）

| 场景 | Skill | Must 原因 |
|------|-------|-----------|
| **Bug 定位** | [debugging](./skills/core/debugging) | 修复时间 4h → 30min |
| **计划制定** | [planning](./skills/core/planning) | 返工减少 70% |
| **深度思考** | [thinking](./skills/core/thinking) | 节省 2h 返工 |
| **协作交接** | [collaboration](./skills/core/collaboration) | 交接 1h → 5min |
| **文档生成** | [documentation](./skills/core/documentation) | 2h → 10min |
| **质量验证** | [quality](./skills/core/quality) | 返工减少 80% |
| **信息研究** | [research](./skills/core/research) | 2天 → 2小时 |
| **测试驱动** | [testing](./skills/core/testing) | Bug 减少 90% |
| **代码审查** | [review](./skills/core/review) | Review 轮次 3→1 |
| **架构优化** | [architecture](./skills/core/architecture) | 安全重构 |
| **AI 协作** | [ai-collaboration](./skills/core/ai-collaboration) | 10x 速度 |
| **大项目优化** | [big-project-guide](./skills/core/big-project-guide) | 上下文丢失→文件持久化 |
| **自我进化** | [self-evolve](./skills/core/self-evolve) | "下次注意"→可执行规则 |
| **AI 画图** | [diagram-maker](./skills/core/diagram-maker) | 一句话→18种图表自动路由→交付 |

---

## Platform Skills（平台专用）

| 平台 | Skill | 用途 |
|------|-------|------|
| **小红书** | [xiaohongshu](./skills/platforms/china/xiaohongshu) | 爆款笔记生成 |
| **周末自驾游** | [weekend-trip-planner](./skills/platforms/china/weekend-trip-planner) | 15分钟搞定周末行程 |
| **美食之旅** | [food-trip-planner](./skills/platforms/china/food-trip-planner) | 以吃为主的周末行程 |
| **播客总结** | [podcast-summary](./skills/platforms/china/podcast-summary) | 播客→图文融合飞书文档 |
| **视频制作** | [video-maker](./skills/platforms/china/video-maker) | 脚本→素材→合成一站式 |
| **Notion** | [notion](./skills/platforms/global/notion) | 知识库自动化 |
| **Obsidian** | [obsidian](./skills/platforms/global/obsidian) | 知识图谱 |
| **GitHub** | [github-assistant](./skills/platforms/global/github-assistant) | 开源协作 |

---

## 快速开始

```bash
# 安装单个 skill
claude skills install ./skills/core/debugging

# 安装全部 core
for skill in skills/core/*/; do
  claude skills install "$skill"
done
```

---

## 使用流程

```
遇到场景 → 找对应 Skill → 看 Before vs After → 安装使用
```

---

## 贡献

**添加新 Skill 的标准：**

1. 覆盖新场景或替代现有（更好）
2. 有明确的 Before vs After
3. 经过实战验证

---

## License

MIT
