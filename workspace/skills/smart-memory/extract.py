#!/usr/bin/env python3
"""
自动记忆提取 - 从对话中提取关键信息
"""

import argparse
import re
from datetime import datetime
from smart_memory import MemoryStore


def extract_facts(text: str) -> list:
    """从文本中提取事实性信息"""
    facts = []
    
    # 模式1: "X 是 Y" / "X 喜欢 Y" / "X 在 Y"
    patterns = [
        r'([\u4e00-\u9fa5\w\s]+?)(?:喜欢|爱|偏好|习惯)([\u4e00-\u9fa5\w\s]+)',
        r'([\u4e00-\u9fa5\w\s]+?)(?:是|在|来自|负责|做)([\u4e00-\u9fa5\w\s]+)',
        r'([\u4e00-\u9fa5\w\s]+?)(?:需要|应该|必须|计划)([\u4e00-\u9fa5\w\s]+)',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            if isinstance(match, tuple):
                subject, predicate = match
                fact = f"{subject.strip()} {predicate.strip()}"
                if len(fact) > 5 and len(fact) < 100:
                    facts.append({
                        "content": fact,
                        "category": "fact",
                        "confidence": 0.7
                    })
    
    return facts


def extract_preferences(text: str) -> list:
    """提取偏好信息"""
    preferences = []
    
    # 喜欢/不喜欢模式
    like_pattern = r'([\u4e00-\u9fa5\w\s]+?)(?:喜欢|偏好|倾向于)([\u4e00-\u9fa5\w\s]+)'
    dislike_pattern = r'([\u4e00-\u9fa5\w\s]+?)(?:不喜欢|讨厌|反感)([\u4e00-\u9fa5\w\s]+)'
    
    for match in re.findall(like_pattern, text):
        preferences.append({
            "content": f"{match[0].strip()} 喜欢 {match[1].strip()}",
            "category": "preference",
            "confidence": 0.8
        })
    
    for match in re.findall(dislike_pattern, text):
        preferences.append({
            "content": f"{match[0].strip()} 不喜欢 {match[1].strip()}",
            "category": "preference",
            "confidence": 0.8
        })
    
    return preferences


def extract_tasks(text: str) -> list:
    """提取任务/待办信息"""
    tasks = []
    
    # 时间相关模式
    time_patterns = [
        r'([\u4e00-\u9fa5\w\s]+?)(?:在|于)(\d{1,2}[:\:]\d{2})(?:要|需要|得|必须)?([\u4e00-\u9fa5\w\s]+)',
        r'(?:明天|后天|下周|今天)(?:要|需要|得)?([\u4e00-\u9fa5\w\s]+)',
        r'(?:记得|别忘了|注意)([\u4e00-\u9fa5\w\s]+)',
    ]
    
    for pattern in time_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            if isinstance(match, tuple):
                content = " ".join(m.strip() for m in match if m.strip())
            else:
                content = match.strip()
            
            if len(content) > 3:
                tasks.append({
                    "content": content,
                    "category": "task",
                    "confidence": 0.6
                })
    
    return tasks


def process_conversation(text: str, min_confidence: float = 0.6) -> list:
    """处理对话文本，提取所有记忆"""
    all_memories = []
    
    # 分段处理
    segments = re.split(r'[。！？\n]+', text)
    
    for segment in segments:
        segment = segment.strip()
        if len(segment) < 5:
            continue
        
        # 提取各类信息
        facts = extract_facts(segment)
        preferences = extract_preferences(segment)
        tasks = extract_tasks(segment)
        
        all_memories.extend(facts)
        all_memories.extend(preferences)
        all_memories.extend(tasks)
    
    # 按置信度过滤
    all_memories = [m for m in all_memories if m["confidence"] >= min_confidence]
    
    # 去重（简单字符串匹配）
    seen = set()
    unique_memories = []
    for m in all_memories:
        key = m["content"][:30]  # 前30字符作为去重键
        if key not in seen:
            seen.add(key)
            unique_memories.append(m)
    
    return unique_memories


def save_to_file(memories: list, output_path: str):
    """保存到 markdown 文件"""
    with open(output_path, "a", encoding="utf-8") as f:
        f.write(f"\n## 自动提取记忆 {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
        for m in memories:
            emoji = {"fact": "📌", "preference": "💚", "task": "📋"}.get(m["category"], "📝")
            f.write(f"- {emoji} **{m['category']}**: {m['content']}\n")
        f.write("\n")


def save_to_vector_db(memories: list, db_path: str = None):
    """保存到向量数据库"""
    store = MemoryStore(db_path)
    for m in memories:
        store.add(
            content=m["content"],
            category=m["category"],
            source="auto-extracted"
        )
    store.close()
    print(f"✅ 已保存 {len(memories)} 条记忆到向量数据库")


def main():
    parser = argparse.ArgumentParser(description="自动提取对话中的记忆")
    parser.add_argument("--input", "-i", help="输入文件路径")
    parser.add_argument("--output", "-o", help="输出 markdown 文件路径")
    parser.add_argument("--db", "-d", action="store_true", help="同时保存到向量数据库")
    parser.add_argument("--text", "-t", help="直接输入文本")
    parser.add_argument("--min-confidence", "-c", type=float, default=0.6, 
                        help="最小置信度 (0-1)")
    
    args = parser.parse_args()
    
    # 获取输入文本
    if args.text:
        text = args.text
    elif args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        print("请提供 --input 文件或 --text 文本")
        return
    
    # 提取记忆
    print("🔍 正在提取记忆...")
    memories = process_conversation(text, args.min_confidence)
    
    if not memories:
        print("ℹ️ 未提取到高置信度记忆")
        return
    
    print(f"\n📝 提取到 {len(memories)} 条记忆:\n")
    for m in memories:
        emoji = {"fact": "📌", "preference": "💚", "task": "📋"}.get(m["category"], "📝")
        print(f"  {emoji} [{m['category']}] {m['content']} (置信度: {m['confidence']:.2f})")
    
    # 保存到文件
    if args.output:
        save_to_file(memories, args.output)
        print(f"\n✅ 已保存到 {args.output}")
    
    # 保存到向量数据库
    if args.db:
        save_to_vector_db(memories)


if __name__ == "__main__":
    main()
