# 记忆冲突处理系统 - 模拟人类的认知更新

## 核心问题

### 人类记忆也会冲突和变化：

1. **客观事实冲突** → "我生日是10月11号" vs "我生日是12月11号"（必须确认）
2. **情感变化** → "我讨厌她" vs "我喜欢她"（情境依赖）
3. **偏好演变** → "我喜欢榴莲" vs "我现在不喜欢榴莲了"（自然变化）
4. **临时状态** → "我在减肥" vs "算了不减了"（目标改变）

### 🎯 核心理念：

```
不是所有冲突都需要纠正
要像人类一样理解：
- 哪些是记错了（需要纠正）
- 哪些是变化了（需要更新）
- 哪些是情境性的（需要区分）
```

---

## 一、记忆冲突类型分类

### 类型1：客观事实冲突（Hard Conflict）

**特征：客观信息不可能同时为真**

```python
class ObjectiveFactConflict:
    """客观事实冲突 - 必须确认真相"""

    IMMUTABLE_FACTS = {
        "生日": {
            "conflict_type": "hard",
            "resolution": "ask_user",
            "reason": "生日不会变，必须确认哪个是对的"
        },
        "出生地": {
            "conflict_type": "hard",
            "resolution": "ask_user"
        },
        "性别": {
            "conflict_type": "hard",
            "resolution": "ask_user"
        },
        "血型": {
            "conflict_type": "hard",
            "resolution": "ask_user"
        },
        "姓名": {
            "conflict_type": "hard",
            "resolution": "ask_user",
            "note": "可能改名，但需要确认"
        }
    }

    def detect_hard_conflict(self, new_memory, existing_memories):
        """检测硬冲突"""

        for existing in existing_memories:
            if self.is_same_fact_type(new_memory, existing):
                if self.values_contradict(new_memory, existing):
                    return {
                        "conflict_type": "hard",
                        "old_value": existing.content,
                        "new_value": new_memory.content,
                        "category": existing.category,
                        "resolution_strategy": "ask_user"
                    }

        return None

# 示例
旧记忆: "我的生日是10月11号"
新输入: "我的生日是12月11号"

检测结果:
→ 硬冲突！生日不会变
→ 策略: 必须询问用户
```

---

### 类型2：情感波动（Emotional Fluctuation）

**特征：情感状态会随情境变化**

```python
class EmotionalFluctuation:
    """情感波动 - 情境依赖的记忆"""

    def detect_emotional_conflict(self, new_memory, existing_memories, context):
        """检测情感冲突"""

        for existing in existing_memories:
            if self.is_about_same_person(new_memory, existing):
                emotion_diff = abs(
                    new_memory.emotion.valence -
                    existing.emotion.valence
                )

                if emotion_diff > 0.6:  # 情感差异大
                    # 分析情境
                    is_contextual = self.analyze_context(
                        new_memory,
                        existing,
                        context
                    )

                    return {
                        "conflict_type": "emotional_fluctuation",
                        "old_emotion": existing.emotion,
                        "new_emotion": new_memory.emotion,
                        "is_contextual": is_contextual,
                        "resolution_strategy": (
                            "keep_both_with_context"
                            if is_contextual
                            else "ask_user"
                        )
                    }

        return None

    def analyze_context(self, new_memory, old_memory, context):
        """分析是否是情境性冲突"""

        # 检测情境标记
        contextual_markers = {
            "吵架": ["吵架", "生气", "气死了", "受不了"],
            "和好": ["和好", "原谅", "算了", "还是喜欢"],
            "失望": ["失望", "伤心", "难过"],
            "开心": ["开心", "高兴", "幸福"]
        }

        old_context = self.extract_context(old_memory)
        new_context = self.extract_context(new_memory)

        # 如果旧记忆是在吵架情境
        if old_context == "吵架" and new_context == "和好":
            return True  # 这是正常的情感波动

        return False

# 示例1：情境性冲突（保留两个）
昨天（吵架情境）:
"我真的很讨厌她！气死我了！"
→ 情感valence = 0.1 (负面)
→ 情境标记: 吵架

今天（平静情境）:
"我还是喜欢她的"
→ 情感valence = 0.8 (正面)
→ 情境标记: 和好

检测结果:
→ 情感波动（情境性）
→ 策略: 保留两个记忆，都标记情境
→ 存储为:
  - "吵架时对她的态度：讨厌" (情境记忆)
  - "平时对她的感觉：喜欢" (核心记忆)

# 示例2：真实情感变化（需要确认）
一个月前:
"我喜欢她"
→ 情感valence = 0.8

现在（平静情境）:
"我现在真的不喜欢她了"
→ 情感valence = 0.2
→ 明确说"现在不喜欢了"

检测结果:
→ 真实情感变化
→ 策略: 更新核心记忆，保留历史
```

