"""
记忆压缩模块
三级压缩：合并相似、删除冗余、生成摘要
"""

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
import anthropic


class MemoryCompressor:
    """记忆压缩器"""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            self.client = anthropic.Anthropic(api_key=api_key)
            self.model = "claude-3-5-haiku-20241022"
        else:
            self.client = None
            print("警告: 未设置 ANTHROPIC_API_KEY，压缩功能将受限")

    async def compress_user_memories(self, user_id: str, storage) -> Dict[str, Any]:
        """
        压缩用户的记忆
        返回压缩统计
        """

        all_memories = storage.get_user_memories(user_id)

        if not all_memories:
            return {
                "compressed_count": 0,
                "space_saved": 0,
                "details": []
            }

        # 统计
        original_size = sum(len(m.content) for m in all_memories)
        compressed_count = 0
        details = []

        # Level 1: 合并相似记忆（活跃层）
        level1_result = await self._merge_similar_memories(all_memories, storage)
        compressed_count += level1_result["count"]
        details.append(level1_result)

        # Level 2: 删除冗余细节（温存层）
        level2_result = await self._remove_redundancy(all_memories, storage)
        compressed_count += level2_result["count"]
        details.append(level2_result)

        # Level 3: 生成摘要（冷存储层）
        level3_result = await self._generate_summaries(all_memories, storage)
        compressed_count += level3_result["count"]
        details.append(level3_result)

        # 计算节省空间
        new_memories = storage.get_user_memories(user_id)
        new_size = sum(len(m.content) for m in new_memories)
        space_saved = original_size - new_size

        return {
            "compressed_count": compressed_count,
            "space_saved": space_saved,
            "space_saved_percent": f"{space_saved / original_size * 100:.1f}%" if original_size > 0 else "0%",
            "details": details
        }

    async def _merge_similar_memories(self, memories: List, storage) -> Dict[str, Any]:
        """
        Level 1: 合并相似记忆
        目标：活跃记忆层
        """

        if not self.client:
            return {"count": 0, "message": "需要 API key"}

        # 找出相似的记忆组
        similar_groups = self._find_similar_groups(memories)

        merged_count = 0

        for group in similar_groups:
            if len(group) < 2:
                continue

            # 使用 LLM 合并
            merged_content = await self._llm_merge_memories(group)

            if merged_content:
                # 保留权重最高的那条记忆，更新内容
                main_memory = max(group, key=lambda m: m.weight)
                main_memory.content = merged_content

                # 删除其他记忆
                for memory in group:
                    if memory.id != main_memory.id:
                        storage.delete_memory(memory.id, memory.user_id)
                        merged_count += 1

                # 更新主记忆
                storage.update_memory(main_memory)

        return {
            "level": 1,
            "name": "合并相似记忆",
            "count": merged_count,
            "message": f"合并了 {merged_count} 条相似记忆"
        }

    async def _llm_merge_memories(self, memories: List) -> str:
        """使用 LLM 合并记忆"""

        contents = "\n".join([f"{i+1}. {m.content}" for i, m in enumerate(memories)])

        prompt = f"""请将以下相似的记忆合并成一条简洁完整的记忆：

{contents}

要求：
1. 保留所有关键信息
2. 去除重复内容
3. 用简洁的语言表达
4. 保持原意不变

直接返回合并后的记忆内容，不要其他说明："""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            return message.content[0].text.strip()

        except Exception as e:
            print(f"合并记忆失败: {e}")
            return ""

    async def _remove_redundancy(self, memories: List, storage) -> Dict[str, Any]:
        """
        Level 2: 删除冗余细节
        目标：温存记忆层（30-90天未访问）
        """

        thirty_days_ago = (datetime.now() - timedelta(days=30)).isoformat()
        ninety_days_ago = (datetime.now() - timedelta(days=90)).isoformat()

        # 筛选温存层记忆
        candidates = [
            m for m in memories
            if m.last_accessed < thirty_days_ago and
            m.last_accessed > ninety_days_ago and
            m.weight < 0.70 and
            not m.is_compressed
        ]

        compressed_count = 0

        for memory in candidates:
            if self.client:
                compressed = await self._llm_compress_content(memory.content)
            else:
                compressed = self._simple_compress(memory.content)

            if compressed and len(compressed) < len(memory.content) * 0.7:
                # 保存原始内容
                memory.original_content = memory.content
                memory.content = compressed
                memory.is_compressed = True
                memory.compression_level = 2

                storage.update_memory(memory)
                compressed_count += 1

        return {
            "level": 2,
            "name": "删除冗余细节",
            "count": compressed_count,
            "message": f"压缩了 {compressed_count} 条记忆"
        }

    async def _llm_compress_content(self, content: str) -> str:
        """使用 LLM 压缩内容"""

        prompt = f"""请压缩以下记忆，保留核心信息，删除不必要的细节：

原始记忆：
{content}

要求：
1. 保留关键事实
2. 删除修饰词、细节描述
3. 用最简洁的语言
4. 压缩到原长度的 40-60%

直接返回压缩后的内容："""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=200,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            return message.content[0].text.strip()

        except Exception as e:
            print(f"压缩内容失败: {e}")
            return ""

    async def _generate_summaries(self, memories: List, storage) -> Dict[str, Any]:
        """
        Level 3: 生成摘要
        目标：冷存储层（90天以上未访问）
        """

        ninety_days_ago = (datetime.now() - timedelta(days=90)).isoformat()

        # 筛选冷存储层记忆
        candidates = [
            m for m in memories
            if m.last_accessed < ninety_days_ago and
            m.weight < 0.60 and
            m.compression_level < 3
        ]

        # 按主题分组
        topic_groups = self._group_by_topic(candidates)

        compressed_count = 0

        for topic, group in topic_groups.items():
            if len(group) < 3:  # 至少3条才值得生成摘要
                continue

            if self.client:
                summary = await self._llm_generate_summary(group, topic)
            else:
                summary = self._simple_summary(group, topic)

            if summary:
                # 保留一条记忆作为摘要载体
                main_memory = group[0]
                main_memory.original_content = "\n".join([m.content for m in group])
                main_memory.content = summary
                main_memory.is_compressed = True
                main_memory.compression_level = 3
                main_memory.tags.append(f"摘要:{topic}")

                storage.update_memory(main_memory)

                # 删除其他记忆
                for memory in group[1:]:
                    storage.delete_memory(memory.id, memory.user_id)
                    compressed_count += 1

        return {
            "level": 3,
            "name": "生成摘要",
            "count": compressed_count,
            "message": f"生成了主题摘要，压缩了 {compressed_count} 条记忆"
        }

    async def _llm_generate_summary(self, memories: List, topic: str) -> str:
        """使用 LLM 生成摘要"""

        contents = "\n".join([f"- {m.content}" for m in memories])

        prompt = f"""请为以下关于"{topic}"的记忆生成一个简洁的摘要：

{contents}

要求：
1. 用3-5句话概括
2. 保留关键事件和信息
3. 按时间顺序组织
4. 删除琐碎细节

直接返回摘要："""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            return message.content[0].text.strip()

        except Exception as e:
            print(f"生成摘要失败: {e}")
            return ""

    async def auto_compress(self, user_id: str, storage):
        """自动压缩（后台定期执行）"""
        await self.compress_user_memories(user_id, storage)

    def _find_similar_groups(self, memories: List) -> List[List]:
        """找出相似的记忆组"""

        # TODO: 使用向量相似度
        # 这里是简化版本 - 基于关键词

        groups = []
        used = set()

        for i, mem1 in enumerate(memories):
            if i in used:
                continue

            group = [mem1]
            used.add(i)

            for j, mem2 in enumerate(memories[i+1:], i+1):
                if j in used:
                    continue

                if self._is_similar(mem1.content, mem2.content):
                    group.append(mem2)
                    used.add(j)

            if len(group) >= 2:
                groups.append(group)

        return groups

    def _is_similar(self, text1: str, text2: str, threshold: float = 0.6) -> bool:
        """判断两段文本是否相似"""

        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 or not words2:
            return False

        intersection = len(words1 & words2)
        union = len(words1 | words2)

        similarity = intersection / union if union > 0 else 0

        return similarity >= threshold

    def _group_by_topic(self, memories: List) -> Dict[str, List]:
        """按主题分组"""

        groups = {}

        for memory in memories:
            # 使用第一个 tag 作为主题
            topic = memory.tags[0] if memory.tags else "其他"

            if topic not in groups:
                groups[topic] = []

            groups[topic].append(memory)

        return groups

    def _simple_compress(self, content: str) -> str:
        """简单的文本压缩（不使用 LLM）"""

        # 简单地删除一些词
        # 这只是示例，实际效果有限

        words = content.split()
        if len(words) <= 10:
            return content

        # 保留前70%的词
        keep_count = int(len(words) * 0.7)
        return " ".join(words[:keep_count])

    def _simple_summary(self, memories: List, topic: str) -> str:
        """简单的摘要生成"""

        # 简单地拼接前几条
        contents = [m.content for m in memories[:3]]
        return f"关于{topic}的记忆：" + "；".join(contents)
