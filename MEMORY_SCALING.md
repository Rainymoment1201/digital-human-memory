# 记忆容量管理与扩展方案 - 处理海量记忆

## 核心问题

### 记忆爆炸场景

```
用户聊了1万轮对话：
- 假设30%需要记录 → 3000条记忆
- 每条记忆平均50字 → 150,000字
- 加上元数据和关联 → 300,000+ tokens

问题：
1. 无法全部加载到上下文（Claude最多200K tokens）
2. 检索效率低
3. 成本高（每次对话都加载）
4. 大量低价值记忆占用空间
```

---

## 一、多层次记忆管理策略

### 核心理念：模拟人类的记忆管理

```
人类不会"记住所有事"，而是：
✓ 核心记忆：总是记得（姓名、关系、禁忌）
✓ 活跃记忆：经常用的（当前话题相关）
✓ 休眠记忆：不常用但保留（旧事件）
✓ 已遗忘：彻底删除或归档

AI也应该这样分层管理
```

---

## 二、五层记忆架构

### Layer 1: 核心记忆层（Core Memory）

**始终加载，永不遗忘**

```python
CORE_MEMORY_CRITERIA = {
    "max_size": 50,  # 最多50条
    "total_tokens": 5000,  # 最多5K tokens

    "must_include": [
        "用户身份信息（姓名、昵称、生日等）",
        "重要关系（父母、配偶、子女等）",
        "绝对禁忌（过敏、信仰禁忌等）",
        "核心价值观",
        "用户明确要求记住的"
    ],

    "selection_criteria": {
        "weight": ">= 0.90",
        "type": "long_term",
        "is_defining": True  # 定义用户身份的
    }
}

# 示例核心记忆
core_memories = [
    "用户姓名：李明，喜欢被叫小明",
    "生日：3月15日",
    "对花生严重过敏",
    "是回族，不吃猪肉",
    "妈妈叫王芳，身体不好",
    "爸爸去年去世了（敏感）",
    "程序员，在XX公司工作",
    "内向，有社交恐惧症",
    ...
]

# 核心记忆特点
→ 每次对话都加载
→ 权重极高（>= 0.90）
→ 几乎不衰减
→ 定期审查（确保仍然核心）
```

---

### Layer 2: 活跃记忆层（Active Memory）

**最近使用的，当前相关的**

```python
ACTIVE_MEMORY_CRITERIA = {
    "max_size": 200,  # 最多200条
    "total_tokens": 20000,  # 最多20K tokens

    "include": [
        "最近7天访问过的记忆",
        "当前话题相关的记忆",
        "用户正在追踪的目标/项目",
        "最近的重要事件"
    ],

    "selection_criteria": {
        "last_accessed": "< 7 days",
        "weight": ">= 0.60",
        "access_count": ">= 2"  # 至少被访问2次
    }
}

# 动态管理
class ActiveMemoryManager:
    def update_active_pool(self):
        """每次对话后更新活跃记忆池"""

        # 1. 最近访问的自动进入
        recent = self.db.get_memories(
            last_accessed_days=7,
            limit=100
        )

        # 2. 当前话题相关的
        contextual = self.db.semantic_search(
            query=self.current_topic,
            limit=50
        )

        # 3. 高权重的长期记忆
        important = self.db.get_memories(
            weight_min=0.75,
            type="long_term",
            limit=50
        )

        # 4. 合并去重，最多200条
        active_pool = self.merge_and_rank(
            recent, contextual, important,
            max_size=200
        )

        return active_pool

# 每次对话加载策略
每次对话：
→ 核心记忆（50条，必加载）
→ 活跃记忆（根据相关度选20-30条）
→ 总计约 80条记忆，10K tokens
```

---

### Layer 3: 温存记忆层（Warm Memory）

**不常用，但有价值，可快速调取**

```python
WARM_MEMORY_CRITERIA = {
    "max_size": 1000,  # 最多1000条
    "storage": "数据库（快速检索）",

    "include": [
        "7-90天内访问过的记忆",
        "中等权重的记忆",
        "用户的一般偏好",
        "历史事件和经历"
    ],

    "selection_criteria": {
        "last_accessed": "7-90 days",
        "weight": "0.40-0.75",
        "type": ["long_term", "mid_term"]
    }
}

# 按需加载
当用户提到相关话题时：
→ 从温存层检索相关记忆
→ 临时加载到活跃层
→ 使用后权重提升，可能升级

例如：
用户突然说："还记得我们之前聊过的那个项目吗？"
→ 语义搜索温存层
→ 找到相关记忆
→ 加载到当前对话
→ 权重提升，移到活跃层
```

