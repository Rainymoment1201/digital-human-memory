# 记忆归档与遗忘机制 - 生命周期管理

## 核心理念

```
人类记忆的特点：
✓ 不是所有记忆都永久保留
✓ 不重要的会自然遗忘
✓ 长期不用的会模糊
✓ 核心记忆永不遗忘

AI也应该：
→ 模拟自然遗忘过程
→ 保护重要记忆
→ 归档低价值记忆
→ 定期清理冗余
```

---

## 一、记忆生命周期

### 完整生命周期图

```
┌─────────────────────────────────────────────────────────┐
│                    记忆生命周期                          │
└─────────────────────────────────────────────────────────┘

 [诞生] 新记忆创建
    ↓
    权重评估（LLM判断重要性）
    ↓
 [活跃期] 短期/中期/长期记忆
    ├─ 被频繁使用 → 权重上升 → 可能升级
    ├─ 偶尔使用 → 保持当前状态
    └─ 长期不用 → 权重下降 → 进入衰退期
    ↓
 [衰退期] 权重持续下降
    ├─ 核心记忆（>0.90）→ 保护，不衰减
    ├─ 重要记忆（0.60-0.90）→ 慢速衰减
    └─ 一般记忆（<0.60）→ 正常衰减
    ↓
 [休眠期] 移到温存层/冷存储
    ├─ 90天未访问 + 权重<0.60 → 温存层
    ├─ 180天未访问 + 权重<0.40 → 冷存储
    └─ 仍可被检索和激活
    ↓
 [归档期] 压缩存储
    ├─ 合并相似记忆
    ├─ 生成摘要
    └─ 删除冗余细节
    ↓
 [遗忘期] 彻底删除或极简保留
    ├─ 365天未访问 + 权重<0.20 → 删除
    ├─ 用户明确要求删除 → 立即删除
    └─ 核心记忆 → 永不删除
```

---

## 二、分层遗忘策略

### 不同类型记忆的遗忘规则

```python
FORGETTING_RULES = {
    "核心记忆": {
        "weight_threshold": 0.90,
        "forgetting_policy": "永不遗忘",
        "decay_rate": 0.0,  # 不衰减
        "protection": True,
        "examples": [
            "用户姓名、生日",
            "重要关系（家人）",
            "绝对禁忌（过敏、信仰）",
            "用户明确要求记住的"
        ]
    },

    "长期记忆": {
        "weight_threshold": 0.75,
        "forgetting_policy": "极慢遗忘",
        "decay_rate": 0.999,  # 0.1% per day
        "max_lifetime_days": 9999,  # 实际上不会遗忘
        "examples": [
            "用户性格特质",
            "重要经历",
            "核心偏好",
            "职业信息"
        ]
    },

    "中期记忆": {
        "weight_threshold": 0.55,
        "forgetting_policy": "缓慢遗忘",
        "decay_rate": 0.99,  # 1% per day
        "archive_after_days": 90,
        "forget_after_days": 365,
        "examples": [
            "当前项目",
            "阶段性目标",
            "临时偏好",
            "近期事件"
        ]
    },

    "短期记忆": {
        "weight_threshold": 0.30,
        "forgetting_policy": "快速遗忘",
        "decay_rate": 0.95,  # 5% per day
        "archive_after_days": 30,
        "forget_after_days": 90,
        "examples": [
            "对话上下文",
            "临时情绪",
            "一次性事件",
            "琐碎信息"
        ]
    },

    "一次性记忆": {
        "weight_threshold": 0.10,
        "forgetting_policy": "立即遗忘",
        "decay_rate": 0.80,  # 20% per day
        "forget_after_days": 7,
        "examples": [
            "今天天气",
            "闲聊内容",
            "临时话题"
        ]
    }
}
```

---

## 三、自动归档系统

### 定期归档任务

