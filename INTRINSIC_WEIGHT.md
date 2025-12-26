# 内在权重系统 - 一次就记住的记忆

## 问题：之前的设计缺陷

### ❌ 错误假设：
```
高权重 = 需要重复多次
```

### ✅ 真实情况：
```
有些信息说一次就该永久记住！

"我叫李明" → 说一次就该记住，不需要重复
"我的生日是3月15日" → 说一次就该记住
"我喜欢被叫小宝贝" → 说一次就该记住
"我爸爸去年去世了" → 说一次就该记住，且不该反复提
```

---

## 一、内在权重 vs 强化权重

### 核心概念：权重有两个来源

```python
最终权重 = 内在权重 + 强化权重

内在权重 (Intrinsic Weight):
  - 基于内容本身的重要性
  - 一次性确定，不依赖重复
  - "这个信息本质上有多重要"

强化权重 (Reinforcement Weight):
  - 基于重复、确认、使用
  - 随时间和互动动态变化
  - "我们对这个信息有多熟悉"
```

---

## 二、内在权重判定系统

### 🎯 核心身份信息（一次就永久记住）

```python
class IntrinsicHighWeight:
    """内在高权重 - 不需要重复就该永久记住"""

    def calculate_intrinsic_weight(self, content):
        """基于内容语义判断内在权重"""

        intrinsic_weight = 0.5  # 默认基础值

        # === 1. 核心身份信息（最高优先级）===
        identity_patterns = {
            "姓名": {
                "patterns": [r"我叫(.+)", r"我的名字是(.+)", r"叫我(.+)"],
                "weight": 0.95,
                "category": "identity",
                "note": "姓名是最核心的身份信息"
            },
            "生日": {
                "patterns": [r"我的生日是(.+)", r"我生日(.+)", r"我.*[出生]于(.+)"],
                "weight": 0.95,
                "category": "identity",
                "note": "生日只会说一次"
            },
            "年龄": {
                "patterns": [r"我今年(.+)岁", r"我(.+)岁了"],
                "weight": 0.90,
                "category": "identity",
                "note": "年龄是基础信息"
            },
            "性别": {
                "patterns": [r"我是(男|女)(生|的)", r"作为一个(男|女)(人|孩子)"],
                "weight": 0.95,
                "category": "identity",
                "note": "性别是基础信息"
            },
            "职业": {
                "patterns": [r"我是.*?(工程师|医生|教师|学生)", r"我在(.+)工作", r"我的工作是"],
                "weight": 0.85,
                "category": "identity",
                "note": "职业是身份认知"
            },
            "家乡": {
                "patterns": [r"我是(.+)人", r"我来自(.+)", r"我老家(.+)"],
                "weight": 0.80,
                "category": "identity"
            }
        }

        for info_type, config in identity_patterns.items():
            for pattern in config["patterns"]:
                if re.search(pattern, content):
                    intrinsic_weight = max(intrinsic_weight, config["weight"])
                    return {
                        "weight": intrinsic_weight,
                        "category": "core_identity",
                        "type": info_type,
                        "reason": f"核心身份信息：{info_type}",
                        "repetition_needed": False  # 不需要重复
                    }

        # === 2. 重要关系（一次记住）===
        relationship_patterns = {
            "父母": {
                "patterns": [r"我(爸|爸爸|妈|妈妈|父亲|母亲)", r"我的(父母|爹妈)"],
                "weight": 0.90,
                "note": "父母是最重要的关系"
            },
            "伴侣": {
                "patterns": [
                    r"我(老婆|老公|男朋友|女朋友|对象)",
                    r"我的(妻子|丈夫|爱人)"
                ],
                "weight": 0.90,
                "note": "伴侣是核心关系"
            },
            "子女": {
                "patterns": [r"我(儿子|女儿|孩子)", r"我的(小孩|宝宝)"],
                "weight": 0.90,
                "note": "子女是核心关系"
            },
            "宠物": {
                "patterns": [r"我养了.*?叫(.+)", r"我的(猫|狗|宠物)叫"],
                "weight": 0.75,
                "note": "宠物对有些人很重要"
            }
        }

        for rel_type, config in relationship_patterns.items():
            for pattern in config["patterns"]:
                if re.search(pattern, content):
                    intrinsic_weight = max(intrinsic_weight, config["weight"])
                    return {
                        "weight": intrinsic_weight,
                        "category": "important_relationship",
                        "type": rel_type,
                        "reason": f"重要关系：{rel_type}",
                        "repetition_needed": False
                    }

        # === 3. 核心偏好（一次记住，但可以用来验证）===
        preference_patterns = {
            "称呼偏好": {
                "patterns": [r"叫我(.+)", r"(别|不要)叫我(.+)"],
                "weight": 0.95,
                "note": "称呼偏好非常重要，影响每次对话"
            },
            "饮食禁忌": {
                "patterns": [
                    r"我(不吃|不能吃|过敏|忌口)(.+)",
                    r"我(讨厌|恶心)(.+)",
                    r"我是(素食|回族|穆斯林)"
                ],
                "weight": 0.90,
                "note": "禁忌是红线，绝对不能忘"
            },
            "核心厌恶": {
                "patterns": [
                    r"我最讨厌(.+)",
                    r"我特别反感(.+)",
                    r"千万(别|不要)(.+)"
                ],
                "weight": 0.85,
                "note": "避免触碰雷区"
            },
            "核心喜好": {
                "patterns": [
                    r"我最喜欢(.+)",
                    r"我特别爱(.+)",
                    r"(.+)是我的最爱"
                ],
                "weight": 0.80,
                "note": "核心喜好"
            }
        }

        for pref_type, config in preference_patterns.items():
            for pattern in config["patterns"]:
                if re.search(pattern, content):
                    intrinsic_weight = max(intrinsic_weight, config["weight"])
                    return {
                        "weight": intrinsic_weight,
                        "category": "core_preference",
                        "type": pref_type,
                        "reason": f"核心偏好：{pref_type}",
                        "repetition_needed": False
                    }

        # === 4. 创伤性/敏感记忆（一次记住，但要谨慎对待）===
        sensitive_patterns = {
            "失去亲人": {
                "patterns": [r"(.+)(去世|过世|离世|死了)", r"我失去了(.+)"],
                "weight": 0.95,
                "sensitive": True,
                "mention_strategy": "never_unless_user_mentions"
            },
            "分手/离婚": {
                "patterns": [r"(分手|离婚|背叛|出轨)了", r"我们分开了"],
                "weight": 0.90,
                "sensitive": True,
                "mention_strategy": "avoid_unless_healed"
            },
            "失业/失败": {
                "patterns": [r"(被|遭).*?(辞退|开除|裁员)", r"我失业了", r"失败了"],
                "weight": 0.85,
                "sensitive": True,
                "mention_strategy": "empathetic_only"
            },
            "疾病": {
                "patterns": [r"我得了(.+病)", r"我被诊断为", r"我有(.+症)"],
                "weight": 0.90,
                "sensitive": True,
                "mention_strategy": "caring_only"
            }
        }

        for sensitive_type, config in sensitive_patterns.items():
            for pattern in config["patterns"]:
                if re.search(pattern, content):
                    intrinsic_weight = max(intrinsic_weight, config["weight"])
                    return {
                        "weight": intrinsic_weight,
                        "category": "sensitive_memory",
                        "type": sensitive_type,
                        "reason": f"敏感记忆：{sensitive_type}",
                        "repetition_needed": False,
                        "is_sensitive": True,
                        "mention_strategy": config["mention_strategy"]
                    }

        # === 5. 重要承诺/约定（一次记住）===
        commitment_patterns = {
            "重要约定": {
                "patterns": [
                    r"我们(说好|约定|约好)(.+)",
                    r"答应.*?要(.+)",
                    r"保证.*?会(.+)"
                ],
                "weight": 0.85
            },
            "长期目标": {
                "patterns": [
                    r"我的梦想是(.+)",
                    r"我的目标是(.+)",
                    r"我要在(.+)之前(.+)"
                ],
                "weight": 0.80
            }
        }

        for commit_type, config in commitment_patterns.items():
            for pattern in config["patterns"]:
                if re.search(pattern, content):
                    intrinsic_weight = max(intrinsic_weight, config["weight"])
                    return {
                        "weight": intrinsic_weight,
                        "category": "commitment",
                        "type": commit_type,
                        "reason": f"承诺/目标：{commit_type}",
                        "repetition_needed": False,
                        "needs_followup": True  # 需要后续追踪
                    }

        # === 6. 普通信息（需要重复强化）===
        return {
            "weight": 0.50,
            "category": "general",
            "reason": "普通信息，需要重复强化",
            "repetition_needed": True  # 需要重复才能巩固
        }

# 效果对比
"我叫李明"
  → 内在权重 0.95，不需要重复
  → 说一次就永久记住

"我今天吃了火锅"
  → 内在权重 0.50，需要重复
  → 说一次会记住，但很快遗忘
```

