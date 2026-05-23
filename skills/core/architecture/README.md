# Architecture Improvement — 代码架构优化

## 🔥 为什么 Must
从不敢改到安全地改，技术债务持续偿还。

---

## 📊 Before vs After

| 场景 | Before | After |
|------|--------|-------|
| 代码结构 | 混乱，耦合严重 | 清晰分层，高内聚低耦合 |
| 新功能添加 | 越加越慢，bug 越多 | 模块化设计，安全扩展 |
| 团队 onboarding | 看代码看一周 | 自解释架构，快速上手 |

---

## 🎯 触发条件
- 代码腐化
- 添加新功能
- 性能问题
- 团队扩张

---

## 💡 核心机制
分析 → 识别坏味道 → 重构 → 验证

---

## 📚 完整内容
- [Prompt (通用)](./prompt.md)
- [CLAUDE.md (Claude Code)](./claude-code/CLAUDE.md)
- [Skill.json (元数据)](./skill.json)

---

## 🚀 立即开始
```bash
claude skills install core/architecture
```
