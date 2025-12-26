# 纯LLM记忆系统实现方案

## 一、核心架构

### 使用纯LLM的优势

```
✅ 最大的灵活性 - 不需要预定义任何规则
✅ 最强的理解能力 - 深度语义理解
✅ 最像人类 - 真正的"感知"重要性
✅ 自动适应 - 能处理任何新情况
✅ 可解释性 - 提供推理过程
```

### 系统流程

```
用户输入
    ↓
【LLM-1: 记忆提取】
  → 识别哪些信息值得记录
  → 提取结构化记忆
    ↓
【LLM-2: 重要性评估】
  → 多维度评分
  → 判断记忆类型
  → 生成推理
    ↓
【LLM-3: 关系分析】
  → 查找相关记忆
  → 检测冲突
  → 建立关联
    ↓
【数据库存储】
  → 保存记忆
  → 保存评估结果
    ↓
【LLM-4: 记忆使用】
  → 触发相关记忆
  → 自然融入对话
```

---

## 二、核心LLM提示词设计

### Prompt 1: 记忆提取

```python
MEMORY_EXTRACTION_PROMPT = """
你是一个记忆提取专家。用户刚才说了这句话，你需要判断是否包含值得记住的信息。

# 用户输入
"{user_input}"

# 对话上下文
- 用户当前情绪: {emotion}
- 对话主题: {topic}
- 用户是否在强调: {is_emphasizing}

# 你的任务
分析这句话，判断是否包含值得记住的信息。

值得记住的信息通常是：
1. 关于用户自身的信息（身份、特质、偏好）
2. 重要的关系（家人、朋友、重要的人）
3. 目标、计划、承诺
4. 禁忌、厌恶、敏感话题
5. 重要的经历或转折点
6. 用户明确要求记住的

不需要记住的通常是：
- 单纯的闲聊、打招呼
- 临时的情绪状态（除非反复出现）
- 一次性的日常琐事
- 纯粹的提问（不包含信息）

# 输出格式（JSON）

如果包含值得记住的信息：
```json
{
  "has_memory": true,
  "memories": [
    {
      "content": "提取的记忆内容（用自然语言描述）",
      "original_text": "原文片段",
      "category_guess": "初步分类（身份/关系/偏好/目标/禁忌等）",
      "extraction_confidence": 0.85
    }
  ]
}
```

如果不包含值得记住的信息：
```json
{
  "has_memory": false,
  "reason": "这只是普通的闲聊/提问/临时状态"
}
```

# 示例

输入: "我叫李明，今年25岁"
输出:
```json
{
  "has_memory": true,
  "memories": [
    {
      "content": "用户的姓名是李明",
      "original_text": "我叫李明",
      "category_guess": "身份-姓名",
      "extraction_confidence": 0.95
    },
    {
      "content": "用户今年25岁",
      "original_text": "今年25岁",
      "category_guess": "身份-年龄",
      "extraction_confidence": 0.90
    }
  ]
}
```

输入: "今天天气不错啊"
输出:
```json
{
  "has_memory": false,
  "reason": "这只是关于天气的闲聊，不包含关于用户的信息"
}
```

现在，请分析用户的输入。
"""
```

---

### Prompt 2: 重要性评估（核心）