---

### 类型3：偏好演变（Preference Evolution）

**特征：喜好会随时间改变**

```python
class PreferenceEvolution:
    """偏好演变 - 允许变化的记忆"""

    def detect_preference_conflict(self, new_memory, existing_memories):
        """检测偏好冲突"""

        for existing in existing_memories:
            if self.is_same_preference(new_memory, existing):
                if self.values_conflict(new_memory, existing):
                    evolution_type = self.classify_evolution(
                        new_memory,
                        existing
                    )

                    return {
                        "conflict_type": "preference_evolution",
                        "evolution_type": evolution_type,
                        "old_preference": existing.content,
                        "new_preference": new_memory.content,
                        "resolution_strategy": self.get_strategy(evolution_type)
                    }

        return None

    def classify_evolution(self, new_memory, old_memory):
        """分类偏好演变类型"""

        time_gap = (new_memory.created_at - old_memory.created_at).days

        # 检测演变信号
        evolution_signals = {
            "temporary_satiation": [  # 临时吃腻/厌倦
                "最近不想", "吃腻了", "吃伤了",
                "暂时不想", "现在不喜欢了"
            ],
            "permanent_change": [  # 永久改变
                "再也不", "不再", "以后不",
                "已经不喜欢了", "现在讨厌"
            ],
            "gradual_change": [  # 逐渐改变
                "越来越", "慢慢", "逐渐",
                "没那么喜欢了"
            ],
            "phase_preference": [  # 阶段性偏好
                "这段时间", "最近", "现在"
            ]
        }

        for evo_type, signals in evolution_signals.items():
            if any(signal in new_memory.content for signal in signals):
                return evo_type

        # 根据时间判断
        if time_gap < 7:
            return "sudden_change"  # 突然改变，可能有原因
        elif time_gap < 90:
            return "gradual_change"
        else:
            return "long_term_evolution"

    def get_strategy(self, evolution_type):
        """根据演变类型选择处理策略"""

        strategies = {
            "temporary_satiation": "create_temporary_override",
            # 创建临时覆盖，不删除旧偏好

            "permanent_change": "update_with_history",
            # 更新偏好，但保留历史记录

            "gradual_change": "update_with_transition",
            # 标记为"从X变成Y"

            "phase_preference": "create_contextual_preference",
            # 创建阶段性偏好

            "sudden_change": "ask_reason_and_update"
            # 询问原因后更新
        }

        return strategies.get(evolution_type, "ask_user")

# 示例1：临时吃腻
之前:
"我喜欢吃榴莲"
→ 权重 0.80

现在:
"我最近吃榴莲吃伤了，不想吃了"
→ 检测到: "吃伤了"、"最近"

处理策略:
→ temporary_satiation (临时饱和)
→ 不删除旧记忆
→ 创建临时覆盖:
  {
    "base_preference": "喜欢榴莲",
    "temporary_state": "临时不想吃榴莲",
    "reason": "吃伤了",
    "duration": "temporary",  // 临时的
    "created_at": now(),
    "expires_check": 30  // 30天后检查是否恢复
  }

AI行为:
→ 近期不推荐榴莲
→ 30天后: "小宝贝，你之前吃榴莲吃伤了，
           现在应该好了吧？要不要试试？"
→ 如果用户说"好啊": 删除临时覆盖，恢复喜欢
→ 如果用户说"还是不想吃": 延长临时覆盖

# 示例2：永久改变
之前:
"我喜欢吃榴莲"

现在:
"我现在真的不喜欢榴莲了，闻到就恶心"
→ 检测到: "真的不喜欢了"、"恶心"
→ 情感强度高 (0.8)

处理策略:
→ permanent_change (永久改变)
→ 更新主记忆:
  {
    "current": "不喜欢榴莲（闻到就恶心）",
    "weight": 0.85,
    "history": [
      {
        "period": "2024-01至2024-06",
        "preference": "喜欢榴莲",
        "weight": 0.80
      }
    ],
    "evolution": "从喜欢变成讨厌",
    "change_date": "2024-06-15"
  }

AI行为:
→ 以后不推荐榴莲
→ 如果别人推荐榴莲，会说"他不吃榴莲"
```

