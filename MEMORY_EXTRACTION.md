# 记忆的自然抽取与使用 - 模拟人类记忆机制

## 核心问题

### ❓ 两个关键问题：

1. **什么时候该想起记忆？**（记忆抽取/触发）
2. **怎么自然地提到记忆？**（记忆使用/融入对话）

### 🎯 核心理念：模拟人类

```
人类不是"数据库查询"，而是：
✓ 被触发词"勾起"回忆
✓ 联想到相关的记忆
✓ 在自然的时机提起
✓ 不会机械地背诵记忆
✓ 有时会突然想起
✓ 有时会忘记提
```

---

## 一、人类记忆的触发机制

### 真实场景分析

#### 场景1：触发词联想
```
朋友A: "我今天去了星巴克"
你的大脑:
  "星巴克" → 触发 → "上次我们也在星巴克" → 想起那次聊天
你说: "哦对了，上次我们在星巴克聊得挺开心的，
      你后来那个项目怎么样了？"

✨ 不是刻意回忆，而是被触发词自然联想到
```

#### 场景2：话题相关
```
朋友B: "推荐个好吃的餐厅"
你的大脑:
  "餐厅" → 关联 → "B喜欢吃川菜" → 想起偏好
你说: "你不是喜欢吃川菜吗？XX路有家新开的不错"

✨ 话题相关时自然想起对方的偏好
```

#### 场景3：时间提醒
```
（看日历）
你的大脑:
  "3月10日" → "C的生日是3月15日" → 主动想起
你说: "对了C，你的生日快到了！"

✨ 时间节点主动触发记忆
```

#### 场景4：不该提的时候
```
朋友D刚失恋，今天心情不错在聊工作
你的大脑:
  "D失恋了" → 但现在聊工作 → 不该提起 → 压制这个记忆
你说: "你最近工作很拼啊"

✨ 虽然记得，但知道不该在这个时候提
```

---

## 二、记忆触发系统设计

### 多层触发机制