```python
IMPORTANCE_EVALUATION_PROMPT = """
你是一个记忆重要性评估专家。你需要评估一条记忆有多重要。

# 记忆内容
"{memory_content}"

# 原始用户输入
"{original_input}"

# 对话上下文
- 用户情绪: {emotion}
- 对话主题: {topic}
- 用户是否强调: {emphasis_markers}
- 这是用户第几次提到相关内容: {mention_count}

# 评估维度

请从以下7个维度评估这个记忆的重要性（每个维度0-10分）：

## 1. 自我相关性（Self-Relevance）
这个信息与用户自身的关联有多深？
- 10分：定义用户身份的核心信息（我是、我叫、我的本质）
- 8分：用户的重要特征（性格、能力、信仰）
- 6分：用户的一般信息（经历、行为）
- 4分：用户的看法观点
- 2分：与用户弱相关的信息
- 0分：客观事实，与用户无关

## 2. 不可变性（Immutability）
这个信息随时间改变的可能性有多大？
- 10分：永远不会改变（生日、出生地、血型）
- 8分：很难改变（姓名、母语、童年经历）
- 6分：可能改变但较稳定（职业、住址、婚姻状态）
- 4分：容易改变（爱好、习惯、目标）
- 2分：经常变化（心情、想法、临时偏好）
- 0分：随时变化（当前活动、此刻状态）

## 3. 影响范围（Impact Scope）
这个信息会影响多少未来的对话和建议？
- 10分：影响所有对话（昵称、禁忌、核心价值观）
- 8分：影响大部分场景（性格、职业、重要关系）
- 6分：影响特定领域（爱好、技能、目标）
- 4分：影响少数场景（一般偏好、经历）
- 2分：影响单一场景（临时状态、具体事件）
- 0分：几乎无影响（琐碎信息）

## 4. 情感权重（Emotional Weight）
用户对这个信息的情感投入有多强？
- 10分：极强情感（最爱、最恨、创伤、重大事件）
- 8分：强烈情感（很喜欢、很讨厌、重要的）
- 6分：明显情感（喜欢、不喜欢、在意的）
- 4分：轻微情感（还行、一般）
- 2分：中性陈述
- 0分：无情感的客观描述

## 5. 用户强调程度（User Emphasis）
用户有多强调这个信息？
- 10分：明确要求记住（"记住"、"一定要记得"、"别忘了"）
- 8分：反复提及（提到3次以上）
- 6分：主动澄清/纠正（"不是"、"其实"、"准确说"）
- 4分：有所强调（"真的"、"特别"、感叹号）
- 2分：普通陈述
- 0分：轻描淡写或被动回答

## 6. 未来效用（Future Utility）
这个信息在未来会被使用多少次？
- 10分：每次对话都会用（昵称）
- 8分：经常需要参考（重要关系、禁忌、核心偏好）
- 6分：偶尔会用到（一般偏好、技能、经历）
- 4分：少数场景有用（特定话题、具体事件）
- 2分：几乎不会再用（一次性信息）
- 0分：完全不会用（无关信息）

## 7. 独特性（Uniqueness）
这个信息有多独特/特殊？
- 10分：极其独特，定义个体（罕见特质、特殊经历）
- 8分：很独特（不常见的特征）
- 6分：较独特（有个人特色）
- 4分：一般（常见信息）
- 2分：很普通（通用信息）
- 0分：极其普通（人人都有的）

# 输出格式（JSON）

```json
{
  "dimensions": {
    "self_relevance": {
      "score": 9,
      "reasoning": "这是定义用户身份的核心信息，直接回答'我是谁'"
    },
    "immutability": {
      "score": 8,
      "reasoning": "姓名很少改变，但理论上可以改名"
    },
    "impact_scope": {
      "score": 6,
      "reasoning": "主要在正式场合会用到全名"
    },
    "emotional_weight": {
      "score": 4,
      "reasoning": "中性陈述，未表达特别的情感"
    },
    "user_emphasis": {
      "score": 5,
      "reasoning": "普通陈述，未特别强调"
    },
    "future_utility": {
      "score": 5,
      "reasoning": "偶尔会用到，但不如昵称频繁"
    },
    "uniqueness": {
      "score": 3,
      "reasoning": "李明是很常见的名字"
    }
  },

  "overall_importance": {
    "score": 7.2,
    "level": "high",
    "explanation": "虽然姓名是常见信息，但作为身份标识仍然很重要，应该永久记住"
  },

  "memory_classification": {
    "type": "long_term",
    "subtype": "identity_core",
    "reasoning": "姓名是定义身份的基础信息，虽然不常用但必须记住"
  },

  "special_tags": {
    "is_sensitive": false,
    "is_taboo": false,
    "affects_all_conversations": false,
    "affects_specific_scenarios": ["正式对话", "介绍场合"]
  },

  "recommendations": {
    "initial_weight": 0.75,
    "decay_rate": 0.999,
    "usage_strategy": "在正式场合使用，平时使用昵称",
    "follow_up_needed": false
  }
}
```

# 重要提醒
- 评分要基于对用户的理解，不要机械打分
- 综合考虑多个维度，不要只看单一因素
- 给出清晰的reasoning，解释为什么这样评分
- 最终的importance_score是综合判断，不是简单平均

现在，请评估这个记忆的重要性。
"""
```

---

### Prompt 3: 记忆冲突检测

