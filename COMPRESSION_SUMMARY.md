# 记忆压缩与摘要系统 - 高效存储与检索

## 核心目标

```
挑战：
- 3000条记忆 × 50字/条 = 150,000字
- 加上元数据 = 300,000+ tokens
- 每次对话只能加载10-15K tokens

解决方案：
→ 智能压缩：保留核心信息，删除冗余
→ 多级摘要：不同粒度的摘要
→ 动态展开：需要时加载详细信息
→ 语义保留:压缩后保持语义完整
```

---

## 一、压缩策略总览

### 三级压缩体系

```python
COMPRESSION_LEVELS = {
    "Level 1 - 无损压缩": {
        "target": "活跃记忆",
        "method": "合并相似记忆",
        "compression_ratio": 0.7,  # 节省30%
        "quality": "无损",
        "reversible": True
    },

    "Level 2 - 有损压缩": {
        "target": "温存记忆",
        "method": "删除冗余细节，保留核心",
        "compression_ratio": 0.4,  # 节省60%
        "quality": "高质量",
        "reversible": "部分"
    },

    "Level 3 - 极限压缩": {
        "target": "冷存储",
        "method": "生成摘要，归档原文",
        "compression_ratio": 0.1,  # 节省90%
        "quality": "摘要",
        "reversible": True  # 有归档
    }
}
```

---

## 二、相似记忆合并（Level 1）

### 智能合并系统

```python
class MemoryConsolidation:
    """记忆整合系统 - Level 1压缩"""

    async def consolidate_similar_memories(
        self,
        user_id: str
    ) -> dict:
        """
        合并相似的记忆
        - 检测语义相似的记忆
        - 使用LLM整合成一条
        - 保留所有信息（无损）
        """

        # === 1. 查找相似记忆组 ===
        similar_groups = await self.find_similar_memory_groups(user_id)

        consolidated_count = 0
        tokens_saved = 0

        for group in similar_groups:
            # === 2. 整合这组记忆 ===
            consolidated = await self.merge_memory_group(group)

            # === 3. 保存整合后的记忆 ===
            await self.db.create(consolidated)

            # === 4. 标记原记忆为已合并 ===
            for original in group:
                original.merged_into = consolidated.id
                original.status = "consolidated"
                await self.db.update(original)

            consolidated_count += 1
            tokens_saved += sum(m.tokens for m in group) - consolidated.tokens

        return {
            "groups_consolidated": consolidated_count,
            "tokens_saved": tokens_saved,
            "compression_ratio": tokens_saved / sum(m.tokens for m in all_memories)
        }

    async def find_similar_memory_groups(
        self,
        user_id: str,
        similarity_threshold: float = 0.85
    ) -> list[list[Memory]]:
        """
        使用向量相似度查找相似记忆组
        """

        # 获取所有活跃和温存记忆
        memories = await self.db.get_memories(
            user_id=user_id,
            layer=["active", "warm"]
        )

        # 计算相似度矩阵
        embeddings = [m.embedding for m in memories]
        similarity_matrix = cosine_similarity(embeddings, embeddings)

        # 聚类相似的记忆
        groups = []
        visited = set()

        for i, memory in enumerate(memories):
            if i in visited:
                continue

            # 找到与当前记忆相似的所有记忆
            similar_indices = [
                j for j, sim in enumerate(similarity_matrix[i])
                if sim >= similarity_threshold and j != i and j not in visited
            ]

            if similar_indices:
                group = [memory] + [memories[j] for j in similar_indices]

                # 只合并3条以上的相似记忆
                if len(group) >= 3:
                    groups.append(group)
                    visited.add(i)
                    visited.update(similar_indices)

        return groups

    async def merge_memory_group(
        self,
        memories: list[Memory]
    ) -> Memory:
        """
        使用LLM合并一组相似记忆
        """

        merge_prompt = f"""
你是记忆整合专家。以下是用户的多条相似记忆，请整合成一条简洁的记忆。

# 待整合记忆（{len(memories)}条）

{self.format_memories_for_prompt(memories)}

# 要求
1. 保留所有关键信息，不要丢失任何重要细节
2. 去除重复和冗余
3. 用简洁准确的语言表达
4. 如果有时间演变，保留时间线
5. 如果有程度变化，体现变化

# 输出格式
```json
{{
  "content": "整合后的记忆内容（自然语言）",
  "key_points": ["要点1", "要点2", "要点3"],
  "timeline": [
    {{"date": "2024-01", "event": "开始喜欢咖啡"}},
    {{"date": "2024-03", "event": "每天喝拿铁"}}
  ],
  "confidence": 0.95,
  "information_preserved": 0.98  // 信息保留度
}}
```

示例：

原始记忆：
1. "用户喜欢喝咖啡"（2024-01-15）
2. "用户每天早上都喝拿铁"（2024-02-20）
3. "用户说咖啡是生活必需品"（2024-03-10）
4. "用户对咖啡品质很讲究"（2024-04-05）

整合结果：
```json
{{
  "content": "用户是资深咖啡爱好者，每天早上必喝拿铁，认为咖啡是生活必需品，对品质很讲究",
  "key_points": ["咖啡爱好者", "每天喝拿铁", "生活必需品", "讲究品质"],
  "timeline": [
    {{"date": "2024-01", "event": "开始喜欢咖啡"}},
    {{"date": "2024-02", "event": "形成每天喝的习惯"}},
    {{"date": "2024-04", "event": "变得很讲究品质"}}
  ],
  "confidence": 0.95,
  "information_preserved": 0.98
}}
```

现在，请整合上述记忆。
"""

        result = await self.llm.generate_json(merge_prompt)

        # 创建整合后的记忆
        consolidated = Memory(
            user_id=memories[0].user_id,
            content=result["content"],
            type=self.determine_type(memories),
            weight=max(m.weight for m in memories),  # 保留最高权重
            layer=memories[0].layer,
            tags=self.merge_tags(memories),
            source_memory_ids=[m.id for m in memories],
            is_consolidated=True,
            consolidation_date=datetime.now(),
            information_preserved=result["information_preserved"]
        )

        return consolidated

    def format_memories_for_prompt(
        self,
        memories: list[Memory]
    ) -> str:
        """格式化记忆用于prompt"""

        formatted = []
        for i, m in enumerate(memories, 1):
            formatted.append(
                f"{i}. \"{m.content}\" "
                f"(创建于: {m.created_at.strftime('%Y-%m-%d')}, "
                f"权重: {m.weight:.2f}, "
                f"访问{m.access_count}次)"
            )

        return "\n".join(formatted)
```