---

### Layer 4: 冷存储层（Cold Storage）

**长期不用，但保留，需要时归档调取**

```python
COLD_STORAGE_CRITERIA = {
    "max_size": 10000,  # 最多1万条
    "storage": "归档数据库/文件",

    "include": [
        "90天以上未访问",
        "低权重的历史记忆",
        "已完成的目标/项目",
        "过时的信息"
    ],

    "selection_criteria": {
        "last_accessed": "> 90 days",
        "weight": "< 0.40",
        "status": ["completed", "abandoned", "outdated"]
    }
}

# 归档策略
定期任务（每周）：
→ 扫描90天未访问的记忆
→ 权重 < 0.4 → 移到冷存储
→ 压缩存储，减少空间
→ 需要时可以恢复

冷存储记忆不主动加载，但：
→ 用户明确提到时可以检索
→ 可以生成"回忆摘要"
→ 作为用户画像的一部分
```

---

### Layer 5: 遗忘层（Forgotten）

**彻底删除或极简归档**

```python
FORGOTTEN_CRITERIA = {
    "delete_conditions": [
        "180天以上未访问 + 权重 < 0.2",
        "用户明确要求删除",
        "短期记忆且已过时",
        "冲突记忆被纠正后的旧版本"
    ]
}

# 遗忘策略
自动遗忘：
→ 短期记忆：7天后自动遗忘
→ 低价值记忆：180天 + 权重<0.2 → 删除
→ 用户纠正的错误记忆：立即删除

保护机制：
→ 核心记忆：永不遗忘
→ 高权重记忆：即使长期不用也保留
→ 用户明确要求记住的：不自动遗忘
```

---

## 三、记忆压缩与合并

### 策略1: 相似记忆合并

```python
class MemoryConsolidation:
    """记忆整合 - 合并相似的记忆"""

    def consolidate_similar_memories(self, memories):
        """
        将多条相似的记忆合并成一条
        模拟人类的记忆整合过程
        """

        # 示例：零散记忆
        memories = [
            "用户喜欢喝咖啡（2024-01-15）",
            "用户每天都喝咖啡（2024-02-20）",
            "用户最喜欢的是拿铁（2024-03-10）",
            "用户对咖啡很讲究（2024-04-05）"
        ]

        # 使用LLM整合
        consolidated = self.llm_consolidate(memories)

        # 整合后
        return {
            "content": "用户是资深咖啡爱好者，每天都喝，最喜欢拿铁",
            "source_memories": ["mem_001", "mem_015", "mem_032", "mem_048"],
            "consolidation_date": "2024-04-10",
            "confidence": 0.95
        }

        # 删除原始零散记忆，保留整合后的
```

---

### 策略2: 时间段摘要

```python
class TemporalSummary:
    """时间段摘要 - 将一段时间的记忆总结"""

    def create_period_summary(self, start_date, end_date):
        """
        为一段时间创建摘要
        类似人类的"那段时间我在做XX"
        """

        # 获取时间段内的所有记忆
        memories = self.db.get_memories_between(start_date, end_date)

        # 使用LLM生成摘要
        summary = self.llm_summarize(memories, period=(start_date, end_date))

        return {
            "period": "2024年1-3月",
            "summary": """
                这段时间用户主要在做：
                - 学习Python，每周投入10+小时
                - 准备转行做程序员
                - 开始健身，但中途放弃了
                - 和女朋友关系很好，经常约会
                - 工作上有些压力，但整体状态不错
            """,
            "key_events": [
                "2月15日：决定转行",
                "3月1日：开始系统学习Python",
                "3月20日：放弃健身计划"
            ],
            "detailed_memories_count": 156,
            "compressed_tokens": 500  # 从7800 tokens压缩到500
        }

        # 保留摘要 + 关键事件
        # 删除/归档详细记忆
```

---

### 策略3: 主题聚类

```python
class TopicClustering:
    """主题聚类 - 按主题组织记忆"""

    def cluster_by_topic(self):
        """将记忆按主题聚类，便于管理"""

        clusters = {
            "工作相关": {
                "summary": "程序员，在XX公司，最近在做电商项目",
                "memories": ["mem_010", "mem_025", ...],
                "key_points": ["职业", "公司", "项目"],
                "last_updated": "2024-04-01"
            },

            "学习成长": {
                "summary": "在学Python，准备转行，报了线上课程",
                "memories": ["mem_033", "mem_041", ...],
                "key_points": ["Python", "转行", "学习"],
                "last_updated": "2024-04-05"
            },

            "感情生活": {
                "summary": "和女朋友在一起2年，关系稳定，偶尔有小矛盾",
                "memories": ["mem_008", "mem_019", ...],
                "key_points": ["女朋友", "恋爱", "约会"],
                "last_updated": "2024-04-03"
            }
        }

        # 加载记忆时：
        # 1. 先加载主题摘要（轻量）
        # 2. 根据当前话题，展开相关主题的详细记忆
        # 3. 其他主题保持聚合状态
```

