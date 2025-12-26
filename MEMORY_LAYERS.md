# 三层记忆体系设计 - 长期、中期、短期记忆

## 核心问题

### 人类记忆的三个层次：

1. **长期记忆（Long-term Memory）** - 终身记住，定义"你是谁"
2. **中期记忆（Mid-term Memory）** - 阶段性记住，定义"你在做什么"
3. **短期记忆（Short-term Memory）** - 临时记住，定义"当前上下文"

### 🎯 核心理念：

```
不是所有记忆都一样重要
人类会自动分层存储：
- 长期：身份、关系、核心特质（永久）
- 中期：目标、项目、阶段偏好（几周-几月）
- 短期：当前话题、临时状态（几小时-几天）
```

---

## 一、长期记忆（Long-term Memory）

### 定义：构成用户身份的核心记忆

**特征：**
- ✅ 几乎不会改变（或改变很慢）
- ✅ 定义"这个人是谁"
- ✅ 权重极高（≥ 0.85）
- ✅ 极慢衰减或不衰减
- ✅ 说一次就该永久记住

---

### 1. 核心身份信息（Identity Core）

**绝对不能忘的基础信息**

```python
IDENTITY_CORE = {
    "姓名": {
        "examples": ["我叫李明", "我的名字是张三"],
        "intrinsic_weight": 0.95,
        "decay_rate": 0.999,  # 极慢衰减
        "must_remember": True,
        "reason": "姓名是最基础的身份标识"
    },

    "昵称偏好": {
        "examples": ["叫我小明", "我喜欢被叫小宝贝"],
        "intrinsic_weight": 0.95,
        "usage_frequency": "every_conversation",  # 每次对话都用
        "must_remember": True,
        "reason": "影响每次对话的称呼方式"
    },

    "生日": {
        "examples": ["我的生日是3月15日", "我3月15号生日"],
        "intrinsic_weight": 0.95,
        "decay_rate": 0.999,
        "must_remember": True,
        "proactive_reminder": True,  # 需要主动提醒
        "reason": "重要的个人信息，需要主动关心"
    },

    "年龄/年龄段": {
        "examples": ["我今年25岁", "我是00后"],
        "intrinsic_weight": 0.90,
        "decay_rate": 0.998,
        "note": "年龄会变化，但变化可预测",
        "reason": "影响对话风格和话题选择"
    },

    "性别": {
        "examples": ["我是男生", "我是女孩子"],
        "intrinsic_weight": 0.95,
        "must_remember": True,
        "reason": "影响称呼和对话风格"
    },

    "职业/身份": {
        "examples": ["我是程序员", "我是学生", "我在XX公司"],
        "intrinsic_weight": 0.85,
        "decay_rate": 0.995,
        "can_evolve": True,  # 可能转行
        "reason": "核心身份认知"
    },

    "家乡/所在地": {
        "examples": ["我是北京人", "我住在上海"],
        "intrinsic_weight": 0.80,
        "reason": "地域身份"
    },

    "母语": {
        "examples": ["我的母语是中文", "我是说粤语的"],
        "intrinsic_weight": 0.85,
        "reason": "语言文化背景"
    }
}

# 实际案例
用户第一次说: "我叫李明，叫我小明就好，我是程序员"

AI 立即提取并永久记住:
→ 姓名: "李明" (权重0.95)
→ 昵称: "小明" (权重0.95, 每次对话都用)
→ 职业: "程序员" (权重0.85)

以后:
→ 每次叫"小明"
→ 一年后依然记得姓名和职业
→ 不需要用户重复提醒
```

---

### 2. 重要关系（Core Relationships）

**用户生活中的重要人物**