---

## 三、细节压缩（Level 2）

### 删除冗余，保留核心

```python
class DetailCompression:
    """细节压缩系统 - Level 2压缩"""

    async def compress_memory_details(
        self,
        memory: Memory
    ) -> Memory:
        """
        压缩单条记忆的细节
        - 保留核心信息
        - 删除不必要的细节
        - 适用于温存层记忆
        """

        compress_prompt = f"""
你是记忆压缩专家。请压缩以下记忆，保留核心信息，删除冗余细节。

# 原始记忆
{memory.content}

# 元数据
- 类型：{memory.type}
- 权重：{memory.weight}
- 访问次数：{memory.access_count}
- 创建时间：{memory.created_at}
- 最后访问：{memory.last_accessed}

# 压缩要求
1. 保留所有关键信息（人名、关系、事件、结论）
2. 删除修饰词、重复描述、过度细节
3. 用最简洁的语言表达
4. 目标：压缩到原长度的40%左右

# 示例

原始（85字）：
"用户的妈妈叫王芳，今年62岁，退休前是中学老师。最近身体不太好，有高血压和糖尿病，需要每天吃药。用户很担心妈妈的健康，经常给妈妈打电话关心她的身体状况。"

压缩后（35字）：
"妈妈王芳，62岁，退休教师。有高血压和糖尿病。用户很关心妈妈健康。"

信息保留：
- ✅ 保留：姓名、年龄、职业、健康问题、关系
- ❌ 删除：退休前、中学、每天吃药、打电话等细节

# 输出格式
```json
{{
  "compressed_content": "压缩后的内容",
  "original_tokens": 原始token数,
  "compressed_tokens": 压缩后token数,
  "compression_ratio": 压缩比例,
  "information_preserved": 0.90,  // 信息保留度
  "removed_details": ["删除的细节1", "删除的细节2"]
}}
```

现在，请压缩上述记忆。
"""

        result = await self.llm.generate_json(compress_prompt)

        # 备份原始内容
        memory.original_content = memory.content
        memory.original_tokens = memory.tokens

        # 应用压缩
        memory.content = result["compressed_content"]
        memory.tokens = result["compressed_tokens"]
        memory.is_compressed = True
        memory.compression_level = 2
        memory.compression_date = datetime.now()
        memory.information_preserved = result["information_preserved"]

        return memory

    async def batch_compress_warm_memories(
        self,
        user_id: str
    ) -> dict:
        """
        批量压缩温存层记忆
        """

        # 获取温存层记忆
        warm_memories = await self.db.get_memories(
            user_id=user_id,
            layer="warm",
            is_compressed=False
        )

        compressed_count = 0
        tokens_saved = 0

        for memory in warm_memories:
            original_tokens = memory.tokens

            compressed = await self.compress_memory_details(memory)
            await self.db.update(compressed)

            tokens_saved += original_tokens - compressed.tokens
            compressed_count += 1

        return {
            "compressed_count": compressed_count,
            "tokens_saved": tokens_saved,
            "compression_ratio": tokens_saved / sum(m.original_tokens for m in warm_memories)
        }
```