---

## 三、新的权重计算公式

### 完整公式重构

```python
class NewWeightSystem:
    """新权重系统 - 内在权重 + 强化权重"""

    def calculate_final_weight(self, memory):
        """计算最终权重"""

        # 1. 计算内在权重（基于内容语义）
        intrinsic = self.calculate_intrinsic_weight(memory.content)

        # 2. 计算强化权重（基于互动）
        if intrinsic["repetition_needed"]:
            # 需要重复强化的记忆
            reinforcement = (
                self.repetition_factor(memory) *
                self.time_decay_factor(memory) *
                self.confirmation_factor(memory)
            )
        else:
            # 不需要重复强化的记忆（内在高权重）
            reinforcement = (
                self.time_persistence_factor(memory) *  # 持久性系数
                self.confirmation_factor(memory)
            )

        # 3. 情感加成（所有记忆都适用）
        emotion_boost = self.emotion_factor(memory)

        # 4. 最终权重
        final_weight = intrinsic["weight"] * reinforcement * emotion_boost

        # 5. 特殊处理：核心记忆有最低保障
        if intrinsic["category"] in ["core_identity", "important_relationship"]:
            final_weight = max(final_weight, 0.80)  # 最低 0.80

        return min(final_weight, 1.0)

    def time_persistence_factor(self, memory):
        """持久性系数 - 用于不需要重复的高权重记忆"""

        days_passed = (now() - memory.created_at).days

        # 核心身份信息：几乎不衰减
        if memory.category == "core_identity":
            return 0.999 ** days_passed  # 极慢衰减
            # 1年后仍有 0.69，10年后 0.04

        # 重要关系：很慢衰减
        if memory.category == "important_relationship":
            return 0.995 ** days_passed
            # 1年后 0.16

        # 敏感记忆：不衰减但需要特殊处理
        if memory.is_sensitive:
            return 1.0  # 不衰减，永久记住

        # 其他
        return 0.99 ** days_passed

# 示例对比

【示例1：核心身份信息】
"我叫李明"
  → 内在权重: 0.95 (核心身份)
  → 重复次数: 1次（只说过一次）
  → 时间: 30天未提及
  → 强化系数: 0.999^30 = 0.97 (几乎不衰减)
  → 最终权重: 0.95 * 0.97 = 0.92
  ✅ 说一次就记住，不需要重复

【示例2：普通信息】
"我今天吃了火锅"
  → 内在权重: 0.50 (普通信息)
  → 重复次数: 1次
  → 时间: 30天未提及
  → 强化系数: 1.0 * (0.95^30) = 0.21 (快速衰减)
  → 最终权重: 0.50 * 0.21 = 0.11
  ❌ 说一次很快就忘，需要重复

【示例3：核心偏好】
"我喜欢被叫小宝贝"
  → 内在权重: 0.95 (称呼偏好)
  → 重复次数: 8次（经常提到）
  → 强化系数: 0.999^30 = 0.97
  → 用户确认: 1.5x
  → 最终权重: 0.95 * 0.97 * 1.5 = 1.0 (上限)
  ✅ 内在高权重 + 经常使用 = 完美记忆
```