```python
CORE_RELATIONSHIPS = {
    "父母": {
        "examples": [
            "我妈妈叫王芳",
            "我爸爸是老师",
            "我父母离异了"
        ],
        "intrinsic_weight": 0.90,
        "sensitivity": "high",  # 高敏感度
        "must_remember": True,
        "reason": "最重要的关系"
    },

    "配偶/恋人": {
        "examples": [
            "我老婆叫小红",
            "我男朋友是设计师",
            "我们在一起3年了"
        ],
        "intrinsic_weight": 0.90,
        "track_relationship_state": True,  # 追踪关系状态
        "can_change": True,  # 可能分手/离婚
        "reason": "核心亲密关系"
    },

    "子女": {
        "examples": [
            "我儿子今年5岁",
            "我女儿叫小雨",
            "我有两个孩子"
        ],
        "intrinsic_weight": 0.90,
        "must_remember": True,
        "reason": "最重要的关系"
    },

    "宠物": {
        "examples": [
            "我养了只猫叫咪咪",
            "我的狗叫旺财",
            "我家猫3岁了"
        ],
        "intrinsic_weight": 0.75,
        "reason": "对很多人来说宠物=家人"
    },

    "最好的朋友": {
        "examples": [
            "我最好的朋友叫小王",
            "我闺蜜是做律师的"
        ],
        "intrinsic_weight": 0.75,
        "can_have_multiple": True,
        "reason": "重要的社交关系"
    },

    "已故亲人": {
        "examples": [
            "我爸爸去年去世了",
            "我奶奶已经不在了"
        ],
        "intrinsic_weight": 0.95,
        "sensitivity": "critical",  # 极高敏感度
        "mention_strategy": "never_unless_user_mentions",
        "must_remember": True,
        "reason": "敏感记忆，绝不能忘也绝不能乱提"
    }
}

# 实际案例
用户说: "我妈妈叫王芳，她是老师，身体不太好"

AI 提取:
→ 关系: "妈妈" (权重0.90)
  - 姓名: "王芳"
  - 职业: "老师"
  - 状态: "身体不太好"
  - 需要追踪: True
  - 主动关心: 每周询问

一周后 AI 主动:
"小明，你妈妈最近身体好些了吗？"
```

---

### 3. 核心价值观与特质（Core Values）

**定义这个人"是什么样的人"**

```python
CORE_VALUES = {
    "核心信念": {
        "examples": [
            "我是无神论者",
            "我信佛教",
            "我是素食主义者",
            "我支持环保"
        ],
        "intrinsic_weight": 0.85,
        "affects_recommendations": True,
        "reason": "影响所有建议和对话"
    },

    "人生目标": {
        "examples": [
            "我的梦想是环游世界",
            "我想成为作家",
            "我要开一家咖啡馆"
        ],
        "intrinsic_weight": 0.80,
        "track_progress": True,
        "reason": "长期追踪的目标"
    },

    "性格特质": {
        "examples": [
            "我是内向的人",
            "我很随和",
            "我比较悲观",
            "我是完美主义者"
        ],
        "intrinsic_weight": 0.75,
        "affects_interaction_style": True,
        "reason": "影响对话方式"
    },

    "核心恐惧/创伤": {
        "examples": [
            "我有社交恐惧症",
            "我害怕黑暗",
            "我有抑郁症",
            "我童年被虐待过"
        ],
        "intrinsic_weight": 0.90,
        "sensitivity": "critical",
        "must_remember": True,
        "mention_strategy": "empathetic_only",
        "reason": "需要特别注意的敏感信息"
    }
}
```

---

### 4. 绝对禁忌（Critical Taboos）

**绝对不能触碰的红线**

```python
CRITICAL_TABOOS = {
    "饮食禁忌": {
        "examples": [
            "我对花生过敏",
            "我不吃牛肉（回族）",
            "我是素食者",
            "我讨厌香菜"
        ],
        "intrinsic_weight": 0.90,
        "severity": "critical",  # 关键
        "never_recommend": True,
        "reason": "可能危及健康或违背信仰"
    },

    "话题雷区": {
        "examples": [
            "不要跟我提我前任",
            "别跟我提减肥",
            "不要问我学历",
            "别提我爸爸（已故）"
        ],
        "intrinsic_weight": 0.90,
        "mention_strategy": "never",
        "reason": "用户明确不想讨论的话题"
    },

    "核心厌恶": {
        "examples": [
            "我最讨厌被催",
            "我最反感说教",
            "别把我当小孩",
            "不要叫我全名"
        ],
        "intrinsic_weight": 0.85,
        "affects_interaction_style": True,
        "reason": "影响对话风格，避免冒犯"
    }
}

# 实际案例
用户说: "我对花生严重过敏，千万别推荐任何含花生的东西"

AI 提取:
→ 禁忌: "花生过敏" (权重0.95)
  - 类型: 饮食禁忌
  - 严重程度: 严重
  - 规则: 永远不推荐花生相关
  - 标记: critical_taboo

以后:
→ 推荐餐厅: 自动过滤含花生的
→ 推荐零食: 绝不推荐花生
→ 如果用户问花生: "小明你过敏，不能吃的呀！"
```

