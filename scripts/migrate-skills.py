#!/usr/bin/env python3
"""
Migrate skills to new universal format with Claude Code support.
"""

import json
import os
from pathlib import Path

SKILLS_DIR = Path("skills")

def update_skill_json(skill_dir: Path, category: str):
    """Update skill.json with new universal format."""
    skill_json = skill_dir / "skill.json"
    if not skill_json.exists():
        return

    with open(skill_json) as f:
        data = json.load(f)

    # Get description from prompt.md if available
    prompt_file = skill_dir / "prompt.md"
    description = data.get("description", "")
    if prompt_file.exists():
        with open(prompt_file) as f:
            first_line = f.readline().strip()
            if first_line.startswith("# "):
                description = first_line[2:]

    # Create new format
    new_data = {
        "name": data.get("name", skill_dir.name),
        "version": data.get("version", "1.0.0"),
        "description": description,
        "author": "must-skills",
        "license": data.get("license", "MIT"),
        "type": "skill",
        "category": category,
        "tags": [category] + [t for t in data.get("tags", []) if t not in ["auto-sync", "source-clawhub", "top-skills"]],
        "agents": {
            "claude-code": {
                "compatible": True,
                "entry": "claude-code/CLAUDE.md"
            },
            "codex": {
                "compatible": True,
                "entry": "prompt.md"
            },
            "openclaw": {
                "compatible": True,
                "entry": "prompt.md"
            }
        },
        "entry": {
            "default": "prompt.md"
        }
    }

    with open(skill_json, "w") as f:
        json.dump(new_data, f, indent=2, ensure_ascii=False)
    print(f"Updated: {skill_json}")

def create_claude_md(skill_dir: Path, category: str):
    """Create CLAUDE.md for Claude Code compatibility."""
    claude_dir = skill_dir / "claude-code"
    claude_dir.mkdir(exist_ok=True)

    claude_md = claude_dir / "CLAUDE.md"

    # Read prompt.md to extract content
    prompt_file = skill_dir / "prompt.md"
    content = ""
    if prompt_file.exists():
        with open(prompt_file) as f:
            content = f.read()

    # Extract role/title
    title = skill_dir.name.replace("-", " ").title()
    if content.startswith("# "):
        title = content.split("\n")[0][2:]

    # Create CLAUDE.md content
    claude_content = f"""# {title} Skill

## 角色

{get_role_description(category, skill_dir.name)}

## 核心能力

{extract_capabilities(content)}

## 使用方式

{extract_usage(content)}

## 注意事项

{extract_notes(content)}
"""

    with open(claude_md, "w") as f:
        f.write(claude_content)
    print(f"Created: {claude_md}")

def get_role_description(category: str, skill_name: str) -> str:
    """Get role description based on category."""
    descriptions = {
        "coding": f"你是专业的 {skill_name.replace('-', ' ')} 开发者，专注于高质量代码和最佳实践。",
        "productivity": f"你是效率工具专家，帮助用户提升工作效率和任务管理。",
        "data": f"你是数据专家，专注于数据处理、分析和可视化。",
        "media": f"你是多媒体处理专家，专注于音视频和图像处理。",
        "content": f"你是内容创作专家，专注于高质量文案和内容生成。",
        "agent-core": f"你是 AI 代理核心能力专家，专注于代理系统优化和安全。",
        "social": f"你是社交媒体专家，专注于平台内容策略和运营。",
        "education": f"你是教育专家，专注于学习路径规划和课件制作。",
    }
    return descriptions.get(category, f"你是 {skill_name.replace('-', ' ')} 专家。")

def extract_capabilities(content: str) -> str:
    """Extract capabilities from prompt content."""
    lines = content.split("\n")
    capabilities = []
    in_features = False

    for line in lines:
        if "特点" in line or "功能" in line or "Features" in line or "## 任务" in line:
            in_features = True
            continue
        if in_features and line.startswith("-"):
            capabilities.append(line.strip())
        elif in_features and line.startswith("## "):
            break

    if capabilities:
        return "\n".join(capabilities[:5])
    return "- 专业领域知识\n- 高质量输出\n- 最佳实践指导"

def extract_usage(content: str) -> str:
    """Extract usage from prompt content."""
    if "## 使用" in content or "## Usage" in content:
        return "根据用户需求提供相应的专业服务和输出。"
    return "根据用户提供的信息，直接开始工作。"

def extract_notes(content: str) -> str:
    """Extract notes from prompt content."""
    if "## 避免" in content or "## 最佳实践" in content:
        return "遵循最佳实践，避免常见陷阱。"
    return "保持专业性和准确性。"

def main():
    for category_dir in SKILLS_DIR.iterdir():
        if not category_dir.is_dir():
            continue

        category = category_dir.name
        for skill_dir in category_dir.iterdir():
            if not skill_dir.is_dir():
                continue

            print(f"\nProcessing: {category}/{skill_dir.name}")
            update_skill_json(skill_dir, category)
            create_claude_md(skill_dir, category)

if __name__ == "__main__":
    main()
