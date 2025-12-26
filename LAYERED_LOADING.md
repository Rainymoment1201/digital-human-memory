# 记忆分层加载策略 - 智能加载系统

## 核心目标

```
挑战：
- 数据库有3000条记忆
- Claude上下文限制200K tokens
- 每次对话只能加载10-15K tokens的记忆（约80-100条）

解决方案：
→ 智能分层加载
→ 确保加载的都是最相关的记忆
→ 模拟人类"想起"记忆的过程
```

---

## 一、加载策略总览

### 三维加载模型

```python
LOADING_DIMENSIONS = {
    "时间维度": {
        "核心记忆": "永久加载（50条）",
        "最近记忆": "7天内使用过的",
        "历史记忆": "按需检索"
    },

    "相关性维度": {
        "直接相关": "当前话题直接相关",
        "语义相关": "语义上相似",
        "联想相关": "可能联想到的"
    },

    "重要性维度": {
        "核心身份": "必须加载",
        "高权重": "优先加载",
        "低权重": "选择性加载"
    }
}

# 综合评分
每条记忆的加载分数 =
    时间相关性(0-1) * 0.3 +
    语义相关性(0-1) * 0.4 +
    重要性权重(0-1) * 0.3
```

---

## 二、分层加载流程

### 完整加载流程

```python
class LayeredMemoryLoader:
    """分层记忆加载器"""

    def __init__(self):
        self.token_budget = 15000  # 每次对话的token预算
        self.loaded_memories = []
        self.token_used = 0

    async def load_memories_for_conversation(
        self,
        user_id: str,
        current_context: str,
        conversation_history: list
    ):
        """
        为当前对话智能加载记忆
        按优先级顺序加载，直到达到token预算
        """

        # === 第0步：分析当前对话上下文 ===
        context_analysis = await self.analyze_context(
            current_context,
            conversation_history
        )

        # 提取关键信息
        # - 当前话题
        # - 用户情绪
        # - 对话意图
        # - 关键实体（人名、地点、事件等）

        # === 第1层：核心记忆（必加载）===
        await self.load_layer1_core(user_id)
        # 5000 tokens，50条记忆

        # === 第2层：上下文直接相关 ===
        if self.has_budget():
            await self.load_layer2_contextual(
                user_id,
                context_analysis
            )
        # 4000-5000 tokens，25-30条记忆

        # === 第3层：最近活跃记忆 ===
        if self.has_budget():
            await self.load_layer3_recent(user_id)
        # 3000 tokens，15-20条记忆

        # === 第4层：联想记忆 ===
        if self.has_budget():
            await self.load_layer4_associative(
                user_id,
                self.loaded_memories
            )
        # 2000 tokens，10-15条记忆

        # === 第5层：主题摘要 ===
        if self.has_budget():
            await self.load_layer5_summaries(user_id)
        # 1000 tokens，摘要信息

        return self.organize_loaded_memories()
```

---

## 三、各层详细设计

### Layer 1: 核心记忆（Core Memory）

**必须加载，定义用户身份**

```python
async def load_layer1_core(self, user_id: str):
    """
    加载核心记忆
    - 这些记忆定义了用户是谁
    - 每次对话都必须知道
    - 权重 >= 0.90
    """

    core_memories = await self.db.get_memories(
        user_id=user_id,
        layer="core",
        weight_min=0.90,
        limit=50,
        order_by="weight DESC"
    )

    # 核心记忆包括
    core_categories = {
        "身份信息": ["姓名", "昵称", "生日", "年龄"],
        "重要关系": ["家人", "配偶", "子女"],
        "核心特质": ["性格", "价值观", "信仰"],
        "绝对禁忌": ["过敏", "禁忌话题", "敏感事件"],
        "核心目标": ["人生目标", "当前追求"],
        "用户强调": ["用户明确要求记住的"]
    }

    # 示例核心记忆
    examples = [
        {
            "content": "用户姓名：李明，喜欢被叫小明",
            "category": "身份信息",
            "weight": 0.95,
            "tokens": 15
        },
        {
            "content": "对花生严重过敏，绝不能吃",
            "category": "绝对禁忌",
            "weight": 0.98,
            "tokens": 12
        },
        {
            "content": "妈妈身体不好，是最关心的人",
            "category": "重要关系",
            "weight": 0.92,
            "tokens": 14
        }
    ]

    self.loaded_memories.extend(core_memories)
    self.token_used += sum(m.tokens for m in core_memories)

    print(f"✅ Layer 1 加载完成：{len(core_memories)}条核心记忆，{self.token_used} tokens")
```

