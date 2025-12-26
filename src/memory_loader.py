"""
动态记忆加载模块
完全动态 - 基于 Token 预算和相关性评分
"""

import math
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
import numpy as np


class MemoryLoader:
    """动态记忆加载器"""

    def __init__(self, storage):
        self.storage = storage

    async def load_for_conversation(
        self,
        user_id: str,
        current_input: str,
        token_budget: int = 15000
    ) -> Tuple[List, Dict[str, Any]]:
        """
        为当前对话动态加载相关记忆

        返回:
            - loaded_memories: 加载的记忆列表
            - stats: 加载统计信息
        """

        # 1. 获取所有记忆
        all_memories = self.storage.get_user_memories(user_id)

        if not all_memories:
            return [], {
                "total_tokens": 0,
                "loaded_count": 0,
                "scores": {}
            }

        # 2. 提取当前输入的特征
        current_features = await self._extract_features(current_input)

        # 3. 为每条记忆计算加载分数
        scored_memories = []
        for memory in all_memories:
            score = await self._calculate_loading_score(
                memory=memory,
                current_features=current_features
            )
            scored_memories.append((memory, score))

        # 4. 按分数排序
        scored_memories.sort(key=lambda x: x[1], reverse=True)

        # 5. 动态加载直到 Token 预算用完
        loaded_memories = []
        current_tokens = 0
        scores_dict = {}

        for memory, score in scored_memories:
            # 估算 token 数
            memory_tokens = self._estimate_tokens(memory.content)

            # 检查是否超预算
            if current_tokens + memory_tokens > token_budget:
                break

            # 如果记忆被压缩，决定是否展开
            if memory.is_compressed:
                if score > 0.8:  # 高相关性 → 展开原始版本
                    if memory.original_content:
                        memory.content = memory.original_content
                        memory.is_compressed = False
                        memory_tokens = self._estimate_tokens(memory.content)
                # 否则使用压缩版本

            loaded_memories.append(memory)
            current_tokens += memory_tokens
            scores_dict[memory.id] = score

            # 更新访问记录
            self.storage.update_access(memory.id, user_id)

        # 6. 统计信息
        stats = {
            "total_tokens": current_tokens,
            "loaded_count": len(loaded_memories),
            "total_memories": len(all_memories),
            "token_budget": token_budget,
            "scores": scores_dict,
            "weight_distribution": self._get_weight_distribution(loaded_memories),
            "features": current_features
        }

        return loaded_memories, stats

    async def _extract_features(self, text: str) -> Dict[str, Any]:
        """
        提取文本特征
        """

        # TODO: 使用真实的 LLM 提取特征
        # 这里是简化版本

        features = {
            "text": text,
            "keywords": self._extract_keywords(text),
            "entities": self._extract_entities_simple(text),
            "emotion": self._detect_emotion_simple(text),
            "topics": self._extract_topics_simple(text),
            "embedding": None  # TODO: 生成 embedding
        }

        return features

    async def _calculate_loading_score(
        self,
        memory,
        current_features: Dict[str, Any]
    ) -> float:
        """
        计算此刻的加载分数

        7个维度综合评估：
        1. 语义相关性
        2. 实体匹配
        3. 情感共鸣
        4. 主题重叠
        5. 记忆权重
        6. 时间新鲜度
        7. 访问频率
        """

        # 维度1: 语义相关性 (0-1)
        semantic_score = await self._calculate_semantic_similarity(
            memory, current_features
        )

        # 维度2: 实体匹配 (0-1)
        entity_score = self._calculate_entity_match(
            memory.entities, current_features["entities"]
        )

        # 维度3: 情感共鸣 (0-1)
        emotion_score = self._calculate_emotion_match(
            memory.emotion, current_features["emotion"]
        )

        # 维度4: 主题重叠 (0-1)
        topic_score = self._calculate_topic_overlap(
            memory.tags, current_features["topics"]
        )

        # 维度5: 记忆权重 (0-1)
        intrinsic_weight = memory.weight

        # 维度6: 时间新鲜度 (0-1)
        freshness = self._calculate_freshness(memory.last_accessed)

        # 维度7: 访问频率 (0-1)
        frequency = min(memory.access_count / 20, 1.0)

        # 综合计算
        score = (
            semantic_score * 0.30 +      # 语义最重要
            entity_score * 0.20 +         # 实体匹配
            intrinsic_weight * 0.20 +     # 记忆本身权重
            topic_score * 0.10 +          # 主题相关
            emotion_score * 0.10 +        # 情感共鸣
            freshness * 0.05 +            # 新鲜度
            frequency * 0.05              # 访问频率
        )

        # 特殊规则：极高权重记忆（≥0.95）强制提升
        # 核心记忆几乎总被加载
        if memory.weight >= 0.95:
            score = max(score, 0.90)
        elif memory.weight >= 0.90:
            score = max(score, 0.70)

        return score

    async def _calculate_semantic_similarity(
        self,
        memory,
        current_features: Dict[str, Any]
    ) -> float:
        """
        计算语义相似度
        """

        # TODO: 使用真实的向量相似度计算
        # 这里是简化版本 - 使用关键词重叠

        memory_keywords = set(self._extract_keywords(memory.content))
        current_keywords = set(current_features["keywords"])

        if not memory_keywords or not current_keywords:
            return 0.0

        intersection = len(memory_keywords & current_keywords)
        union = len(memory_keywords | current_keywords)

        return intersection / union if union > 0 else 0.0

    def _calculate_entity_match(
        self,
        memory_entities: List[str],
        current_entities: List[str]
    ) -> float:
        """实体匹配度"""

        if not current_entities:
            return 0.0

        memory_set = set(memory_entities)
        current_set = set(current_entities)

        matched = len(memory_set & current_set)
        return matched / len(current_set) if current_set else 0.0

    def _calculate_emotion_match(
        self,
        memory_emotion: str,
        current_emotion: str
    ) -> float:
        """情感匹配度"""

        if not memory_emotion or not current_emotion:
            return 0.3  # 中性

        # 完全匹配
        if memory_emotion == current_emotion:
            return 1.0

        # 相似情感（简化版）
        similar_emotions = {
            "开心": ["兴奋", "愉快", "满足"],
            "悲伤": ["难过", "沮丧", "失落"],
            "愤怒": ["生气", "烦躁", "不满"],
            "担心": ["焦虑", "紧张", "害怕"]
        }

        for base, similar in similar_emotions.items():
            if memory_emotion == base and current_emotion in similar:
                return 0.7
            if current_emotion == base and memory_emotion in similar:
                return 0.7

        return 0.3

    def _calculate_topic_overlap(
        self,
        memory_tags: List[str],
        current_topics: List[str]
    ) -> float:
        """主题重叠度"""

        if not current_topics:
            return 0.0

        memory_set = set(memory_tags)
        current_set = set(current_topics)

        overlap = len(memory_set & current_set)
        return overlap / len(current_set) if current_set else 0.0

    def _calculate_freshness(self, last_accessed: str) -> float:
        """
        时间新鲜度
        最近访问的记忆分数更高
        """

        try:
            last_time = datetime.fromisoformat(last_accessed)
            days_since = (datetime.now() - last_time).days

            # 7天内: 1.0 → 0.5
            # 30天: 0.3
            # 90天: 0.1
            # 365天: 0.01

            return 1.0 / (1.0 + days_since / 7)

        except:
            return 0.5

    def _estimate_tokens(self, text: str) -> int:
        """
        估算 token 数
        简单估算：中文 1字≈1.5token，英文 1词≈1token
        """

        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        other_chars = len(text) - chinese_chars

        # 粗略估算
        return int(chinese_chars * 1.5 + other_chars / 4)

    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词（简化版）"""

        # TODO: 使用真实的关键词提取算法
        # 这里只是简单分词

        # 移除标点
        import re
        text = re.sub(r'[^\w\s]', ' ', text)

        # 分词（简化）
        words = text.split()

        # 移除停用词（简化）
        stopwords = {'的', '了', '是', '我', '你', '他', '她', '在', '有', '和', '这', '那'}
        keywords = [w for w in words if len(w) > 1 and w not in stopwords]

        return keywords[:10]  # 最多10个关键词

    def _extract_entities_simple(self, text: str) -> List[str]:
        """简单实体提取"""

        # TODO: 使用 NER 模型
        # 这里是简化版 - 提取首字母大写的词（可能是人名、地名）

        import re
        # 提取中文人名相关词汇
        common_names = []

        # 检测常见称呼
        relations = ['妈妈', '爸爸', '姐姐', '弟弟', '妹妹', '哥哥', '女朋友', '男朋友', '老婆', '老公']
        for rel in relations:
            if rel in text:
                common_names.append(rel)

        return common_names

    def _detect_emotion_simple(self, text: str) -> str:
        """简单情感检测"""

        # TODO: 使用情感分析模型
        # 这里是基于关键词的简化版

        emotions = {
            "开心": ["开心", "高兴", "愉快", "兴奋", "满足", "哈哈"],
            "悲伤": ["难过", "伤心", "悲伤", "失落", "沮丧", "哭"],
            "愤怒": ["生气", "愤怒", "烦", "讨厌", "恨"],
            "担心": ["担心", "焦虑", "紧张", "害怕", "不安"],
            "平静": []
        }

        for emotion, keywords in emotions.items():
            for keyword in keywords:
                if keyword in text:
                    return emotion

        return "平静"

    def _extract_topics_simple(self, text: str) -> List[str]:
        """简单主题提取"""

        # TODO: 使用主题模型
        # 这里是基于关键词的简化版

        topics = {
            "工作": ["工作", "公司", "项目", "老板", "同事", "加班"],
            "学习": ["学习", "课程", "考试", "作业", "教程", "书"],
            "家庭": ["家", "妈妈", "爸爸", "父母", "家人"],
            "感情": ["女朋友", "男朋友", "老婆", "老公", "恋爱", "喜欢"],
            "健康": ["身体", "健康", "生病", "医院", "药", "疼"],
            "娱乐": ["电影", "游戏", "音乐", "旅游", "运动"]
        }

        detected_topics = []
        for topic, keywords in topics.items():
            for keyword in keywords:
                if keyword in text:
                    detected_topics.append(topic)
                    break

        return detected_topics

    def _get_weight_distribution(self, memories: List) -> Dict[str, int]:
        """获取权重分布统计"""

        distribution = {
            "core": 0,      # ≥0.90
            "high": 0,      # 0.70-0.90
            "medium": 0,    # 0.50-0.70
            "low": 0        # <0.50
        }

        for memory in memories:
            if memory.weight >= 0.90:
                distribution["core"] += 1
            elif memory.weight >= 0.70:
                distribution["high"] += 1
            elif memory.weight >= 0.50:
                distribution["medium"] += 1
            else:
                distribution["low"] += 1

        return distribution
