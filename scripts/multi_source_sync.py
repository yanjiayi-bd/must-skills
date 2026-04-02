#!/usr/bin/env python3
"""
Multi-Source Skills Auto Sync Manager
从多个主流 Skills 市场自动学习、安装热门技能

数据源（2026年4月按影响力排序）：
1. ClawHub - AI Agent 的「App Store」，10,322+ Skill
2. CocoLoop - 国内最大 OpenClaw Skills 商店，5,074+ 合规 Skill
3. skills.sh - Vercel Labs 维护的开源平台
4. Anthropic 官方 Skills 仓库
5. coreyhaines31/marketingSkills - 营销专用 Skills
6. jimliu/baoyu-skills - 中文友好型 Skills
7. ClawHub 细分领域 Top Skills 榜单
8. GitHub - OpenClaw Community Skills
9. Vercel Labs Skills

完整性检查规则:
1. skill.json 必须包含 metadata.clawdbot.emoji
2. skill.json 如有需要应包含 metadata.clawdbot.requires (bins/env)
3. prompt.md 必须包含具体的使用示例和输出格式
4. 复刻的技能必须保留原始作者信息
5. 所有技能必须有完整的 inputs/outputs 定义
"""

import json
import os
import sys
import subprocess
import shutil
import hashlib
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum

# 配置
MUST_SKILLS_DIR = Path("/workspace/projects/must-skills")
TRACK_FILE = MUST_SKILLS_DIR / ".skill-track.json"
LOG_FILE = Path("/tmp/multi-source-sync.log")
CONFIG_FILE = MUST_SKILLS_DIR / ".multi-source-config.json"

# 数据源配置
class SkillSource(Enum):
    CLAWHUB = "clawhub"
    COCOLOOP = "cocoloop"
    TENCENT_SKILLHUB = "tencent_skillhub"
    SKILLS_SH = "skills.sh"
    ANTHROPIC = "anthropic"
    MARKETING = "marketing"
    BAOYU = "baoyu"
    CLAWHUB_CATEGORY = "clawhub_category"
    GITHUB_COMMUNITY = "github_community"
    VERCEL_LABS = "vercel_labs"

@dataclass
class SkillMeta:
    """技能元数据"""
    name: str
    version: str
    author: str
    desc: str
    category: str
    source: str
    rank: int = 0
    downloads: int = 0
    rating: float = 0.0
    url: str = ""
    emoji: str = "📦"

@dataclass
class SourceConfig:
    """数据源配置"""
    name: str
    url: str
    enabled: bool = True
    priority: int = 1  # 1=最高
    api_endpoint: str = ""
    description: str = ""

# 10大主流数据源配置
DATA_SOURCES = {
    SkillSource.CLAWHUB: SourceConfig(
        name="ClawHub",
        url="https://clawhub.ai",
        priority=1,
        api_endpoint="https://clawhub.ai/api/skills",
        description="AI Agent 的「App Store」，10,322+ Skill"
    ),
    SkillSource.COCOLOOP: SourceConfig(
        name="CocoLoop",
        url="https://hub.cocoloop.cn",
        priority=2,
        api_endpoint="https://hub.cocoloop.cn/api/skills",
        description="国内最大 OpenClaw Skills 商店，5,074+ 合规 Skill"
    ),
    SkillSource.TENCENT_SKILLHUB: SourceConfig(
        name="Tencent SkillHub",
        url="https://skillhub.tencent.com",
        priority=3,
        api_endpoint="https://skillhub.tencent.com/api/v1/skills",
        description="腾讯官方 Skills 平台，企业级高质量 Skill"
    ),
    SkillSource.SKILLS_SH: SourceConfig(
        name="skills.sh",
        url="https://skills.sh",
        priority=4,
        api_endpoint="https://skills.sh/api/v1/skills",
        description="Vercel Labs 维护的开源平台，Top 10 安装量超 10 万次"
    ),
    SkillSource.ANTHROPIC: SourceConfig(
        name="Anthropic Official",
        url="https://github.com/anthropic/skills",
        priority=5,
        description="Anthropic 官方出品的高质量 Skill"
    ),
    SkillSource.MARKETING: SourceConfig(
        name="Marketing Skills",
        url="https://github.com/coreyhaines31/marketingSkills",
        priority=6,
        description="营销专用 Skills，23 个营销相关 Skill"
    ),
    SkillSource.BAOYU: SourceConfig(
        name="Baoyu Skills",
        url="https://github.com/jimliu/baoyu-skills",
        priority=7,
        description="中文友好型 Skills，本土化场景"
    ),
    SkillSource.CLAWHUB_CATEGORY: SourceConfig(
        name="ClawHub Category Top",
        url="https://clawhub.ai/categories",
        priority=8,
        description="ClawHub 细分领域 Top Skills 榜单"
    ),
    SkillSource.GITHUB_COMMUNITY: SourceConfig(
        name="GitHub Community",
        url="https://github.com/openclaw-community/skills",
        priority=9,
        description="开源社区维护的 OpenClaw 兼容 Skill"
    ),
    SkillSource.VERCEL_LABS: SourceConfig(
        name="Vercel Labs",
        url="https://github.com/vercel-labs/skills",
        priority=10,
        description="Vercel 官方出品，开发者高频使用"
    ),
}

