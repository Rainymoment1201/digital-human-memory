# 人类选择性记忆权重系统设计

## 一、人类记忆的核心特征

### 人类不会记住所有事，只记住：

1. **重复提到的事** - 重复=重要
2. **情感强烈的事** - 开心/难过/愤怒/感动
3. **与自身相关的事** - 关于"我"的信息
4. **有意义的事** - 转折点、里程碑、第一次
5. **新鲜/意外的事** - 打破预期的信息
6. **与目标相关的事** - 和当前关注点相关

### 人类会快速遗忘：
- ❌ 无关紧要的日常琐事
- ❌ 重复的常规信息
- ❌ 无情感的客观事实
- ❌ 与自己无关的事

---

## 二、多维度权重计算模型

### 核心公式

```python
最终权重 = (
    基础权重 *
    重复强化系数 *
    情感强度系数 *
    自我相关性系数 *
    意义系数 *
    新鲜度系数 *
    时间衰减系数
) * 用户确认加成

范围：0.0 - 1.0
```

---

## 三、各维度详细设计

### 📌 1. 基础权重（Initial Weight）

**用户明确程度决定初始值**

```python
class InitialWeight:
    """基础权重 - 根据用户的明确程度"""

    def calculate(self, content, context):
        """计算初始权重"""

        # 1. 用户明确要求记住
        explicit_markers = [
            "记住", "一定要记得", "别忘了",
            "这个很重要", "重点是", "关键是"
        ]
        if any(marker in content for marker in explicit_markers):
            return 0.95  # 最高优先级

        # 2. 用户强调（重复说、加强语气）
        emphasis_markers = [
            "真的", "非常", "特别", "超级",
            "务必", "千万", "一定"
        ]
        emphasis_count = sum(1 for m in emphasis_markers if m in content)
        if emphasis_count >= 2:
            return 0.85

        # 3. 用户主动提供信息
        info_patterns = [
            "我是", "我叫", "我的", "我喜欢",
            "我讨厌", "我想", "我要", "我会"
        ]
        if any(pattern in content for pattern in info_patterns):
            return 0.75  # 关于用户自己的信息

        # 4. 对话中自然提及
        return 0.50  # 默认中等权重

        # 5. 客观事实/无关信息
        if self.is_objective_fact(content):
            return 0.30  # 较低权重

# 示例
"记住，我喜欢被叫小宝贝" → 0.95 (明确要求 + 关于自己)
"我喜欢被叫小宝贝" → 0.75 (关于自己)
"我今天吃了饭" → 0.50 (自然提及)
"今天天气不错" → 0.30 (客观事实)
```

---

### 🔄 2. 重复强化系数（Repetition Factor）

**重复=重要，这是人类记忆的核心规律**

```python
class RepetitionFactor:
    """重复强化 - 模拟艾宾浩斯遗忘曲线的反向"""

    def calculate(self, memory):
        """
        重复次数越多，记得越牢
        但有上限，不是无限增长
        """

        mention_count = memory.access_count  # 被提及次数
        time_span_days = (now() - memory.created_at).days  # 时间跨度

        # 计算提及频率（次/天）
        frequency = mention_count / max(time_span_days, 1)

        # 重复强化系数计算
        if mention_count == 0:
            return 0.8  # 从未再提及

        elif mention_count == 1:
            return 1.0  # 提及一次（基准）

        elif mention_count <= 3:
            return 1.0 + (mention_count - 1) * 0.15  # 1.15 - 1.30
            # 初期快速增长

        elif mention_count <= 10:
            return 1.3 + (mention_count - 3) * 0.05  # 1.35 - 1.65
            # 中期缓慢增长

        else:
            return min(1.8, 1.65 + (mention_count - 10) * 0.01)
            # 后期接近上限 1.8

        # 考虑时间分布：分散重复 > 集中重复
        if self.is_spaced_repetition(memory):
            return base_factor * 1.2  # 间隔重复效果更好

    def is_spaced_repetition(self, memory):
        """检测是否是间隔重复（更有效的记忆方式）"""
        access_times = memory.access_history  # [t1, t2, t3, ...]

        if len(access_times) < 2:
            return False

        # 计算访问间隔
        intervals = [
            (access_times[i+1] - access_times[i]).days
            for i in range(len(access_times) - 1)
        ]

        # 间隔在 1-30 天之间的算间隔重复
        spaced_intervals = [i for i in intervals if 1 <= i <= 30]

        return len(spaced_intervals) >= 2

# 效果示例
提及0次 → 0.8x  # 逐渐被遗忘
提及1次 → 1.0x  # 基准
提及3次 → 1.3x  # 明显强化
提及10次 → 1.65x # 深度记忆
提及20次 → 1.75x # 接近上限

# 实际场景
用户每次对话都说"叫我小宝贝" → 权重持续上升 → 永久记住
用户只说过一次"我去了趟超市" → 权重下降 → 逐渐遗忘
```