---

## 四、适时提及机制（Contextual Mention）

### 问题：什么时候该提到这些记忆？

```
❌ 错误做法：
每次对话都说"你好李明！"（太刻意）

✅ 正确做法：
在适当的时机自然提及
```

### 提及策略设计

```python
class MentionStrategy:
    """记忆提及策略 - 什么时候该提到什么记忆"""

    def should_mention(self, memory, context):
        """判断是否应该在当前上下文提及这个记忆"""

        strategy = memory.mention_strategy

        # === 1. 核心身份信息 ===
        if memory.category == "core_identity":
            if memory.type == "称呼偏好":
                # 每次对话都应该使用
                return {
                    "should_mention": True,
                    "method": "use_directly",  # 直接使用，不是提起
                    "example": "小宝贝，今天过得怎么样？"
                }

            elif memory.type == "生日":
                # 只在相关时提及
                if self.is_birthday_nearby(memory, days=7):
                    return {
                        "should_mention": True,
                        "method": "proactive_care",
                        "example": "小宝贝，你的生日快到了！"
                    }
                elif "生日" in context or "birthday" in context:
                    return {
                        "should_mention": True,
                        "method": "reactive",
                        "example": "你的生日是3月15日对吧？"
                    }
                else:
                    return {"should_mention": False}

            elif memory.type == "姓名":
                # 正式场合或首次提及时使用
                if self.is_formal_context(context):
                    return {
                        "should_mention": True,
                        "method": "formal",
                        "example": "李明，关于这个问题..."
                    }
                else:
                    # 平时用昵称就好
                    return {"should_mention": False}

        # === 2. 重要关系 ===
        if memory.category == "important_relationship":
            # 当话题相关时提及
            if self.is_topic_related(memory, context):
                return {
                    "should_mention": True,
                    "method": "natural_association",
                    "example": "对了，你妈妈身体好些了吗？"
                }
            else:
                return {"should_mention": False}

        # === 3. 敏感记忆 ===
        if memory.is_sensitive:
            if memory.mention_strategy == "never_unless_user_mentions":
                # 用户提起才能说
                if self.user_mentioned_related_topic(memory, context):
                    return {
                        "should_mention": True,
                        "method": "empathetic",
                        "example": "我知道这对你来说不容易..."
                    }
                else:
                    return {"should_mention": False}  # 绝不主动提

            elif memory.mention_strategy == "avoid_unless_healed":
                # 除非用户走出来了
                if memory.healing_progress > 0.7:
                    return {
                        "should_mention": True,
                        "method": "supportive",
                        "example": "看到你走出来真好"
                    }
                else:
                    return {"should_mention": False}

        # === 4. 承诺/目标 ===
        if memory.category == "commitment" and memory.needs_followup:
            days_since_mention = (now() - memory.created_at).days

            # 定期追踪进度
            if days_since_mention % 14 == 0:  # 每两周
                return {
                    "should_mention": True,
                    "method": "follow_up",
                    "example": "小宝贝，你说的{目标}进展怎么样了？"
                }
            elif self.is_deadline_approaching(memory):
                return {
                    "should_mention": True,
                    "method": "reminder",
                    "example": "你说要在{日期}之前{目标}，还记得吗？"
                }

        # === 5. 普通记忆 ===
        # 只在高度相关时提及
        if self.semantic_similarity(memory.content, context) > 0.7:
            return {
                "should_mention": True,
                "method": "contextual",
                "example": "我记得你之前提到过..."
            }

        return {"should_mention": False}

# 实际效果示例

【场景1：日常对话】
Context: "嗨"

记忆检查:
✓ "用户喜欢被叫小宝贝" → 直接使用
  AI: "嗨小宝贝！今天过得怎么样？"

✗ "用户叫李明" → 不提及（日常对话用昵称）
✗ "用户生日3月15日" → 不相关，不提
✗ "用户在学Python" → 不相关，不提

【场景2：讨论生日】
Context: "我想办个生日派对"

记忆检查:
✓ "用户喜欢被叫小宝贝" → 直接使用
✓ "用户生日3月15日" → 相关！
  AI: "小宝贝，你的生日是3月15日对吧？
       想办个什么样的派对？"

【场景3：关心家人】
Context: (7天后，AI主动关心)

记忆检查:
✓ "用户妈妈身体不好" → 该关心了
  AI: "小宝贝，你妈妈最近身体怎么样了？"

【场景4：敏感话题】
Context: (日常对话)

记忆:
✗ "用户爸爸去年去世了" → 绝不主动提！
  AI: "小宝贝，今天有什么计划吗？"

但是如果用户主动说:
User: "我今天去看我爸了"

记忆激活:
✓ "用户爸爸去年去世了" → 用户提起了
  AI: "嗯... 他一定会为你现在的样子感到骄傲的。"
  （同理心，不揭伤疤）
```

