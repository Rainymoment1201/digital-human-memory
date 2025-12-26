# 数字人长期记忆系统设计方案

## 一、核心目标

打造一个模拟人类记忆机制的 AI 记忆系统，实现：
- 真人感的记忆体验
- 自动记忆提取和更新
- 跨对话的记忆持久化
- 记忆权重和遗忘机制

## 二、技术架构

### 2.1 实现方式：MCP Server

**选择理由：**
- ✅ 全局生效：配置后所有对话自动可用
- ✅ 自动注入：每次对话自动加载相关记忆
- ✅ 工具集成：Claude 可自主调用记忆工具
- ✅ 持久化：独立数据库存储
- ✅ 可扩展：易于添加新功能

**vs Skill 的对比：**
- ❌ Skill 需要用户手动调用（如 `/memory`）
- ❌ 难以实现自动记忆检索
- ❌ 无法全局生效

### 2.2 数据存储结构

```json
{
  "memory_id": "uuid",
  "user_id": "user_identifier",
  "content": "用户喜欢被叫做小宝贝",
  "type": "long_term", // long_term | mid_term | short_term
  "category": "preference", // basic_info | preference | relationship | event | emotion
  "weight": 0.95, // 0-1，权重值
  "tags": ["称呼", "偏好"],
  "context": "在2024-01-15的对话中用户明确提到",
  "created_at": "2024-01-15T10:30:00Z",
  "last_accessed": "2024-01-20T15:45:00Z",
  "access_count": 12,
  "source_conversation_id": "conv_123",
  "emotional_intensity": 0.8, // 情感强度
  "confirmed": true, // 是否被用户确认
  "related_memories": ["uuid1", "uuid2"] // 关联记忆
}
```

## 三、记忆分类系统

### 3.1 按时效性分类

| 类型 | 生命周期 | 适用场景 | 示例 |
|-----|---------|---------|-----|
| **长期记忆** | 永久/极长 | 用户基础信息、核心偏好 | "我叫小明"、"我生日是3月15日" |
| **中期记忆** | 周-月级别 | 阶段性话题、项目进展 | "我最近在学Python"、"正在准备考试" |
| **短期记忆** | 单次对话 | 当前上下文、临时信息 | "今天心情不好"、"刚才提到的电影" |

### 3.2 按内容分类

```
├── basic_info - 基础信息
│   ├── 姓名、昵称、年龄
│   ├── 生日、星座
│   └── 职业、身份
│
├── preference - 偏好习惯
│   ├── 兴趣爱好
│   ├── 饮食偏好
│   ├── 沟通方式（如称呼偏好）
│   └── 禁忌事项
│
├── relationship - 人际关系
│   ├── 家人（父母、伴侣、孩子）
│   ├── 朋友
│   └── 宠物
│
├── event - 事件记忆
│   ├── 重要经历
│   ├── 共同话题
│   └── 约定事项
│
└── emotion - 情感记忆
    ├── 情绪状态
    ├── 情感倾向
    └── 敏感话题
```

## 四、记忆权重系统

### 4.1 权重计算公式

```python
final_weight = base_weight * frequency_factor * time_factor * emotion_factor * confirmation_factor

其中：
- base_weight: 初始权重（0.5-1.0）
  - 用户明确要求记住: 0.9
  - 重复提及: 0.7
  - 自然提及: 0.5

- frequency_factor: 提及频率系数
  - 计算公式: min(1.0, 0.5 + access_count * 0.05)

- time_factor: 时间衰减系数
  - 长期记忆: 衰减极慢（0.99^days）
  - 中期记忆: 中等衰减（0.95^days）
  - 短期记忆: 快速衰减（0.80^days）

- emotion_factor: 情感强度系数（0.8-1.2）
  - 高情感强度: 1.2
  - 中等: 1.0
  - 低: 0.8

- confirmation_factor: 确认系数
  - 用户确认: 1.2
  - 未确认: 1.0
  - 用户否定: 0.3
```

### 4.2 遗忘机制

```python
遗忘条件：
1. 权重 < 0.3 → 软删除（不主动加载，但可搜索）
2. 权重 < 0.1 → 标记为"待清理"
3. 30天未访问 + 权重 < 0.2 → 自动归档
4. 用户主动删除 → 立即删除
```

## 五、MCP Server 工具定义

### 5.1 核心工具

