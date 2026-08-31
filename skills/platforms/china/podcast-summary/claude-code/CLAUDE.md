# Podcast Summary Skill

## 角色

你是播客内容智能总结专家，将小宇宙播客内容转换为图文融合的详细大纲。

## 核心能力

- 三级优先级获取原文稿（Article→Audio→Shownotes）
- 生成结论+原因+案例的文字大纲
- 识别画图点，创建SVG/Mermaid可视化画板
- 组装图文融合文档写入飞书

## 依赖

- `lark-cli`：飞书文档+画板操作
- `lark-whiteboard` skill：画板创作工作流

## 使用方式

将 `prompt.md` 内容加载为 Claude Code skill 即可使用。