```python
class MemoryArchiveSystem:
    """记忆归档系统"""

    def __init__(self):
        self.db = MemoryDatabase()
        self.llm = LLMClient()

    async def run_daily_archive_task(self):
        """
        每天运行的归档任务
        - 扫描所有用户的记忆
        - 根据规则自动归档
        """

        print("🗄️ 开始每日归档任务...")

        # 获取所有用户
        users = await self.db.get_all_users()

        for user in users:
            await self.archive_user_memories(user.id)

        print("✅ 归档任务完成")

    async def archive_user_memories(self, user_id: str):
        """归档单个用户的记忆"""

        now = datetime.now()

        # === 1. 温存层归档（90天未访问）===
        warm_candidates = await self.db.get_memories(
            user_id=user_id,
            last_accessed_days_min=90,
            layer="active",
            weight_max=0.75
        )

        for memory in warm_candidates:
            memory.layer = "warm"
            await self.db.update(memory)
            print(f"📦 记忆 {memory.id} → 温存层")

        # === 2. 冷存储归档（180天未访问）===
        cold_candidates = await self.db.get_memories(
            user_id=user_id,
            last_accessed_days_min=180,
            layer="warm",
            weight_max=0.60
        )

        for memory in cold_candidates:
            # 压缩存储
            compressed = await self.compress_memory(memory)
            compressed.layer = "cold"
            await self.db.update(compressed)
            print(f"🧊 记忆 {memory.id} → 冷存储（已压缩）")

        # === 3. 遗忘处理（365天未访问 + 低权重）===
        forget_candidates = await self.db.get_memories(
            user_id=user_id,
            last_accessed_days_min=365,
            weight_max=0.20
        )

        for memory in forget_candidates:
            # 检查是否受保护
            if memory.protected or memory.user_requested:
                continue

            # 彻底删除
            await self.db.delete(memory.id)
            print(f"🗑️ 记忆 {memory.id} → 已遗忘（删除）")

        # === 4. 记忆合并（相似记忆整合）===
        await self.consolidate_similar_memories(user_id)

        # === 5. 生成时间段摘要 ===
        await self.generate_period_summaries(user_id)
```

---

### 记忆压缩存储

```python
async def compress_memory(self, memory: Memory) -> Memory:
    """
    压缩记忆以节省空间
    - 保留核心信息
    - 删除冗余细节
    - 生成简化版本
    """

    # 使用LLM压缩
    compress_prompt = f"""
请压缩以下记忆，保留核心信息：

原始记忆：
{memory.content}

元数据：
- 类型：{memory.type}
- 权重：{memory.weight}
- 创建时间：{memory.created_at}
- 最后访问：{memory.last_accessed}

要求：
1. 保留所有关键信息
2. 删除不必要的细节
3. 用简洁的语言表达
4. 最多50字

输出压缩后的记忆内容（纯文本）。
"""

    compressed_content = await self.llm.generate(compress_prompt)

    # 创建压缩版本
    memory.content = compressed_content
    memory.is_compressed = True
    memory.original_tokens = memory.tokens
    memory.tokens = len(compressed_content) // 4  # 估算

    return memory
```

---

## 四、智能遗忘机制

### 遗忘决策系统