---

### Layer 2: 上下文相关记忆

**最重要的层：直接相关的记忆**

```python
async def load_layer2_contextual(
    self,
    user_id: str,
    context_analysis: dict
):
    """
    加载与当前对话上下文直接相关的记忆
    - 使用语义搜索
    - 结合关键词匹配
    - 考虑情感共鸣
    """

    # 提取上下文信息
    current_topic = context_analysis["topic"]
    keywords = context_analysis["keywords"]
    entities = context_analysis["entities"]  # 人名、地点等
    emotion = context_analysis["emotion"]

    # === 策略1: 语义搜索 ===
    semantic_memories = await self.semantic_search(
        user_id=user_id,
        query=current_topic,
        top_k=20,
        weight_min=0.50
    )

    # === 策略2: 关键词匹配 ===
    keyword_memories = await self.keyword_search(
        user_id=user_id,
        keywords=keywords,
        top_k=15
    )

    # === 策略3: 实体关联 ===
    entity_memories = []
    for entity in entities:
        # 如果提到了某个人/地点，加载相关记忆
        related = await self.db.get_memories(
            user_id=user_id,
            contains_entity=entity,
            limit=5
        )
        entity_memories.extend(related)

    # === 策略4: 情感共鸣 ===
    if emotion in ["难过", "焦虑", "兴奋"]:
        # 如果用户有强烈情绪，加载相关情感记忆
        emotional_memories = await self.db.get_memories(
            user_id=user_id,
            emotion=emotion,
            limit=10
        )
        entity_memories.extend(emotional_memories)

    # === 合并去重 ===
    all_candidates = self.merge_and_deduplicate([
        semantic_memories,
        keyword_memories,
        entity_memories
    ])

    # === 相关性评分 ===
    scored_memories = []
    for memory in all_candidates:
        score = self.calculate_relevance_score(
            memory,
            context_analysis
        )
        scored_memories.append((score, memory))

    # 按分数排序
    scored_memories.sort(reverse=True, key=lambda x: x[0])

    # === 加载最相关的，直到预算用完 ===
    loaded = 0
    budget_for_layer2 = 5000  # 为这一层预留5K tokens

    for score, memory in scored_memories:
        if self.token_used + memory.tokens > self.token_budget:
            break
        if self.token_used - self.initial_tokens > budget_for_layer2:
            break

        self.loaded_memories.append(memory)
        self.token_used += memory.tokens
        loaded += 1

    print(f"✅ Layer 2 加载完成：{loaded}条相关记忆")


def calculate_relevance_score(
    self,
    memory: Memory,
    context: dict
) -> float:
    """
    计算记忆与当前上下文的相关性分数
    """

    score = 0.0

    # 1. 语义相似度（最重要）
    semantic_sim = self.cosine_similarity(
        memory.embedding,
        context["embedding"]
    )
    score += semantic_sim * 0.40

    # 2. 关键词重叠
    keyword_overlap = len(
        set(memory.keywords) & set(context["keywords"])
    ) / max(len(memory.keywords), 1)
    score += keyword_overlap * 0.20

    # 3. 实体匹配
    entity_match = any(
        entity in memory.content
        for entity in context["entities"]
    )
    if entity_match:
        score += 0.15

    # 4. 情感匹配
    if memory.emotion == context["emotion"]:
        score += 0.10

    # 5. 记忆权重
    score += memory.weight * 0.15

    return score
```

---

### Layer 3: 最近活跃记忆

**时间维度：最近使用的记忆**

```python
async def load_layer3_recent(self, user_id: str):
    """
    加载最近活跃的记忆
    - 7天内被访问过的
    - 按访问时间排序
    - 排除已加载的
    """

    recent_memories = await self.db.get_memories(
        user_id=user_id,
        last_accessed_days=7,
        exclude=self.loaded_memory_ids,
        order_by="last_accessed DESC",
        limit=30
    )

    # 过滤：只加载中高权重的
    filtered = [
        m for m in recent_memories
        if m.weight >= 0.50
    ]

    # 加载
    loaded = 0
    budget_for_layer3 = 3000

    for memory in filtered:
        if self.token_used + memory.tokens > self.token_budget:
            break
        if loaded * 150 > budget_for_layer3:  # 粗略估算
            break

        self.loaded_memories.append(memory)
        self.token_used += memory.tokens
        loaded += 1

    print(f"✅ Layer 3 加载完成：{loaded}条最近活跃记忆")
```

---

### Layer 4: 联想记忆

**记忆链：从已加载的记忆联想到其他记忆**