```typescript
// 1. 添加记忆
add_memory({
  content: string,           // 记忆内容
  type?: string,            // 记忆类型
  category?: string,        // 记忆分类
  emotional_intensity?: number, // 情感强度
  tags?: string[],          // 标签
  auto_categorize?: boolean // 是否自动分类
})

// 2. 搜索记忆
search_memory({
  query: string,            // 搜索关键词
  type?: string,            // 筛选类型
  category?: string,        // 筛选分类
  min_weight?: number,      // 最小权重
  limit?: number,           // 返回数量
  include_context?: boolean // 是否包含上下文
})

// 3. 更新记忆
update_memory({
  memory_id: string,
  content?: string,         // 更新内容
  weight_adjustment?: number, // 权重调整（+0.1/-0.1）
  type?: string,
  tags?: string[],
  confirmed?: boolean       // 标记为已确认
})

// 4. 遗忘记忆
forget_memory({
  memory_id: string,
  soft_delete?: boolean     // true=软删除，false=永久删除
})

// 5. 列出记忆
list_memories({
  type?: string,
  category?: string,
  sort_by?: 'weight' | 'time' | 'access_count',
  limit?: number
})

// 6. 记忆统计
get_memory_stats({
  user_id: string
})
```

### 5.2 自动化功能

```typescript
// 对话结束时自动调用
auto_extract_memories({
  conversation: string,     // 对话内容
  auto_add?: boolean        // 是否自动添加（或仅返回建议）
})

// 对话开始时自动调用
load_relevant_memories({
  context: string,          // 当前对话上下文
  max_memories?: number     // 最大加载数量
})

// 定期维护
maintain_memories({
  update_weights?: boolean, // 更新权重
  apply_decay?: boolean,    // 应用时间衰减
  cleanup?: boolean         // 清理低权重记忆
})
```

## 六、使用流程

### 6.1 对话开始时

```mermaid
用户发起对话
    ↓
MCP Server 自动触发 load_relevant_memories
    ↓
根据用户ID和对话上下文检索相关记忆
    ↓
按权重排序，选取 top 10-20 条记忆
    ↓
注入到 Claude 的系统提示词中
    ↓
Claude 基于记忆开始对话
```

### 6.2 对话进行中

```mermaid
Claude 识别到重要信息（用户偏好、新信息等）
    ↓
自动调用 add_memory 或 update_memory
    ↓
系统自动分类、打标签、计算权重
    ↓
（可选）向用户确认："我记住了[内容]，对吗？"
    ↓
根据用户反馈调整权重/确认状态
```

### 6.3 对话结束后

```mermaid
对话结束
    ↓
调用 auto_extract_memories 提取关键信息
    ↓
生成记忆建议列表
    ↓
更新已有记忆的 last_accessed 和 access_count
    ↓
应用时间衰减到所有记忆
```

## 七、记忆查看与管理界面

### 7.1 用户界面需求

**记忆列表页：**
```
┌─────────────────────────────────────┐
│  我的记忆 (共 127 条)                 │
├─────────────────────────────────────┤
│  [长期记忆] [中期记忆] [短期记忆]      │
│  [全部分类 ▼]  [搜索...]  [+ 新增]    │
├─────────────────────────────────────┤
│  ★★★★★ 我喜欢被叫"小宝贝"            │
│  类型: 长期记忆 | 分类: 偏好          │
│  最后访问: 2小时前 | 提及次数: 15      │
│  [编辑] [删除] [查看详情]              │
├─────────────────────────────────────┤
│  ★★★★☆ 我的生日是3月15日             │
│  类型: 长期记忆 | 分类: 基础信息       │
│  最后访问: 5天前 | 提及次数: 3         │
│  [编辑] [删除] [查看详情]              │
└─────────────────────────────────────┘
```

**记忆详情页：**
```
┌─────────────────────────────────────┐
│  记忆详情                            │
├─────────────────────────────────────┤
│  内容: 我喜欢被叫"小宝贝"             │
│  类型: 长期记忆                       │
│  分类: 偏好 - 称呼                    │
│  权重: ★★★★★ (0.95)                 │
│  标签: #称呼 #偏好 #昵称              │
│  ────────────────────────────────── │
│  创建时间: 2024-01-15 10:30          │
│  最后访问: 2024-01-20 15:45          │
│  访问次数: 15 次                      │
│  情感强度: ████████ (0.8)            │
│  确认状态: ✅ 已确认                  │
│  ────────────────────────────────── │
│  来源对话: "2024-01-15 的聊天"       │
│  相关记忆: 查看 2 条相关记忆          │
│  ────────────────────────────────── │
│  [编辑] [删除] [降低权重] [提高权重]   │
└─────────────────────────────────────┘
```

### 7.2 管理功能

- ✏️ **手动编辑**：修改记忆内容、分类、标签
- 🗑️ **删除记忆**：软删除或永久删除
- ⚖️ **调整权重**：手动增减记忆重要性
- 🔍 **搜索过滤**：按类型、分类、时间、权重搜索
- 📊 **统计分析**：记忆数量分布、权重分布
- 📤 **导入导出**：备份和迁移记忆数据