---

### 类型4：临时状态变化（Temporary State）

**特征：短期目标/状态会变化**

```python
class TemporaryStateChange:
    """临时状态变化 - 目标、计划等可变信息"""

    TEMPORARY_STATES = {
        "diet": ["减肥", "健身", "锻炼"],
        "project": ["项目", "工作", "任务"],
        "study": ["学习", "考试", "课程"],
        "mood": ["心情", "状态", "情绪"]
    }

    def handle_state_change(self, new_memory, old_memory):
        """处理状态变化"""

        state_type = self.identify_state_type(old_memory)

        if state_type:
            # 检测是放弃、完成还是调整
            change_type = self.detect_change_type(new_memory)

            strategies = {
                "abandoned": "mark_as_abandoned",  # 标记为放弃
                "completed": "mark_as_completed",  # 标记为完成
                "adjusted": "update_details",      # 更新细节
                "ongoing": "keep_tracking"         # 继续追踪
            }

            return strategies.get(change_type)

        return "ask_user"

    def detect_change_type(self, new_memory):
        """检测变化类型"""

        abandoned_signals = ["算了", "不了", "放弃", "太难了"]
        completed_signals = ["完成了", "达成了", "成功了"]
        adjusted_signals = ["改成", "换成", "调整"]

        content = new_memory.content

        if any(s in content for s in abandoned_signals):
            return "abandoned"
        elif any(s in content for s in completed_signals):
            return "completed"
        elif any(s in content for s in adjusted_signals):
            return "adjusted"
        else:
            return "ongoing"

# 示例1：放弃目标
上周:
"我要减肥，目标是瘦10斤"

今天:
"算了，不减肥了，太难了"

处理:
→ 检测到: abandoned
→ 标记旧记忆:
  {
    "goal": "减肥10斤",
    "status": "abandoned",
    "reason": "太难了",
    "duration": "7天",
    "outcome": "未完成"
  }

AI行为:
→ 不再追踪减肥进度
→ 不会问"减肥怎么样了"
→ 如果用户又提减肥:
  "小宝贝，你之前说太难不减了，
   现在又想试试吗？"

# 示例2：完成目标
上月:
"我要在月底前完成项目"

今天:
"项目完成了！"

处理:
→ 检测到: completed
→ 标记为已完成:
  {
    "goal": "完成项目",
    "status": "completed",
    "completion_date": now(),
    "celebration": true  // 应该祝贺
  }

AI行为:
→ "太棒了小宝贝！恭喜你完成项目！" 🎉
→ 不再追踪这个项目
→ 成为成就记忆
```

---

## 二、冲突检测系统

### 完整的冲突检测流程