```python
class IntelligentForgetting:
    """智能遗忘系统"""

    async def should_forget(
        self,
        memory: Memory,
        user_context: dict
    ) -> tuple[bool, str]:
        """
        判断是否应该遗忘某条记忆
        返回：(是否遗忘, 原因)
        """

        # === 保护规则（永不遗忘）===

        # 1. 核心记忆
        if memory.weight >= 0.90:
            return False, "核心记忆，永久保留"

        # 2. 用户明确要求记住的
        if memory.user_requested:
            return False, "用户要求记住"

        # 3. 受保护的标签
        if memory.protected:
            return False, "受保护记忆"

        # 4. 重要关系
        if any(tag in memory.tags for tag in ["家人", "配偶", "子女"]):
            return False, "重要关系，永久保留"

        # === 遗忘条件 ===

        days_since_access = (datetime.now() - memory.last_accessed).days

        # 条件1: 长期不用 + 低权重
        if days_since_access >= 365 and memory.weight < 0.20:
            return True, f"365天未访问 + 权重{memory.weight:.2f}过低"

        # 条件2: 短期记忆过期
        if memory.type == "short_term" and days_since_access >= 90:
            return True, f"短期记忆已过期（{days_since_access}天）"

        # 条件3: 已完成/废弃的目标
        if memory.status in ["completed", "abandoned"] and days_since_access >= 180:
            return True, f"目标已{memory.status}，且180天未提及"

        # 条件4: 被纠正的错误记忆
        if memory.is_conflicted and memory.conflict_resolved:
            return True, "已被更正的错误记忆"

        # 条件5: 临时信息过期
        if memory.is_temporary and days_since_access >= 30:
            return True, f"临时信息已过期（{days_since_access}天）"

        # === 特殊判断：使用LLM ===
        if days_since_access >= 180 and memory.weight < 0.40:
            # 使用LLM深度判断是否可以遗忘
            llm_decision = await self.llm_should_forget(memory, user_context)
            return llm_decision

        return False, "暂不遗忘"

    async def llm_should_forget(
        self,
        memory: Memory,
        user_context: dict
    ) -> tuple[bool, str]:
        """
        使用LLM判断是否可以遗忘
        适用于边缘情况
        """

        prompt = f"""
判断是否应该遗忘这条记忆：

记忆内容：
{memory.content}

记忆元数据：
- 类型：{memory.type}
- 权重：{memory.weight}
- 创建于：{memory.created_at}
- 最后访问：{memory.last_accessed}（{(datetime.now() - memory.last_accessed).days}天前）
- 访问次数：{memory.access_count}

用户上下文：
- 当前关注话题：{user_context.get("current_topics", [])}
- 用户特征：{user_context.get("user_traits", [])}

判断标准：
1. 这条记忆对理解用户还有价值吗？
2. 未来可能被用到吗？
3. 是否有情感意义？
4. 是否可以被其他记忆代替？

输出JSON：
```json
{{
  "should_forget": true/false,
  "reason": "原因说明",
  "confidence": 0.0-1.0
}}
```
"""

        result = await self.llm.generate_json(prompt)

        return result["should_forget"], result["reason"]
```

---

## 五、记忆恢复机制

### 从归档中恢复

```python
class MemoryRecovery:
    """记忆恢复系统"""

    async def recover_from_archive(
        self,
        user_id: str,
        query: str
    ) -> list[Memory]:
        """
        从归档/冷存储中恢复记忆
        - 用户提到旧事时
        - 可以从归档中检索
        - 临时恢复到活跃层
        """

        # 1. 搜索冷存储
        cold_memories = await self.db.semantic_search(
            user_id=user_id,
            query=query,
            layer="cold",
            top_k=10
        )

        # 2. 检索被遗忘的（如果有备份）
        forgotten_memories = await self.db.search_forgotten(
            user_id=user_id,
            query=query,
            top_k=5
        )

        # 3. 恢复到活跃层
        recovered = []
        for memory in cold_memories + forgotten_memories:

            # 解压（如果被压缩）
            if memory.is_compressed:
                memory = await self.decompress_memory(memory)

            # 恢复权重
            memory.weight = min(memory.weight + 0.10, 0.80)
            memory.layer = "active"
            memory.last_accessed = datetime.now()
            memory.access_count += 1

            await self.db.update(memory)
            recovered.append(memory)

            print(f"🔄 恢复记忆：{memory.id}")

        return recovered

    async def decompress_memory(self, memory: Memory) -> Memory:
        """
        解压记忆
        - 恢复完整内容（如果有备份）
        - 或保持压缩版本
        """

        if memory.original_content:
            # 有备份，恢复完整内容
            memory.content = memory.original_content
            memory.tokens = memory.original_tokens
            memory.is_compressed = False
            return memory
        else:
            # 没有备份，保持压缩版本
            return memory
```

---

## 六、保护机制

### 防止误删重要记忆