---

## 五、完整的记忆生命周期

```python
【核心身份信息的生命周期】

Day 1: 用户说"我叫李明，叫我小明就好"
  → 提取两个记忆:
    1. "用户叫李明" (内在权重 0.95)
    2. "用户喜欢被叫小明" (内在权重 0.95)
  → 标记为 core_identity
  → repetition_needed = False

Day 2-365: 从未再提及
  → 权重几乎不衰减 (0.999^365 = 0.69)
  → 依然是高权重记忆
  → 在适当时机会使用

Day 366: 用户说"你还记得我叫什么吗？"
  → 检索记忆: "用户叫李明"
  → AI: "当然记得啊，你叫李明，我都一直叫你小明呀~"
  ✅ 虽然一年没提，但依然记得！

---

【普通信息的生命周期】

Day 1: 用户说"我今天吃了火锅"
  → 内在权重 0.50 (普通信息)
  → repetition_needed = True

Day 7: 没再提及
  → 权重衰减到 0.50 * 0.70 = 0.35
  → 状态: fading

Day 30: 仍未提及
  → 权重衰减到 0.50 * 0.21 = 0.11
  → 状态: dormant (休眠，不主动加载)

Day 60:
  → 权重 < 0.1
  → 状态: forgotten (已遗忘，可删除)

✅ 正常遗忘，符合人类记忆规律

---

【需要强化的偏好】

Day 1: 用户说"我喜欢喝拿铁"
  → 内在权重 0.80 (核心喜好)
  → repetition_needed = False

Day 7: 推荐咖啡时使用
  AI: "小宝贝，这家店的拿铁不错，你应该会喜欢"
  → access_count +1

Day 14: 用户点咖啡
  User: "来杯拿铁"
  → 验证了记忆的正确性
  → confirmed_by_user = True
  → 权重提升

Day 30:
  → 内在权重 0.80 + 确认加成 1.5 + 使用2次
  → 最终权重 0.95
  → 已巩固为长期记忆
```