```python
class ConflictDetectionSystem:
    """记忆冲突检测系统"""

    def detect_conflicts(self, new_input, context):
        """检测新输入与现有记忆的冲突"""

        # 1. 提取新记忆
        new_memories = self.extract_memories_from_input(new_input)

        conflicts = []

        for new_mem in new_memories:
            # 2. 查找相关的现有记忆
            related_memories = self.find_related_memories(new_mem)

            if not related_memories:
                continue  # 没有相关记忆，不存在冲突

            # 3. 多层冲突检测
            for existing_mem in related_memories:

                # 层1: 硬冲突检测（客观事实）
                hard_conflict = self.detect_hard_conflict(
                    new_mem,
                    existing_mem
                )
                if hard_conflict:
                    conflicts.append(hard_conflict)
                    continue

                # 层2: 情感冲突检测
                emotional_conflict = self.detect_emotional_conflict(
                    new_mem,
                    existing_mem,
                    context
                )
                if emotional_conflict:
                    conflicts.append(emotional_conflict)
                    continue

                # 层3: 偏好演变检测
                preference_conflict = self.detect_preference_conflict(
                    new_mem,
                    existing_mem
                )
                if preference_conflict:
                    conflicts.append(preference_conflict)
                    continue

                # 层4: 临时状态变化
                state_change = self.detect_state_change(
                    new_mem,
                    existing_mem
                )
                if state_change:
                    conflicts.append(state_change)

        return conflicts

    def find_related_memories(self, new_memory):
        """查找相关的现有记忆"""

        # 1. 精确匹配（同一实体/属性）
        exact_matches = self.db.find_exact_entity_match(
            new_memory.entity,
            new_memory.attribute
        )

        # 2. 语义相似
        semantic_matches = self.db.semantic_search(
            new_memory.content,
            threshold=0.8
        )

        # 3. 合并去重
        return self.merge_and_deduplicate(exact_matches, semantic_matches)
```

---

## 三、冲突解决策略

### 策略1：询问用户（Ask User）

**适用：硬冲突、不确定的情况**

```python
class AskUserStrategy:
    """询问用户策略"""

    def resolve_by_asking(self, conflict):
        """通过询问用户解决冲突"""

        templates = {
            "hard_conflict": [
                "小宝贝，我记得你{old_value}，但刚才你说{new_value}，
                 哪个是对的呀？",

                "等等，你之前说{old_value}，现在又说{new_value}，
                 我有点搞混了，能确认一下吗？"
            ],

            "preference_conflict": [
                "小宝贝，你之前说{old_value}，
                 现在是{new_value}了吗？",

                "你的想法变了吗？之前是{old_value}，
                 现在{new_value}？"
            ],

            "goal_conflict": [
                "你之前说要{old_value}，现在{new_value}了？",

                "计划改变了吗？从{old_value}变成{new_value}？"
            ]
        }

        template = self.select_template(conflict.type, templates)

        question = template.format(
            old_value=conflict.old_value,
            new_value=conflict.new_value
        )

        # 记录等待用户澄清
        self.mark_as_pending_clarification(conflict)

        return question

    def process_user_response(self, response, conflict):
        """处理用户的澄清"""

        response_lower = response.lower()

        # 用户确认新值
        if any(word in response_lower for word in ["是", "对", "新的", "现在"]):
            return self.update_to_new(conflict)

        # 用户确认旧值
        elif any(word in response_lower for word in ["不是", "旧的", "之前", "错了"]):
            return self.keep_old(conflict)

        # 用户说两个都对（需要进一步理解）
        elif "都" in response_lower:
            return self.ask_for_context(conflict)

        else:
            # 不确定，再次询问
            return self.ask_again_clearly(conflict)

# 实际效果

【场景1：生日冲突】
旧记忆: "生日是10月11号"
新输入: "我的生日是12月11号"

AI检测到硬冲突:
AI: "小宝贝，我记得你生日是10月11号，
     但刚才你说12月11号，哪个是对的呀？"

用户: "啊，我记错了，是12月11号"
→ 更新记忆为12月11号
→ 删除10月11号
→ 标记为用户确认 (confirmed_by_user = true)

【场景2：偏好冲突】
旧记忆: "喜欢喝咖啡"
新输入: "我不喝咖啡的"

AI:
"小宝贝，你之前说喜欢喝咖啡，
 现在是不喝了吗？还是我记错了？"

用户情况A: "对，我戒咖啡了"
→ 更新为"不喝咖啡（已戒）"
→ 保留历史"之前喜欢"

用户情况B: "我一直不喝啊，你记错了"
→ 删除"喜欢咖啡"
→ 更新为"不喝咖啡"
→ 降低AI信心度
```