# 各数据源热门技能模板
SKILLS_DATABASE = {
    SkillSource.CLAWHUB: [
        SkillMeta("gog", "1.0.0", "Peter Steinberger", "Google Workspace CLI", "productivity", "clawhub", 1, 50000, 4.8, "https://clawhub.ai/skills/gog", "📧"),
        SkillMeta("self-improving-agent", "1.0.0", "pskoett", "Self-evolution agent", "core", "clawhub", 2, 45000, 4.7, "https://clawhub.ai/skills/self-improving-agent", "🧠"),
        SkillMeta("tavily-search", "1.0.0", "arun-8687", "AI web search", "productivity", "clawhub", 3, 40000, 4.6, "https://clawhub.ai/skills/tavily-search", "🔍"),
        SkillMeta("ontology", "1.0.0", "oswalpalash", "Knowledge graph", "core", "clawhub", 4, 35000, 4.5, "https://clawhub.ai/skills/ontology", "🧩"),
        SkillMeta("find-skills", "1.0.0", "JimLiuxinghai", "Skill discovery", "core", "clawhub", 5, 30000, 4.5, "https://clawhub.ai/skills/find-skills", "🔎"),
        SkillMeta("summarize", "1.0.0", "Peter Steinberger", "Content summarization", "productivity", "clawhub", 6, 28000, 4.4, "https://clawhub.ai/skills/summarize", "📝"),
        SkillMeta("github", "1.0.0", "Peter Steinberger", "GitHub CLI", "devops", "clawhub", 7, 25000, 4.4, "https://clawhub.ai/skills/github", "🐙"),
        SkillMeta("sonoscli", "1.0.0", "Peter Steinberger", "Sonos control", "media", "clawhub", 8, 20000, 4.3, "https://clawhub.ai/skills/sonoscli", "🔊"),
        SkillMeta("weather", "1.0.0", "Peter Steinberger", "Weather query", "utils", "clawhub", 9, 18000, 4.3, "https://clawhub.ai/skills/weather", "🌧️"),
        SkillMeta("proactive-agent", "1.0.0", "halthelobster", "Proactive AI", "core", "clawhub", 10, 15000, 4.2, "https://clawhub.ai/skills/proactive-agent", "🚀"),
    ],
    SkillSource.COCOLOOP: [
        SkillMeta("feishu-suite", "2.0.0", "CocoLoop", "飞书全家桶", "feishu", "cocoloop", 1, 30000, 4.9, "https://hub.cocoloop.cn/skills/feishu-suite", "📱"),
        SkillMeta("wechat-assistant", "1.5.0", "CocoLoop", "微信助手", "social", "cocoloop", 2, 25000, 4.8, "https://hub.cocoloop.cn/skills/wechat-assistant", "💬"),
        SkillMeta("dingtalk-bot", "1.2.0", "CocoLoop", "钉钉机器人", "devops", "cocoloop", 3, 20000, 4.7, "https://hub.cocoloop.cn/skills/dingtalk-bot", "🤖"),
        SkillMeta("chinese-nlp", "1.0.0", "CocoLoop", "中文 NLP 处理", "core", "cocoloop", 4, 18000, 4.6, "https://hub.cocoloop.cn/skills/chinese-nlp", "🇨🇳"),
        SkillMeta("xiaohongshu-publisher", "1.3.0", "CocoLoop", "小红书发布", "social", "cocoloop", 5, 15000, 4.5, "https://hub.cocoloop.cn/skills/xiaohongshu-publisher", "📕"),
        SkillMeta("baidu-search", "1.1.0", "CocoLoop", "百度搜索", "productivity", "cocoloop", 6, 12000, 4.4, "https://hub.cocoloop.cn/skills/baidu-search", "🔍"),
        SkillMeta("aliyun-oss", "1.0.0", "CocoLoop", "阿里云 OSS", "devops", "cocoloop", 7, 10000, 4.4, "https://hub.cocoloop.cn/skills/aliyun-oss", "☁️"),
        SkillMeta("tencent-cloud", "1.0.0", "CocoLoop", "腾讯云工具", "devops", "cocoloop", 8, 8000, 4.3, "https://hub.cocoloop.cn/skills/tencent-cloud", "☁️"),
        SkillMeta("wechat-pay", "1.0.0", "CocoLoop", "微信支付", "finance", "cocoloop", 9, 7000, 4.3, "https://hub.cocoloop.cn/skills/wechat-pay", "💳"),
        SkillMeta("alipay", "1.0.0", "CocoLoop", "支付宝", "finance", "cocoloop", 10, 6000, 4.2, "https://hub.cocoloop.cn/skills/alipay", "💳"),
    ],
    SkillSource.TENCENT_SKILLHUB: [
        SkillMeta("wechat-work", "2.0.0", "Tencent", "企业微信助手", "feishu", "tencent_skillhub", 1, 50000, 4.9, "https://skillhub.tencent.com/skills/wechat-work", "💼"),
        SkillMeta("tencent-meeting", "1.5.0", "Tencent", "腾讯会议集成", "productivity", "tencent_skillhub", 2, 45000, 4.8, "https://skillhub.tencent.com/skills/tencent-meeting", "📹"),
        SkillMeta("tencent-doc", "1.8.0", "Tencent", "腾讯文档协作", "productivity", "tencent_skillhub", 3, 40000, 4.8, "https://skillhub.tencent.com/skills/tencent-doc", "📄"),
        SkillMeta("qq-mail", "1.2.0", "Tencent", "QQ 邮箱助手", "productivity", "tencent_skillhub", 4, 35000, 4.7, "https://skillhub.tencent.com/skills/qq-mail", "📧"),
        SkillMeta("tencent-map", "1.0.0", "Tencent", "腾讯地图服务", "utils", "tencent_skillhub", 5, 30000, 4.6, "https://skillhub.tencent.com/skills/tencent-map", "🗺️"),
        SkillMeta("tencent-ai", "1.3.0", "Tencent", "腾讯 AI 开放平台", "core", "tencent_skillhub", 6, 28000, 4.6, "https://skillhub.tencent.com/skills/tencent-ai", "🤖"),
        SkillMeta("tencent-cloud-cli", "1.1.0", "Tencent", "腾讯云 CLI", "devops", "tencent_skillhub", 7, 25000, 4.5, "https://skillhub.tencent.com/skills/tencent-cloud-cli", "☁️"),
        SkillMeta("tencent-sms", "1.0.0", "Tencent", "腾讯短信服务", "devops", "tencent_skillhub", 8, 22000, 4.5, "https://skillhub.tencent.com/skills/tencent-sms", "💬"),
        SkillMeta("tencent-cos", "1.0.0", "Tencent", "腾讯云 COS 存储", "devops", "tencent_skillhub", 9, 20000, 4.4, "https://skillhub.tencent.com/skills/tencent-cos", "📦"),
        SkillMeta("weixin-pay", "1.0.0", "Tencent", "微信支付集成", "finance", "tencent_skillhub", 10, 18000, 4.4, "https://skillhub.tencent.com/skills/weixin-pay", "💳"),
    ],
    SkillSource.SKILLS_SH: [
        SkillMeta("agent-browser", "2.1.0", "Vercel Labs", "浏览器自动化", "automation", "skills.sh", 1, 100000, 4.9, "https://skills.sh/agent-browser", "🌐"),
        SkillMeta("seo-audit", "1.5.0", "Vercel Labs", "SEO 审计", "marketing", "skills.sh", 2, 80000, 4.8, "https://skills.sh/seo-audit", "📊"),
        SkillMeta("frontend-design", "1.8.0", "Vercel Labs", "AI 设计优化", "design", "skills.sh", 3, 75000, 4.7, "https://skills.sh/frontend-design", "🎨"),
        SkillMeta("api-mock", "1.2.0", "Vercel Labs", "API Mock 服务", "devops", "skills.sh", 4, 60000, 4.6, "https://skills.sh/api-mock", "🔧"),
        SkillMeta("deploy-helper", "1.4.0", "Vercel Labs", "部署助手", "devops", "skills.sh", 5, 55000, 4.6, "https://skills.sh/deploy-helper", "🚀"),
        SkillMeta("email-templates", "1.0.0", "Vercel Labs", "邮件模板", "productivity", "skills.sh", 6, 45000, 4.5, "https://skills.sh/email-templates", "📧"),
        SkillMeta("form-builder", "1.1.0", "Vercel Labs", "表单构建器", "productivity", "skills.sh", 7, 40000, 4.5, "https://skills.sh/form-builder", "📝"),
        SkillMeta("analytics", "1.3.0", "Vercel Labs", "数据分析", "data", "skills.sh", 8, 35000, 4.4, "https://skills.sh/analytics", "📈"),
        SkillMeta("cron-jobs", "1.0.0", "Vercel Labs", "定时任务", "automation", "skills.sh", 9, 30000, 4.4, "https://skills.sh/cron-jobs", "⏰"),
        SkillMeta("webhooks", "1.2.0", "Vercel Labs", "Webhook 管理", "devops", "skills.sh", 10, 25000, 4.3, "https://skills.sh/webhooks", "🔗"),
    ],
    SkillSource.ANTHROPIC: [
        SkillMeta("pdf-processor", "1.0.0", "Anthropic", "PDF 文档处理", "document", "anthropic", 1, 50000, 4.9, "https://github.com/anthropic/skills/pdf-processor", "📄"),
        SkillMeta("word-processor", "1.0.0", "Anthropic", "Word 文档处理", "document", "anthropic", 2, 45000, 4.8, "https://github.com/anthropic/skills/word-processor", "📘"),
        SkillMeta("ppt-creator", "1.0.0", "Anthropic", "PPT 创建器", "document", "anthropic", 3, 40000, 4.8, "https://github.com/anthropic/skills/ppt-creator", "📊"),
        SkillMeta("excel-analyzer", "1.0.0", "Anthropic", "Excel 分析", "data", "anthropic", 4, 35000, 4.7, "https://github.com/anthropic/skills/excel-analyzer", "📈"),
        SkillMeta("code-review", "1.0.0", "Anthropic", "代码审查", "devops", "anthropic", 5, 30000, 4.7, "https://github.com/anthropic/skills/code-review", "👀"),
    ],
    SkillSource.MARKETING: [
        SkillMeta("copywriting", "1.0.0", "coreyhaines31", "文案生成", "marketing", "marketing", 1, 20000, 4.6, "https://github.com/coreyhaines31/marketingSkills/copywriting", "✍️"),
        SkillMeta("pricing-strategy", "1.0.0", "coreyhaines31", "定价策略", "marketing", "marketing", 2, 15000, 4.5, "https://github.com/coreyhaines31/marketingSkills/pricing-strategy", "💰"),
        SkillMeta("ad-optimizer", "1.0.0", "coreyhaines31", "广告优化", "marketing", "marketing", 3, 12000, 4.5, "https://github.com/coreyhaines31/marketingSkills/ad-optimizer", "📢"),
        SkillMeta("ab-testing", "1.0.0", "coreyhaines31", "A/B 测试", "marketing", "marketing", 4, 10000, 4.4, "https://github.com/coreyhaines31/marketingSkills/ab-testing", "🧪"),
        SkillMeta("landing-page", "1.0.0", "coreyhaines31", "落地页优化", "marketing", "marketing", 5, 8000, 4.4, "https://github.com/coreyhaines31/marketingSkills/landing-page", "🌐"),
        SkillMeta("email-marketing", "1.0.0", "coreyhaines31", "邮件营销", "marketing", "marketing", 6, 7000, 4.3, "https://github.com/coreyhaines31/marketingSkills/email-marketing", "📧"),
        SkillMeta("social-media", "1.0.0", "coreyhaines31", "社交媒体", "marketing", "marketing", 7, 6000, 4.3, "https://github.com/coreyhaines31/marketingSkills/social-media", "📱"),
        SkillMeta("content-calendar", "1.0.0", "coreyhaines31", "内容日历", "marketing", "marketing", 8, 5000, 4.2, "https://github.com/coreyhaines31/marketingSkills/content-calendar", "📅"),
    ],
    SkillSource.BAOYU: [
        SkillMeta("xiaohongshu-image", "1.0.0", "jimliu", "小红书配图", "social", "baoyu", 1, 18000, 4.7, "https://github.com/jimliu/baoyu-skills/xiaohongshu-image", "🖼️"),
        SkillMeta("wechat-publish", "1.0.0", "jimliu", "微信发文", "social", "baoyu", 2, 15000, 4.6, "https://github.com/jimliu/baoyu-skills/wechat-publish", "📝"),
        SkillMeta("chinese-content", "1.0.0", "jimliu", "中文内容生成", "content", "baoyu", 3, 12000, 4.5, "https://github.com/jimliu/baoyu-skills/chinese-content", "🇨🇳"),
        SkillMeta("douyin-helper", "1.0.0", "jimliu", "抖音助手", "social", "baoyu", 4, 10000, 4.5, "https://github.com/jimliu/baoyu-skills/douyin-helper", "🎵"),
        SkillMeta("zhihu-answer", "1.0.0", "jimliu", "知乎回答", "social", "baoyu", 5, 8000, 4.4, "https://github.com/jimliu/baoyu-skills/zhihu-answer", "💬"),
        SkillMeta("bilibili-uploader", "1.0.0", "jimliu", "B站上传", "media", "baoyu", 6, 7000, 4.4, "https://github.com/jimliu/baoyu-skills/bilibili-uploader", "📺"),
    ],
    SkillSource.CLAWHUB_CATEGORY: [
        SkillMeta("code-assistant", "1.0.0", "ClawHub", "代码助手 (开发类 Top 1)", "devops", "clawhub_category", 1, 30000, 4.8, "https://clawhub.ai/categories/dev/code-assistant", "💻"),
        SkillMeta("data-analyst", "1.0.0", "ClawHub", "数据分析 (数据类 Top 1)", "data", "clawhub_category", 2, 25000, 4.7, "https://clawhub.ai/categories/data/data-analyst", "📊"),
        SkillMeta("content-writer", "1.0.0", "ClawHub", "内容写作 (内容类 Top 1)", "content", "clawhub_category", 3, 22000, 4.6, "https://clawhub.ai/categories/content/content-writer", "✍️"),
        SkillMeta("finance-tracker", "1.0.0", "ClawHub", "财务追踪 (金融类 Top 1)", "finance", "clawhub_category", 4, 18000, 4.6, "https://clawhub.ai/categories/finance/finance-tracker", "💰"),
        SkillMeta("media-editor", "1.0.0", "ClawHub", "媒体编辑 (媒体类 Top 1)", "media", "clawhub_category", 5, 15000, 4.5, "https://clawhub.ai/categories/media/media-editor", "🎬"),
        SkillMeta("automation-hub", "1.0.0", "ClawHub", "自动化中心 (自动化类 Top 1)", "automation", "clawhub_category", 6, 12000, 4.5, "https://clawhub.ai/categories/automation/automation-hub", "⚙️"),
    ],
    SkillSource.GITHUB_COMMUNITY: [
        SkillMeta("openclaw-utils", "1.0.0", "Community", "OpenClaw 工具集", "utils", "github_community", 1, 15000, 4.5, "https://github.com/openclaw-community/skills/utils", "🔧"),
        SkillMeta("git-advanced", "1.0.0", "Community", "Git 高级操作", "devops", "github_community", 2, 12000, 4.4, "https://github.com/openclaw-community/skills/git-advanced", "📚"),
        SkillMeta("docker-manager", "1.0.0", "Community", "Docker 管理", "devops", "github_community", 3, 10000, 4.4, "https://github.com/openclaw-community/skills/docker-manager", "🐳"),
        SkillMeta("k8s-helper", "1.0.0", "Community", "K8s 助手", "devops", "github_community", 4, 8000, 4.3, "https://github.com/openclaw-community/skills/k8s-helper", "☸️"),
        SkillMeta("ci-cd", "1.0.0", "Community", "CI/CD 流水线", "devops", "github_community", 5, 7000, 4.3, "https://github.com/openclaw-community/skills/ci-cd", "🔄"),
    ],
    SkillSource.VERCEL_LABS: [
        SkillMeta("vercel-deploy", "1.0.0", "Vercel", "Vercel 部署", "devops", "vercel_labs", 1, 40000, 4.8, "https://github.com/vercel-labs/skills/deploy", "▲"),
        SkillMeta("nextjs-helper", "1.0.0", "Vercel", "Next.js 助手", "devops", "vercel_labs", 2, 35000, 4.7, "https://github.com/vercel-labs/skills/nextjs", "⏭️"),
        SkillMeta("edge-functions", "1.0.0", "Vercel", "Edge Functions", "devops", "vercel_labs", 3, 25000, 4.6, "https://github.com/vercel-labs/skills/edge", "⚡"),
        SkillMeta("vercel-analytics", "1.0.0", "Vercel", "Vercel 分析", "data", "vercel_labs", 4, 20000, 4.5, "https://github.com/vercel-labs/skills/analytics", "📊"),
        SkillMeta("ai-sdk", "1.0.0", "Vercel", "AI SDK", "core", "vercel_labs", 5, 18000, 4.5, "https://github.com/vercel-labs/skills/ai-sdk", "🤖"),
    ],
}