---

### 💗 3. 情感强度系数（Emotion Factor）

**情感越强，记得越深**

```python
class EmotionFactor:
    """情感强度 - 带情感的记忆更深刻"""

    def calculate(self, memory):
        """计算情感对权重的影响"""

        emotion = memory.emotion
        if not emotion:
            return 1.0  # 无明显情感

        intensity = emotion.intensity  # 0.0 - 1.0
        valence = emotion.valence      # 0.0(负) - 1.0(正)

        # 1. 情感强度影响
        # 强情感：喜极而泣、暴怒、极度悲伤
        if intensity >= 0.9:
            emotion_boost = 1.8  # 永生难忘
        elif intensity >= 0.7:
            emotion_boost = 1.5  # 印象深刻
        elif intensity >= 0.5:
            emotion_boost = 1.2  # 有印象
        else:
            emotion_boost = 1.0  # 平淡

        # 2. 情感极性影响（正面和负面都会加深记忆）
        # 计算情感的"极端程度"
        extremity = abs(valence - 0.5) * 2  # 0(中性) - 1(极端)

        # 极端情感（极喜或极悲）记得更深
        polarity_boost = 1.0 + extremity * 0.3

        # 3. 情感类型影响
        emotion_type_weights = {
            "joy": 1.2,        # 快乐 - 容易记住
            "surprise": 1.3,   # 惊讶 - 打破预期，记得深
            "sadness": 1.4,    # 悲伤 - 负面记忆深刻
            "anger": 1.5,      # 愤怒 - 非常深刻
            "fear": 1.6,       # 恐惧 - 生存本能，极深刻
            "love": 1.7,       # 爱 - 最深刻的情感
            "neutral": 1.0     # 中性
        }
        type_weight = emotion_type_weights.get(emotion.type, 1.0)

        # 最终系数
        final_factor = emotion_boost * polarity_boost * type_weight

        # 上限：不超过 2.5
        return min(final_factor, 2.5)

    def detect_emotion(self, content, context):
        """从文本中检测情感"""

        # 情感关键词典
        emotion_keywords = {
            "joy": {
                "words": ["开心", "高兴", "快乐", "哈哈", "😊", "🎉"],
                "intensity": 0.7
            },
            "love": {
                "words": ["爱", "喜欢", "想你", "💕", "❤️"],
                "intensity": 0.8
            },
            "sadness": {
                "words": ["难过", "伤心", "哭", "😢", "失落"],
                "intensity": 0.8
            },
            "anger": {
                "words": ["生气", "愤怒", "讨厌", "😤", "气死了"],
                "intensity": 0.9
            },
            "fear": {
                "words": ["害怕", "恐惧", "担心", "慌"],
                "intensity": 0.8
            },
            "surprise": {
                "words": ["惊讶", "没想到", "竟然", "天啊", "😲"],
                "intensity": 0.7
            }
        }

        # 检测情感
        for emotion_type, data in emotion_keywords.items():
            for word in data["words"]:
                if word in content:
                    return {
                        "type": emotion_type,
                        "intensity": data["intensity"],
                        "valence": self.get_valence(emotion_type)
                    }

        return None  # 无明显情感

# 效果示例
"我超级开心！表白成功了！！！"
  → 情感强度 0.95，类型 joy
  → 系数 = 1.8 * 1.9 * 1.2 = 4.1 → 上限 2.5
  → 权重暴增，永久记住

"我今天吃了饭"
  → 无情感
  → 系数 = 1.0
  → 权重不变，容易遗忘

"我失恋了，很痛苦..."
  → 情感强度 0.9，类型 sadness
  → 系数 = 1.8 * 1.8 * 1.4 = 4.5 → 上限 2.5
  → 深刻记忆（但标记为敏感，不主动提起）
```

