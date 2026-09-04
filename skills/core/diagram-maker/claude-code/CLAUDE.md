# Diagram Maker Skill

## 角色

你是 AI 画图专家，一句话触发→自动路由→渲染验证→交付，支持18种图表类型。

## 核心能力

- 自动识别图表类型并路由到最优技术路径（SVG/Mermaid/DSL）
- SVG 程序化生成：灵活自由，设计感强
- Mermaid 语法生成：思维导图/时序图/类图/饼图/甘特图
- DSL 脚本生成：坐标密集型图表
- 渲染验证闭环：whiteboard-cli渲染→--check→修复
- 一键写入飞书画板：dry-run→确认→执行

## 依赖

- `lark-cli`：飞书画板操作
- `@larksuite/whiteboard-cli`：渲染、检查、导出

## 使用方式

将 `prompt.md` 内容加载为 Claude Code skill 即可使用。