---

## 四、摘要生成（Level 3）

### 多粒度摘要系统

```python
class SummarySystem:
    """摘要系统 - Level 3压缩"""

    async def generate_period_summary(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> Summary:
        """
        生成时间段摘要
        - 将一段时间的多条记忆总结成摘要
        - 极限压缩（90%）
        - 保留原始记忆归档
        """

        # 获取这段时间的所有记忆
        memories = await self.db.get_memories_between(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )

        if not memories:
            return None

        summary_prompt = f"""
你是记忆摘要专家。请为用户这段时间的记忆生成一个全面的摘要。

# 时间段
{start_date.strftime('%Y年%m月')} 至 {end_date.strftime('%Y年%m月')}

# 这段时间的记忆（{len(memories)}条）

{self.format_memories_by_category(memories)}

# 要求
生成一个全面但简洁的摘要，包括：

1. **这段时间的主题** - 用户主要在关注什么（1-2句话）
2. **重要事件** - 发生了哪些重要的事（3-5个关键事件）
3. **状态变化** - 用户的状态、心情、目标有什么变化
4. **人际关系** - 提到的重要人物和关系变化
5. **成长与进步** - 学到了什么，完成了什么
6. **持续关注** - 哪些话题/问题是持续的

# 输出格式
```json
{{
  "period": "2024年1-3月",
  "theme": "这段时间用户主要在...",
  "summary": "简明扼要的总结（100-150字）",

  "key_events": [
    {{
      "date": "2024-01-15",
      "event": "决定学习Python",
      "importance": "high"
    }},
    ...
  ],

  "state_changes": {{
    "beginning": "1月初的状态描述",
    "end": "3月底的状态描述",
    "trend": "整体趋势（上升/稳定/下降）"
  }},

  "relationships": [
    {{
      "person": "女朋友",
      "summary": "关系稳定，偶有小矛盾但很快和好"
    }},
    ...
  ],

  "achievements": [
    "学完Python基础",
    "开始做项目",
    ...
  ],

  "ongoing_concerns": [
    "妈妈的健康",
    "职业转型",
    ...
  ],

  "original_memory_count": {len(memories)},
  "original_tokens": 估算的总token数,
  "summary_tokens": 摘要的token数
}}
```

示例：

时间段：2024年1-3月，52条记忆

摘要：
```json
{{
  "theme": "这段时间用户主要在学习Python和准备职业转型",
  "summary": "用户在1-3月专注于学习Python编程，报了线上课程，每周投入10+小时。2月决定从当前工作转行做程序员。期间保持健身习惯但3月中旬因工作忙放弃。和女朋友关系稳定，偶有争吵但很快和好。妈妈的健康是持续关注点，经常通话关心。整体状态积极向上。",

  "key_events": [
    {{"date": "2024-01-05", "event": "开始学Python", "importance": "high"}},
    {{"date": "2024-02-15", "event": "决定转行", "importance": "high"}},
    {{"date": "2024-03-20", "event": "放弃健身", "importance": "medium"}}
  ],

  "state_changes": {{
    "beginning": "对当前工作不满，迷茫",
    "end": "目标明确，正在努力学习",
    "trend": "上升"
  }},

  "relationships": [
    {{"person": "女朋友", "summary": "关系稳定，偶有小矛盾"}},
    {{"person": "妈妈", "summary": "担心妈妈健康，经常关心"}}
  ],

  "achievements": ["学完Python基础", "报了线上课程"],

  "ongoing_concerns": ["妈妈健康", "职业转型"],

  "original_memory_count": 52,
  "original_tokens": 7800,
  "summary_tokens": 450
}}
```

现在，请为上述记忆生成摘要。
"""

        result = await self.llm.generate_json(summary_prompt)

        # 创建摘要对象
        summary = Summary(
            user_id=user_id,
            period_start=start_date,
            period_end=end_date,
            theme=result["theme"],
            summary=result["summary"],
            key_events=result["key_events"],
            state_changes=result["state_changes"],
            relationships=result["relationships"],
            achievements=result["achievements"],
            ongoing_concerns=result["ongoing_concerns"],
            source_memory_ids=[m.id for m in memories],
            original_memory_count=len(memories),
            original_tokens=sum(m.tokens for m in memories),
            summary_tokens=result["summary_tokens"],
            compression_ratio=result["summary_tokens"] / sum(m.tokens for m in memories),
            created_at=datetime.now()
        )

        await self.db.create_summary(summary)

        # 将原始记忆移到冷存储
        for memory in memories:
            memory.layer = "cold"
            memory.summarized_in = summary.id
            await self.db.update(memory)

        return summary

    def format_memories_by_category(
        self,
        memories: list[Memory]
    ) -> str:
        """
        按类别格式化记忆
        """

        # 按主题聚类
        categories = {}
        for memory in memories:
            topic = memory.primary_topic or "其他"
            if topic not in categories:
                categories[topic] = []
            categories[topic].append(memory)

        # 格式化输出
        formatted = []
        for topic, mems in categories.items():
            formatted.append(f"\n## {topic}（{len(mems)}条）\n")
            for i, m in enumerate(mems, 1):
                formatted.append(
                    f"{i}. {m.content} "
                    f"({m.created_at.strftime('%m-%d')})"
                )

        return "\n".join(formatted)

    async def generate_topic_summary(
        self,
        user_id: str,
        topic: str
    ) -> TopicSummary:
        """
        生成主题摘要
        - 不按时间，按主题聚合
        - 例如：工作、学习、感情等
        """

        # 获取这个主题的所有记忆
        memories = await self.db.get_memories(
            user_id=user_id,
            topic=topic
        )

        topic_prompt = f"""
请为用户关于「{topic}」的所有记忆生成一个主题摘要。

# 相关记忆（{len(memories)}条）

{self.format_memories_chronologically(memories)}

# 要求
生成一个全面的主题摘要：

1. 总体描述（2-3句话概括）
2. 时间演变（如果有明显变化）
3. 关键细节（最重要的3-5个细节）
4. 当前状态（最新情况）

# 输出格式
```json
{{
  "topic": "{topic}",
  "overview": "总体描述",
  "timeline": [
    {{"period": "时间段", "status": "状态描述"}},
    ...
  ],
  "key_details": ["细节1", "细节2", ...],
  "current_status": "当前状态",
  "detail_memory_ids": [原始记忆的IDs],
  "summary_tokens": 估算token数
}}
```

现在，请生成摘要。
"""

        result = await self.llm.generate_json(topic_prompt)

        topic_summary = TopicSummary(
            user_id=user_id,
            topic=topic,
            overview=result["overview"],
            timeline=result["timeline"],
            key_details=result["key_details"],
            current_status=result["current_status"],
            detail_memory_ids=result["detail_memory_ids"],
            memory_count=len(memories),
            summary_tokens=result["summary_tokens"],
            created_at=datetime.now()
        )

        await self.db.create_topic_summary(topic_summary)

        return topic_summary
```