```python
async def load_layer4_associative(
    self,
    user_id: str,
    loaded_memories: list
):
    """
    联想记忆加载
    - 从已加载的记忆出发
    - 找到相关联的记忆
    - 模拟人类的"想起来"过程

    例如：
    已加载："用户在学Python"
    联想到："用户报了Python课程"
    联想到："用户想转行做程序员"
    ```
    """

    associative_memories = []

    for memory in loaded_memories[-20:]:  # 只从最近20条联想

        # === 方法1: 从记忆的关联ID ===
        if memory.related_memory_ids:
            related = await self.db.get_memories_by_ids(
                memory.related_memory_ids
            )
            associative_memories.extend(related)

        # === 方法2: 语义相似 ===
        similar = await self.db.semantic_search(
            user_id=user_id,
            embedding=memory.embedding,
            top_k=3,
            exclude=self.loaded_memory_ids
        )
        associative_memories.extend(similar)

        # === 方法3: 共同标签 ===
        if memory.tags:
            tagged = await self.db.get_memories(
                user_id=user_id,
                tags_overlap=memory.tags,
                limit=3
            )
            associative_memories.extend(tagged)

    # 去重
    associative_memories = self.deduplicate(associative_memories)

    # 按相关性排序
    associative_memories.sort(
        key=lambda m: m.weight,
        reverse=True
    )

    # 加载
    loaded = 0
    budget_for_layer4 = 2000

    for memory in associative_memories:
        if self.token_used + memory.tokens > self.token_budget:
            break
        if loaded * 150 > budget_for_layer4:
            break

        self.loaded_memories.append(memory)
        self.token_used += memory.tokens
        loaded += 1

    print(f"✅ Layer 4 加载完成：{loaded}条联想记忆")
```

---

### Layer 5: 主题摘要

**压缩信息：主题级别的摘要**

```python
async def load_layer5_summaries(self, user_id: str):
    """
    加载主题摘要
    - 不加载详细记忆
    - 只加载每个主题的摘要
    - 提供全局上下文
    """

    # 获取所有主题摘要
    summaries = await self.db.get_topic_summaries(user_id)

    # 示例摘要
    example_summaries = [
        {
            "topic": "工作",
            "summary": "程序员，在XX公司，正在做电商项目",
            "memory_count": 45,
            "tokens": 30
        },
        {
            "topic": "学习",
            "summary": "在学Python，想转行，报了课程",
            "memory_count": 32,
            "tokens": 25
        },
        {
            "topic": "感情",
            "summary": "和女朋友在一起2年，关系稳定",
            "memory_count": 28,
            "tokens": 20
        }
    ]

    # 加载所有摘要（通常很小）
    for summary in summaries:
        if self.token_used + summary.tokens > self.token_budget:
            break

        self.loaded_memories.append({
            "type": "summary",
            "content": summary.summary,
            "topic": summary.topic,
            "detail_count": summary.memory_count
        })
        self.token_used += summary.tokens

    print(f"✅ Layer 5 加载完成：{len(summaries)}个主题摘要")
```

---

## 四、上下文分析系统

### 深度分析当前对话

```python
class ContextAnalyzer:
    """上下文分析器 - 理解当前对话"""

    async def analyze_context(
        self,
        current_input: str,
        conversation_history: list
    ) -> dict:
        """
        深度分析当前对话上下文
        决定应该加载哪些记忆
        """

        # === 使用LLM分析 ===
        analysis_prompt = f"""
分析这段对话，提取关键信息：

用户最新输入：
{current_input}

对话历史（最近3轮）：
{conversation_history[-3:]}

请提取：
1. 当前话题（一句话概括）
2. 关键词（5-10个）
3. 提到的实体（人名、地点、事件等）
4. 用户情绪（平静/开心/难过/焦虑/愤怒等）
5. 对话意图（闲聊/倾诉/求助/分享等）
6. 是否需要历史记忆（是/否，为什么）