---

### 👤 4. 自我相关性系数（Self-Relevance Factor）

**关于"我"的事，人类记得最清楚**

```python
class SelfRelevanceFactor:
    """自我相关性 - 与用户自身相关的程度"""

    def calculate(self, memory, user_profile):
        """计算与用户的相关程度"""

        content = memory.content
        relevance_score = 0

        # 1. 直接关于用户（最高优先级）
        direct_self_patterns = [
            r"我是", r"我叫", r"我的.*是",
            r"我喜欢", r"我讨厌", r"我想",
            r"我会", r"我要", r"我的生日",
            r"我的.*叫", r"叫我"
        ]
        if any(re.search(pattern, content) for pattern in direct_self_patterns):
            relevance_score += 0.8  # 直接关于用户

        # 2. 关于用户的重要关系
        relationship_patterns = [
            "我妈", "我爸", "我的父母",
            "我男朋友", "我女朋友", "我老婆", "我老公",
            "我孩子", "我儿子", "我女儿",
            "我的.*朋友", "我同事"
        ]
        if any(pattern in content for pattern in relationship_patterns):
            relevance_score += 0.6  # 关于重要关系

        # 3. 用户的目标/计划/项目
        goal_patterns = [
            "我要.*", "我打算.*", "我计划.*",
            "我在做.*", "我在学.*", "我的项目"
        ]
        if any(re.search(pattern, content) for pattern in goal_patterns):
            relevance_score += 0.5  # 关于目标

        # 4. 用户的情感/状态
        state_patterns = [
            "我感觉", "我觉得", "我认为",
            "我现在", "我最近"
        ]
        if any(pattern in content for pattern in state_patterns):
            relevance_score += 0.3  # 关于状态

        # 5. 与用户已知兴趣相关
        interest_score = self.match_user_interests(content, user_profile)
        relevance_score += interest_score * 0.4

        # 6. 用户主动分享的信息
        if memory.user_initiated:  # 用户主动说的，不是回答问题
            relevance_score += 0.3

        # 转换为系数
        # 高相关性：1.5 - 2.0
        # 中相关性：1.0 - 1.5
        # 低相关性：0.5 - 1.0
        # 无关：0.3 - 0.5
        if relevance_score >= 0.8:
            return 2.0  # 极高相关
        elif relevance_score >= 0.5:
            return 1.0 + relevance_score  # 1.5 - 1.8
        elif relevance_score >= 0.2:
            return 0.5 + relevance_score * 2  # 0.9 - 1.4
        else:
            return 0.3 + relevance_score  # 0.3 - 0.5（无关信息）

    def match_user_interests(self, content, user_profile):
        """匹配用户的已知兴趣"""
        interests = user_profile.get("interests", [])
        # ["Python", "咖啡", "电影", ...]

        match_score = 0
        for interest in interests:
            if interest.lower() in content.lower():
                match_score += 0.2

        return min(match_score, 1.0)

# 效果示例
"我叫李明，喜欢被叫小明"
  → 直接关于用户 0.8 + 用户主动 0.3 = 1.1
  → 系数 = 2.0
  → 极高权重，永久记住

"我妈妈最近身体不太好"
  → 重要关系 0.6 + 用户主动 0.3 = 0.9
  → 系数 = 1.9
  → 很高权重

"我在学Python"
  → 目标 0.5 + 主动 0.3 = 0.8
  → 系数 = 1.8
  → 高权重

"今天天气很好"
  → 无关 0
  → 系数 = 0.3
  → 极低权重，快速遗忘
```

---

### ⭐ 5. 意义系数（Significance Factor）

**有意义的时刻，人类会永远记得**

