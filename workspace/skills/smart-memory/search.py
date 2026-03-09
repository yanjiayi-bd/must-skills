#!/usr/bin/env python3
"""
记忆检索工具 - 用于 OpenClaw 中搜索记忆
"""

import argparse
import json
from smart_memory import MemoryStore


def main():
    parser = argparse.ArgumentParser(description="检索智能记忆")
    parser.add_argument("query", help="搜索关键词")
    parser.add_argument("-n", "--top-k", type=int, default=5, help="返回结果数")
    parser.add_argument("-c", "--category", help="按类别过滤 (fact/preference/task/event)")
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")
    parser.add_argument("--db", help="数据库路径")
    
    args = parser.parse_args()
    
    store = MemoryStore(args.db)
    results = store.search(args.query, top_k=args.top_k, category=args.category)
    
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        if not results:
            print("未找到相关记忆")
            return
        
        print(f"🔍 '{args.query}' 的搜索结果:\n")
        for i, r in enumerate(results, 1):
            emoji = {"fact": "📌", "preference": "💚", "task": "📋", "event": "📅"}.get(r["category"], "📝")
            print(f"{i}. {emoji} {r['content']}")
            print(f"   类别: {r['category']} | 相似度: {r['similarity']:.3f} | 来源: {r['source']}")
            print()
    
    store.close()


if __name__ == "__main__":
    main()
