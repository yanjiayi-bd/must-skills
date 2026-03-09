#!/usr/bin/env python3
"""
Smart Memory - Vector-based semantic memory system for OpenClaw
简化版 - 不依赖 sqlite-vec，纯 Python 实现
"""

import sqlite3
import json
import hashlib
import math
from datetime import datetime
from typing import List, Dict, Optional
import os


class SimpleEmbedder:
    """轻量级嵌入器，无需额外模型下载"""
    
    def __init__(self, dim: int = 128):
        self.dim = dim
        
    def embed(self, text: str) -> List[float]:
        """生成文本的向量表示 - 使用字符 n-gram"""
        text = text.lower().strip()
        vec = [0.0] * self.dim
        
        # 字符 n-gram 哈希
        for i in range(len(text) - 2):
            ngram = text[i:i+3]
            idx = hash(ngram) % self.dim
            vec[idx] += 1.0
            
        # 归一化
        norm = sum(x*x for x in vec) ** 0.5
        if norm > 0:
            vec = [x/norm for x in vec]
        return vec
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """计算余弦相似度"""
        dot = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = sum(a * a for a in vec1) ** 0.5
        norm2 = sum(b * b for b in vec2) ** 0.5
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)


class MemoryStore:
    """向量记忆存储 - 简化版"""
    
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_path = os.environ.get(
                "SMART_MEMORY_DB", 
                "/workspace/projects/workspace/memory/vector.db"
            )
        
        self.db_path = db_path
        self.embedder = SimpleEmbedder(dim=128)
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.db = sqlite3.connect(self.db_path)
        
        # 创建记忆表 - 向量以 JSON 存储
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                memory_id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                embedding TEXT NOT NULL,  -- JSON array
                category TEXT DEFAULT 'fact',
                source TEXT DEFAULT 'manual',
                created_at TEXT,
                importance INTEGER DEFAULT 1
            )
        """)
        
        # 创建索引
        self.db.execute("CREATE INDEX IF NOT EXISTS idx_category ON memories(category)")
        self.db.execute("CREATE INDEX IF NOT EXISTS idx_created ON memories(created_at)")
        self.db.commit()
    
    def add(self, content: str, category: str = "fact", source: str = "manual") -> str:
        """添加记忆"""
        memory_id = hashlib.md5(f"{content}:{datetime.now().isoformat()}".encode()).hexdigest()[:16]
        created_at = datetime.now().isoformat()
        embedding = self.embedder.embed(content)
        
        self.db.execute("""
            INSERT INTO memories (memory_id, content, embedding, category, source, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (memory_id, content, json.dumps(embedding), category, source, created_at))
        
        self.db.commit()
        return memory_id
    
    def search(self, query: str, top_k: int = 5, category: Optional[str] = None) -> List[Dict]:
        """语义搜索记忆"""
        query_vec = self.embedder.embed(query)
        
        # 从数据库获取候选
        if category:
            rows = self.db.execute(
                "SELECT memory_id, content, category, source, created_at, embedding FROM memories WHERE category = ?",
                (category,)
            )
        else:
            rows = self.db.execute(
                "SELECT memory_id, content, category, source, created_at, embedding FROM memories"
            )
        
        # 计算相似度并排序
        results = []
        for row in rows:
            memory_vec = json.loads(row[5])
            similarity = self.embedder.cosine_similarity(query_vec, memory_vec)
            results.append({
                "memory_id": row[0],
                "content": row[1],
                "category": row[2],
                "source": row[3],
                "created_at": row[4],
                "similarity": similarity
            })
        
        # 按相似度排序并返回 top_k
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]
    
    def get_stats(self) -> Dict:
        """获取记忆统计"""
        total = self.db.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
        by_category = {}
        for row in self.db.execute("SELECT category, COUNT(*) FROM memories GROUP BY category"):
            by_category[row[0]] = row[1]
        
        return {
            "total_memories": total,
            "by_category": by_category,
            "db_path": self.db_path
        }
    
    def delete(self, memory_id: str) -> bool:
        """删除记忆"""
        cursor = self.db.execute("DELETE FROM memories WHERE memory_id = ?", (memory_id,))
        self.db.commit()
        return cursor.rowcount > 0
    
    def close(self):
        """关闭数据库"""
        self.db.close()


if __name__ == "__main__":
    # 测试
    store = MemoryStore()
    
    # 添加测试记忆
    store.add("Jesse 喜欢喝咖啡，不喜欢太甜的", category="preference", source="manual")
    store.add("Jesse 在北京做 AI 相关工作", category="fact", source="manual")
    store.add("每周五 15:00 要生成周复盘报告", category="task", source="manual")
    
    # 搜索测试
    print("=== 搜索 'Jesse 喜欢什么饮料' ===")
    results = store.search("Jesse 喜欢什么饮料", top_k=3)
    for r in results:
        print(f"[{r['similarity']:.3f}] {r['content']} ({r['category']})")
    
    print("\n=== 统计 ===")
    print(store.get_stats())
    
    store.close()