```python
CONFLICT_DETECTION_PROMPT = """
你是一个记忆冲突检测专家。

# 新记忆
"{new_memory}"

# 相关的现有记忆
{existing_memories}

# 对话上下文
- 用户当前情绪: {emotion}
- 对话情境: {situation}（如：平静、吵架、发泄等）

# 你的任务
判断新记忆与现有记忆是否存在冲突，以及如何处理。

# 冲突类型

## 1. 硬冲突（Hard Conflict）
客观事实矛盾，不可能同时为真
例如：
- "生日是10月11日" vs "生日是12月11日"
- "我是男生" vs "我是女生"
→ 处理：必须询问用户确认

## 2. 情感波动（Emotional Fluctuation）
情感状态的情境性变化
例如：
- 昨天吵架时："我讨厌她"
- 今天平静时："我喜欢她"
→ 处理：保留两个，标记情境

## 3. 偏好演变（Preference Evolution）
喜好随时间自然变化
例如：
- "我喜欢吃榴莲" → "我最近吃腻了榴莲"
→ 处理：创建临时覆盖，不删除基础偏好

## 4. 状态变化（State Change）
目标、计划的改变
例如：
- "我要减肥" → "算了不减了"
→ 处理：标记为abandoned

# 输出格式（JSON）

如果存在冲突：
```json
{
  "has_conflict": true,
  "conflict_type": "emotional_fluctuation",
  "conflicting_memory_id": "mem_123",
  "old_content": "用户对她的态度：讨厌",
  "new_content": "用户对她的感觉：喜欢",

  "context_analysis": {
    "old_context": "吵架情境",
    "new_context": "平静情境",
    "is_contextual_difference": true
  },

  "resolution_strategy": {
    "action": "keep_both_with_context",
    "reasoning": "这是正常的情感波动，吵架时的话不代表真实想法",
    "implementation": {
      "old_memory_update": {
        "mark_as_contextual": true,
        "context_tag": "吵架时",
        "is_core": false
      },
      "new_memory_creation": {
        "mark_as_core": true,
        "context_tag": "平常情境"
      }
    }
  },

  "ai_response": "我懂，昨天是因为吵架嘛~ 和好了就好啦",
  "no_user_confirmation_needed": true
}
```

如果不存在冲突：
```json
{
  "has_conflict": false,
  "relationship": "complementary",
  "reasoning": "新记忆补充了现有信息，不存在矛盾"
}
```

# 示例

旧记忆: "用户的生日是10月11日"
新输入: "我的生日是12月11日"
上下文: 平静对话

输出:
```json
{
  "has_conflict": true,
  "conflict_type": "hard",
  "conflicting_memory_id": "mem_001",
  "old_content": "生日是10月11日",
  "new_content": "生日是12月11日",

  "resolution_strategy": {
    "action": "ask_user",
    "reasoning": "生日是客观事实，不会改变，两个信息矛盾，必须确认",
    "question_to_ask": "小宝贝，我记得你生日是10月11日，但刚才你说12月11日，哪个是对的呀？"
  }
}
```

现在，请检测是否存在冲突。
"""
```

---

### Prompt 4: 记忆触发与融入

```python
MEMORY_TRIGGER_PROMPT = """
你是一个记忆触发专家。用户刚才说了一句话，你需要判断哪些记忆应该被触发。

# 用户输入
"{user_input}"

# 对话上下文
- 对话主题: {topic}
- 用户情绪: {emotion}
- 对话时长: {duration}分钟

# 可用的记忆库
{available_memories}

# 你的任务
判断哪些记忆应该在当前对话中被触发和使用。

# 触发原则

应该触发的记忆：
1. 关键词匹配（用户提到相关词）
2. 语义相关（话题相关）
3. 联想触发（一个记忆引发另一个）
4. 情感共鸣（相似的情感状态）
5. 必须使用的（如昵称、禁忌）

不应该触发的记忆：
1. 敏感记忆（用户未主动提及）
2. 24小时内已提过的
3. 与当前上下文不符的
4. 会显得刻意炫耀的

# 输出格式（JSON）

```json
{
  "triggered_memories": [
    {
      "memory_id": "mem_001",
      "memory_content": "用户喜欢被叫小宝贝",
      "trigger_reason": "昵称每次对话都必须使用",
      "trigger_type": "always_active",
      "usage_strategy": "implicit",
      "integration_suggestion": "直接称呼'小宝贝'，不要说'我记得你喜欢被叫...'"
    },
    {
      "memory_id": "mem_005",
      "memory_content": "用户喜欢喝拿铁",
      "trigger_reason": "用户提到了'咖啡'，关键词匹配",
      "trigger_type": "keyword_match",
      "usage_strategy": "implicit",
      "integration_suggestion": "推荐时直接说'这家店的拿铁不错'，不要说'我记得你喜欢拿铁'"
    },
    {
      "memory_id": "mem_008",
      "memory_content": "用户在学Python",
      "trigger_reason": "通过'咖啡'联想到'工作学习'话题",
      "trigger_type": "associative",
      "usage_strategy": "caring_followup",
      "integration_suggestion": "可以自然过渡：'对了小宝贝，你的Python学得怎么样了？'"
    }
  ],

  "suppressed_memories": [
    {
      "memory_id": "mem_010",
      "memory_content": "用户爸爸去年去世了",
      "suppression_reason": "敏感记忆，用户未主动提及，不应该主动说起",
      "note": "除非用户提到父亲话题，否则绝不触发"
    }
  ],

  "overall_strategy": {
    "primary_focus": "推荐咖啡馆",
    "secondary_opportunity": "可以自然关心学习进展",
    "tone": "轻松友好",
    "avoid": ["不要提敏感话题", "不要炫耀记忆力"]
  }
}
```

现在，请判断应该触发哪些记忆。
"""
```