---

### 策略2：智能更新（Smart Update）

**适用：可确定的演变、情境性变化**

```python
class SmartUpdateStrategy:
    """智能更新策略 - 不询问用户，自动处理"""

    def resolve_automatically(self, conflict):
        """自动解决冲突"""

        if conflict.type == "temporary_satiation":
            return self.create_temporary_override(conflict)

        elif conflict.type == "contextual_emotion":
            return self.create_contextual_memory(conflict)

        elif conflict.type == "gradual_evolution":
            return self.update_with_transition(conflict)

        elif conflict.type == "state_completed":
            return self.mark_as_completed(conflict)

        elif conflict.type == "state_abandoned":
            return self.mark_as_abandoned(conflict)

    def create_temporary_override(self, conflict):
        """创建临时覆盖"""

        # 保留基础偏好
        base_memory = conflict.old_memory
        base_memory.status = "base"

        # 创建临时状态
        temp_override = Memory(
            content=conflict.new_value,
            base_memory_id=base_memory.id,
            type="temporary_override",
            reason=conflict.reason,
            created_at=now(),
            check_recovery_after_days=30
        )

        self.db.save(temp_override)

        # AI 表达理解
        understanding = self.generate_understanding(conflict)
        # "知道啦，你最近不想吃榴莲了~"

        return {
            "action": "create_temporary_override",
            "response": understanding,
            "no_confirmation_needed": True
        }

    def create_contextual_memory(self, conflict):
        """创建情境记忆"""

        # 旧记忆标记情境
        old_memory = conflict.old_memory
        old_memory.context = conflict.old_context
        old_memory.is_contextual = True

        # 新记忆也标记情境
        new_memory = Memory(
            content=conflict.new_value,
            context=conflict.new_context,
            is_contextual=True,
            related_to=old_memory.id
        )

        # 判断哪个是核心记忆
        if conflict.new_context == "normal" or conflict.frequency_new > conflict.frequency_old:
            new_memory.is_core = True
            old_memory.is_core = False

        self.db.save(new_memory)
        self.db.update(old_memory)

        # AI 表达理解
        understanding = "理解，那次是因为吵架嘛~"

        return {
            "action": "create_contextual_memory",
            "response": understanding,
            "no_confirmation_needed": True
        }

# 实际效果

【场景1：吃腻了】
旧: "喜欢吃榴莲"
新: "最近吃榴莲吃伤了"

AI自动处理:
→ 保留"喜欢榴莲"（base）
→ 创建临时覆盖"暂时不想吃榴莲"
→ 30天后检查

AI回应:
"知道啦小宝贝，你最近吃伤了，那就先不吃啦~"

（不询问，表达理解）

【场景2：吵架后的话】
旧（昨天吵架）: "我讨厌她"
新（今天平静）: "我还是喜欢她的"

AI自动处理:
→ 旧记忆标记"吵架情境"
→ 新记忆标记"平常情境"
→ 新记忆设为核心记忆

AI回应:
"嗯嗯，昨天是因为吵架嘛，我懂~"

（不询问，表达理解）
```

---

### 策略3：保留历史（Keep History）

**适用：重要的演变、值得追踪的变化**

