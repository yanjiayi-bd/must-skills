# Code Review — 自审清单

## 🔥 为什么 Must
Review 轮次从 3 轮 → 1 轮，减少 60% 来回。

---

## 📊 Before vs After

| 场景 | Before | After |
|------|--------|-------|
| 提交 PR | 直接提交，等别人找问题 | 先自检，减少低级错误 |
| 发现 bug | review 时才发现 | upfront 自测，提前修复 |
| 理解成本 | reviewer 看不懂 | 自解释代码 + 上下文 |

---

## 🎯 触发条件
- 完成编码
- 创建 PR
- 提交前
- 代码合并前

---

## 💡 核心机制
Self-Review → Evidence → Request Review

---

## 📚 完整内容
- [Prompt (通用)](./prompt.md)
- [CLAUDE.md (Claude Code)](./claude-code/CLAUDE.md)
- [Skill.json (元数据)](./skill.json)

---

## 🚀 立即开始
```bash
claude skills install core/review
```
