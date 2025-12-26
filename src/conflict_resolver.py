"""
记忆冲突检测与解决模块
处理4种冲突类型：硬冲突、情绪波动、偏好演变、状态变化
"""

import json
import os
from typing import Dict, Any, List
import anthropic


class ConflictResolver:
    """记忆冲突解决器"""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            self.client = anthropic.Anthropic(api_key=api_key)
            self.model = "claude-3-5-haiku-20241022"
        else:
            self.client = None
            print("警告: 未设置 ANTHROPIC_API_KEY，冲突检测将使用简化逻辑")

    async def check_conflicts(self, new_memory, existing_memories: List) -> Dict[str, Any]:
        """
        检测新记忆是否与现有记忆冲突
        """

        # 1. 语义相似度筛选 - 找到可能冲突的记忆
        potential_conflicts = []
        for existing in existing_memories:
            # 简单的关键词重叠检测
            if self._has_keyword_overlap(new_memory.content, existing.content):
                potential_conflicts.append(existing)

        if not potential_conflicts:
            return {
                "has_conflict": False
            }

        # 2. 使用 LLM 判断是否真的冲突
        if self.client:
            conflict_result = await self._llm_detect_conflict(
                new_memory, potential_conflicts
            )
        else:
            conflict_result = self._simple_detect_conflict(
                new_memory, potential_conflicts
            )

        return conflict_result

    async def _llm_detect_conflict(self, new_memory, candidates: List) -> Dict[str, Any]:
        """使用 LLM 检测冲突"""

        # 构建候选记忆列表
        candidates_text = "\n".join([
            f"[记忆{i+1}] {m.content} (权重:{m.weight:.2f}, 时间:{m.created_at[:10]})"
            for i, m in enumerate(candidates)
        ])

        prompt = f"""你是一个记忆冲突检测专家。判断新记忆是否与现有记忆冲突。

新记忆：
{new_memory.content}

现有记忆：
{candidates_text}

请判断：
1. 是否存在冲突？
2. 如果冲突，是哪种类型？
   - hard_conflict: 硬冲突（客观事实矛盾，如"生日是10月11号" vs "生日是12月11号"）
   - emotional_fluctuation: 情绪波动（如吵架时说"讨厌她" vs 平时说"喜欢她"）
   - preference_evolution: 偏好演变（如"喜欢吃榴莲" vs "最近吃伤了不想吃"）
   - state_change: 状态变化（如"要学Python" vs "已经学会Python了"）
3. 冲突的记忆ID（从上面列表中选择）
4. 如何解决？

以 JSON 格式返回：
{{
  "has_conflict": true/false,
  "conflict_type": "类型",
  "conflicting_memory_index": 0,
  "resolution": "建议的解决方式",
  "reasoning": "判断理由"
}}

如果没有冲突，返回：
{{
  "has_conflict": false
}}"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            content = message.content[0].text.strip()

            # 提取 JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            result = json.loads(content)

            # 补充冲突记忆对象
            if result.get("has_conflict") and "conflicting_memory_index" in result:
                idx = result["conflicting_memory_index"]
                if 0 <= idx < len(candidates):
                    result["conflicting_memory"] = candidates[idx]

            return result

        except Exception as e:
            print(f"LLM 冲突检测失败: {e}")
            return {"has_conflict": False}

    def _simple_detect_conflict(self, new_memory, candidates: List) -> Dict[str, Any]:
        """简化的冲突检测（不使用 LLM）"""

        # TODO: 实现基于规则的冲突检测
        # 这里返回无冲突

        return {"has_conflict": False}

    async def resolve_conflict(self, conflict_result: Dict[str, Any], storage) -> bool:
        """
        解决冲突
        根据冲突类型采取不同策略
        """

        if not conflict_result.get("has_conflict"):
            return True

        conflict_type = conflict_result.get("conflict_type")
        conflicting_memory = conflict_result.get("conflicting_memory")

        if not conflicting_memory:
            return False

        if conflict_type == "hard_conflict":
            # 硬冲突：标记旧记忆为"待确认"，降低权重
            await self._handle_hard_conflict(conflicting_memory, storage)

        elif conflict_type == "emotional_fluctuation":
            # 情绪波动：保留两条，添加情境标签
            await self._handle_emotional_fluctuation(conflicting_memory, storage)

        elif conflict_type == "preference_evolution":
            # 偏好演变：判断是临时还是永久
            await self._handle_preference_evolution(conflicting_memory, storage)

        elif conflict_type == "state_change":
            # 状态变化：标记旧记忆为"已完成"
            await self._handle_state_change(conflicting_memory, storage)

        return True

    async def _handle_hard_conflict(self, old_memory, storage):
        """处理硬冲突"""
        # 降低旧记忆的权重
        old_memory.weight *= 0.5
        # 添加标签标记为"待确认"
        if "待确认" not in old_memory.tags:
            old_memory.tags.append("待确认")

        storage.update_memory(old_memory)

    async def _handle_emotional_fluctuation(self, old_memory, storage):
        """处理情绪波动"""
        # 保留两条记忆，添加情境标签
        if "情绪相关" not in old_memory.tags:
            old_memory.tags.append("情绪相关")

        storage.update_memory(old_memory)

    async def _handle_preference_evolution(self, old_memory, storage):
        """处理偏好演变"""
        # 如果是临时改变，添加"临时"标签
        # 如果是永久改变，降低旧记忆权重

        # 简化处理：降低权重但保留
        old_memory.weight *= 0.7
        storage.update_memory(old_memory)

    async def _handle_state_change(self, old_memory, storage):
        """处理状态变化"""
        # 标记为"已完成"
        if "已完成" not in old_memory.tags:
            old_memory.tags.append("已完成")

        # 适当降低权重
        old_memory.weight *= 0.8
        storage.update_memory(old_memory)

    def _has_keyword_overlap(self, text1: str, text2: str) -> bool:
        """简单的关键词重叠检测"""

        # 提取关键词
        words1 = set(text1.split())
        words2 = set(text2.split())

        # 计算重叠
        overlap = len(words1 & words2)

        # 如果有3个以上关键词重叠，认为可能相关
        return overlap >= 3