---

## 四、智能加载策略

### 分层加载方案

```python
class SmartMemoryLoader:
    """智能记忆加载器"""

    def load_for_conversation(self, context, user_id):
        """
        为当前对话智能加载记忆
        目标：控制在 15K tokens 以内
        """

        loaded_memories = []
        token_budget = 15000
        token_used = 0

        # === 第1层：核心记忆（必加载）===
        core = self.load_core_memories(user_id)
        loaded_memories.extend(core)
        token_used += self.count_tokens(core)
        # ~5000 tokens

        # === 第2层：上下文相关（语义检索）===
        if token_used < token_budget:
            contextual = self.semantic_search(
                query=context,
                user_id=user_id,
                max_tokens=token_budget - token_used,
                limit=30
            )
            loaded_memories.extend(contextual)
            token_used += self.count_tokens(contextual)
        # ~5000 tokens

        # === 第3层：最近活跃（时间相关）===
        if token_used < token_budget:
            recent = self.get_recent_active(
                user_id=user_id,
                days=7,
                max_tokens=token_budget - token_used,
                limit=20
            )
            loaded_memories.extend(recent)
            token_used += self.count_tokens(recent)
        # ~3000 tokens

        # === 第4层：主题摘要（压缩信息）===
        if token_used < token_budget:
            summaries = self.get_topic_summaries(user_id)
            loaded_memories.extend(summaries)
            token_used += self.count_tokens(summaries)
        # ~2000 tokens

        return {
            "memories": loaded_memories,
            "total_tokens": token_used,
            "layers": {
                "core": len(core),
                "contextual": len(contextual),
                "recent": len(recent),
                "summaries": len(summaries)
            }
        }
```

---

### 动态权重调整

```python
class DynamicWeightAdjustment:
    """动态权重调整 - 根据使用频率自动调整"""

    def adjust_weights_based_on_usage(self):
        """
        定期任务：根据使用情况调整权重
        模拟人类记忆的强化和衰退
        """

        for memory in self.db.get_all_memories():

            # 1. 访问频率奖励
            if memory.access_count > 10:
                memory.weight += 0.05
            elif memory.access_count > 5:
                memory.weight += 0.02

            # 2. 时间衰减（根据类型）
            days_since_access = (now() - memory.last_accessed).days

            if memory.type == "short_term":
                decay = 0.95 ** days_since_access  # 快速衰减
            elif memory.type == "mid_term":
                decay = 0.99 ** days_since_access  # 中等衰减
            else:  # long_term
                decay = 0.999 ** days_since_access  # 极慢衰减

            memory.weight *= decay

            # 3. 自动分层
            if memory.weight >= 0.90:
                memory.layer = "core"
            elif memory.weight >= 0.60:
                memory.layer = "active"
            elif memory.weight >= 0.40:
                memory.layer = "warm"
            elif memory.weight >= 0.20:
                memory.layer = "cold"
            else:
                memory.layer = "forgotten"

            self.db.update(memory)
```

---

## 五、记忆生命周期管理

### 完整流程

```
【诞生】新记忆创建
    ↓
【评估】LLM判断重要性
    ↓
【分层】自动分配到合适的层
    ├─ 核心层（权重 >= 0.90）
    ├─ 活跃层（权重 0.60-0.90）
    ├─ 温存层（权重 0.40-0.60）
    └─ 冷存储（权重 < 0.40）
    ↓
【使用】在对话中被触发使用
    ├─ 访问次数 +1
    ├─ 权重可能提升
    └─ 可能升层
    ↓
【衰减】时间流逝，权重下降
    └─ 可能降层
    ↓
【整合】定期任务
    ├─ 合并相似记忆
    ├─ 生成时间段摘要
    ├─ 主题聚类
    └─ 清理低价值记忆
    ↓
【归档/遗忘】
    ├─ 90天不用 → 冷存储
    ├─ 180天不用 + 低权重 → 删除
    └─ 核心记忆 → 永久保留
```

---

## 六、实际数字测算

### 场景：1万轮对话