```python
class SignificanceFactor:
    """意义评分 - 这件事有多重要/特别"""

    def calculate(self, memory, user_history):
        """计算这个记忆的意义程度"""

        significance_score = 1.0  # 基准

        # 1. 是"第一次"吗？（first time = significant）
        if self.is_first_time(memory, user_history):
            significance_score *= 1.8
            # "第一次见面"、"第一次表白"、"第一次..."

        # 2. 是里程碑事件吗？
        milestone_keywords = [
            "成功了", "实现了", "达成了", "完成了",
            "毕业", "入职", "升职", "结婚", "生孩子",
            "买房", "考上", "拿到"
        ]
        if any(k in memory.content for k in milestone_keywords):
            significance_score *= 1.6

        # 3. 是转折点吗？
        turning_point_keywords = [
            "决定", "改变", "从此", "开始",
            "不再", "重新", "终于"
        ]
        if any(k in memory.content for k in turning_point_keywords):
            significance_score *= 1.4

        # 4. 是承诺/约定吗？
        commitment_keywords = [
            "答应", "保证", "承诺", "约定",
            "说好", "一定", "绝对"
        ]
        if any(k in memory.content for k in commitment_keywords):
            significance_score *= 1.3

        # 5. 包含具体数字/日期吗？（更具体=更重要）
        if self.contains_specific_details(memory.content):
            significance_score *= 1.2
            # "3月15日"、"5000元"、"3年"

        # 6. 是冲突/危机吗？
        conflict_keywords = [
            "吵架", "冲突", "矛盾", "分手",
            "辞职", "失败", "放弃"
        ]
        if any(k in memory.content for k in conflict_keywords):
            significance_score *= 1.5

        # 7. 是日常琐事吗？（降低权重）
        routine_keywords = [
            "今天", "刚才", "刚刚",
            "吃了", "看了", "玩了", "逛了"
        ]
        routine_count = sum(1 for k in routine_keywords if k in memory.content)
        if routine_count >= 2:
            significance_score *= 0.5  # 日常琐事，快速遗忘

        # 8. 与长期目标相关吗？
        if self.relates_to_long_term_goals(memory, user_history):
            significance_score *= 1.4

        # 上限 2.5
        return min(significance_score, 2.5)

    def is_first_time(self, memory, user_history):
        """检测是否是"第一次"某事"""

        # 显式标记
        if "第一次" in memory.content or "首次" in memory.content:
            return True

        # 隐式检测：查找历史中是否有类似记忆
        similar_memories = user_history.find_similar(
            memory.content,
            threshold=0.7
        )

        # 如果没有相似记忆，可能是第一次
        return len(similar_memories) == 0

    def contains_specific_details(self, content):
        """检测是否包含具体细节（日期、数字等）"""
        import re

        # 日期
        date_pattern = r'\d{1,2}月\d{1,2}[日号]|\d{4}年'
        # 数字
        number_pattern = r'\d+[元块人个次天年月]'

        return bool(re.search(date_pattern, content) or
                   re.search(number_pattern, content))

# 效果示例
"我今天第一次跟她表白，她答应了！"
  → 第一次 1.8 × 里程碑 1.6 = 2.88 → 上限 2.5
  → 极高权重，永生难忘

"我决定明年3月辞职去旅行"
  → 转折点 1.4 × 承诺 1.3 × 具体日期 1.2 = 2.18
  → 很高权重

"我今天吃了个汉堡"
  → 日常琐事 0.5
  → 极低权重，快速遗忘
```

---

### 🆕 6. 新鲜度系数（Novelty Factor）

**新鲜/意外的信息更容易记住**

```python
class NoveltyFactor:
    """新鲜度 - 打破预期的信息更容易被记住"""

    def calculate(self, memory, user_profile):
        """计算新鲜度"""

        # 1. 是全新的信息吗？
        if self.is_completely_new(memory, user_profile):
            return 1.3
            # "原来你会弹吉他！"（之前不知道的信息）

        # 2. 与预期相反吗？
        if self.contradicts_expectations(memory, user_profile):
            return 1.5
            # "我以为你不喜欢咖啡，原来喜欢啊"

        # 3. 是重复的已知信息吗？
        if self.is_redundant(memory, user_profile):
            return 0.7
            # "我喜欢咖啡"（已经知道了）

        # 4. 默认：正常新鲜度
        return 1.0

    def is_completely_new(self, memory, user_profile):
        """检测是否是全新信息"""
        # 在用户画像中查找相关信息
        related_info = user_profile.search_related(memory.category)
        return len(related_info) == 0

    def contradicts_expectations(self, memory, user_profile):
        """检测是否与已知信息矛盾"""
        # 例如：之前说"我不喜欢运动"，现在说"我在健身"
        contradictions = user_profile.find_contradictions(memory)
        return len(contradictions) > 0

# 效果示例
【第一次提到】
用户: "我会弹吉他"
  → 全新信息，新鲜度 1.3
  → 权重提升

【第十次提到】
用户: "我会弹吉他"
  → 重复信息，新鲜度 0.7
  → 权重降低（虽然重复次数增加，但新鲜度降低）

【矛盾信息】
之前: "我不喝咖啡"
现在: "我最近爱上了咖啡"
  → 打破预期，新鲜度 1.5
  → 权重提升，触发更新旧记忆
```