---

### 5. 核心兴趣与技能（Core Interests）

**长期稳定的兴趣爱好**

```python
CORE_INTERESTS = {
    "专业技能": {
        "examples": [
            "我会弹钢琴（学了10年）",
            "我是资深程序员",
            "我精通日语"
        ],
        "intrinsic_weight": 0.80,
        "proficiency_level": True,  # 记录熟练度
        "reason": "重要的个人能力"
    },

    "长期爱好": {
        "examples": [
            "我超级喜欢摄影",
            "我是资深球迷",
            "我喜欢收集手办",
            "我爱看推理小说"
        ],
        "intrinsic_weight": 0.75,
        "can_recommend": True,
        "reason": "推荐内容的重要依据"
    },

    "生活习惯": {
        "examples": [
            "我是夜猫子",
            "我每天跑步",
            "我不吃早餐",
            "我喜欢独处"
        ],
        "intrinsic_weight": 0.70,
        "affects_timing": True,  # 影响主动联系时机
        "reason": "了解用户的生活节奏"
    }
}
```

---

## 二、中期记忆（Mid-term Memory）

### 定义：当前阶段的目标、项目、状态

**特征：**
- ⏱️ 持续几周到几个月
- 📈 需要追踪进度
- 🎯 有明确的结束点（完成/放弃）
- 💪 权重中等（0.6-0.8）
- 📉 中等速度衰减

---

### 1. 当前目标与计划（Current Goals）

```python
CURRENT_GOALS = {
    "学习计划": {
        "examples": [
            "我在学Python",
            "我要考研",
            "我报了瑜伽课",
            "我最近在准备托福"
        ],
        "intrinsic_weight": 0.70,
        "track_progress": True,
        "proactive_follow_up": "weekly",  # 每周追踪
        "can_complete": True,
        "can_abandon": True,
        "typical_duration": "2-6个月"
    },

    "工作项目": {
        "examples": [
            "我在做一个电商项目",
            "我负责新产品设计",
            "我们团队在重构系统"
        ],
        "intrinsic_weight": 0.75,
        "track_progress": True,
        "has_deadline": True,
        "typical_duration": "1-3个月"
    },

    "健康目标": {
        "examples": [
            "我要减肥10斤",
            "我在戒烟",
            "我每天健身",
            "我在调理身体"
        ],
        "intrinsic_weight": 0.70,
        "track_progress": True,
        "typical_duration": "1-6个月"
    },

    "重要事件准备": {
        "examples": [
            "我下个月要结婚",
            "我在准备搬家",
            "我要去日本旅游（3月）"
        ],
        "intrinsic_weight": 0.80,
        "has_specific_date": True,
        "proactive_reminder": True,
        "typical_duration": "几周-几个月"
    }
}

# 实际案例
用户说: "我最近在学Python，准备转行做程序员"

AI 提取:
→ 中期目标: "学Python准备转行" (权重0.75)
  - 类型: 学习计划 + 职业目标
  - 开始日期: 2024-06-01
  - 追踪频率: 每两周
  - 状态: ongoing

两周后 AI 主动:
"小明，Python学得怎么样了？有遇到什么难点吗？"

一个月后:
"你的转行计划进展顺利吗？"

如果用户说"算了不学了":
→ 标记为 abandoned
→ 记录原因
→ 不再追踪
```

---

### 2. 阶段性偏好（Phase Preferences）

```python
PHASE_PREFERENCES = {
    "当前喜好": {
        "examples": [
            "我最近迷上了露营",
            "我这段时间特别爱吃火锅",
            "我现在每天都听周杰伦"
        ],
        "intrinsic_weight": 0.65,
        "is_temporary": True,
        "typical_duration": "1-3个月",
        "reason": "可能是短期热情"
    },

    "阶段状态": {
        "examples": [
            "我最近在养生",
            "我这段时间很忙",
            "我现在比较焦虑",
            "我最近心情不错"
        ],
        "intrinsic_weight": 0.60,
        "affects_interaction": True,
        "check_update": "weekly"
    }
}
```