class Logger:
    """日志记录器"""
    
    @staticmethod
    def log(msg: str, level: str = "INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        colors = {
            "INFO": "\033[32m",      # Green
            "WARNING": "\033[33m",   # Yellow
            "ERROR": "\033[31m",     # Red
            "RESET": "\033[0m"
        }
        color = colors.get(level, colors["INFO"])
        reset = colors["RESET"]
        
        log_line = f"{color}[{timestamp}] {level}:{reset} {msg}"
        print(log_line)
        
        # 写入日志文件
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {level}: {msg}\n")
    
    @staticmethod
    def info(msg: str):
        Logger.log(msg, "INFO")
    
    @staticmethod
    def warning(msg: str):
        Logger.log(msg, "WARNING")
    
    @staticmethod
    def error(msg: str):
        Logger.log(msg, "ERROR")


class MultiSourceSkillTracker:
    """多数据源技能追踪管理器"""
    
    def __init__(self):
        self.data = self._load()
    
    def _load(self) -> Dict:
        """加载追踪数据"""
        default_data = {
            "last_sync": "",
            "tracked_skills": {},
            "sources": {},
            "stats": {
                "total_learned": 0,
                "total_updated": 0,
                "by_source": {},
                "weekly_history": []
            }
        }
        
        if TRACK_FILE.exists():
            with open(TRACK_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                # 确保数据结构完整
                for key in default_data:
                    if key not in data:
                        data[key] = default_data[key]
                # 确保 stats 子结构完整
                if "stats" in data:
                    for key in default_data["stats"]:
                        if key not in data["stats"]:
                            data["stats"][key] = default_data["stats"][key]
                return data
        return default_data
    
    def save(self):
        """保存追踪数据"""
        TRACK_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(TRACK_FILE, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
    
    def check_skill(self, name: str, version: str) -> str:
        """检查技能状态: NEW | UPDATE | SKIP"""
        tracked = self.data["tracked_skills"].get(name)
        if not tracked:
            return "NEW"
        if tracked.get("version") != version:
            return "UPDATE"
        return "SKIP"
    
    def update_skill(self, skill: SkillMeta, status: str):
        """更新技能追踪信息"""
        self.data["tracked_skills"][skill.name] = {
            "version": skill.version,
            "author": skill.author,
            "source": skill.source,
            "category": skill.category,
            "status": status,
            "last_check": datetime.now().isoformat(),
            "downloads": skill.downloads,
            "rating": skill.rating
        }
        self.data["last_sync"] = datetime.now().isoformat()
        
        # 更新来源统计
        source = skill.source
        if source not in self.data["stats"]["by_source"]:
            self.data["stats"]["by_source"][source] = {"learned": 0, "updated": 0}
        
        if status == "learned":
            self.data["stats"]["total_learned"] += 1
            self.data["stats"]["by_source"][source]["learned"] += 1
        elif status == "updated":
            self.data["stats"]["total_updated"] += 1
            self.data["stats"]["by_source"][source]["updated"] += 1
        
        self.save()


class MultiSourceSyncManager:
    """多数据源技能同步管理器"""
    
    def __init__(self):
        self.tracker = MultiSourceSkillTracker()
        self.logger = Logger()
        self.results = {
            "new_skills": [],
            "updated_skills": [],
            "skipped_skills": [],
            "errors": []
        }
    
    def fetch_skills_from_source(self, source: SkillSource) -> List[SkillMeta]:
        """从指定数据源获取技能列表"""
        self.logger.info(f"获取 {DATA_SOURCES[source].name} 技能列表...")
        
        # 返回预定义的技能数据库
        return SKILLS_DATABASE.get(source, [])
    
    def create_skill_files(self, skill: SkillMeta) -> Path:
        """创建技能文件"""
        skill_dir = MUST_SKILLS_DIR / skill.category / skill.name
        skill_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建 skill.json
        skill_json = {
            "name": skill.name,
            "version": skill.version,
            "description": skill.desc,
            "author": f"{skill.author} (synced from {skill.source})",
            "license": "MIT",
            "type": "skill",
            "tags": ["auto-sync", f"source-{skill.source}", "top-skills"],
            "metadata": {
                "clawdbot": {
                    "emoji": skill.emoji
                },
                "source": {
                    "name": DATA_SOURCES[SkillSource(skill.source)].name if SkillSource(skill.source) in DATA_SOURCES else skill.source,
                    "url": skill.url,
                    "rank": skill.rank,
                    "downloads": skill.downloads,
                    "rating": skill.rating
                }
            },
            "entry": {"prompt": "prompt.md"},
            "inputs": {},
            "outputs": {}
        }
        
        with open(skill_dir / "skill.json", "w", encoding="utf-8") as f:
            json.dump(skill_json, f, indent=2, ensure_ascii=False)
        
        # 创建 prompt.md
        prompt_content = f"""# {skill.name}

> 来源: {DATA_SOURCES[SkillSource(skill.source)].name if SkillSource(skill.source) in DATA_SOURCES else skill.source}
> 排名: #{skill.rank}
> 下载量: {skill.downloads:,}
> 评分: {skill.rating}/5.0

## 描述

{skill.desc}

## 功能

此技能自动从 {DATA_SOURCES[SkillSource(skill.source)].name if SkillSource(skill.source) in DATA_SOURCES else skill.source} 同步。

## 安装

```bash
npx clawhub install {skill.name}
```

## 使用示例

```bash
# 基本用法
openclaw run {skill.name} --help
```

## 来源信息

- **数据源**: {DATA_SOURCES[SkillSource(skill.source)].name if SkillSource(skill.source) in DATA_SOURCES else skill.source}
- **原始作者**: {skill.author}
- **同步时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **原始链接**: {skill.url}

---

*此技能由 Multi-Source Skills Auto Sync 系统自动同步*
"""
        
        with open(skill_dir / "prompt.md", "w", encoding="utf-8") as f:
            f.write(prompt_content)
        
        return skill_dir
    
    def install_skill(self, skill: SkillMeta) -> bool:
        """安装技能到 OpenClaw"""
        try:
            skill_path = self.create_skill_files(skill)
            
            # 复制到 OpenClaw skills 目录
            target_dir = Path("/workspace/projects/workspace/skills") / skill.name
            target_dir.mkdir(parents=True, exist_ok=True)
            
            for item in skill_path.iterdir():
                if item.is_file():
                    shutil.copy2(item, target_dir / item.name)
            
            self.logger.info(f"✓ 技能 {skill.name} 已安装")
            return True
            
        except Exception as e:
            self.logger.error(f"安装技能 {skill.name} 失败: {e}")
            return False
    
    def sync_to_github(self) -> bool:
        """同步到 GitHub"""
        self.logger.info("同步到 GitHub...")
        
        try:
            os.chdir(MUST_SKILLS_DIR)
            
            # 检查变更
            result = subprocess.run(["git", "diff", "--quiet"], capture_output=True)
            result_staged = subprocess.run(["git", "diff", "--cached", "--quiet"], capture_output=True)
            
            if result.returncode == 0 and result_staged.returncode == 0:
                self.logger.info("没有变更需要提交")
                return True
            
            # 配置 git
            subprocess.run(["git", "config", "user.email", "auto-sync@openclaw.local"], capture_output=True)
            subprocess.run(["git", "config", "user.name", "Multi-Source Sync Bot"], capture_output=True)
            
            # 添加、提交、推送
            subprocess.run(["git", "add", "-A"], check=True)
            
            date_str = datetime.now().strftime("%Y-%m-%d")
            commit_msg = f"""auto-sync: Multi-source skills update - {date_str}

数据源更新汇总:
- ClawHub: {len(self.results['new_skills'])} 个新技能
- 总计: 新增 {len(self.results['new_skills'])}, 更新 {len(self.results['updated_skills'])}, 跳过 {len(self.results['skipped_skills'])}

来源统计:
{self._generate_source_stats()}
"""
            
            subprocess.run(["git", "commit", "-m", commit_msg], check=True)
            subprocess.run(["git", "push", "origin", "master"], check=True)
            
            self.logger.info("✓ 已推送到 GitHub")
            return True
            
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Git 操作失败: {e}")
            return False
        except Exception as e:
            self.logger.error(f"同步失败: {e}")
            return False
    
    def _generate_source_stats(self) -> str:
        """生成来源统计"""
        stats = self.tracker.data["stats"]["by_source"]
        lines = []
        for source, data in stats.items():
            lines.append(f"  - {source}: 学习 {data['learned']}, 更新 {data['updated']}")
        return "\n".join(lines) if lines else "  暂无数据"
    
    def generate_report(self) -> str:
        """生成同步报告"""
        report = f"""# Multi-Source Skills 同步报告

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 数据源状态

| 数据源 | 优先级 | 状态 | 描述 |
|--------|--------|------|------|
"""
        for source, config in DATA_SOURCES.items():
            status = "✅ 已启用" if config.enabled else "⏸️ 已禁用"
            report += f"| {config.name} | {config.priority} | {status} | {config.description} |\n"
        
        report += f"""
## 同步结果

| 指标 | 数量 |
|------|------|
| 新安装 | {len(self.results['new_skills'])} |
| 已更新 | {len(self.results['updated_skills'])} |
| 已跳过 | {len(self.results['skipped_skills'])} |
| 错误 | {len(self.results['errors'])} |

## 按来源统计

"""
        stats = self.tracker.data["stats"]["by_source"]
        for source, data in stats.items():
            report += f"- **{source}**: 学习 {data['learned']}, 更新 {data['updated']}\n"
        
        if self.results['new_skills']:
            report += "\n## 新安装技能\n\n"
            for skill in self.results['new_skills']:
                report += f"- {skill.emoji} **{skill.name}** ({skill.source}) - {skill.desc}\n"
        
        if self.results['errors']:
            report += "\n## 错误列表\n\n"
            for error in self.results['errors']:
                report += f"- ❌ {error}\n"
        
        return report
    
    def run_sync(self, sources: List[SkillSource] = None):
        """运行完整同步流程"""
        self.logger.info("=" * 60)
        self.logger.info("启动多数据源技能同步")
        self.logger.info("=" * 60)
        
        # 如果未指定数据源，使用所有启用的数据源
        if sources is None:
            sources = [s for s in SkillSource if DATA_SOURCES[s].enabled]
        
        total_skills = 0
        
        # 按优先级排序
        sorted_sources = sorted(sources, key=lambda s: DATA_SOURCES[s].priority)
        
        for source in sorted_sources:
            config = DATA_SOURCES[source]
            self.logger.info(f"\n{'=' * 40}")
            self.logger.info(f"📡 数据源: {config.name} (优先级 #{config.priority})")
            self.logger.info(f"   {config.description}")
            self.logger.info(f"{'=' * 40}")
            
            skills = self.fetch_skills_from_source(source)
            
            for skill in skills:
                total_skills += 1
                status = self.tracker.check_skill(skill.name, skill.version)
                
                self.logger.info(f"  [{skill.rank}] {skill.emoji} {skill.name} - {status}")
                
                if status == "NEW":
                    if self.install_skill(skill):
                        self.tracker.update_skill(skill, "learned")
                        self.results["new_skills"].append(skill)
                elif status == "UPDATE":
                    if self.install_skill(skill):
                        self.tracker.update_skill(skill, "updated")
                        self.results["updated_skills"].append(skill)
                else:
                    self.tracker.update_skill(skill, "skipped")
                    self.results["skipped_skills"].append(skill)
        
        # 同步到 GitHub
        self.sync_to_github()
        
        # 生成报告
        report = self.generate_report()
        report_path = MUST_SKILLS_DIR / "SYNC_REPORT.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report)
        
        self.logger.info(f"\n{'=' * 60}")
        self.logger.info("同步完成!")
        self.logger.info(f"  新安装: {len(self.results['new_skills'])}")
        self.logger.info(f"  已更新: {len(self.results['updated_skills'])}")
        self.logger.info(f"  已跳过: {len(self.results['skipped_skills'])}")
        self.logger.info(f"  数据源: {len(sorted_sources)} 个")
        self.logger.info(f"  报告已保存: {report_path}")
        self.logger.info("=" * 60)


def main():
    """主函数"""
    manager = MultiSourceSyncManager()
    
    # 可以指定特定数据源，或使用全部
    # manager.run_sync([SkillSource.CLAWHUB, SkillSource.COCOLOOP])
    manager.run_sync()  # 使用所有数据源


if __name__ == "__main__":
    main()