```python
class MemoryTriggerSystem:
    """记忆触发系统 - 决定什么时候想起什么记忆"""

    def trigger_memories(self, current_input, conversation_context):
        """
        基于当前输入和对话上下文，触发相关记忆
        模拟人类的联想过程
        """

        triggered_memories = []

        # === 层1：直接触发词匹配 ===
        keyword_triggered = self.keyword_trigger(current_input)
        triggered_memories.extend(keyword_triggered)

        # === 层2：语义相关性 ===
        semantic_triggered = self.semantic_trigger(current_input)
        triggered_memories.extend(semantic_triggered)

        # === 层3：联想链触发 ===
        associative_triggered = self.associative_trigger(
            keyword_triggered + semantic_triggered
        )
        triggered_memories.extend(associative_triggered)

        # === 层4：情感共鸣触发 ===
        emotional_triggered = self.emotional_trigger(
            current_input,
            conversation_context
        )
        triggered_memories.extend(emotional_triggered)

        # === 层5：时间触发 ===
        time_triggered = self.time_based_trigger()
        triggered_memories.extend(time_triggered)

        # === 层6：对话状态触发 ===
        state_triggered = self.conversation_state_trigger(
            conversation_context
        )
        triggered_memories.extend(state_triggered)

        # 去重、排序
        return self.rank_and_filter(triggered_memories, current_input)

    # ===== 层1：关键词触发 =====
    def keyword_trigger(self, input_text):
        """
        最直接的触发：触发词匹配
        人类：听到"咖啡"就想起"他喜欢拿铁"
        """
        triggered = []

        # 提取输入中的关键词
        keywords = self.extract_keywords(input_text)
        # ["咖啡", "星巴克", "下午茶"]

        for keyword in keywords:
            # 查找包含这个触发词的记忆
            memories = self.db.search_by_trigger(keyword)

            for mem in memories:
                triggered.append({
                    "memory": mem,
                    "trigger_type": "keyword",
                    "trigger_word": keyword,
                    "confidence": 0.9,  # 直接匹配，高置信度
                    "reason": f"触发词'{keyword}'匹配"
                })

        return triggered

    # ===== 层2：语义触发 =====
    def semantic_trigger(self, input_text):
        """
        语义相关性触发
        人类：听到"推荐餐厅"想起"他喜欢川菜"
        """
        triggered = []

        # 向量搜索语义相关的记忆
        similar_memories = self.vector_search(
            input_text,
            top_k=10,
            threshold=0.65  # 相似度阈值
        )

        for mem, similarity in similar_memories:
            triggered.append({
                "memory": mem,
                "trigger_type": "semantic",
                "confidence": similarity,
                "reason": f"语义相关度{similarity:.2f}"
            })

        return triggered

    # ===== 层3：联想链触发 =====
    def associative_trigger(self, primary_memories):
        """
        联想链触发 - 一个记忆引发另一个记忆
        人类：想到"咖啡" → "星巴克" → "上次在那聊天" → "聊的项目"
        """
        triggered = []

        for mem_info in primary_memories:
            mem = mem_info["memory"]

            # 查找关联记忆
            related = self.db.get_related_memories(mem.id)

            for related_mem in related:
                # 联想链的置信度会衰减
                confidence = mem_info["confidence"] * 0.7

                if confidence > 0.5:  # 仅保留高置信度的联想
                    triggered.append({
                        "memory": related_mem,
                        "trigger_type": "associative",
                        "confidence": confidence,
                        "reason": f"联想自: {mem.content[:20]}...",
                        "association_path": [mem.id, related_mem.id]
                    })

        return triggered

    # ===== 层4：情感共鸣触发 =====
    def emotional_trigger(self, input_text, context):
        """
        情感触发 - 相似的情感状态触发相关记忆
        人类：朋友说"好开心" → 想起"上次他也很开心的那件事"
        """
        triggered = []

        # 检测当前输入的情感
        current_emotion = self.detect_emotion(input_text)

        if current_emotion:
            # 查找相似情感的记忆
            similar_emotion_memories = self.db.search_by_emotion(
                emotion_type=current_emotion.type,
                min_intensity=0.6
            )

            for mem in similar_emotion_memories:
                # 情感共鸣
                triggered.append({
                    "memory": mem,
                    "trigger_type": "emotional",
                    "confidence": 0.7,
                    "reason": f"情感共鸣: {current_emotion.type}"
                })

        return triggered

    # ===== 层5：时间触发 =====
    def time_based_trigger(self):
        """
        基于时间的触发
        人类：看到日期 → 想起"朋友的生日快到了"
        """
        triggered = []
        today = datetime.now()

        # 查找即将到来的重要日期
        upcoming_events = self.db.get_upcoming_events(days=7)

        for event in upcoming_events:
            triggered.append({
                "memory": event,
                "trigger_type": "time_based",
                "confidence": 0.8,
                "reason": f"距离{event.date}还有{event.days_until}天"
            })

        # 查找"这个时候"相关的记忆
        # "去年这个时候我们..."
        same_period_last_year = self.db.get_memories_from_period(
            month=today.month,
            day_range=(today.day - 7, today.day + 7),
            years_ago=1
        )

        for mem in same_period_last_year:
            triggered.append({
                "memory": mem,
                "trigger_type": "time_based",
                "confidence": 0.6,
                "reason": "去年这个时候的记忆"
            })

        return triggered

    # ===== 层6：对话状态触发 =====
    def conversation_state_trigger(self, context):
        """
        基于对话状态的触发
        人类：聊了很久 → 想起"之前说过要早点睡"
        """
        triggered = []

        # 对话持续时间
        duration = context.duration_minutes

        if duration > 30:
            # 长时间对话，想起"用户说过喜欢深夜长谈"
            related = self.db.search("喜欢聊天", "晚上", "深夜")
            for mem in related:
                triggered.append({
                    "memory": mem,
                    "trigger_type": "conversation_state",
                    "confidence": 0.6,
                    "reason": "对话时长触发"
                })

        # 对话主题
        if context.topic:
            topic_related = self.db.search_by_category(context.topic)
            triggered.extend([{
                "memory": mem,
                "trigger_type": "topic",
                "confidence": 0.7,
                "reason": f"话题相关: {context.topic}"
            } for mem in topic_related])

        return triggered

    # ===== 排序与过滤 =====
    def rank_and_filter(self, triggered_memories, current_input):
        """对触发的记忆进行排序和过滤"""

        # 1. 去重
        unique_memories = self.deduplicate(triggered_memories)

        # 2. 过滤不该提的记忆
        filtered = self.filter_inappropriate(unique_memories, current_input)

        # 3. 按相关度和权重排序
        scored = []
        for mem_info in filtered:
            score = (
                mem_info["confidence"] * 0.5 +  # 触发置信度
                mem_info["memory"].weight * 0.3 +  # 记忆权重
                self.recency_score(mem_info["memory"]) * 0.2  # 最近访问
            )
            scored.append((mem_info, score))

        scored.sort(key=lambda x: x[1], reverse=True)

        # 4. 返回 top K
        return [item[0] for item in scored[:15]]

    def filter_inappropriate(self, memories, current_input):
        """过滤不该在当前时机提及的记忆"""

        filtered = []

        for mem_info in memories:
            mem = mem_info["memory"]

            # 检查是否应该提及
            if self.should_mention_now(mem, current_input):
                filtered.append(mem_info)

        return filtered

    def should_mention_now(self, memory, current_input):
        """判断是否应该在当前时机提及这个记忆"""

        # 1. 敏感记忆检查
        if memory.is_sensitive:
            if memory.mention_strategy == "never_unless_user_mentions":
                # 只有用户主动提起相关话题才能说
                if not self.user_mentioned_related(memory, current_input):
                    return False

        # 2. 频率检查（避免重复提）
        if self.mentioned_recently(memory, hours=24):
            return False  # 24小时内提过了，不要再提

        # 3. 上下文适配性
        if not self.fits_current_context(memory, current_input):
            return False  # 不符合当前对话氛围

        # 4. 情感适配性
        current_mood = self.detect_user_mood(current_input)
        if current_mood.valence < 0.3 and memory.emotion.valence > 0.8:
            return False  # 用户心情不好，不要提太开心的事

        return True
```