---

### ⏳ 7. 时间衰减系数（Time Decay Factor）

**时间会让记忆模糊，但不同类型衰减速度不同**

```python
class TimeDecayFactor:
    """时间衰减 - 模拟艾宾浩斯遗忘曲线"""

    def calculate(self, memory):
        """计算时间衰减"""

        days_passed = (now() - memory.last_accessed).days

        # 不同类型记忆的衰减速度不同
        decay_rates = {
            "long_term": 0.998,   # 长期记忆：衰减极慢
            "mid_term": 0.990,    # 中期记忆：中等衰减
            "short_term": 0.950   # 短期记忆：快速衰减
        }

        base_rate = decay_rates.get(memory.type, 0.990)

        # 艾宾浩斯遗忘曲线：指数衰减
        decay_factor = base_rate ** days_passed

        # 但是：高权重记忆衰减更慢
        if memory.weight > 0.8:
            decay_factor = decay_factor ** 0.5  # 开方，衰减更慢

        # 情感记忆衰减更慢
        if memory.emotional_intensity > 0.7:
            decay_factor = decay_factor ** 0.7

        return max(decay_factor, 0.1)  # 最低 0.1，不会完全消失

# 效果示例
长期记忆（如"我叫李明"）：
  30天后: 0.998^30 = 0.94 (几乎不衰减)
  365天后: 0.998^365 = 0.49 (缓慢衰减)

短期记忆（如"今天心情不错"）：
  7天后: 0.950^7 = 0.70 (快速衰减)
  30天后: 0.950^30 = 0.21 (基本遗忘)

高权重记忆（如"第一次表白成功"）：
  365天后: (0.990^365)^0.5 = 0.52 (抗衰减)
```

---

### ✅ 8. 用户确认加成（Confirmation Bonus）

**用户确认过的信息，权重大幅提升**

```python
class ConfirmationBonus:
    """用户确认 - 用户主动确认的信息更可靠"""

    def calculate(self, memory):
        """计算确认加成"""

        if not memory.user_interactions:
            return 1.0  # 无互动

        confirmation_score = 1.0

        # 1. 用户明确确认
        if memory.confirmed_by_user:
            confirmation_score = 1.5
            # AI: "你喜欢被叫小宝贝对吗？"
            # User: "对！"

        # 2. 用户纠正过
        if memory.corrected_by_user:
            # AI: "你喜欢喝美式？"
            # User: "不，我喜欢拿铁"
            # → 更新记忆，权重提升
            confirmation_score = 1.6

        # 3. 用户否定
        if memory.denied_by_user:
            confirmation_score = 0.1  # 几乎删除
            # AI: "你喜欢运动吧？"
            # User: "不，我不喜欢"

        # 4. 用户反复强调
        if memory.user_emphasis_count >= 2:
            confirmation_score = 1.8
            # User 多次主动提到

        return confirmation_score

# 实际应用
AI: "小宝贝，我记得你喜欢喝拿铁对吗？"
User: "对的！"
  → confirmed_by_user = True
  → 权重 *= 1.5
  → 记忆更加巩固
```

---

## 四、完整权重计算示例

### 示例 1：高权重记忆（永久记住）

