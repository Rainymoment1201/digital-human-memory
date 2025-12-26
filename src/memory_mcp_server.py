"""
数字人记忆系统 - MCP Server 主文件
基于完全动态加载的记忆管理架构
"""

import asyncio
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

# MCP SDK imports
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# 内部模块
from .memory_storage import MemoryStorage
from .memory_evaluator import MemoryEvaluator
from .memory_loader import MemoryLoader
from .memory_compressor import MemoryCompressor
from .conflict_resolver import ConflictResolver


@dataclass
class Memory:
    """记忆数据结构"""
    id: str
    user_id: str
    content: str

    # 核心属性
    weight: float  # 0.0-1.0
    created_at: str
    last_accessed: str
    access_count: int

    # 元数据
    embedding: Optional[List[float]] = None
    entities: List[str] = None
    emotion: str = ""
    tags: List[str] = None

    # 压缩状态
    is_compressed: bool = False
    compression_level: int = 0  # 0=原始, 1-3=压缩级别
    original_content: str = ""  # 压缩前的原始内容

    # 7维评估分数
    dimension_scores: Dict[str, float] = None

    def __post_init__(self):
        if self.entities is None:
            self.entities = []
        if self.tags is None:
            self.tags = []
        if self.dimension_scores is None:
            self.dimension_scores = {}