```python
class HistoryTrackingStrategy:
    """历史追踪策略 - 保留演变轨迹"""

    def update_with_history(self, conflict):
        """更新记忆但保留历史"""

        old_memory = conflict.old_memory

        # 创建历史记录
        if not old_memory.history:
            old_memory.history = []

        old_memory.history.append({
            "period_start": old_memory.created_at,
            "period_end": now(),
            "value": old_memory.content,
            "weight": old_memory.weight,
            "context": old_memory.context
        })

        # 更新当前值
        old_memory.content = conflict.new_value
        old_memory.updated_at = now()
        old_memory.evolution_type = conflict.evolution_type

        # 标记为演变记忆
        old_memory.has_evolved = True

        self.db.update(old_memory)

        return {
            "action": "updated_with_history",
            "can_reference_history": True
        }

    def generate_evolution_summary(self, memory):
        """生成演变摘要"""

        if not memory.history or len(memory.history) == 0:
            return None

        summary = {
            "evolution_path": [],
            "turning_points": []
        }

        for hist in memory.history:
            summary["evolution_path"].append({
                "time": hist["period_start"],
                "state": hist["value"]
            })

        summary["evolution_path"].append({
            "time": memory.updated_at,
            "state": memory.content
        })

        return summary

# 实际效果

【场景：职业变化】
2024年1月: "我是程序员"
2024年6月: "我转行做设计了"

存储结构:
{
  "content": "我是设计师",
  "weight": 0.85,
  "has_evolved": True,
  "history": [
    {
      "period_start": "2024-01-01",
      "period_end": "2024-06-15",
      "value": "我是程序员",
      "weight": 0.85
    }
  ],
  "evolution_summary": "从程序员转行到设计师"
}

AI可以引用历史:
"小宝贝，你之前做程序员的时候..."
"你转行做设计之后感觉怎么样？"
```

---

## 四、情境感知系统

### 检测用户当前情境

```python
class ContextAwarenessSystem:
    """情境感知系统 - 理解用户说话的场景"""

    def detect_context(self, input_text, conversation_history):
        """检测当前情境"""

        context = {
            "emotional_state": self.detect_emotional_state(input_text),
            "situation": self.detect_situation(input_text),
            "topic": self.detect_topic(input_text),
            "is_venting": self.is_venting(input_text),
            "is_joking": self.is_joking(input_text)
        }

        return context

    def detect_emotional_state(self, text):
        """检测情绪状态"""

        emotional_markers = {
            "angry": ["气死了", "烦死了", "讨厌", "！！"],
            "sad": ["难过", "伤心", "哭", "呜呜"],
            "happy": ["开心", "哈哈", "太好了", "😊"],
            "calm": ["还好", "平静", "冷静"]
        }

        for state, markers in emotional_markers.items():
            if any(m in text for m in markers):
                return state

        return "neutral"

    def detect_situation(self, text):
        """检测情况/场景"""

        situation_markers = {
            "arguing": ["吵架", "冷战", "争吵"],
            "reconciled": ["和好", "算了", "原谅"],
            "working": ["工作", "开会", "加班"],
            "relaxing": ["休息", "放松", "闲着"]
        }

        for situation, markers in situation_markers.items():
            if any(m in text for m in markers):
                return situation

        return "normal"

    def is_venting(self, text):
        """是否在发泄情绪"""

        venting_signals = [
            "！！" in text,
            text.count("！") >= 3,
            any(word in text for word in ["气死", "烦死", "受够了"]),
            len(text) > 50 and self.detect_emotional_state(text) == "angry"
        ]

        return any(venting_signals)

# 基于情境的记忆处理

【场景：发泄情绪】
用户（刚吵完架）:
"她太过分了！！我真的受够了！！我讨厌她！"

情境检测:
→ emotional_state: angry
→ situation: arguing
→ is_venting: True
→ 情感强度: 0.9

记忆处理:
→ 创建情境记忆:
  {
    "content": "对她的态度：讨厌",
    "context": "吵架时",
    "is_contextual": True,
    "is_venting": True,  # 标记为发泄
    "weight": 0.6,  // 情境记忆权重较低
    "is_core": False
  }

→ 不更新核心记忆（因为是发泄）

AI 行为:
→ 当时: 同理心安慰，不记录为"真实想法"
→ 以后: 不会说"你讨厌她"
→ 如果用户平静时提到她，AI知道"核心是喜欢的"
```

---

## 五、完整的冲突处理流程