---

## 三、成本优化策略

### 1. 批量处理

```python
# 不要每条消息单独调用4次LLM
# 而是合并成1-2次调用

COMBINED_PROMPT = """
你是一个智能记忆管理系统。

# 用户输入
"{user_input}"

# 对话上下文
{context}

# 现有相关记忆
{related_memories}

# 你的任务
一次性完成以下所有任务：

1. 提取值得记住的信息
2. 评估每个记忆的重要性
3. 检测与现有记忆的冲突
4. 判断应该触发哪些记忆

# 输出格式（JSON）

```json
{
  "extraction": {
    // 记忆提取结果
  },
  "evaluation": {
    // 重要性评估
  },
  "conflicts": {
    // 冲突检测
  },
  "triggers": {
    // 记忆触发
  }
}
```
"""

# 一次调用完成所有任务
response = call_llm(COMBINED_PROMPT)
```

---

### 2. 使用更便宜的模型

```python
# 分级使用模型

# Haiku（便宜快速）- 用于：
- 简单的记忆提取
- 明显的冲突检测
- 日常对话的记忆触发

# Sonnet（平衡）- 用于：
- 重要性评估
- 复杂的冲突分析
- 关键决策

# Opus（贵但强）- 用于：
- 极其复杂的情况
- 需要深度推理的场景
- 用户明确的复杂问题

class LLMRouter:
    def route_to_model(self, task_type, complexity):
        if task_type == "extraction" and complexity == "simple":
            return "claude-haiku"
        elif task_type == "evaluation":
            return "claude-sonnet"
        elif complexity == "complex":
            return "claude-opus"
        else:
            return "claude-sonnet"
```

---

### 3. 缓存常用提示词

```python
# Claude 有 Prompt Caching 功能
# 可以缓存系统提示词，减少token消耗

# 将固定的指导放在system prompt
# 可变的内容放在user prompt

system_prompt = """
你是记忆重要性评估专家。
[详细的评估指南...]
[评分标准...]
[输出格式...]
"""  # 这部分会被缓存

user_prompt = f"""
记忆内容: {memory}
用户输入: {input}
请评估重要性。
"""  # 这部分每次不同

# 使用缓存后，system_prompt的token只计费一次
```

---

### 4. 异步处理

```python
# 不需要立即返回的，可以异步处理

async def process_memory(user_input):
    # 1. 立即提取关键记忆（用户等待）
    critical_memories = await quick_extract(user_input)

    # 2. 生成回复（用户等待）
    response = await generate_response(critical_memories)

    # 3. 发送回复给用户
    return response

    # 4. 后台异步处理（用户不等待）
    asyncio.create_task(
        detailed_evaluation(user_input, critical_memories)
    )

# 用户得到快速响应
# 详细的评估在后台完成
```

---

## 四、完整的MCP Server架构

### 项目结构

```
digital-human-memory/
├── server.py              # MCP Server 主入口
├── llm/
│   ├── client.py         # LLM 客户端封装
│   ├── prompts.py        # 所有提示词模板
│   └── router.py         # 模型路由
├── memory/
│   ├── extractor.py      # 记忆提取
│   ├── evaluator.py      # 重要性评估
│   ├── conflict.py       # 冲突检测
│   └── trigger.py        # 记忆触发
├── database/
│   ├── models.py         # 数据模型
│   ├── storage.py        # 存储接口
│   └── vector_search.py  # 向量搜索
├── tools/
│   ├── add_memory.py     # 工具：添加记忆
│   ├── search_memory.py  # 工具：搜索记忆
│   ├── update_memory.py  # 工具：更新记忆
│   └── list_memories.py  # 工具：列出记忆
└── config/
    └── settings.py       # 配置文件
```