---

## 五、动态展开机制

### 需要时加载详细信息

```python
class DynamicExpansion:
    """动态展开系统"""

    async def expand_summary_when_needed(
        self,
        summary_id: str,
        context: str
    ) -> list[Memory]:
        """
        当用户深入讨论某个话题时，展开摘要加载详细记忆

        场景：
        初始加载：只加载摘要（"1-3月主要在学Python"）
        用户提到："我们之前聊Python的时候..."
        → 展开：加载这段时间Python相关的所有详细记忆
        """

        summary = await self.db.get_summary(summary_id)

        # 从冷存储加载原始记忆
        detailed_memories = await self.db.get_memories_by_ids(
            summary.source_memory_ids
        )

        # 根据上下文过滤最相关的
        relevant = await self.filter_by_relevance(
            detailed_memories,
            context
        )

        # 临时移到活跃层
        for memory in relevant:
            memory.layer = "active"
            memory.last_accessed = datetime.now()
            memory.access_count += 1
            await self.db.update(memory)

        return relevant

    async def expand_topic_summary(
        self,
        topic_summary_id: str
    ) -> list[Memory]:
        """
        展开主题摘要，加载详细记忆
        """

        topic_summary = await self.db.get_topic_summary(topic_summary_id)

        # 加载详细记忆
        detailed_memories = await self.db.get_memories_by_ids(
            topic_summary.detail_memory_ids
        )

        return detailed_memories

    async def progressive_loading(
        self,
        user_id: str,
        query: str
    ) -> dict:
        """
        渐进式加载：先摘要，后详情

        流程：
        1. 首先加载摘要（快速，轻量）
        2. 用户如果感兴趣某个话题
        3. 再加载那个话题的详细记忆
        """

        # 第一步：加载所有摘要
        summaries = await self.db.get_all_summaries(user_id)

        # 第二步：根据query找最相关的摘要
        relevant_summaries = await self.rank_summaries_by_relevance(
            summaries,
            query
        )

        # 第三步：只展开最相关的前2个摘要
        expanded_memories = []
        for summary in relevant_summaries[:2]:
            memories = await self.expand_summary_when_needed(
                summary.id,
                query
            )
            expanded_memories.extend(memories)

        return {
            "summaries": relevant_summaries,  # 所有摘要（轻量）
            "expanded_details": expanded_memories,  # 展开的详细记忆
            "total_tokens": (
                sum(s.summary_tokens for s in relevant_summaries) +
                sum(m.tokens for m in expanded_memories)
            )
        }
```