```
新输入
    ↓
【提取记忆】
    ↓
【查找相关记忆】
    ↓
【冲突检测】
    ├─ 硬冲突（生日等）
    ├─ 情感冲突
    ├─ 偏好演变
    └─ 状态变化
    ↓
【情境分析】
    ├─ 情绪状态
    ├─ 是否发泄
    ├─ 场景识别
    └─ 时间跨度
    ↓
【选择策略】
    ├─ 询问用户（硬冲突）
    ├─ 智能更新（可确定）
    ├─ 保留历史（重要演变）
    ├─ 情境区分（临时状态）
    └─ 延迟处理（不确定）
    ↓
【执行处理】
    ├─ 更新记忆
    ├─ 创建临时覆盖
    ├─ 标记情境
    └─ 保存历史
    ↓
【生成回应】
    ├─ 询问澄清
    ├─ 表达理解
    ├─ 确认更新
    └─ 自然过渡
```

---

## 六、数据库设计

### 支持冲突处理的记忆表

```sql
CREATE TABLE memories (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    content TEXT NOT NULL,

    -- 基础信息
    type TEXT,  -- long_term / mid_term / short_term
    category TEXT,
    weight REAL DEFAULT 0.5,

    -- 冲突相关
    is_contextual BOOLEAN DEFAULT FALSE,  -- 是否是情境性的
    context TEXT,  -- 情境标记（吵架、发泄、平常等）
    is_core BOOLEAN DEFAULT TRUE,  -- 是否是核心记忆
    is_venting BOOLEAN DEFAULT FALSE,  -- 是否是发泄

    -- 演变追踪
    has_evolved BOOLEAN DEFAULT FALSE,
    evolution_type TEXT,  -- gradual / sudden / abandoned等
    history TEXT,  -- JSON: 历史记录

    -- 临时覆盖
    is_temporary_override BOOLEAN DEFAULT FALSE,
    base_memory_id TEXT,  -- 基于哪个记忆的临时覆盖
    check_recovery_after_days INTEGER,  -- 多少天后检查恢复

    -- 冲突标记
    has_conflict BOOLEAN DEFAULT FALSE,
    pending_clarification BOOLEAN DEFAULT FALSE,
    conflict_type TEXT,

    -- 确认状态
    confirmed_by_user BOOLEAN DEFAULT FALSE,
    corrected_by_user BOOLEAN DEFAULT FALSE,
    confidence REAL DEFAULT 0.8,  -- AI对这个记忆的信心度

    -- 时间
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    last_accessed TIMESTAMP,

    -- 关联
    related_memories TEXT,  -- JSON: 相关记忆ID
    contradicts_memory_id TEXT  -- 与哪个记忆冲突
);

-- 记忆历史表（单独存储详细历史）
CREATE TABLE memory_history (
    id TEXT PRIMARY KEY,
    memory_id TEXT NOT NULL,
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    old_value TEXT,
    new_value TEXT,
    change_reason TEXT,
    change_type TEXT,
    FOREIGN KEY (memory_id) REFERENCES memories(id)
);
```

---

## 七、总结

### 🎯 核心原则

1. **不是所有冲突都要纠正**
   - 客观事实 → 必须确认
   - 情感波动 → 理解情境
   - 偏好演变 → 允许变化
   - 临时状态 → 追踪变化

2. **情境感知很关键**
   - 吵架时说的话 ≠ 真实想法
   - 发泄情绪 ≠ 长期态度
   - 临时厌倦 ≠ 永久改变

3. **保留历史很重要**
   - 演变轨迹是宝贵信息
   - 可以引用过去
   - 理解用户的变化

4. **智能判断何时询问**
   - 硬冲突 → 必须问
   - 明显演变 → 不用问
   - 不确定 → 谨慎询问

### 最终效果

```
【生日冲突】→ 询问确认
"你生日到底是10月还是12月呀？"

【吵架后的话】→ 理解情境
"昨天是因为吵架嘛，我懂~"

【吃腻了】→ 智能更新
"知道啦，你最近吃伤了，那就先不吃~"
（30天后）"应该好了吧？要不要试试？"

【永久改变】→ 保留历史
"你之前做程序员的时候..."
"转行后感觉怎么样？"

这才是真正理解人类的AI！
```