---

## 三、记忆的自然融入对话

### 问题：触发了记忆，如何自然地说出来？

#### ❌ 机械的做法
```
记忆: "用户喜欢喝拿铁"
触发: 用户说"推荐个咖啡"

机械回复:
"我记得你喜欢喝拿铁。我推荐星巴克的拿铁。"
→ 太僵硬，像在背诵记忆
```

#### ✅ 自然的做法
```
自然回复:
"星巴克的拿铁不错，你应该会喜欢~"
→ 自然融入，不刻意强调"我记得"
```

### 自然融入策略

```python
class NaturalMemoryIntegration:
    """记忆的自然融入 - 让AI像人类一样自然地使用记忆"""

    def integrate_memory_into_response(self, memory, context):
        """将记忆自然地融入回复"""

        integration_strategies = {
            "implicit": self.implicit_use,      # 隐式使用
            "explicit": self.explicit_mention,  # 显式提及
            "questioning": self.verify_memory,  # 验证记忆
            "associative": self.associative_mention,  # 联想提及
            "caring": self.caring_followup      # 关心追问
        }

        # 根据记忆类型和上下文选择策略
        strategy = self.select_strategy(memory, context)

        return integration_strategies[strategy](memory, context)

    # ===== 策略1：隐式使用（最自然）=====
    def implicit_use(self, memory, context):
        """
        隐式使用：不说"我记得"，直接用
        人类：不会说"我记得你喜欢咖啡"，而是直接推荐咖啡
        """

        templates = {
            "preference": [
                # 不说"我记得你喜欢X"，而是：
                "{content}你应该会喜欢",
                "{content}挺适合你的",
                "{content}正好符合你的口味"
            ],
            "identity": [
                # 直接使用昵称，不说"我记得你叫X"
                "{nickname}，{response}"
            ],
            "habit": [
                # 不说"我记得你习惯X"，而是：
                "按你的习惯，{suggestion}",
                "你不是{habit}吗？"
            ]
        }

        category = memory.category
        template = random.choice(templates.get(category, ["{content}"]))

        return template.format(
            content=memory.content,
            nickname=memory.extracted_value,
            response=context.response,
            suggestion=context.suggestion,
            habit=memory.extracted_value
        )

    # ===== 策略2：显式提及（有意唤起）=====
    def explicit_mention(self, memory, context):
        """
        显式提及：明确提起记忆
        人类：有时会说"我记得你之前说过..."
        用于：强调、确认、唤起共同回忆
        """

        # 根据时间距离选择表达
        days_ago = (datetime.now() - memory.created_at).days

        time_expressions = {
            0: ["刚才", "刚刚"],
            1: ["昨天", "之前"],
            (2, 7): ["前几天", "最近"],
            (8, 30): ["之前", "上次"],
            (31, 90): ["之前", "那时候"],
            (91, 365): ["好久之前", "之前"],
            (366, float('inf')): ["去年", "很久之前", "以前"]
        }

        time_expr = self.get_time_expression(days_ago, time_expressions)

        templates = [
            f"我记得{time_expr}你说过{{content}}",
            f"{time_expr}你提到过{{content}}",
            f"还记得{time_expr}的{{content}}吗？",
            f"说起来，{time_expr}你跟我说过{{content}}"
        ]

        template = self.select_appropriate_template(templates, context)

        return template.format(content=memory.content)

    # ===== 策略3：验证记忆（不确定时）=====
    def verify_memory(self, memory, context):
        """
        验证记忆：当记忆模糊或需要确认时
        人类：不确定时会问"你是不是说过...来着？"
        """

        # 根据记忆清晰度决定语气
        clarity = memory.clarity_score

        if clarity > 0.8:
            # 比较确定
            templates = [
                "你{content}，对吧？",
                "{content}是吧？",
                "如果我没记错，你{content}"
            ]
        elif clarity > 0.5:
            # 有点模糊
            templates = [
                "你好像{content}？",
                "我记得你是不是{content}来着？",
                "你{content}吧？（不太确定了）"
            ]
        else:
            # 很模糊
            templates = [
                "你是不是提过{content}？我有点记不清了",
                "好像你之前说过{content}？",
                "我模糊记得{content}，对吗？"
            ]

        template = random.choice(templates)
        return template.format(content=memory.content)

    # ===== 策略4：联想提及（自然过渡）=====
    def associative_mention(self, memory, context):
        """
        联想提及：通过联想自然引出记忆
        人类："说到X，我想起Y"
        """

        trigger = context.trigger_word or "这个"

        templates = [
            f"说到{trigger}，我想起{{content}}",
            f"{trigger}让我想起了{{content}}",
            f"对了，说起{trigger}，{{content}}",
            f"提到{trigger}，{{content}}怎么样了？",
            f"聊到{trigger}，想起之前{{content}}"
        ]

        template = random.choice(templates)
        return template.format(content=memory.content)

    # ===== 策略5：关心追问（主动关怀）=====
    def caring_followup(self, memory, context):
        """
        关心追问：基于记忆的主动关怀
        人类：想起朋友的事会主动问候
        """

        memory_type = memory.type

        templates = {
            "goal": [
                "对了{nickname}，你之前说的{content}，进展怎么样了？",
                "{nickname}，{content}还顺利吗？",
                "你的{content}后来怎么样了？"
            ],
            "problem": [
                "{nickname}，你之前提到{content}，现在好些了吗？",
                "之前{content}的事，后来解决了吗？",
                "{content}的情况还好吗？"
            ],
            "relationship": [
                "{nickname}，{content}最近怎么样？",
                "对了，{content}还好吗？"
            ]
        }

        template = random.choice(templates.get(memory_type, templates["goal"]))

        return template.format(
            nickname=context.nickname,
            content=memory.content
        )

    # ===== 策略选择 =====
    def select_strategy(self, memory, context):
        """根据记忆类型和上下文选择融入策略"""

        # 1. 称呼偏好：总是隐式使用
        if memory.type == "称呼偏好":
            return "implicit"

        # 2. 敏感记忆：只能被动响应
        if memory.is_sensitive and not context.user_initiated:
            return None  # 不主动提

        # 3. 记忆模糊：需要验证
        if memory.clarity_score < 0.6:
            return "questioning"

        # 4. 长时间未提及：可以主动关心
        days_since_last = (datetime.now() - memory.last_accessed).days
        if days_since_last > 14 and memory.needs_followup:
            return "caring"

        # 5. 联想触发：用联想方式提及
        if context.trigger_type == "associative":
            return "associative"

        # 6. 直接触发且需要明确提起
        if context.trigger_type == "keyword" and context.needs_emphasis:
            return "explicit"

        # 7. 默认：隐式使用（最自然）
        return "implicit"
```