---

## 六、压缩质量监控

### 确保压缩不损失关键信息

```python
class CompressionQualityMonitor:
    """压缩质量监控"""

    async def validate_compression(
        self,
        original: Memory,
        compressed: Memory
    ) -> dict:
        """
        验证压缩质量
        - 检查是否丢失关键信息
        - 评估语义保留程度
        """

        validation_prompt = f"""
你是质量检验专家。请验证记忆压缩的质量。

# 原始记忆
{original.content}

# 压缩后记忆
{compressed.content}

# 要求
检查以下方面：

1. 关键信息保留
   - 人名是否保留？
   - 关系是否保留？
   - 事件是否保留？
   - 结论是否保留？

2. 语义完整性
   - 压缩后语义是否完整？
   - 是否有歧义？
   - 是否改变了原意？

3. 信息损失评估
   - 哪些信息被删除了？
   - 这些信息重要吗？

# 输出格式
```json
{{
  "quality_score": 0.0-1.0,  // 整体质量分数

  "key_info_preserved": {{
    "people": true/false,
    "relationships": true/false,
    "events": true/false,
    "conclusions": true/false
  }},

  "semantic_integrity": 0.0-1.0,

  "lost_information": [
    {{"content": "丢失的信息", "importance": "high/medium/low"}}
  ],

  "issues": [
    "问题描述（如果有）"
  ],

  "recommendation": "通过/需要改进/拒绝"
}}
```

现在，请验证压缩质量。
"""

        result = await self.llm.generate_json(validation_prompt)

        # 如果质量不合格，拒绝压缩
        if result["recommendation"] == "拒绝":
            raise CompressionRejected(
                f"压缩质量不合格：{result['issues']}"
            )

        return result

    async def monitor_compression_metrics(self) -> dict:
        """
        监控压缩指标
        """

        metrics = {
            "total_memories": await self.db.count_memories(),
            "compressed_memories": await self.db.count_memories(is_compressed=True),
            "consolidation_count": await self.db.count_memories(is_consolidated=True),
            "summaries_count": await self.db.count_summaries(),

            "tokens_saved": await self.calculate_tokens_saved(),
            "average_compression_ratio": await self.calculate_avg_compression_ratio(),
            "average_quality_score": await self.calculate_avg_quality_score(),

            "rejection_rate": await self.calculate_rejection_rate(),
            "recovery_rate": await self.calculate_recovery_rate()
        }

        return metrics

    async def detect_over_compression(
        self,
        user_id: str
    ) -> list[dict]:
        """
        检测过度压缩
        - 压缩导致信息丢失
        - 压缩质量过低
        """

        warnings = []

        # 检查质量分数过低的压缩
        low_quality = await self.db.get_compressed_memories(
            user_id=user_id,
            quality_score_max=0.70
        )

        if low_quality:
            warnings.append({
                "type": "low_quality_compression",
                "severity": "high",
                "count": len(low_quality),
                "message": f"有{len(low_quality)}条记忆压缩质量过低",
                "memories": low_quality
            })

        # 检查重要信息丢失
        important_info_lost = await self.db.get_compressed_memories(
            user_id=user_id,
            information_preserved_max=0.80,
            weight_min=0.70
        )

        if important_info_lost:
            warnings.append({
                "type": "important_info_lost",
                "severity": "critical",
                "count": len(important_info_lost),
                "message": f"有{len(important_info_lost)}条重要记忆丢失信息",
                "memories": important_info_lost
            })

        return warnings
```