class MemoryMCPServer:
    """数字人记忆系统 MCP Server"""

    def __init__(self, data_dir: str = "./memory_data"):
        self.server = Server("digital-human-memory")
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # 初始化各个组件
        self.storage = MemoryStorage(self.data_dir)
        self.evaluator = MemoryEvaluator()
        self.loader = MemoryLoader(self.storage)
        self.compressor = MemoryCompressor()
        self.conflict_resolver = ConflictResolver()

        # 注册工具
        self._register_tools()

    def _register_tools(self):
        """注册 MCP Tools"""

        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            return [
                Tool(
                    name="process_conversation",
                    description="处理一轮对话，自动提取记忆、评估重要性、检测冲突",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "用户ID"
                            },
                            "user_input": {
                                "type": "string",
                                "description": "用户的输入消息"
                            },
                            "ai_response": {
                                "type": "string",
                                "description": "AI的回复"
                            },
                            "context": {
                                "type": "object",
                                "description": "对话上下文（情绪、话题等）",
                                "properties": {
                                    "emotion": {"type": "string"},
                                    "topics": {"type": "array", "items": {"type": "string"}}
                                }
                            }
                        },
                        "required": ["user_id", "user_input", "ai_response"]
                    }
                ),
                Tool(
                    name="load_memories",
                    description="为当前对话动态加载相关记忆",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "用户ID"
                            },
                            "current_input": {
                                "type": "string",
                                "description": "当前用户输入"
                            },
                            "token_budget": {
                                "type": "integer",
                                "description": "Token预算上限",
                                "default": 15000
                            }
                        },
                        "required": ["user_id", "current_input"]
                    }
                ),
                Tool(
                    name="search_memories",
                    description="搜索记忆（语义搜索或关键词搜索）",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "用户ID"
                            },
                            "query": {
                                "type": "string",
                                "description": "搜索查询"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "返回结果数量",
                                "default": 10
                            }
                        },
                        "required": ["user_id", "query"]
                    }
                ),
                Tool(
                    name="update_memory",
                    description="更新或修正一条记忆",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "memory_id": {
                                "type": "string",
                                "description": "记忆ID"
                            },
                            "new_content": {
                                "type": "string",
                                "description": "新的记忆内容"
                            },
                            "user_id": {
                                "type": "string",
                                "description": "用户ID"
                            }
                        },
                        "required": ["memory_id", "new_content", "user_id"]
                    }
                ),
                Tool(
                    name="delete_memory",
                    description="删除一条记忆",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "memory_id": {
                                "type": "string",
                                "description": "记忆ID"
                            },
                            "user_id": {
                                "type": "string",
                                "description": "用户ID"
                            }
                        },
                        "required": ["memory_id", "user_id"]
                    }
                ),
                Tool(
                    name="get_memory_stats",
                    description="获取用户的记忆统计信息",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "用户ID"
                            }
                        },
                        "required": ["user_id"]
                    }
                ),
                Tool(
                    name="compress_memories",
                    description="手动触发记忆压缩",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "用户ID"
                            }
                        },
                        "required": ["user_id"]
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict) -> List[TextContent]:
            """处理工具调用"""

            if name == "process_conversation":
                result = await self.process_conversation(
                    user_id=arguments["user_id"],
                    user_input=arguments["user_input"],
                    ai_response=arguments["ai_response"],
                    context=arguments.get("context", {})
                )
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

            elif name == "load_memories":
                result = await self.load_memories(
                    user_id=arguments["user_id"],
                    current_input=arguments["current_input"],
                    token_budget=arguments.get("token_budget", 15000)
                )
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

            elif name == "search_memories":
                result = await self.search_memories(
                    user_id=arguments["user_id"],
                    query=arguments["query"],
                    limit=arguments.get("limit", 10)
                )
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

            elif name == "update_memory":
                result = await self.update_memory(
                    memory_id=arguments["memory_id"],
                    new_content=arguments["new_content"],
                    user_id=arguments["user_id"]
                )
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

            elif name == "delete_memory":
                result = await self.delete_memory(
                    memory_id=arguments["memory_id"],
                    user_id=arguments["user_id"]
                )
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

            elif name == "get_memory_stats":
                result = await self.get_memory_stats(
                    user_id=arguments["user_id"]
                )
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

            elif name == "compress_memories":
                result = await self.compress_memories(
                    user_id=arguments["user_id"]
                )
                return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]

            else:
                raise ValueError(f"Unknown tool: {name}")

    async def process_conversation(
        self,
        user_id: str,
        user_input: str,
        ai_response: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        处理一轮对话
        1. 提取记忆
        2. 评估重要性
        3. 检测冲突
        4. 存储记忆
        """

        # 1. 提取记忆（使用纯 LLM）
        extracted_memories = await self.evaluator.extract_memories(
            user_input=user_input,
            ai_response=ai_response,
            context=context
        )

        if not extracted_memories:
            return {
                "success": True,
                "extracted_count": 0,
                "message": "没有发现值得记录的信息"
            }

        # 2. 评估重要性（7维评估）
        evaluated_memories = []
        for mem_content in extracted_memories:
            evaluation = await self.evaluator.evaluate_importance(
                content=mem_content,
                user_id=user_id
            )

            # 创建记忆对象
            memory = Memory(
                id=self.storage.generate_id(),
                user_id=user_id,
                content=mem_content,
                weight=evaluation["weight"],
                created_at=datetime.now().isoformat(),
                last_accessed=datetime.now().isoformat(),
                access_count=0,
                entities=evaluation.get("entities", []),
                emotion=evaluation.get("emotion", ""),
                tags=evaluation.get("tags", []),
                dimension_scores=evaluation.get("dimension_scores", {})
            )

            evaluated_memories.append(memory)

        # 3. 检测冲突
        conflicts = []
        for memory in evaluated_memories:
            conflict_result = await self.conflict_resolver.check_conflicts(
                new_memory=memory,
                existing_memories=self.storage.get_user_memories(user_id)
            )

            if conflict_result["has_conflict"]:
                conflicts.append(conflict_result)
                # 根据冲突类型处理
                await self.conflict_resolver.resolve_conflict(
                    conflict_result,
                    self.storage
                )

        # 4. 存储记忆
        stored_count = 0
        for memory in evaluated_memories:
            # 生成 embedding
            memory.embedding = await self.evaluator.get_embedding(memory.content)

            # 存储
            self.storage.save_memory(memory)
            stored_count += 1

        return {
            "success": True,
            "extracted_count": len(extracted_memories),
            "stored_count": stored_count,
            "conflicts_detected": len(conflicts),
            "conflicts": conflicts,
            "memories": [
                {
                    "id": m.id,
                    "content": m.content,
                    "weight": m.weight,
                    "dimension_scores": m.dimension_scores
                }
                for m in evaluated_memories
            ]
        }

    async def load_memories(
        self,
        user_id: str,
        current_input: str,
        token_budget: int = 15000
    ) -> Dict[str, Any]:
        """
        动态加载相关记忆
        """

        loaded_memories, stats = await self.loader.load_for_conversation(
            user_id=user_id,
            current_input=current_input,
            token_budget=token_budget
        )

        return {
            "success": True,
            "loaded_count": len(loaded_memories),
            "total_tokens": stats["total_tokens"],
            "token_budget": token_budget,
            "memories": [
                {
                    "id": m.id,
                    "content": m.content,
                    "weight": m.weight,
                    "loading_score": stats["scores"].get(m.id, 0),
                    "is_compressed": m.is_compressed
                }
                for m in loaded_memories
            ],
            "stats": stats
        }

    async def search_memories(
        self,
        user_id: str,
        query: str,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        搜索记忆
        """

        results = await self.storage.search(
            user_id=user_id,
            query=query,
            limit=limit
        )

        return {
            "success": True,
            "count": len(results),
            "memories": [
                {
                    "id": m.id,
                    "content": m.content,
                    "weight": m.weight,
                    "created_at": m.created_at,
                    "similarity": results[i].get("similarity", 0)
                }
                for i, m in enumerate(results)
            ]
        }

    async def update_memory(
        self,
        memory_id: str,
        new_content: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        更新记忆
        """

        memory = self.storage.get_memory(memory_id, user_id)
        if not memory:
            return {
                "success": False,
                "error": "记忆不存在"
            }

        # 重新评估
        evaluation = await self.evaluator.evaluate_importance(
            content=new_content,
            user_id=user_id
        )

        # 更新
        memory.content = new_content
        memory.weight = evaluation["weight"]
        memory.dimension_scores = evaluation.get("dimension_scores", {})
        memory.embedding = await self.evaluator.get_embedding(new_content)

        self.storage.update_memory(memory)

        return {
            "success": True,
            "memory": {
                "id": memory.id,
                "content": memory.content,
                "weight": memory.weight
            }
        }

    async def delete_memory(
        self,
        memory_id: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        删除记忆
        """

        success = self.storage.delete_memory(memory_id, user_id)

        return {
            "success": success,
            "message": "记忆已删除" if success else "记忆不存在"
        }

    async def get_memory_stats(self, user_id: str) -> Dict[str, Any]:
        """
        获取记忆统计
        """

        stats = self.storage.get_stats(user_id)

        return {
            "success": True,
            "user_id": user_id,
            "stats": stats
        }

    async def compress_memories(self, user_id: str) -> Dict[str, Any]:
        """
        压缩记忆
        """

        result = await self.compressor.compress_user_memories(
            user_id=user_id,
            storage=self.storage
        )

        return {
            "success": True,
            "compressed_count": result["compressed_count"],
            "space_saved": result["space_saved"],
            "details": result["details"]
        }

    async def run(self):
        """运行 MCP Server"""

        # 启动后台任务
        asyncio.create_task(self._background_maintenance())

        # 运行服务器
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )

    async def _background_maintenance(self):
        """后台维护任务"""
        while True:
            try:
                # 每小时执行一次
                await asyncio.sleep(3600)

                # 获取所有用户
                users = self.storage.get_all_users()

                for user_id in users:
                    # 自动压缩
                    await self.compressor.auto_compress(user_id, self.storage)

                    # 权重衰减
                    await self.storage.decay_weights(user_id)

            except Exception as e:
                print(f"后台维护任务错误: {e}")


async def main():
    """主入口"""
    server = MemoryMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
