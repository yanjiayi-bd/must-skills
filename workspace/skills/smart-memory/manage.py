#!/usr/bin/env python3
"""
记忆管理工具 - 添加、删除、查看记忆
"""

import argparse
import json
from smart_memory import MemoryStore


def main():
    parser = argparse.ArgumentParser(description="管理智能记忆")
    subparsers = parser.add_subparsers(dest="command", help="命令")
    
    # add 命令
    add_parser = subparsers.add_parser("add", help="添加记忆")
    add_parser.add_argument("content", help="记忆内容")
    add_parser.add_argument("-c", "--category", default="fact", 
                           choices=["fact", "preference", "task", "event"],
                           help="记忆类别")
    add_parser.add_argument("-s", "--source", default="manual", help="来源")
    
    # list 命令
    list_parser = subparsers.add_parser("list", help="列出记忆")
    list_parser.add_argument("-c", "--category", help="按类别过滤")
    list_parser.add_argument("-n", "--limit", type=int, default=20, help="数量限制")
    
    # stats 命令
    stats_parser = subparsers.add_parser("stats", help="统计信息")
    
    # delete 命令
    delete_parser = subparsers.add_parser("delete", help="删除记忆")
    delete_parser.add_argument("memory_id", help="记忆ID")
    
    # 通用参数
    parser.add_argument("--db", help="数据库路径")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    store = MemoryStore(args.db)
    
    if args.command == "add":
        memory_id = store.add(args.content, category=args.category, source=args.source)
        print(f"✅ 已添加记忆 (ID: {memory_id})")
        
    elif args.command == "list":
        # 简单列出最近的记忆
        db = store.db
        if args.category:
            rows = db.execute(
                "SELECT memory_id, content, category, created_at FROM memory_meta WHERE category = ? ORDER BY created_at DESC LIMIT ?",
                (args.category, args.limit)
            )
        else:
            rows = db.execute(
                "SELECT memory_id, content, category, created_at FROM memory_meta ORDER BY created_at DESC LIMIT ?",
                (args.limit,)
            )
        
        print(f"\n最近{' ' + args.category if args.category else ''} 记忆:\n")
        for row in rows:
            emoji = {"fact": "📌", "preference": "💚", "task": "📋", "event": "📅"}.get(row[2], "📝")
            print(f"{emoji} {row[1][:60]}{'...' if len(row[1]) > 60 else ''}")
            print(f"   ID: {row[0]} | 类别: {row[2]} | 时间: {row[3]}")
            print()
            
    elif args.command == "stats":
        stats = store.get_stats()
        print(f"\n📊 记忆统计:\n")
        print(f"总记忆数: {stats['total_memories']}")
        print(f"数据库: {stats['db_path']}")
        if stats['by_category']:
            print(f"\n按类别分布:")
            for cat, count in stats['by_category'].items():
                emoji = {"fact": "📌", "preference": "💚", "task": "📋", "event": "📅"}.get(cat, "📝")
                print(f"  {emoji} {cat}: {count}")
                
    elif args.command == "delete":
        if store.delete(args.memory_id):
            print(f"✅ 已删除记忆 {args.memory_id}")
        else:
            print(f"❌ 未找到记忆 {args.memory_id}")
    
    store.close()


if __name__ == "__main__":
    main()