---

## 七、智能压缩决策

### 何时压缩、压缩多少

```python
class CompressionDecisionMaker:
    """压缩决策系统"""

    async def should_compress(
        self,
        memory: Memory
    ) -> tuple[bool, int, str]:
        """
        判断是否应该压缩，以及压缩等级
        返回：(是否压缩, 压缩等级, 原因)
        """

        # === 不压缩的情况 ===

        # 1. 核心记忆不压缩
        if memory.weight >= 0.90:
            return False, 0, "核心记忆，不压缩"

        # 2. 最近活跃不压缩
        days_since_access = (datetime.now() - memory.last_accessed).days
        if days_since_access < 30:
            return False, 0, "最近活跃，不压缩"

        # 3. 已经很短了不压缩
        if memory.tokens < 20:
            return False, 0, "已经很短，无需压缩"

        # 4. 用户明确要求保留原样
        if memory.user_requested and memory.preserve_details:
            return False, 0, "用户要求保留细节"

        # === 压缩等级决策 ===

        # Level 1: 合并（适用于有相似记忆的情况）
        similar_count = await self.db.count_similar_memories(
            memory.id,
            similarity_threshold=0.85
        )

        if similar_count >= 2:
            return True, 1, f"有{similar_count}条相似记忆，建议合并"

        # Level 2: 细节压缩（适用于温存层）
        if (
            memory.layer == "warm" and
            memory.weight < 0.75 and
            days_since_access > 60 and
            memory.tokens > 50
        ):
            return True, 2, "温存层记忆，压缩细节"

        # Level 3: 生成摘要（适用于冷存储）
        if (
            memory.layer == "cold" and
            memory.weight < 0.60 and
            days_since_access > 180
        ):
            return True, 3, "冷存储，生成摘要"

        return False, 0, "暂不压缩"

    async def run_intelligent_compression(
        self,
        user_id: str
    ) -> dict:
        """
        运行智能压缩任务
        - 自动判断哪些记忆需要压缩
        - 选择合适的压缩等级
        - 确保质量
        """

        all_memories = await self.db.get_memories(
            user_id=user_id,
            is_compressed=False
        )

        compression_plan = {
            "level1_consolidation": [],
            "level2_detail_compression": [],
            "level3_summarization": []
        }

        # 为每条记忆做决策
        for memory in all_memories:
            should_compress, level, reason = await self.should_compress(memory)

            if should_compress:
                if level == 1:
                    compression_plan["level1_consolidation"].append(memory)
                elif level == 2:
                    compression_plan["level2_detail_compression"].append(memory)
                elif level == 3:
                    compression_plan["level3_summarization"].append(memory)

        # 执行压缩计划
        results = await self.execute_compression_plan(
            user_id,
            compression_plan
        )

        return results
```