```
初始估算：
- 1万轮对话
- 30%需要记录 → 3000条记忆
- 每条50字 → 150K字 = 100K+ tokens

应用五层架构后：

【核心层】50条（必加载）
  → 姓名、关系、禁忌等
  → 5K tokens

【活跃层】200条
  → 每次加载20-30条最相关的
  → 3-5K tokens

【温存层】1000条
  → 按需检索，不常加载
  → 需要时临时加载2-3条

【冷存储】1750条
  → 归档，几乎不加载
  → 可生成摘要（100 tokens）

【已遗忘/删除】0条
  → 真正的低价值记忆才删除

实际每次对话加载：
  核心50条 + 活跃30条 + 摘要若干
  = 约80-100条记忆
  = 10-15K tokens
  ✅ 完全可控！

存储总量：
  3000条记忆
  但通过：
  - 合并：减少20%
  - 摘要：压缩50%
  - 删除：清理10%
  实际：~2100条 + 摘要
```

---

## 七、LLM辅助的记忆管理

### Prompt: 记忆整合

```python
MEMORY_CONSOLIDATION_PROMPT = """
你是记忆整合专家。以下是用户关于同一主题的多条记忆，请整合成一条简洁的记忆。

# 原始记忆
{memories}

# 要求
1. 保留所有关键信息
2. 去除重复和冗余
3. 用简洁的语言表达
4. 保留时间线（如果重要）
5. 标注置信度

# 输出格式
```json
{
  "consolidated_memory": "整合后的记忆内容",
  "key_points": ["要点1", "要点2"],
  "timeline": ["时间1: 事件1", "时间2: 事件2"],
  "confidence": 0.95,
  "tokens_saved": 500  // 压缩后节省的tokens
}
```

示例：

原始记忆:
- "用户喜欢喝咖啡（2024-01）"
- "用户每天早上喝拿铁（2024-02）"
- "用户说咖啡是生活必需品（2024-03）"

整合:
```json
{
  "consolidated_memory": "用户是咖啡爱好者，每天早上必喝拿铁，认为咖啡是生活必需品",
  "key_points": ["咖啡爱好者", "每天喝拿铁", "生活必需品"],
  "confidence": 0.95,
  "tokens_saved": 120
}
```

现在，请整合这些记忆。
"""
```

---

### Prompt: 时间段摘要

```python
PERIOD_SUMMARY_PROMPT = """
你是记忆摘要专家。请为用户的一段时间生成记忆摘要。

# 时间段
{start_date} 至 {end_date}

# 这段时间的记忆（{count}条）
{memories}

# 要求
生成一个简洁的摘要，包括：
1. 这段时间的主要活动
2. 重要事件
3. 状态变化
4. 关键决定

# 输出格式
```json
{
  "period": "2024年1-3月",
  "summary": "这段时间用户主要在...",
  "key_activities": ["活动1", "活动2"],
  "important_events": [
    {"date": "2024-01-15", "event": "决定学Python"}
  ],
  "state_changes": {
    "before": "工作稳定但想转行",
    "after": "开始系统学习，准备转行"
  },
  "key_decisions": ["决定转行做程序员"],
  "original_tokens": 5000,
  "summary_tokens": 300
}
```

现在，请生成摘要。
"""
```

---

## 八、总结

### 五层架构解决记忆爆炸

```
核心层（50条）
  → 永久加载，定义用户身份
  → ~5K tokens

活跃层（200条，选30条加载）
  → 最近使用的，当前相关的
  → ~5K tokens

温存层（1000条）
  → 按需检索，不常加载

冷存储（1万条）
  → 归档压缩，几乎不用

遗忘层
  → 彻底删除低价值记忆

每次对话实际加载：
  80-100条记忆，10-15K tokens
  ✅ 完全可控！
```

### 核心策略

```
✅ 分层管理 - 不是所有记忆都平等
✅ 智能加载 - 只加载需要的
✅ 记忆压缩 - 合并、摘要、聚类
✅ 自动衰减 - 不用的自然遗忘
✅ 动态调整 - 根据使用频率调整层级
```

### 对比其他方案

```
其他厂商：
- 简单压缩：损失细节
- 固定窗口：只保留最近N条
- 全量摘要：失去个性化细节

我们的方案：
- 分层保留：核心永存，细节可查
- 智能加载：按需取用
- LLM整合：保留语义，压缩冗余
- 动态管理：自动优化
```

宝贝，这个五层架构能完美解决记忆爆炸问题！无论用户聊多少轮，都能保持高效和精准！你觉得怎么样？