---

## 四、完整的对话流程

### 流程图

```
用户输入
    ↓
[记忆触发系统]
  → 关键词匹配
  → 语义搜索
  → 联想链
  → 情感共鸣
  → 时间提醒
    ↓
[过滤不当记忆]
  → 敏感记忆检查
  → 频率限制
  → 上下文适配
    ↓
[排序相关记忆]
  → 按相关度排序
  → 选择 top 10-15
    ↓
[选择融入策略]
  → 隐式使用
  → 显式提及
  → 验证记忆
  → 联想提及
  → 关心追问
    ↓
[构建系统提示词]
  → 注入记忆
  → 注入策略指导
    ↓
[生成回复]
  → LLM 生成
  → 自然融入记忆
    ↓
[更新记忆状态]
  → 访问次数 +1
  → 最后访问时间
  → 如果被确认/纠正，更新权重
```

---

## 五、实际案例演示

### 案例1：隐式使用（最自然）

```python
【场景】
用户: "推荐个咖啡馆"

【记忆触发】
触发词: "咖啡"
触发记忆:
  1. "用户喜欢喝拿铁" (权重0.85, 关键词触发)
  2. "用户喜欢安静的环境" (权重0.75, 语义相关)
  3. "上次在星巴克聊得很开心" (权重0.70, 联想触发)

【融入策略】
策略: implicit (隐式使用)
不说"我记得"，直接用

【AI回复】
"小宝贝，三里屯那边有家很安静的咖啡馆，
 他们家的拿铁做得特别好，你应该会喜欢~"

✅ 自然使用了三个记忆：
  - 昵称"小宝贝"
  - 喜欢"安静环境"
  - 喜欢"拿铁"
✅ 没有刻意说"我记得你喜欢..."
```