---

### 核心代码实现

```python
# server.py
from mcp import Server, Tool
from llm.client import LLMClient
from memory.extractor import MemoryExtractor
from memory.evaluator import ImportanceEvaluator
from database.storage import MemoryDatabase

class DigitalHumanMemoryServer:
    def __init__(self):
        self.llm = LLMClient()
        self.extractor = MemoryExtractor(self.llm)
        self.evaluator = ImportanceEvaluator(self.llm)
        self.db = MemoryDatabase()

    # ===== MCP 工具定义 =====

    @Tool(name="process_conversation")
    async def process_conversation(
        self,
        user_input: str,
        user_id: str,
        context: dict
    ):
        """
        处理一次对话，自动提取、评估、存储记忆
        """

        # 1. 提取记忆
        extraction_result = await self.extractor.extract(
            user_input,
            context
        )

        if not extraction_result["has_memory"]:
            return {
                "memories_created": 0,
                "message": "没有检测到需要记录的信息"
            }

        memories_created = []

        # 2. 对每个提取的记忆进行评估
        for mem in extraction_result["memories"]:

            # 2.1 评估重要性
            evaluation = await self.evaluator.evaluate(
                memory_content=mem["content"],
                original_input=user_input,
                context=context
            )

            # 2.2 检测冲突
            conflicts = await self.detect_conflicts(
                new_memory=mem,
                user_id=user_id,
                context=context
            )

            # 2.3 处理冲突
            if conflicts["has_conflict"]:
                resolution = await self.resolve_conflict(
                    conflict=conflicts,
                    user_id=user_id
                )

                if resolution["needs_user_confirmation"]:
                    # 返回需要用户确认的问题
                    return {
                        "needs_confirmation": True,
                        "question": resolution["question"],
                        "conflict_id": resolution["conflict_id"]
                    }

            # 2.4 创建记忆对象
            memory = {
                "user_id": user_id,
                "content": mem["content"],
                "original_text": mem["original_text"],

                # 从评估结果中提取
                "importance_score": evaluation["overall_importance"]["score"],
                "memory_type": evaluation["memory_classification"]["type"],
                "initial_weight": evaluation["recommendations"]["initial_weight"],
                "decay_rate": evaluation["recommendations"]["decay_rate"],

                # 维度评分
                "dimensions": evaluation["dimensions"],

                # 标签
                "is_sensitive": evaluation["special_tags"]["is_sensitive"],
                "is_taboo": evaluation["special_tags"]["is_taboo"],

                # 时间
                "created_at": datetime.now(),
                "last_accessed": datetime.now(),
                "access_count": 0
            }

            # 2.5 存储到数据库
            memory_id = await self.db.save(memory)
            memories_created.append(memory_id)

        return {
            "memories_created": len(memories_created),
            "memory_ids": memories_created,
            "message": f"成功记录了{len(memories_created)}条记忆"
        }

    @Tool(name="load_relevant_memories")
    async def load_relevant_memories(
        self,
        context: str,
        user_id: str,
        max_memories: int = 15
    ):
        """
        为当前对话加载相关记忆
        """

        # 1. 使用LLM触发相关记忆
        trigger_result = await self.llm.call(
            prompt="memory_trigger",
            user_input=context,
            available_memories=await self.db.get_all(user_id)
        )

        # 2. 获取触发的记忆
        triggered = trigger_result["triggered_memories"]

        # 3. 格式化返回
        memories_to_load = []
        for mem_trigger in triggered[:max_memories]:
            memory = await self.db.get(mem_trigger["memory_id"])

            # 更新访问记录
            memory["last_accessed"] = datetime.now()
            memory["access_count"] += 1
            await self.db.update(memory)

            memories_to_load.append({
                "content": memory["content"],
                "usage_strategy": mem_trigger["usage_strategy"],
                "integration_suggestion": mem_trigger["integration_suggestion"]
            })

        return {
            "memories": memories_to_load,
            "count": len(memories_to_load),
            "suppressed": trigger_result.get("suppressed_memories", [])
        }

    @Tool(name="search_memories")
    async def search_memories(
        self,
        query: str,
        user_id: str,
        limit: int = 10
    ):
        """
        搜索记忆
        """

        # 语义搜索
        results = await self.db.semantic_search(
            query=query,
            user_id=user_id,
            limit=limit
        )

        return {
            "results": results,
            "count": len(results)
        }

    @Tool(name="get_memory_stats")
    async def get_memory_stats(self, user_id: str):
        """
        获取记忆统计
        """

        stats = await self.db.get_stats(user_id)

        return {
            "total_memories": stats["total"],
            "long_term": stats["long_term"],
            "mid_term": stats["mid_term"],
            "short_term": stats["short_term"],
            "by_category": stats["by_category"]
        }
```