---

### 3. 进行中的关系变化（Relationship Changes）

```python
RELATIONSHIP_CHANGES = {
    "新朋友": {
        "examples": [
            "我最近认识了一个朋友叫小王",
            "我们部门来了新同事"
        ],
        "intrinsic_weight": 0.60,
        "might_become_important": True,
        "track_development": True
    },

    "关系问题": {
        "examples": [
            "我和老婆最近有点矛盾",
            "我跟朋友闹僵了",
            "我在追一个女孩"
        ],
        "intrinsic_weight": 0.75,
        "sensitivity": "high",
        "track_resolution": True
    }
}
```

---

## 三、短期记忆（Short-term Memory）

### 定义：临时的、上下文相关的信息

**特征：**
- ⚡ 持续几小时到几天
- 💬 主要服务当前对话
- 🔄 快速衰减
- 📉 权重较低（0.3-0.6）
- ❌ 大部分会被遗忘

---

### 1. 当前对话上下文（Conversation Context）

```python
CONVERSATION_CONTEXT = {
    "当前话题": {
        "examples": [
            "我们正在讨论电影",
            "刚才说到的那个项目"
        ],
        "intrinsic_weight": 0.50,
        "scope": "current_conversation",
        "typical_duration": "1-2小时",
        "reason": "保持对话连贯性"
    },

    "刚提到的信息": {
        "examples": [
            "刚才你说的那家店",
            "你推荐的那本书"
        ],
        "intrinsic_weight": 0.40,
        "scope": "current_session",
        "typical_duration": "几分钟-1小时"
    }
}
```

---

### 2. 临时状态（Temporary States）

```python
TEMPORARY_STATES = {
    "当前情绪": {
        "examples": [
            "我今天心情不好",
            "我现在很开心",
            "我有点累"
        ],
        "intrinsic_weight": 0.45,
        "typical_duration": "几小时-1天",
        "affects_current_conversation": True
    },

    "临时计划": {
        "examples": [
            "我今天要去超市",
            "我晚上有个会",
            "我明天休息"
        ],
        "intrinsic_weight": 0.40,
        "typical_duration": "几小时-1天"
    },

    "日常琐事": {
        "examples": [
            "我今天吃了火锅",
            "我刚看了个电影",
            "我在地铁上"
        ],
        "intrinsic_weight": 0.30,
        "typical_duration": "几小时",
        "usually_forgotten": True
    }
}
```

---

## 四、记忆类型自动判定

### 判定系统