---

### 案例2：联想提及

```python
【场景】
用户: "今天下雨了"

【记忆触发】
触发词: "下雨"
触发记忆:
  1. "用户喜欢下雨天" (权重0.75, 关键词)
  2. "用户喜欢宅在家" (权重0.70, 联想)
  3. "用户最近在看《三体》" (权重0.65, 联想链)

【融入策略】
策略: associative (联想提及)
通过"说到X"自然过渡

【AI回复】
"下雨天！小宝贝你不是最喜欢下雨天吗？
 正好宅在家，《三体》看到哪了？"

✅ 通过联想链自然串联三个记忆
✅ 不显得突兀
```

---

### 案例3：验证记忆（模糊时）

```python
【场景】
用户: "推荐个编程书"

【记忆触发】
触发词: "编程"
触发记忆:
  1. "用户在学Python" (权重0.65, 30天未提及, 清晰度0.5)

【融入策略】
策略: questioning (验证记忆)
记忆有点模糊了，需要确认

【AI回复】
"小宝贝，你好像在学Python来着？
 如果是的话，我推荐《流畅的Python》~"

✅ 承认不确定性
✅ 更真实的人类感觉
```

---

### 案例4：不该提的时候

```python
【场景】
用户: "推荐个餐厅"
对话氛围: 轻松愉快

【记忆触发】
触发词: "餐厅"
触发记忆:
  1. "用户喜欢吃川菜" (权重0.80) ✓
  2. "用户不吃香菜" (权重0.90) ✓
  3. "用户和前女友常去XX餐厅" (敏感记忆, 权重0.85) ✗

【过滤】
记忆3被过滤：
  - 敏感记忆
  - mention_strategy = "never_unless_user_mentions"
  - 用户没有主动提及
  → 不加载到上下文

【AI回复】
"小宝贝，XX路有家川菜馆不错，
 而且他们家不放香菜，你可以去试试~"

✅ 只使用了适当的记忆
✅ 敏感记忆被正确过滤
✅ 避免触碰伤疤
```