输出JSON格式。
"""

        result = await self.llm_analyze(analysis_prompt)

        # 生成语义embedding
        embedding = await self.get_embedding(current_input)

        return {
            "topic": result["topic"],
            "keywords": result["keywords"],
            "entities": result["entities"],
            "emotion": result["emotion"],
            "intent": result["intent"],
            "need_history": result["need_history"],
            "embedding": embedding,
            "raw_input": current_input
        }
```

---

## 五、智能加载优化

### 优化策略1: 预加载

```python
class PreloadingOptimizer:
    """预加载优化器"""

    async def preload_for_user(self, user_id: str):
        """
        用户上线时预加载常用记忆
        - 减少首次对话的延迟
        - 缓存到Redis
        """

        # 预加载内容
        preload = {
            "core_memories": await self.load_core(user_id),
            "recent_active": await self.load_recent(user_id, days=3),
            "topic_summaries": await self.load_summaries(user_id)
        }

        # 缓存15分钟
        await self.redis.setex(
            f"preload:{user_id}",
            900,  # 15分钟
            json.dumps(preload)
        )

        return preload
```

---

### 优化策略2: 增量加载

```python
class IncrementalLoader:
    """增量加载器"""

    def __init__(self):
        self.current_load = []

    async def load_more_if_needed(
        self,
        user_id: str,
        conversation_turn: int
    ):
        """
        如果对话继续，增量加载更多记忆

        场景：
        - 用户突然提到新话题
        - 需要更深的历史信息
        - 联想到其他记忆
        """

        # 每3轮对话，检查是否需要更多记忆
        if conversation_turn % 3 == 0:

            # 分析最近3轮对话
            recent_topics = self.extract_topics(
                self.conversation_history[-3:]
            )

            # 如果出现新话题
            new_topics = set(recent_topics) - set(self.loaded_topics)

            if new_topics:
                # 增量加载新话题相关的记忆
                for topic in new_topics:
                    additional = await self.db.semantic_search(
                        user_id=user_id,
                        query=topic,
                        top_k=5,
                        exclude=self.loaded_memory_ids
                    )

                    self.current_load.extend(additional)
                    self.loaded_topics.add(topic)

                print(f"📥 增量加载：{len(additional)}条新记忆")
```

---

### 优化策略3: 懒加载细节

```python
class LazyDetailLoader:
    """懒加载详细信息"""

    async def load_summary_first_then_details(
        self,
        user_id: str,
        topic: str
    ):
        """
        先加载摘要，需要时再加载详细记忆

        流程：
        1. 初始加载：只加载摘要
        2. 用户提到具体话题：展开加载详细记忆
        3. 对话结束：卸载详细记忆
        """

        # 初始：只加载摘要
        summary = await self.db.get_topic_summary(user_id, topic)

        self.loaded_memories.append({
            "type": "summary",
            "topic": topic,
            "content": summary.content,
            "can_expand": True,
            "detail_ids": summary.related_memory_ids
        })

        # 如果用户深入讨论这个话题
        if self.is_discussing_topic(topic):
            # 展开加载详细记忆
            details = await self.db.get_memories_by_ids(
                summary.related_memory_ids
            )

            # 替换摘要为详细记忆
            self.loaded_memories.remove(summary)
            self.loaded_memories.extend(details)

            print(f"🔍 展开话题 '{topic}'：加载{len(details)}条详细记忆")
```

---

## 六、加载效果示例

### 示例对话1: 日常闲聊

```
用户："今天天气真好啊"

上下文分析：
- 话题：天气
- 关键词：["今天", "天气", "好"]
- 实体：[]
- 情绪：平静
- 意图：闲聊
- 需要历史记忆：否

加载决策：
→ 核心记忆（50条）：加载
→ 上下文相关：天气相关很少，跳过
→ 最近活跃（5条）：加载最近聊过的
→ 联想记忆：跳过
→ 主题摘要（10个）：加载

总计：65条记忆，约8K tokens
```

---

### 示例对话2: 提到具体人物

```
用户："我妈最近身体不太好，我很担心"

上下文分析：
- 话题：妈妈的健康
- 关键词：["妈妈", "身体", "不好", "担心"]
- 实体：["妈妈"]
- 情绪：焦虑、担心
- 意图：倾诉
- 需要历史记忆：是（妈妈相关的历史）

加载决策：
→ 核心记忆（50条）：包含"妈妈叫王芳，身体不好"
→ 上下文相关（25条）：
   • 所有提到"妈妈"的记忆
   • 健康相关的记忆
   • 之前表达担心的记忆
→ 情感共鸣（10条）：之前焦虑、担心的记忆
→ 联想记忆（5条）：家人、医院等相关
→ 主题摘要（8个）：加载

总计：98条记忆，约14K tokens

AI回应可以自然提及：
"小明，我记得你之前说过妈妈有高血压，最近是不是又不舒服了？你要不要陪她去医院看看？"
```

---

### 示例对话3: 突然提到旧事

```
用户："还记得我之前说过要学Python吗？我现在已经学完基础了！"

上下文分析：
- 话题：学习Python的进展
- 关键词：["Python", "学完", "基础"]
- 实体：["Python"]
- 情绪：兴奋、自豪
- 意图：分享成就
- 需要历史记忆：是（Python学习历史）

加载决策：
→ 核心记忆（50条）：加载
→ 上下文相关（30条）：
   • 所有Python学习相关的记忆
   • "想转行"的记忆
   • "报了课程"的记忆
→ 时间序列：按时间排序展示学习进程
→ 联想记忆（10条）：职业、目标相关
→ 主题摘要（10个）：加载

特殊处理：
→ 从温存层/冷存储检索Python相关记忆
→ 重新激活到活跃层
→ 权重提升

总计：100条记忆，约15K tokens

AI回应可以：
"哇小明！恭喜你！我记得你是3月1日开始学Python的，现在才过了不到2个月就学完基础了，进度很快啊！还记得吗，你当时说想转行做程序员，现在离目标又近了一步！接下来打算学什么？"

（自然地引用了多条历史记忆，展现了"陪伴感"）
```

---

## 七、加载性能监控

### 监控指标

```python
class LoadingMonitor:
    """加载性能监控"""

    def record_loading_metrics(self, loading_result: dict):
        """记录加载指标"""

        metrics = {
            # 基础指标
            "total_memories_loaded": loading_result["total_count"],
            "total_tokens_used": loading_result["total_tokens"],
            "loading_time_ms": loading_result["duration"],

            # 分层指标
            "layer1_core_count": loading_result["layers"]["core"],
            "layer2_contextual_count": loading_result["layers"]["contextual"],
            "layer3_recent_count": loading_result["layers"]["recent"],
            "layer4_associative_count": loading_result["layers"]["associative"],
            "layer5_summaries_count": loading_result["layers"]["summaries"],

            # 质量指标
            "relevance_score": loading_result["avg_relevance"],
            "hit_rate": loading_result["memory_hit_rate"],

            # 效率指标
            "cache_hit_rate": loading_result["cache_hits"] / loading_result["total_queries"],
            "db_query_count": loading_result["db_queries"],
            "llm_calls": loading_result["llm_analysis_calls"]
        }

        # 记录到监控系统
        self.prometheus.record(metrics)

        # 告警阈值
        if metrics["loading_time_ms"] > 1000:
            self.alert("加载时间过长", metrics)

        if metrics["total_tokens_used"] > 18000:
            self.alert("Token使用超预算", metrics)
```

---

## 八、总结

### 加载策略总览

```
╔══════════════════════════════════════════════════════╗
║           智能分层加载策略                             ║
╠══════════════════════════════════════════════════════╣
║                                                       ║
║  Layer 1: 核心记忆（50条，5K tokens）                 ║
║  ├─ 永久加载                                          ║
║  └─ 定义用户身份                                      ║
║                                                       ║
║  Layer 2: 上下文相关（25-30条，4-5K tokens）          ║
║  ├─ 语义搜索                                          ║
║  ├─ 关键词匹配                                        ║
║  ├─ 实体关联                                          ║
║  └─ 情感共鸣                                          ║
║                                                       ║
║  Layer 3: 最近活跃（15-20条，3K tokens）              ║
║  ├─ 7天内访问过                                       ║
║  └─ 按时间排序                                        ║
║                                                       ║
║  Layer 4: 联想记忆（10-15条，2K tokens）              ║
║  ├─ 从已加载记忆联想                                  ║
║  ├─ 语义相似                                          ║
║  └─ 标签匹配                                          ║
║                                                       ║
║  Layer 5: 主题摘要（1K tokens）                       ║
║  └─ 提供全局上下文                                    ║
║                                                       ║
║  总计：80-100条记忆，10-15K tokens                    ║
║                                                       ║
╚══════════════════════════════════════════════════════╝
```

### 核心优势

```
✅ 智能加载 - 只加载最相关的记忆
✅ 分层设计 - 核心必加载，其他按需加载
✅ 语义搜索 - 深度理解上下文相关性
✅ 联想机制 - 模拟人类记忆链
✅ 性能优化 - 预加载、缓存、增量加载
✅ 可控预算 - 始终控制在15K tokens内
```

### 效果对比

```
传统方案：
→ 加载最近N条 → 可能不相关
→ 全量加载 → 超出token限制
→ 固定规则 → 不够灵活

我们的方案：
→ 智能分层 → 保证相关性
→ 按需加载 → 控制token使用
→ LLM分析 → 深度理解上下文
→ 动态调整 → 适应不同场景
```

这个分层加载策略确保无论有多少记忆，每次都能加载最相关的，同时严格控制token使用！