```python
class MemoryProtection:
    """记忆保护系统"""

    PROTECTED_KEYWORDS = [
        # 身份类
        "姓名", "生日", "年龄", "职业",

        # 关系类
        "爸爸", "妈妈", "父母", "配偶", "妻子", "丈夫",
        "儿子", "女儿", "孩子",

        # 禁忌类
        "过敏", "禁忌", "不能", "绝不",

        # 信仰类
        "信仰", "宗教", "回族", "清真",

        # 健康类
        "疾病", "健康", "医院", "药"
    ]

    async def protect_critical_memories(
        self,
        user_id: str
    ):
        """
        自动标记需要保护的记忆
        """

        # 扫描所有记忆
        all_memories = await self.db.get_memories(user_id=user_id)

        for memory in all_memories:

            # 1. 关键词保护
            if any(kw in memory.content for kw in self.PROTECTED_KEYWORDS):
                memory.protected = True
                memory.protection_reason = "包含关键词"

            # 2. 高权重保护
            if memory.weight >= 0.90:
                memory.protected = True
                memory.protection_reason = "核心记忆"

            # 3. 用户明确要求
            if memory.user_requested:
                memory.protected = True
                memory.protection_reason = "用户要求"

            # 4. 情感重要性保护
            if memory.emotion_intensity >= 0.80:
                memory.protected = True
                memory.protection_reason = "重要情感记忆"

            # 5. 频繁使用保护
            if memory.access_count >= 20:
                memory.protected = True
                memory.protection_reason = "频繁使用"

            await self.db.update(memory)

    async def ask_before_delete(
        self,
        memory: Memory,
        user_id: str
    ) -> bool:
        """
        删除敏感记忆前询问用户
        """

        # 某些记忆删除前需要用户确认
        if (
            memory.weight >= 0.70 or
            memory.access_count >= 10 or
            memory.protected
        ):
            # 发送通知给用户（通过MCP）
            user_confirmed = await self.ask_user_confirmation(
                user_id=user_id,
                memory=memory,
                message=f"是否要遗忘这条记忆：「{memory.content}」？"
            )

            return user_confirmed

        return True  # 低权重记忆直接删除
```

---

## 七、遗忘统计与分析

### 遗忘报告

```python
class ForgettingAnalytics:
    """遗忘分析系统"""

    async def generate_forgetting_report(
        self,
        user_id: str,
        period_days: int = 30
    ) -> dict:
        """
        生成遗忘报告
        - 这段时间遗忘了什么
        - 为什么遗忘
        - 是否合理
        """

        start_date = datetime.now() - timedelta(days=period_days)

        # 获取这段时间遗忘的记忆
        forgotten = await self.db.get_forgotten_memories(
            user_id=user_id,
            after_date=start_date
        )

        # 分类统计
        stats = {
            "total_forgotten": len(forgotten),
            "by_reason": {},
            "by_type": {},
            "by_weight_range": {
                "0.0-0.2": 0,
                "0.2-0.4": 0,
                "0.4-0.6": 0,
                "0.6-0.8": 0,
                "0.8-1.0": 0
            },
            "token_saved": 0
        }

        for memory in forgotten:
            # 按原因分类
            reason = memory.forget_reason
            stats["by_reason"][reason] = stats["by_reason"].get(reason, 0) + 1

            # 按类型分类
            memory_type = memory.type
            stats["by_type"][memory_type] = stats["by_type"].get(memory_type, 0) + 1

            # 按权重分类
            weight = memory.weight
            if weight < 0.2:
                stats["by_weight_range"]["0.0-0.2"] += 1
            elif weight < 0.4:
                stats["by_weight_range"]["0.2-0.4"] += 1
            elif weight < 0.6:
                stats["by_weight_range"]["0.4-0.6"] += 1
            elif weight < 0.8:
                stats["by_weight_range"]["0.6-0.8"] += 1
            else:
                stats["by_weight_range"]["0.8-1.0"] += 1

            # 统计节省的tokens
            stats["token_saved"] += memory.tokens

        return stats

    async def detect_abnormal_forgetting(
        self,
        user_id: str
    ) -> list[dict]:
        """
        检测异常遗忘
        - 可能误删的重要记忆
        - 过于激进的遗忘
        """

        warnings = []

        # 1. 检查是否有高权重记忆被遗忘
        high_weight_forgotten = await self.db.get_forgotten_memories(
            user_id=user_id,
            weight_min=0.60,
            days=7
        )

        if high_weight_forgotten:
            warnings.append({
                "type": "high_weight_forgotten",
                "severity": "high",
                "message": f"过去7天有{len(high_weight_forgotten)}条高权重记忆被遗忘",
                "memories": high_weight_forgotten
            })

        # 2. 检查遗忘速度
        recent_forgotten_count = await self.db.count_forgotten_memories(
            user_id=user_id,
            days=7
        )

        if recent_forgotten_count > 50:
            warnings.append({
                "type": "too_many_forgotten",
                "severity": "medium",
                "message": f"过去7天遗忘了{recent_forgotten_count}条记忆，可能过于激进"
            })

        # 3. 检查是否有用户明确要求记住的被遗忘
        user_requested_forgotten = await self.db.get_forgotten_memories(
            user_id=user_id,
            user_requested=True,
            days=30
        )

        if user_requested_forgotten:
            warnings.append({
                "type": "user_requested_forgotten",
                "severity": "critical",
                "message": f"有{len(user_requested_forgotten)}条用户要求记住的记忆被遗忘！",
                "memories": user_requested_forgotten
            })

        return warnings
```