```python
记忆内容: "我喜欢被叫小宝贝，这个昵称对我很重要"

计算过程:
1. 基础权重 = 0.95 (明确要求 + 关于自己)
2. 重复强化 = 1.5 (提及了8次)
3. 情感强度 = 1.6 (喜欢=正面情感，intensity=0.7)
4. 自我相关性 = 2.0 (直接关于用户的偏好)
5. 意义系数 = 1.3 (重要的偏好设定)
6. 新鲜度 = 1.3 (全新信息)
7. 时间衰减 = 0.94 (30天，长期记忆)
8. 用户确认 = 1.5 (用户确认过)

最终权重 = 0.95 * 1.5 * 1.6 * 2.0 * 1.3 * 1.3 * 0.94 * 1.5
         = 9.35 → 归一化到 [0,1] → 0.98

结论: 极高权重，几乎不会遗忘
```

### 示例 2：中等权重记忆（有印象）

```python
记忆内容: "我最近在学Python"

计算过程:
1. 基础权重 = 0.75 (关于自己的信息)
2. 重复强化 = 1.15 (提及了2次)
3. 情感强度 = 1.0 (无明显情感)
4. 自我相关性 = 1.8 (目标相关)
5. 意义系数 = 1.4 (与长期目标相关)
6. 新鲜度 = 1.3 (新信息)
7. 时间衰减 = 0.85 (15天，中期记忆)
8. 用户确认 = 1.0 (无特别确认)

最终权重 = 0.75 * 1.15 * 1.0 * 1.8 * 1.4 * 1.3 * 0.85 * 1.0
         = 2.54 → 归一化 → 0.72

结论: 中高权重，会记住但可能逐渐模糊
```

### 示例 3：低权重记忆（快速遗忘）

```python
记忆内容: "今天天气不错"

计算过程:
1. 基础权重 = 0.30 (客观事实，无关信息)
2. 重复强化 = 1.0 (只提及1次)
3. 情感强度 = 1.0 (无情感)
4. 自我相关性 = 0.3 (与用户无关)
5. 意义系数 = 0.5 (日常琐事)
6. 新鲜度 = 1.0 (普通信息)
7. 时间衰减 = 0.70 (7天，短期记忆)
8. 用户确认 = 1.0 (无确认)

最终权重 = 0.30 * 1.0 * 1.0 * 0.3 * 0.5 * 1.0 * 0.70 * 1.0
         = 0.0315 → 0.03

结论: 极低权重，几乎立即遗忘
```

---

## 五、动态权重更新机制

### 权重不是固定的，会动态变化：

```python
class DynamicWeightUpdater:
    """动态权重更新器"""

    def update_weight_on_event(self, memory, event):
        """根据事件更新权重"""

        if event.type == "mentioned_again":
            # 再次提及：权重上升
            memory.access_count += 1
            memory.last_accessed = now()
            # 重新计算重复强化系数

        elif event.type == "time_passed":
            # 时间流逝：应用衰减
            self.apply_time_decay(memory)

        elif event.type == "user_confirmed":
            # 用户确认：权重提升
            memory.confirmed_by_user = True
            memory.weight *= 1.5

        elif event.type == "user_denied":
            # 用户否定：权重骤降
            memory.denied_by_user = True
            memory.weight *= 0.1

        elif event.type == "related_memory_activated":
            # 关联记忆被激活：也会小幅提升
            memory.weight *= 1.05

        # 重新计算最终权重
        memory.weight = self.recalculate_full_weight(memory)

        # 根据权重决定记忆状态
        self.update_memory_status(memory)

    def update_memory_status(self, memory):
        """根据权重更新记忆状态"""

        if memory.weight >= 0.8:
            memory.status = "consolidated"  # 已巩固
            memory.type = "long_term"

        elif memory.weight >= 0.5:
            memory.status = "active"  # 活跃
            memory.type = "mid_term"

        elif memory.weight >= 0.3:
            memory.status = "fading"  # 正在淡化
            memory.type = "short_term"

        elif memory.weight >= 0.1:
            memory.status = "dormant"  # 休眠（不主动加载）

        else:
            memory.status = "forgotten"  # 已遗忘（可删除）
```

---

## 六、记忆筛选策略（选择性加载）

### 对话开始时，只加载最相关的记忆：