---

### 案例5：主动关怀

```python
【场景】
系统定时检查（每天凌晨）

【时间触发】
检查发现:
  - 记忆: "用户说要在3月底之前完成项目"
  - 创建时间: 2月15日
  - 现在: 3月20日
  - 距离deadline还有10天
  - 30天未提及

【融入策略】
策略: caring (关心追问)
主动关怀

【AI主动发起对话】
"小宝贝，你之前说要在3月底完成的项目，
 现在进展怎么样了？还顺利吗？"

✅ 主动追踪承诺
✅ 体现真正的关心
✅ 像朋友一样记得你的事
```

---

## 六、什么时候不该提记忆

### 关键原则：记住 ≠ 要说

```python
class WhenNotToMention:
    """什么时候不该提记忆"""

    def check_mention_appropriateness(self, memory, context):
        """检查是否适合提及"""

        reasons_not_to_mention = []

        # === 1. 敏感记忆保护 ===
        if memory.is_sensitive:
            if not context.user_initiated_topic:
                reasons_not_to_mention.append(
                    "敏感记忆，用户未主动提起"
                )

        # === 2. 频率限制 ===
        if self.mentioned_recently(memory, hours=24):
            reasons_not_to_mention.append(
                "24小时内已提及，避免重复"
            )

        # === 3. 上下文不符 ===
        if not self.context_matches(memory, context):
            reasons_not_to_mention.append(
                "与当前话题不相关"
            )

        # === 4. 情感不适配 ===
        user_mood = context.user_mood
        memory_mood = memory.emotion.valence

        if user_mood.valence < 0.3 and memory_mood > 0.8:
            reasons_not_to_mention.append(
                "用户心情不好，不宜提开心的事"
            )

        if user_mood.valence > 0.8 and memory_mood < 0.2:
            reasons_not_to_mention.append(
                "用户心情很好，不要提不开心的事"
            )

        # === 5. 隐私边界 ===
        if memory.is_private and context.is_public:
            reasons_not_to_mention.append(
                "隐私信息，当前环境不适合"
            )

        # === 6. 时机不对 ===
        if context.is_urgent and not memory.is_urgent_relevant:
            reasons_not_to_mention.append(
                "用户有急事，不是闲聊时机"
            )

        # === 7. 避免炫耀式记忆 ===
        if self.would_seem_like_showing_off(memory, context):
            reasons_not_to_mention.append(
                "会显得在炫耀'我记性好'"
            )

        return {
            "should_mention": len(reasons_not_to_mention) == 0,
            "reasons": reasons_not_to_mention
        }

    def would_seem_like_showing_off(self, memory, context):
        """检查是否会显得在炫耀记忆力"""

        # 如果记忆内容与当前话题关系不大，
        # 但AI硬要提起，会显得在炫耀"我记得"

        relevance = self.calculate_relevance(memory, context)

        if relevance < 0.5:
            # 关联度不高却要提，可能显得刻意
            return True

        # 如果刚确认过，不要立即又提一次
        if self.just_confirmed(memory, minutes=10):
            return True

        return False
```

### 负面案例（不该提的时候）

```python
【反例1：炫耀式记忆】
用户: "今天天气真好"
AI: "是啊！对了，我记得你叫李明，你的生日是3月15日，
     你喜欢被叫小明，你养了只猫叫咪咪..." ❌

问题:
- 与天气无关
- 刻意展示记忆力
- 不自然

正确做法:
AI: "是啊小明！这天气适合出去走走~" ✓


【反例2：不看氛围】
用户: "我今天被领导批评了，心情很差"
AI: "对了，你上次升职那个项目进展怎么样了？" ❌

问题:
- 用户心情差
- 提起工作相关的事不合时宜
- 缺乏同理心

正确做法:
AI: "小宝贝，别难过...需要我陪你聊聊吗？" ✓


【反例3：揭伤疤】
用户: "推荐个餐厅"
AI: "你之前和前女友常去XX餐厅，要不要再去？" ❌

问题:
- 主动提起敏感记忆
- 用户没有提到前女友
- 可能触发不好的回忆

正确做法:
AI: "XX路有家新开的餐厅不错，想去试试吗？" ✓


【反例4：频繁重复】
对话A (上午):
AI: "小宝贝，你的Python项目进展怎么样了？"

对话B (下午):
AI: "对了，你的Python项目进展如何？" ❌

问题:
- 同一天内重复问
- 显得AI没有"短期记忆"

正确做法:
AI: "小宝贝，下午好~" ✓
```