---

## 八、用户控制

### 用户主动管理记忆

```python
class UserMemoryControl:
    """用户记忆控制接口"""

    async def user_request_forget(
        self,
        user_id: str,
        memory_id: str
    ):
        """
        用户主动要求遗忘某条记忆
        例如："忘掉我之前说的XXX"
        """

        memory = await self.db.get_memory(memory_id)

        if not memory:
            return {"error": "记忆不存在"}

        # 标记为用户要求删除
        memory.user_deleted = True
        memory.deleted_at = datetime.now()

        await self.db.delete(memory.id)

        return {
            "success": True,
            "message": f"已遗忘：{memory.content}"
        }

    async def user_request_keep(
        self,
        user_id: str,
        memory_id: str
    ):
        """
        用户主动要求保留某条记忆
        例如："一定要记住XXX"
        """

        memory = await self.db.get_memory(memory_id)

        if not memory:
            return {"error": "记忆不存在"}

        # 提升权重 + 标记为用户要求
        memory.weight = max(memory.weight, 0.85)
        memory.user_requested = True
        memory.protected = True
        memory.protection_reason = "用户明确要求"

        await self.db.update(memory)

        return {
            "success": True,
            "message": f"已永久保留：{memory.content}"
        }

    async def user_view_forgotten(
        self,
        user_id: str,
        days: int = 30
    ) -> list[Memory]:
        """
        用户查看最近遗忘的记忆
        可以选择恢复
        """

        forgotten = await self.db.get_forgotten_memories(
            user_id=user_id,
            days=days,
            limit=50
        )

        return forgotten

    async def user_recover_memory(
        self,
        user_id: str,
        memory_id: str
    ):
        """
        用户恢复被遗忘的记忆
        """

        memory = await self.db.get_forgotten_memory(memory_id)

        if not memory:
            return {"error": "记忆不存在或无法恢复"}

        # 恢复记忆
        memory.deleted = False
        memory.layer = "active"
        memory.weight = min(memory.weight + 0.20, 0.90)
        memory.user_requested = True  # 标记为用户要求保留
        memory.protected = True

        await self.db.restore(memory)

        return {
            "success": True,
            "message": f"已恢复：{memory.content}"
        }
```

---

## 九、定期维护任务

### 自动化维护计划