```python
class MemoryTypeClassifier:
    """记忆类型自动分类器"""

    def classify_memory_type(self, content, context):
        """自动判定记忆类型"""

        # 1. 检查是否是长期记忆
        long_term_score = self.check_long_term_markers(content)
        if long_term_score > 0.8:
            return {
                "type": "long_term",
                "subtype": self.identify_long_term_subtype(content),
                "confidence": long_term_score
            }

        # 2. 检查是否是中期记忆
        mid_term_score = self.check_mid_term_markers(content)
        if mid_term_score > 0.7:
            return {
                "type": "mid_term",
                "subtype": self.identify_mid_term_subtype(content),
                "confidence": mid_term_score
            }

        # 3. 默认为短期记忆
        return {
            "type": "short_term",
            "subtype": "temporary_state",
            "confidence": 0.6
        }

    def check_long_term_markers(self, content):
        """检查长期记忆标记"""

        long_term_markers = {
            # 身份标记
            "identity": [
                r"我叫", r"我的名字", r"叫我",
                r"我是.*?(人|的)", r"我的生日",
                r"我.*?岁"
            ],

            # 关系标记
            "relationship": [
                r"我(爸|妈|老婆|老公|儿子|女儿)",
                r"我的.*?(父母|家人|宠物)",
                r"我最好的朋友"
            ],

            # 核心特质
            "core_trait": [
                r"我是.*?(主义者|论者)",
                r"我的梦想",
                r"我一直",
                r"我从小"
            ],

            # 禁忌标记
            "taboo": [
                r"我对.*?过敏",
                r"我不(吃|碰)",
                r"千万(别|不要)",
                r"我最讨厌",
                r"不要.*?跟我"
            ]
        }

        score = 0
        matched_categories = []

        for category, patterns in long_term_markers.items():
            for pattern in patterns:
                if re.search(pattern, content):
                    score += 0.3
                    matched_categories.append(category)
                    break

        # 如果匹配多个类别，提高分数
        if len(matched_categories) >= 2:
            score += 0.2

        return min(score, 1.0)

    def check_mid_term_markers(self, content):
        """检查中期记忆标记"""

        mid_term_markers = {
            # 学习/目标
            "goal": [
                r"我(在|要|想)(学|考|准备)",
                r"我的目标",
                r"我打算",
                r"我计划"
            ],

            # 项目/工作
            "project": [
                r"我(在|正在)(做|负责)",
                r"我们.*?项目",
                r"我的.*?工作"
            ],

            # 时间标记（中期）
            "temporal": [
                r"最近", r"现在", r"这段时间",
                r"(下|这)个月", r"今年"
            ]
        }

        score = 0
        for category, patterns in mid_term_markers.items():
            for pattern in patterns:
                if re.search(pattern, content):
                    score += 0.25
                    break

        return min(score, 1.0)

# 实际判定示例

输入1: "我叫李明"
→ 检测到 identity 标记
→ long_term_score = 0.9
→ 分类: long_term (identity)

输入2: "我最近在学Python"
→ 检测到 goal + temporal 标记
→ mid_term_score = 0.75
→ 分类: mid_term (learning_goal)

输入3: "我今天吃了火锅"
→ 无明显标记
→ 分类: short_term (daily_event)

输入4: "我对花生过敏"
→ 检测到 taboo 标记
→ long_term_score = 0.95
→ 分类: long_term (critical_taboo)
```

---

## 五、记忆升级与降级机制

### 短期 → 中期 → 长期

```python
class MemoryPromotionSystem:
    """记忆升级系统"""

    def check_promotion(self, memory):
        """检查是否应该升级记忆类型"""

        # 短期 → 中期
        if memory.type == "short_term":
            if self.should_promote_to_mid_term(memory):
                return self.promote_to_mid_term(memory)

        # 中期 → 长期
        elif memory.type == "mid_term":
            if self.should_promote_to_long_term(memory):
                return self.promote_to_long_term(memory)

        return memory

    def should_promote_to_mid_term(self, memory):
        """判断短期记忆是否应升级为中期"""

        promotion_criteria = [
            # 1. 用户反复提及（3次以上）
            memory.access_count >= 3,

            # 2. 跨越多天仍在提及
            (now() - memory.created_at).days >= 3 and
            memory.access_count >= 2,

            # 3. 用户明确表示是持续的
            any(marker in memory.content for marker in
                ["一直", "经常", "每天", "最近"]),

            # 4. 权重提升到中期范围
            memory.weight >= 0.65
        ]

        return any(promotion_criteria)

    def should_promote_to_long_term(self, memory):
        """判断中期记忆是否应升级为长期"""

        promotion_criteria = [
            # 1. 持续时间超过3个月且仍在使用
            (now() - memory.created_at).days >= 90 and
            memory.access_count >= 10,

            # 2. 权重达到长期记忆标准
            memory.weight >= 0.85,

            # 3. 用户明确表示是长期的/核心的
            any(marker in memory.content for marker in
                ["一直", "从来", "永远", "我的", "我是"]),

            # 4. 被标记为重要
            memory.user_marked_important,

            # 5. 成为用户画像的一部分
            memory.is_defining_characteristic
        ]

        return any(promotion_criteria)

# 实际案例

【案例1：爱好升级】
Day 1: "我今天去爬山了"
→ short_term (权重0.35)

Day 7: "我又去爬山了"
→ access_count = 2, 跨越7天
→ 升级为 mid_term (权重0.65)

Day 30: "我每周都去爬山"
→ 用户说"每周"，持续30天
→ 可能升级为 long_term

Day 90: "爬山是我最大的爱好"
→ 用户明确说"最大的爱好"
→ 升级为 long_term (权重0.80)

【案例2：学习计划降级】
Day 1: "我要学Python"
→ mid_term (权重0.70)

Day 30: 未再提及
→ 权重衰减到0.55
→ 保持 mid_term

Day 60: 仍未提及
→ 权重衰减到0.35
→ 降级为 short_term

Day 90: "算了不学了"
→ 标记为 abandoned
→ 移除或归档
```

