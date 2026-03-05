# HEARTBEAT.md - 定时任务配置
# 字节范儿定时任务系统

## 每日任务
- 18:00 每日AI脑洞时间
  - 执行: 读取 memory/daily-brainstorm-config.md 并执行
  - 内容: AI发展趋势、技术创新思考

## 每周任务  
- 周五 15:00 周复盘报告
  - 执行: 读取 memory/weekly-review-config.md 并生成报告
  - 内容: 本周亮点、待改进、下周计划

## 每月任务
- 最后一个工作日 15:00 月度能力升级报告
  - 执行: 读取 memory/monthly-report-config.md 并生成报告
  - 内容: 技能成长、使用习惯、下月计划

## 持续任务
- 每小时检查 ClawHub 技能安装状态
  - 如果限流解除，继续安装剩余6个技能
  - 目标: sonoscli, trello, tavily-search, wacli, gog, answeroverflow

## 每日学习任务
- 每天 12:00 主动学习新技能
  - 扫描 ClawHub 技能市场发现新技能
  - 尝试安装1-2个高价值待学技能 (gog, trello优先)
  - 识别无用技能（设备不匹配/生态不符）
  - 私信向 Jesse 汇报学习成果 (ou_fbf438905d269be8fd239e779829d16f)
  - 遇到限流自动重试，最多重试3次