---

## 八、总结

### 压缩与摘要策略全景

```
╔═══════════════════════════════════════════════════════════╗
║             记忆压缩与摘要系统                             ║
╠═══════════════════════════════════════════════════════════╣
║                                                            ║
║  【三级压缩体系】                                           ║
║                                                            ║
║  Level 1: 无损压缩（合并相似记忆）                          ║
║  ├─ 目标：活跃记忆                                          ║
║  ├─ 方法：3条以上相似记忆合并成1条                           ║
║  ├─ 压缩比：70%（节省30%）                                  ║
║  └─ 质量：无损，保留所有信息                                 ║
║                                                            ║
║  Level 2: 有损压缩（删除冗余细节）                          ║
║  ├─ 目标：温存记忆                                          ║
║  ├─ 方法：保留核心信息，删除修饰词和过度细节                  ║
║  ├─ 压缩比：40%（节省60%）                                  ║
║  └─ 质量：高质量，信息保留度>90%                             ║
║                                                            ║
║  Level 3: 极限压缩（生成摘要）                              ║
║  ├─ 目标：冷存储                                            ║
║  ├─ 方法：多条记忆生成摘要，归档原文                         ║
║  ├─ 压缩比：10%（节省90%）                                  ║
║  └─ 质量：摘要级别，可展开查看详情                           ║
║                                                            ║
║  【多粒度摘要】                                             ║
║  ├─ 时间段摘要：按月/季度总结                                ║
║  ├─ 主题摘要：按话题聚合（工作、学习、感情）                  ║
║  └─ 动态展开：需要时加载详细信息                             ║
║                                                            ║
║  【质量保证】                                               ║
║  ├─ 压缩前后对比验证                                        ║
║  ├─ 信息保留度评估                                          ║
║  ├─ 语义完整性检查                                          ║
║  └─ 过度压缩告警                                            ║
║                                                            ║
║  【智能决策】                                               ║
║  ├─ 自动判断是否压缩                                        ║
║  ├─ 选择合适的压缩等级                                      ║
║  ├─ 核心记忆永不压缩                                        ║
║  └─ 用户可控制压缩行为                                      ║
║                                                            ║
╚═══════════════════════════════════════════════════════════╝
```

### 压缩效果

```
场景：1万轮对话，3000条记忆

不压缩：
→ 3000条 × 50字/条 = 150,000字
→ 约100,000 tokens
→ 每次对话无法全部加载

应用三级压缩后：

Level 1 合并：
→ 600条相似记忆 → 200条整合记忆
→ 节省400条，约20,000 tokens

Level 2 细节压缩：
→ 1000条温存记忆 → 压缩到60%
→ 节省20,000 tokens

Level 3 摘要：
→ 1400条冷存储 → 生成140条摘要
→ 节省56,000 tokens

总节省：96,000 tokens（节省96%）

最终：
→ 核心50条（5K tokens）
→ 活跃200条（15K tokens）
→ 摘要140条（4K tokens）
→ 总计：24K tokens
→ ✅ 完全可控！
```

### 核心优势

```
✅ 三级压缩 - 根据重要性选择压缩等级
✅ 质量保证 - 多重验证确保不丢失关键信息
✅ 动态展开 - 需要时可以加载详细信息
✅ 智能决策 - 自动判断何时压缩、压缩多少
✅ 可逆操作 - 压缩有备份，可以恢复
✅ 用户控制 - 用户可以选择保留细节
```

这套压缩与摘要系统可以将记忆容量减少90%以上，同时确保关键信息完整保留！