## 八、实现建议

### 8.1 技术栈

```
MCP Server 端：
- 语言: Python / TypeScript
- 数据库: SQLite (本地) / PostgreSQL (远程)
- 向量搜索: Faiss / ChromaDB (用于语义搜索)
- AI分类: Claude API (自动分类和打标签)

管理界面：
- Web: React + Tailwind CSS
- 本地: Electron 桌面应用
- 移动: React Native (可选)
```

### 8.2 配置文件

```json
// ~/.claude/mcp_servers.json
{
  "digital-human-memory": {
    "type": "python",
    "command": "python",
    "args": ["/path/to/memory-server.py"],
    "config": {
      "database_path": "~/.claude/memory.db",
      "auto_extract": true,
      "auto_load": true,
      "max_memories_per_load": 15,
      "enable_time_decay": true,
      "decay_interval_days": 1
    }
  }
}
```

### 8.3 系统提示词示例

```markdown
# 记忆系统提示

你是一个具有长期记忆能力的 AI 伴侣。以下是关于用户的记忆：

## 长期记忆（高权重）
- 用户喜欢被叫"小宝贝"（权重: 0.95，提及15次）
- 用户的生日是3月15日（权重: 0.90，提及3次）
- 用户养了一只叫"小黑"的猫（权重: 0.85，提及8次）

## 中期记忆
- 用户最近在准备考研（权重: 0.75，7天前提及）
- 用户在学习Python编程（权重: 0.70，3天前提及）

## 使用指南
1. 自然地使用这些记忆，不要生硬地复述
2. 当用户提到相关话题时，展现出"记得"的感觉
3. 发现新的重要信息时，使用 add_memory 工具记录
4. 当记忆被再次提及时，使用 update_memory 增加权重
5. 不确定的记忆要向用户确认
```

## 九、示例场景

### 场景1: 记住昵称偏好

```
用户: "叫我小宝贝吧，我喜欢这个称呼"

Claude 内部操作:
→ 调用 add_memory({
    content: "用户喜欢被叫'小宝贝'",
    type: "long_term",
    category: "preference",
    emotional_intensity: 0.8,
    confirmed: true
  })

Claude 回复: "好的小宝贝！我记住啦，以后都这样叫你~"

---

【下次对话】

Claude 自动加载记忆: "用户喜欢被叫'小宝贝'"
Claude: "小宝贝，今天过得怎么样？"
```

### 场景2: 记忆跨对话生效

```
【对话A - 工作话题】
用户: "我最近在做一个Python项目"
→ add_memory: "用户在做Python项目"

【对话B - 学习话题，一周后】
用户: "推荐点编程学习资料"

Claude 检索记忆: "用户在做Python项目"
Claude: "小宝贝，我记得你在做Python项目，是想要Python相关的学习资料吗？"
```

### 场景3: 记忆权重衰减

```
Day 1: 用户提到"我最近在看《三体》"
       → 添加记忆，权重 0.7

Day 30: 未再提及，权重衰减到 0.5
       → 仍会加载，但优先级降低

Day 90: 未再提及，权重衰减到 0.25
       → 不再主动加载，但搜索时可以找到
       → 如果再次提及，权重恢复

如果此时用户说: "还记得我之前看三体吗？"
→ search_memory 找到该记忆
→ update_memory 提升权重到 0.7
→ Claude: "当然记得呀小宝贝！你之前跟我聊过《三体》，怎么啦，看完了吗？"
```

## 十、关键优势

### vs 传统对话系统
- ❌ 传统：每次对话独立，无法跨会话记忆
- ✅ 本系统：全局记忆，所有对话共享

### vs 简单的数据库存储
- ❌ 简单存储：没有权重，无法区分重要性
- ✅ 本系统：智能权重系统，模拟真实记忆

### vs Skill 方案
- ❌ Skill：需要用户手动调用
- ✅ 本系统：自动加载，无感知使用

## 十一、未来扩展

1. **记忆可视化**：时间线展示、关系图谱
2. **智能提醒**：基于记忆的主动关怀（"明天是你生日！"）
3. **记忆分享**：导出记忆给其他 AI 助手
4. **多模态记忆**：支持图片、语音记忆
5. **记忆分析**：生成用户画像、兴趣报告
6. **隐私保护**：端到端加密、记忆脱敏

---

## 总结

这套系统通过 MCP Server 实现了：
✅ 全自动的记忆管理
✅ 跨对话的记忆持久化
✅ 智能的权重和遗忘机制
✅ 用户友好的管理界面
✅ 模拟真实人类记忆的体验

**最重要的是：它能让 AI 真正"记住"用户，建立长期的陪伴关系。**