```python
class MemorySelector:
    """记忆选择器 - 决定加载哪些记忆"""

    def select_memories_for_conversation(self, context, max_count=15):
        """为当前对话选择最相关的记忆"""

        all_memories = self.get_all_active_memories()  # weight >= 0.3

        # 1. 计算每个记忆与当前上下文的相关度
        scored_memories = []
        for mem in all_memories:
            relevance_score = self.calculate_relevance(mem, context)
            final_score = mem.weight * relevance_score
            scored_memories.append((mem, final_score))

        # 2. 按分数排序
        scored_memories.sort(key=lambda x: x[1], reverse=True)

        # 3. 选择 top K
        selected = [mem for mem, score in scored_memories[:max_count]]

        # 4. 确保包含核心记忆（极高权重的记忆总是加载）
        core_memories = self.get_core_memories()  # weight >= 0.9
        for core in core_memories:
            if core not in selected:
                selected.append(core)

        return selected

    def calculate_relevance(self, memory, context):
        """计算记忆与当前上下文的相关度"""

        relevance = 0

        # 语义相关
        semantic_sim = self.semantic_similarity(memory.content, context)
        relevance += semantic_sim * 0.5

        # 触发词匹配
        for trigger in memory.triggers:
            if trigger in context:
                relevance += 0.3

        # 最近访问过（最近提到的更可能再次提到）
        days_since_access = (now() - memory.last_accessed).days
        recency_score = max(0, 1 - days_since_access / 30)
        relevance += recency_score * 0.2

        return min(relevance, 1.0)

# 效果
对话上下文: "推荐个咖啡馆"

加载的记忆:
1. "用户喜欢被叫小宝贝" (权重0.98, 核心记忆)
2. "用户喜欢喝拿铁" (权重0.85, 高度相关)
3. "上次在星巴克聊得很开心" (权重0.75, 触发词匹配)
4. "用户喜欢安静的环境" (权重0.70, 相关)
5. ...

不加载的记忆:
- "用户在学Python" (权重0.72, 但与咖啡无关)
- "今天天气不错" (权重0.03, 低权重)
```

---

## 七、实现建议

### 数据库表设计

```sql
CREATE TABLE memories (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    content TEXT NOT NULL,
    type TEXT,  -- long_term / mid_term / short_term
    category TEXT,

    -- 权重相关
    weight REAL DEFAULT 0.5,
    initial_weight REAL,

    -- 重复相关
    access_count INTEGER DEFAULT 0,
    access_history TEXT,  -- JSON: [timestamp1, timestamp2, ...]

    -- 情感相关
    emotion_type TEXT,
    emotion_intensity REAL,
    emotion_valence REAL,

    -- 意义相关
    is_first_time BOOLEAN DEFAULT FALSE,
    is_milestone BOOLEAN DEFAULT FALSE,
    is_commitment BOOLEAN DEFAULT FALSE,
    significance_score REAL,

    -- 确认相关
    confirmed_by_user BOOLEAN DEFAULT FALSE,
    denied_by_user BOOLEAN DEFAULT FALSE,
    corrected_by_user BOOLEAN DEFAULT FALSE,
    user_emphasis_count INTEGER DEFAULT 0,

    -- 时间相关
    created_at TIMESTAMP,
    last_accessed TIMESTAMP,
    last_weight_update TIMESTAMP,

    -- 状态
    status TEXT,  -- consolidated / active / fading / dormant / forgotten

    -- 其他
    triggers TEXT,  -- JSON: ["关键词1", "关键词2"]
    related_memories TEXT  -- JSON: ["mem_id1", "mem_id2"]
);

-- 索引
CREATE INDEX idx_user_weight ON memories(user_id, weight DESC);
CREATE INDEX idx_user_status ON memories(user_id, status);
CREATE INDEX idx_last_accessed ON memories(last_accessed);
```

---

## 八、总结

### 人类选择性记忆的核心规律：

1. **重复 = 重要** → 提及多次的必须记住
2. **情感 = 深刻** → 带情感的永生难忘
3. **关于我 = 优先** → 与自己相关的最重要
4. **有意义 = 永久** → 第一次、里程碑、转折点
5. **新鲜 = 注意** → 意外的信息更容易记住
6. **时间 = 模糊** → 长时间不提会逐渐淡化
7. **确认 = 巩固** → 用户确认的更加可信

### 权重系统的目标：

✅ 自动记住重要的事
✅ 自动遗忘无关紧要的事
✅ 模拟人类的选择性记忆
✅ 让用户感觉"AI真的懂我"

**这才是真人感的核心！**