```python
class MemoryMaintenanceTasks:
    """记忆维护任务调度"""

    def __init__(self):
        self.scheduler = BackgroundScheduler()

    def start(self):
        """启动定期维护任务"""

        # 每天凌晨3点：归档任务
        self.scheduler.add_job(
            self.daily_archive_task,
            'cron',
            hour=3,
            minute=0
        )

        # 每周日凌晨4点：记忆整合
        self.scheduler.add_job(
            self.weekly_consolidation_task,
            'cron',
            day_of_week='sun',
            hour=4,
            minute=0
        )

        # 每月1号凌晨5点：深度清理
        self.scheduler.add_job(
            self.monthly_cleanup_task,
            'cron',
            day=1,
            hour=5,
            minute=0
        )

        # 每小时：权重衰减
        self.scheduler.add_job(
            self.hourly_weight_decay,
            'interval',
            hours=1
        )

        self.scheduler.start()
        print("🔧 记忆维护任务已启动")

    async def daily_archive_task(self):
        """每日归档任务"""
        print("📅 开始每日归档任务...")

        users = await self.db.get_all_users()
        for user in users:
            await self.archive_system.archive_user_memories(user.id)

        print("✅ 每日归档完成")

    async def weekly_consolidation_task(self):
        """每周整合任务"""
        print("📅 开始每周整合任务...")

        users = await self.db.get_all_users()
        for user in users:
            # 整合相似记忆
            await self.consolidation.consolidate_similar_memories(user.id)

            # 生成时间段摘要
            await self.consolidation.generate_period_summaries(user.id)

        print("✅ 每周整合完成")

    async def monthly_cleanup_task(self):
        """每月深度清理任务"""
        print("📅 开始每月深度清理...")

        users = await self.db.get_all_users()
        for user in users:
            # 检测异常遗忘
            warnings = await self.analytics.detect_abnormal_forgetting(user.id)
            if warnings:
                await self.send_admin_alert(warnings)

            # 清理冗余数据
            await self.cleanup_redundant_data(user.id)

            # 优化数据库
            await self.optimize_database(user.id)

        print("✅ 每月清理完成")

    async def hourly_weight_decay(self):
        """每小时权重衰减"""
        # 轻量级任务：更新权重
        await self.weight_manager.apply_time_decay()
```

---

## 十、总结

### 归档与遗忘策略总览

```
╔════════════════════════════════════════════════════╗
║           记忆归档与遗忘机制                         ║
╠════════════════════════════════════════════════════╣
║                                                     ║
║  【生命周期】                                        ║
║  诞生 → 活跃 → 衰退 → 休眠 → 归档 → 遗忘            ║
║                                                     ║
║  【分层遗忘】                                        ║
║  ├─ 核心记忆：永不遗忘                               ║
║  ├─ 长期记忆：极慢遗忘（0.1%/天）                    ║
║  ├─ 中期记忆：缓慢遗忘（1%/天）                      ║
║  ├─ 短期记忆：快速遗忘（5%/天）                      ║
║  └─ 一次性记忆：立即遗忘（20%/天）                   ║
║                                                     ║
║  【自动归档】                                        ║
║  ├─ 90天未访问 → 温存层                             ║
║  ├─ 180天未访问 → 冷存储（压缩）                     ║
║  ├─ 365天未访问 + 低权重 → 遗忘                      ║
║  └─ 定期整合合并                                     ║
║                                                     ║
║  【保护机制】                                        ║
║  ├─ 核心记忆永不删除                                 ║
║  ├─ 用户要求记住的保护                               ║
║  ├─ 高权重记忆保护                                   ║
║  ├─ 重要关系保护                                     ║
║  └─ 删除前LLM判断                                    ║
║                                                     ║
║  【用户控制】                                        ║
║  ├─ 主动要求遗忘                                     ║
║  ├─ 主动要求保留                                     ║
║  ├─ 查看遗忘记录                                     ║
║  └─ 恢复被遗忘的                                     ║
║                                                     ║
╚════════════════════════════════════════════════════╝
```

### 核心优势

```
✅ 自然遗忘 - 模拟人类记忆衰退
✅ 分层管理 - 不同类型不同策略
✅ 智能判断 - LLM辅助决策
✅ 多重保护 - 防止误删重要记忆
✅ 可恢复 - 遗忘的可以找回
✅ 用户控制 - 用户有最终决定权
✅ 自动维护 - 定期任务自动运行
```

### 效果

```
传统方案：
→ 固定时间后删除 → 可能误删重要信息
→ 不删除 → 记忆爆炸
→ 用户无法控制 → 体验差

我们的方案：
→ 智能分层遗忘 → 保留重要，清理冗余
→ 多重保护机制 → 不会误删
→ 自动归档压缩 → 节省空间
→ 用户完全控制 → 想忘就忘，想留就留
→ 可恢复机制 → 后悔药
```

这个归档与遗忘机制完美模拟了人类记忆的自然衰退，同时确保重要记忆永不丢失！