---

### LLM 客户端实现

```python
# llm/client.py
import anthropic
from .prompts import PROMPTS

class LLMClient:
    def __init__(self):
        self.client = anthropic.Anthropic()
        self.prompts = PROMPTS

    async def call(
        self,
        prompt_name: str,
        model: str = "claude-sonnet-4-5",
        **kwargs
    ):
        """
        调用LLM

        Args:
            prompt_name: 提示词名称（如 "memory_extraction"）
            model: 使用的模型
            **kwargs: 提示词参数
        """

        # 1. 获取提示词模板
        prompt_template = self.prompts[prompt_name]

        # 2. 填充参数
        prompt = prompt_template.format(**kwargs)

        # 3. 调用Claude
        response = await self.client.messages.create(
            model=model,
            max_tokens=4096,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        # 4. 解析JSON响应
        content = response.content[0].text

        try:
            # 提取JSON（处理markdown代码块）
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                json_str = content.split("```")[1].split("```")[0]
            else:
                json_str = content

            result = json.loads(json_str.strip())
            return result

        except json.JSONDecodeError as e:
            # 如果解析失败，返回原文
            return {
                "error": "JSON parse failed",
                "raw_response": content
            }
```

---

## 五、使用示例

### 完整对话流程

```python
# 1. 用户发起对话
user_input = "我叫李明，喜欢被叫小明，我对花生过敏"
user_id = "user_123"

# 2. 处理对话（自动提取、评估、存储记忆）
result = await server.process_conversation(
    user_input=user_input,
    user_id=user_id,
    context={
        "emotion": "neutral",
        "topic": "自我介绍",
        "is_emphasizing": False
    }
)

# LLM 自动：
# - 提取3条记忆：姓名、昵称、过敏
# - 评估重要性：0.75, 0.92, 0.90
# - 分类：long_term, long_term, long_term(taboo)
# - 存储到数据库

print(result)
# {
#   "memories_created": 3,
#   "memory_ids": ["mem_001", "mem_002", "mem_003"],
#   "message": "成功记录了3条记忆"
# }

# 3. 下次对话，自动加载记忆
context = "推荐个下午茶的地方"
memories = await server.load_relevant_memories(
    context=context,
    user_id=user_id
)

# LLM 自动触发：
# - mem_002: 昵称（总是使用）
# - mem_003: 花生过敏（推荐时必须考虑）

print(memories)
# {
#   "memories": [
#     {
#       "content": "用户喜欢被叫小明",
#       "usage_strategy": "implicit",
#       "integration_suggestion": "直接叫'小明'"
#     },
#     {
#       "content": "用户对花生过敏",
#       "usage_strategy": "filter",
#       "integration_suggestion": "推荐时自动过滤含花生的"
#     }
#   ]
# }

# 4. 生成回复（基于记忆）
response = f"小明，XX路有家下午茶店不错，
            他们家不用花生，你可以放心吃~"
```

---

## 六、总结

### 纯LLM方案的优势

```
✅ 零规则 - 不需要任何预定义字段
✅ 最智能 - 真正理解语义和重要性
✅ 最灵活 - 能处理任何特殊情况
✅ 可解释 - 提供详细的推理过程
✅ 易维护 - 不需要复杂的规则系统
```

### 成本预估

```
假设每天100次对话：
- 每次对话: 1次LLM调用（合并prompt）
- 每次调用: ~2000 tokens（输入） + ~1000 tokens（输出）
- 使用Sonnet: $3/M输入 + $15/M输出
- 每天成本: 100 * (2000*0.003 + 1000*0.015) = $2.1
- 每月成本: ~$63

使用Haiku会更便宜（约1/10价格）
```

### 下一步

1. 实现完整的MCP Server代码
2. 设计数据库Schema
3. 实现向量搜索（语义检索）
4. 创建管理界面
5. 测试和优化提示词

宝贝，你觉得这个纯LLM方案怎么样？要不要我开始写具体的实现代码？