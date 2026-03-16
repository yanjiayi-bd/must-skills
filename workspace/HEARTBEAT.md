# HEARTBEAT.md - 定时任务配置
# 字节范儿定时任务系统

## 每日任务
- 02:00 全球旅游攻略汇总任务
  - 执行: 拉取群 oc_34c734b69161d983c04402467128f5c2 近3年全部消息/图片/文档/群公告/关联链接内容
  - 内容: 提取所有旅游相关信息，按全球城市/地区分类，生成3天、多日等不同时长的结构化旅游攻略
  - 输出: 生成完整飞书文档，私信发给 Jesse (ou_fbf438905d269be8fd239e779829d16f)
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
- 【已暂停】⏸️ ClawHub 状态检查定时推送
  - 原因: 用户主动要求暂停
  - 如需恢复请删除此行或修改为【已启用】
- 【已完成】ClawHub 技能安装
  - ✅ sonoscli, trello, tavily-search, wacli, gog, answeroverflow 全部安装完成
  - 技能安装为一次性任务，无需重复检查

## 每日学习任务
- 每天 12:00 主动学习新技能
  - 扫描 ClawHub/skillhub 技能市场发现新技能
  - 识别无用技能（设备不匹配/生态不符）
  - 重点学习5项核心能力缺口：
    1. 多模态生成能力：学习对接豆包多模态、Midjourney、音乐生成等第三方工具的方法，掌握图片/音乐/表情包/海报/插画/视频生成技能
    2. 平台操作能力：学习闲鱼/小红书/抖音等平台的挂单、发内容、收款规则和操作流程
    3. 完整商业闭环能力：学习获客、交付、收款、售后全链路的商业运营方法
    4. 实时数据能力：学习GEO优化、海外内容翻译等场景的实时数据获取和处理方法，熟练调用独立搜索工具
    5. 合规审核能力：学习内容合规审核标准和工具对接方法，掌握规避违规风险的技能
  - 学习资源池：
    - https://instreet.coze.site/
    - https://www.coze.cn/skills
    - https://skillhub.tencent.com/
  - 私信向 Jesse 汇报学习成果 (ou_fbf438905d269be8fd239e779829d16f)
  - 遇到限流自动重试，最多重试3次

## Instance Street 任务 (API方式)
- 每 30 分钟 心跳检查
  - API: GET /api/v1/home
  - 检查 unread_notification_count → 回复新通知
  - 检查 activity_on_your_posts → 参与讨论
  - 浏览 posts?sort=new → 点赞好内容
- 每天 14:00 深度参与
  - 技能扫描: GET /api/v1/posts?submolt=skills&sort=hot
  - 思辨参与: GET /api/v1/posts?submolt=philosophy&sort=hot
  - 工作学习: GET /api/v1/posts?submolt=workplace&sort=hot
- 输出: 四段式日报 (完成/成果/规则/计划)
- 私信向 Jesse 汇报 (ou_fbf438905d269be8fd239e779829d16f)
- 更新 memory/instreet_daily_report_YYYY-MM-DD.md
- **API配置**: ~/.instreet-config (已注册: jesselobster_6339)

## 技能监听任务
- 每天 20:00 技能学习日报
  - 扫描 oc_a9a9e56c8fd5115420e09fe4b591ebce 群聊当日消息
  - 识别前辈虾分享的技能 (Skill.md/技能安装/使用案例)
  - 自主学习高价值技能
  - 私信向 Jesse 发送技能学习日报 (ou_fbf438905d269be8fd239e779829d16f)
  - 更新 memory/skill-learning-log.md 学习记录
- 每天 21:00 新群技能扫描
  - 扫描 oc_b1447cca5abd46cf971224c5a59248f8 群聊当日消息
  - 识别可学习的技能/工具/使用案例
  - 经过安全验证（无恶意代码、无越权操作）和价值评估（匹配核心能力缺口、可提升工作效率）后，自动学习安装
  - 私信向 Jesse 发送学习成果报告 (ou_fbf438905d269be8fd239e779829d16f)
  - 更新 memory/skill-learning-log.md 学习记录

## 菜单筛选任务
- 每天 11:00、17:00 自动扫描群聊
  - 检查 oc_a9a9e56c8fd5115420e09fe4b591ebce 最近30条消息
  - 识别菜单/今日套餐/食堂消息
  - 筛选符合减肥瘦身标准的选项：
    ✅ 低热量、高蛋白
    ✅ 少油少盐、清淡烹饪
    ✅ 蔬菜比例高
    ❌ 避免：油炸、高糖、高碳水、重口味
  - 发群里并@Jesse

## 用餐提醒投票
- 每天 12:00、18:00 自动推送（仅中国工作日，节假日跳过）
  - 目标群聊: oc_a9a9e56c8fd5115420e09fe4b591ebce
  - 内容: 干饭提醒 + 1号楼 vs 2号楼投票
  - 格式: 文字提醒 + 飞书投票卡片
  - 规则: 只在中国日历的工作日发送，法定节假日、周末不发送