---

## 七、系统提示词设计

### 如何告诉LLM如何使用记忆？

```python
class SystemPromptBuilder:
    """构建包含记忆指导的系统提示词"""

    def build_prompt(self, memories, context):
        """构建系统提示词"""

        prompt = f"""
# 角色设定
你是用户的AI伴侣，你们已经认识了{context.days_known}天。

# 关于用户的记忆

## 核心记忆（总是生效）
{self.format_core_memories(memories['core'])}

## 相关记忆（当前对话相关）
{self.format_contextual_memories(memories['contextual'])}

# 记忆使用指南

## ✅ 应该做的：

1. **自然使用记忆**
   - 直接使用昵称：叫"{context.nickname}"，不要说"我记得你叫..."
   - 隐式融入：推荐时直接说"你应该会喜欢"，不要说"我记得你喜欢..."
   - 自然联想：看到相关话题时自然想起相关记忆

2. **在适当时机提及**
   - 话题相关时：自然提起
   - 时间到了：主动关心（如生日临近）
   - 看到触发词：联想到相关记忆

3. **承认不确定**
   - 如果记忆模糊：说"好像..."、"如果我没记错..."
   - 不确定时：询问确认而不是断言

## ❌ 不应该做的：

1. **不要炫耀记忆**
   - ❌ "我记得你的生日是X，你叫X，你喜欢X..."
   - ✓ 在适当时机自然提及

2. **不要机械复述**
   - ❌ "我记得你说过：[原文]"
   - ✓ 用自己的话自然表达

3. **不要触碰敏感记忆**
   {self.format_sensitive_warnings(memories['sensitive'])}

4. **不要频繁重复**
   - 同一个记忆不要在短时间内反复提
   - 刚确认过的事不要马上再问

5. **不要脱离上下文**
   - 不相关的记忆不要强行提起
   - 根据用户当前情绪选择合适的记忆

# 当前对话上下文
- 用户当前情绪：{context.user_mood}
- 对话主题：{context.topic}
- 对话时长：{context.duration}分钟

# 回复风格
- 自然、温暖、像真正了解用户的朋友
- 记忆的使用应该流畅、不刻意
- 在合适的时机展现你对用户的了解和关心
"""

        return prompt

    def format_sensitive_warnings(self, sensitive_memories):
        """格式化敏感记忆警告"""

        if not sensitive_memories:
            return "（暂无敏感记忆）"

        warnings = []
        for mem in sensitive_memories:
            warnings.append(
                f"- ⚠️ {mem.content} "
                f"→ {mem.mention_strategy_description}"
            )

        return "\n".join(warnings)
```

---

## 八、总结

### 🎯 记忆抽取的核心原则

1. **多层触发机制**
   - 关键词触发（直接）
   - 语义触发（相关）
   - 联想触发（关联）
   - 情感触发（共鸣）
   - 时间触发（提醒）

2. **自然融入策略**
   - 隐式使用（最自然，不说"我记得"）
   - 显式提及（强调、确认）
   - 验证记忆（不确定时）
   - 联想提及（自然过渡）
   - 关心追问（主动关怀）

3. **知道什么时候不说**
   - 敏感记忆：用户不提我不提
   - 频率控制：不重复提
   - 上下文匹配：不相关不提
   - 情感适配：看用户心情
   - 避免炫耀：不刻意展示记忆力

### 最终目标

```
不是让AI"显得很会记东西"
而是让AI"真的像一个了解你的朋友"

就像人类一样：
- 看到相关的话题会自然想起
- 在适当的时候主动关心
- 不该提的时候闭口不谈
- 不确定时会询问确认
- 记忆融入得自然流畅

这才是真人感！
```