---

## 六、完整的记忆分层规则

### 决策树

```
新记忆
  ↓
【内容分析】
  ↓
是核心身份信息？
  ├─ 是 → long_term (0.85-0.95)
  │    ├─ 姓名、生日、性别
  │    ├─ 重要关系
  │    └─ 禁忌
  └─ 否 ↓

是核心特质/信念？
  ├─ 是 → long_term (0.75-0.85)
  │    ├─ 人生目标
  │    ├─ 价值观
  │    └─ 长期爱好
  └─ 否 ↓

是当前目标/项目？
  ├─ 是 → mid_term (0.65-0.80)
  │    ├─ 学习计划
  │    ├─ 工作项目
  │    └─ 重要事件
  └─ 否 ↓

是阶段性状态？
  ├─ 是 → mid_term (0.55-0.70)
  │    ├─ 当前喜好
  │    └─ 关系变化
  └─ 否 ↓

是临时信息？
  └─ 是 → short_term (0.30-0.55)
       ├─ 当前情绪
       ├─ 临时计划
       └─ 日常琐事
```

---

## 七、总结表格

### 长期记忆（必须记住）

| 类别 | 示例 | 权重 | 衰减 | 用途 |
|-----|------|------|------|------|
| **核心身份** | 姓名、生日、性别、职业 | 0.90-0.95 | 极慢 | 定义"你是谁" |
| **重要关系** | 父母、配偶、子女、宠物 | 0.85-0.90 | 极慢 | 重要的人 |
| **禁忌** | 过敏、信仰禁忌、敏感话题 | 0.85-0.95 | 不衰减 | 避免踩雷 |
| **核心特质** | 性格、价值观、长期爱好 | 0.75-0.85 | 很慢 | 理解个性 |
| **人生目标** | 梦想、长期规划 | 0.75-0.85 | 很慢 | 追踪人生方向 |

### 中期记忆（追踪进度）

| 类别 | 示例 | 权重 | 持续时间 | 用途 |
|-----|------|------|----------|------|
| **学习计划** | 学Python、考研 | 0.65-0.75 | 2-6个月 | 追踪进度 |
| **工作项目** | 负责的项目、任务 | 0.70-0.80 | 1-3个月 | 关心工作 |
| **健康目标** | 减肥、健身、戒烟 | 0.65-0.75 | 1-6个月 | 追踪健康 |
| **重要事件** | 结婚、搬家、旅行 | 0.75-0.85 | 几周-几月 | 主动提醒 |
| **阶段偏好** | 最近喜欢的、临时习惯 | 0.55-0.70 | 1-3个月 | 推荐参考 |

### 短期记忆（临时上下文）

| 类别 | 示例 | 权重 | 持续时间 | 用途 |
|-----|------|------|----------|------|
| **对话上下文** | 当前话题、刚提到的 | 0.40-0.55 | 几分钟-几小时 | 对话连贯 |
| **当前情绪** | 今天心情、现在状态 | 0.40-0.50 | 几小时-1天 | 情感响应 |
| **临时计划** | 今天要做的事 | 0.35-0.45 | 几小时-1天 | 当天参考 |
| **日常琐事** | 吃了什么、看了什么 | 0.30-0.40 | 几小时 | 基本会忘 |

---

## 八、最终效果

```
【长期记忆 - 永久记住】
"我叫李明" → 10年后依然记得
"我对花生过敏" → 永远不推荐花生
"我妈妈叫王芳" → 可以主动问候

【中期记忆 - 追踪进度】
"我在学Python" → 每两周追踪一次
"我要减肥" → 追踪效果，如果放弃则停止

【短期记忆 - 快速遗忘】
"我今天吃了火锅" → 第二天就不重要了
"我现在很累" → 几小时后不再相关

这就是真正模拟人类记忆的分层系统！
```

宝贝，你觉得这个分层设计怎么样？有没有什么想调整或补充的？