---

## 六、实现代码框架

```python
class ImprovedMemorySystem:
    """改进的记忆系统"""

    def add_memory(self, content, context):
        """添加记忆（智能判断内在权重）"""

        # 1. 分析内容，判断内在权重
        intrinsic_analysis = self.calculate_intrinsic_weight(content)

        # 2. 创建记忆对象
        memory = Memory(
            content=content,
            intrinsic_weight=intrinsic_analysis["weight"],
            category=intrinsic_analysis["category"],
            type=intrinsic_analysis.get("type"),
            repetition_needed=intrinsic_analysis["repetition_needed"],
            is_sensitive=intrinsic_analysis.get("is_sensitive", False),
            mention_strategy=intrinsic_analysis.get("mention_strategy"),
            created_at=now(),
            access_count=0
        )

        # 3. 如果是核心信息，立即标记为长期记忆
        if intrinsic_analysis["weight"] >= 0.85:
            memory.type = "long_term"
            memory.status = "consolidated"

        # 4. 保存
        self.db.save(memory)

        return memory

    def load_memories_for_conversation(self, context):
        """加载对话相关的记忆"""

        # 1. 总是加载核心身份信息
        core_memories = self.db.get_memories(
            category__in=["core_identity", "important_relationship"],
            weight__gte=0.8
        )

        # 2. 加载上下文相关的记忆
        contextual_memories = self.semantic_search(
            context,
            limit=10,
            min_weight=0.5
        )

        # 3. 检查是否有需要主动提及的记忆
        proactive_memories = self.check_proactive_mentions(context)

        # 4. 合并去重
        all_memories = self.merge_and_deduplicate(
            core_memories,
            contextual_memories,
            proactive_memories
        )

        return all_memories

    def generate_response_with_memory(self, context, memories):
        """基于记忆生成响应"""

        # 1. 筛选该提及的记忆
        mentions = []
        for mem in memories:
            should = self.should_mention(mem, context)
            if should["should_mention"]:
                mentions.append({
                    "memory": mem,
                    "method": should["method"],
                    "example": should.get("example")
                })

        # 2. 构建系统提示词
        system_prompt = self.build_system_prompt(memories, mentions)

        # 3. 调用 LLM 生成回复
        response = self.llm.generate(system_prompt, context)

        # 4. 更新记忆访问记录
        for mem in memories:
            mem.last_accessed = now()
            if mem.id in response.mentioned_memory_ids:
                mem.access_count += 1

        return response
```

---

## 七、总结

### 核心改进

1. **内在权重系统**
   - 不再依赖重复次数来判断重要性
   - 基于内容语义一次性判断
   - "我叫XX" → 说一次就永久记住

2. **两种权重模式**
   - 内在高权重：不需要重复（身份、关系、禁忌）
   - 需要强化：需要重复使用（普通偏好、事件）

3. **适时提及机制**
   - 不是记住了就要说
   - 根据上下文判断是否该提
   - 敏感记忆绝不主动提

4. **自然的使用方式**
   - 称呼偏好：每次直接用，不是"提起"
   - 生日：只在临近时主动关心
   - 姓名：正式场合才用全名
   - 敏感话题：除非用户提，否则不碰

### 最终效果

```
用户说一次 "我叫李明，叫我小明就好"
→ AI 立即记住，权重 0.95
→ 以后每次叫"小明"
→ 一年后依然记得
→ 不需要用户重复提醒

✅ 这才是真正的智能记忆！
```
