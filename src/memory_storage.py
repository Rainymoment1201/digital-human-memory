"""
记忆存储模块
使用 SQLite + 向量数据库实现
"""

import sqlite3
import json
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path
import numpy as np


class MemoryStorage:
    """记忆存储管理"""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.db_path = data_dir / "memories.db"
        self.vector_db_path = data_dir / "vectors.npy"

        # 初始化数据库
        self._init_database()

    def _init_database(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 创建记忆表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                content TEXT NOT NULL,

                -- 核心属性
                weight REAL NOT NULL,
                created_at TEXT NOT NULL,
                last_accessed TEXT NOT NULL,
                access_count INTEGER DEFAULT 0,

                -- 元数据
                entities TEXT,  -- JSON array
                emotion TEXT,
                tags TEXT,  -- JSON array

                -- 压缩状态
                is_compressed INTEGER DEFAULT 0,
                compression_level INTEGER DEFAULT 0,
                original_content TEXT,

                -- 7维评估分数
                dimension_scores TEXT,  -- JSON object

                -- 向量索引
                embedding_index INTEGER,

                -- 索引
                UNIQUE(id)
            )
        """)

        # 创建索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_id ON memories(user_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_weight ON memories(weight DESC)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_last_accessed ON memories(last_accessed DESC)
        """)

        conn.commit()
        conn.close()

    def generate_id(self) -> str:
        """生成唯一ID"""
        return str(uuid.uuid4())

    def save_memory(self, memory) -> bool:
        """保存记忆"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 保存向量
            embedding_index = self._save_embedding(memory.embedding) if memory.embedding else -1

            cursor.execute("""
                INSERT INTO memories (
                    id, user_id, content, weight, created_at, last_accessed,
                    access_count, entities, emotion, tags, is_compressed,
                    compression_level, original_content, dimension_scores, embedding_index
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                memory.id,
                memory.user_id,
                memory.content,
                memory.weight,
                memory.created_at,
                memory.last_accessed,
                memory.access_count,
                json.dumps(memory.entities, ensure_ascii=False),
                memory.emotion,
                json.dumps(memory.tags, ensure_ascii=False),
                1 if memory.is_compressed else 0,
                memory.compression_level,
                memory.original_content,
                json.dumps(memory.dimension_scores, ensure_ascii=False),
                embedding_index
            ))

            conn.commit()
            conn.close()
            return True

        except Exception as e:
            print(f"保存记忆失败: {e}")
            return False

    def get_memory(self, memory_id: str, user_id: str):
        """获取单条记忆"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM memories WHERE id = ? AND user_id = ?
        """, (memory_id, user_id))

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return self._row_to_memory(row)

    def get_user_memories(self, user_id: str, limit: int = None) -> List:
        """获取用户所有记忆"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = "SELECT * FROM memories WHERE user_id = ? ORDER BY weight DESC, last_accessed DESC"
        if limit:
            query += f" LIMIT {limit}"

        cursor.execute(query, (user_id,))
        rows = cursor.fetchall()
        conn.close()

        return [self._row_to_memory(row) for row in rows]

    def update_memory(self, memory) -> bool:
        """更新记忆"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 更新向量
            if memory.embedding:
                self._update_embedding(memory.embedding_index, memory.embedding)

            cursor.execute("""
                UPDATE memories SET
                    content = ?,
                    weight = ?,
                    last_accessed = ?,
                    access_count = ?,
                    entities = ?,
                    emotion = ?,
                    tags = ?,
                    is_compressed = ?,
                    compression_level = ?,
                    original_content = ?,
                    dimension_scores = ?
                WHERE id = ? AND user_id = ?
            """, (
                memory.content,
                memory.weight,
                memory.last_accessed,
                memory.access_count,
                json.dumps(memory.entities, ensure_ascii=False),
                memory.emotion,
                json.dumps(memory.tags, ensure_ascii=False),
                1 if memory.is_compressed else 0,
                memory.compression_level,
                memory.original_content,
                json.dumps(memory.dimension_scores, ensure_ascii=False),
                memory.id,
                memory.user_id
            ))

            conn.commit()
            conn.close()
            return True

        except Exception as e:
            print(f"更新记忆失败: {e}")
            return False

    def delete_memory(self, memory_id: str, user_id: str) -> bool:
        """删除记忆"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM memories WHERE id = ? AND user_id = ?
            """, (memory_id, user_id))

            deleted = cursor.rowcount > 0
            conn.commit()
            conn.close()

            return deleted

        except Exception as e:
            print(f"删除记忆失败: {e}")
            return False

    def update_access(self, memory_id: str, user_id: str):
        """更新访问记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE memories
            SET last_accessed = ?, access_count = access_count + 1
            WHERE id = ? AND user_id = ?
        """, (datetime.now().isoformat(), memory_id, user_id))

        conn.commit()
        conn.close()

    async def search(self, user_id: str, query: str, limit: int = 10) -> List:
        """
        搜索记忆
        支持关键词搜索和语义搜索（如果有 embedding）
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 简单关键词搜索
        cursor.execute("""
            SELECT * FROM memories
            WHERE user_id = ? AND content LIKE ?
            ORDER BY weight DESC
            LIMIT ?
        """, (user_id, f"%{query}%", limit))

        rows = cursor.fetchall()
        conn.close()

        results = [self._row_to_memory(row) for row in rows]

        # TODO: 如果有 embedding，使用向量相似度搜索

        return results

    def get_stats(self, user_id: str) -> Dict[str, Any]:
        """获取统计信息"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 总记忆数
        cursor.execute("SELECT COUNT(*) FROM memories WHERE user_id = ?", (user_id,))
        total_count = cursor.fetchone()[0]

        # 按权重分布
        cursor.execute("""
            SELECT
                COUNT(CASE WHEN weight >= 0.90 THEN 1 END) as core,
                COUNT(CASE WHEN weight >= 0.70 AND weight < 0.90 THEN 1 END) as high,
                COUNT(CASE WHEN weight >= 0.50 AND weight < 0.70 THEN 1 END) as medium,
                COUNT(CASE WHEN weight < 0.50 THEN 1 END) as low
            FROM memories WHERE user_id = ?
        """, (user_id,))
        weight_dist = cursor.fetchone()

        # 压缩统计
        cursor.execute("""
            SELECT COUNT(*) FROM memories
            WHERE user_id = ? AND is_compressed = 1
        """, (user_id,))
        compressed_count = cursor.fetchone()[0]

        # 最近活跃
        seven_days_ago = (datetime.now() - timedelta(days=7)).isoformat()
        cursor.execute("""
            SELECT COUNT(*) FROM memories
            WHERE user_id = ? AND last_accessed > ?
        """, (user_id, seven_days_ago))
        active_count = cursor.fetchone()[0]

        conn.close()

        return {
            "total_memories": total_count,
            "weight_distribution": {
                "core": weight_dist[0],  # ≥0.90
                "high": weight_dist[1],  # 0.70-0.90
                "medium": weight_dist[2],  # 0.50-0.70
                "low": weight_dist[3]  # <0.50
            },
            "compressed_count": compressed_count,
            "active_last_7_days": active_count,
            "compression_rate": f"{compressed_count / total_count * 100:.1f}%" if total_count > 0 else "0%"
        }

    def get_all_users(self) -> List[str]:
        """获取所有用户ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT DISTINCT user_id FROM memories")
        users = [row[0] for row in cursor.fetchall()]

        conn.close()
        return users

    async def decay_weights(self, user_id: str):
        """权重衰减"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 获取需要衰减的记忆（权重 < 0.90）
        cursor.execute("""
            SELECT id, weight FROM memories
            WHERE user_id = ? AND weight < 0.90
        """, (user_id,))

        rows = cursor.fetchall()

        for memory_id, weight in rows:
            # 根据当前权重确定衰减率
            if weight >= 0.75:
                decay_rate = 0.001  # 0.1% per day
            elif weight >= 0.55:
                decay_rate = 0.01  # 1% per day
            elif weight >= 0.30:
                decay_rate = 0.05  # 5% per day
            else:
                decay_rate = 0.20  # 20% per day

            new_weight = max(weight * (1 - decay_rate), 0.0)

            cursor.execute("""
                UPDATE memories SET weight = ? WHERE id = ?
            """, (new_weight, memory_id))

        conn.commit()
        conn.close()

    def _row_to_memory(self, row):
        """将数据库行转换为 Memory 对象"""
        from .memory_mcp_server import Memory

        return Memory(
            id=row[0],
            user_id=row[1],
            content=row[2],
            weight=row[3],
            created_at=row[4],
            last_accessed=row[5],
            access_count=row[6],
            entities=json.loads(row[7]) if row[7] else [],
            emotion=row[8] or "",
            tags=json.loads(row[9]) if row[9] else [],
            is_compressed=bool(row[10]),
            compression_level=row[11],
            original_content=row[12] or "",
            dimension_scores=json.loads(row[13]) if row[13] else {},
            embedding=None  # 需要时再加载
        )

    def _save_embedding(self, embedding: List[float]) -> int:
        """保存向量（简单实现，实际应该用专门的向量数据库）"""
        # TODO: 使用 FAISS 或 Qdrant 等向量数据库
        return -1

    def _update_embedding(self, index: int, embedding: List[float]):
        """更新向量"""
        # TODO: 实现向量更新
        pass
