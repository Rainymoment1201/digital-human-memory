# 🧠 数字人记忆系统

**让 AI 像人一样拥有长期记忆 | 真正的陪伴感**

基于 MCP (Model Context Protocol) 的动态记忆管理系统，为数字人长线陪伴提供完整的记忆能力。

## ✨ 核心特性

### 1. 完全动态加载
- ❌ 不设固定条数
- ✅ 纯 AI 判断，基于 Token 预算
- ✅ 每次对话重新评估相关性
- ✅ 7维动态评分系统

### 2. 纯 LLM 语义理解
- ❌ 没有固定字段
- ✅ AI 自动识别重要信息
- ✅ 7维重要性评估
- ✅ 智能冲突检测与解决

### 3. 三级智能压缩
- **Level 1**: 合并相似记忆（节省 30%）
- **Level 2**: 删除冗余细节（节省 60%）
- **Level 3**: 生成主题摘要（节省 90%）

### 4. 4种冲突解决
- 硬冲突（客观事实矛盾）
- 情绪波动（情境依赖）
- 偏好演变（临时 vs 永久）
- 状态变化（已完成/放弃）

## 🏗️ 系统架构

```
数字人记忆系统
├── 记忆提取 (MemoryEvaluator)
│   ├── 纯 LLM 提取
│   ├── 7维重要性评估
│   └── 实体/情感/主题识别
│
├── 动态加载 (MemoryLoader)
│   ├── 7维相关性评分
│   ├── Token 预算管理
│   └── 压缩记忆展开
│
├── 冲突解决 (ConflictResolver)
│   ├── 语义冲突检测
│   ├── LLM 类型判断
│   └── 智能解决策略
│
├── 智能压缩 (MemoryCompressor)
│   ├── 相似记忆合并
│   ├── 冗余细节删除
│   └── 主题摘要生成
│
└── 持久化存储 (MemoryStorage)
    ├── SQLite 数据库
    ├── 向量索引
    └── 自动权重衰减
```

## 📦 安装

### 前置要求
- Python 3.10+
- Anthropic API Key

### 安装步骤

```bash
# 1. 克隆仓库
cd /Users/mac017/.claude/skills/digital-human-memory

# 2. 安装依赖
pip install -e .

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，添加你的 ANTHROPIC_API_KEY
```

## 🚀 快速开始

### 1. 启动 MCP Server

```bash
python -m src.memory_mcp_server
```

### 2. 配置 Claude Desktop

编辑 `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "digital-human-memory": {
      "command": "python",
      "args": ["-m", "src.memory_mcp_server"],
      "cwd": "/Users/mac017/.claude/skills/digital-human-memory",
      "env": {
        "ANTHROPIC_API_KEY": "your-api-key"
      }
    }
  }
}
```

### 3. 使用 MCP Tools

在 Claude 对话中，系统会自动调用以下工具：

#### `process_conversation` - 处理对话
```json
{
  "user_id": "user123",
  "user_input": "我叫李明，对花生严重过敏",
  "ai_response": "知道了，小明！我会记住你对花生过敏"
}
```

#### `load_memories` - 加载记忆
```json
{
  "user_id": "user123",
  "current_input": "今天想吃点零食",
  "token_budget": 15000
}
```

#### `search_memories` - 搜索记忆
```json
{
  "user_id": "user123",
  "query": "妈妈",
  "limit": 10
}
```

## 📊 记忆评估系统

### 7维重要性评估

每条记忆从7个维度评分（0-10分）：

| 维度 | 说明 | 示例 |
|------|------|------|
| **自我相关性** | 多大程度定义用户 | "我是程序员" = 9分 |
| **不可变性** | 改变的可能性 | "生日3月15日" = 10分 |
| **影响范围** | 影响多少场景 | "花生过敏" = 9分 |
| **情感权重** | 情感投入强度 | "爸爸去世" = 10分 |
| **用户强调** | 用户强调程度 | "一定要记住" = 10分 |
| **未来效用** | 未来使用频率 | "想被叫小明" = 9分 |
| **独特性** | 特殊程度 | "社交恐惧症" = 8分 |

**综合权重计算**：
```
weight = (所有维度分数的平均值) / 10
```

## 🔄 动态加载算法

### 加载分数计算

```
加载分数 =
  语义相关性 × 0.30 +
  实体匹配   × 0.20 +
  记忆权重   × 0.20 +
  主题重叠   × 0.10 +
  情感共鸣   × 0.10 +
  时间新鲜度 × 0.05 +
  访问频率   × 0.05
```

### 特殊规则

- 权重 ≥ 0.95 的核心记忆：加载分数强制提升到 0.90
- 权重 ≥ 0.90 的重要记忆：加载分数保底 0.70

### 加载流程

1. 提取当前输入特征（关键词、实体、情感、主题）
2. 为所有记忆计算加载分数
3. 按分数排序
4. 动态加载直到 Token 预算用完
5. 高相关性的压缩记忆自动展开

## 🗜️ 三级压缩策略

### Level 1: 合并相似记忆
**目标**: 活跃记忆
**效果**: 节省 30% 空间
**示例**:
```
4条记忆:
  "喜欢咖啡" + "每天喝" + "喜欢拿铁" + "很讲究"
→ 1条记忆:
  "资深咖啡爱好者，每天必喝拿铁，对品质很讲究"
```

### Level 2: 删除冗余细节
**目标**: 30-90天未访问，权重 < 0.70
**效果**: 节省 60% 空间
**示例**:
```
原始 (85字):
  "妈妈叫王芳，今年62岁，退休前是中学老师。最近身体不太好..."
→ 压缩 (35字):
  "妈妈王芳，62岁，退休教师。有高血压和糖尿病。"
```

### Level 3: 生成主题摘要
**目标**: 90天以上未访问，权重 < 0.60
**效果**: 节省 90% 空间
**示例**:
```
52条记忆 (2024年1-3月学习Python相关)
→ 1条摘要:
  "这段时间主要在学Python，报了课程，每周10+小时。
   2月决定转行做程序员。期间保持健身但3月放弃。"
```

## 🔧 配置选项

### Token 预算
默认: 15000 tokens
可调整范围: 5000 - 30000

```python
loaded_memories, stats = await loader.load_for_conversation(
    user_id="user123",
    current_input="今天想聊聊工作",
    token_budget=20000  # 自定义预算
)
```

### 权重衰减
- 核心记忆 (≥0.90): 不衰减
- 高权重 (0.75-0.90): 0.1%/天
- 中权重 (0.55-0.75): 1%/天
- 低权重 (0.30-0.55): 5%/天
- 一次性 (<0.30): 20%/天

### 压缩触发条件
- Level 1: 相似度 > 0.6
- Level 2: 30天未访问 + 权重 < 0.70
- Level 3: 90天未访问 + 权重 < 0.60 + 至少3条同主题

## 📈 性能指标

### 容量管理
- **10000轮对话**: 产生约 3000 条记忆
- **压缩后**: 约 500-800 条有效记忆
- **每次加载**: 80-120 条记忆，10-15K tokens
- **空间节省**: 96%

### API 成本估算
- **模型**: Claude 3.5 Haiku
- **每次对话**: 约 $0.001
- **100次对话/天**: 约 $3/月
- **包含**: 提取 + 评估 + 冲突检测 + 压缩

## 🧪 测试

```bash
# 运行测试
pytest tests/

# 运行特定测试
pytest tests/test_memory_loader.py

# 查看覆盖率
pytest --cov=src tests/
```

## 📖 API 文档

### MemoryStorage

```python
storage = MemoryStorage(data_dir="./memory_data")

# 保存记忆
storage.save_memory(memory)

# 获取记忆
memory = storage.get_memory(memory_id, user_id)

# 搜索
results = await storage.search(user_id, "妈妈")

# 统计
stats = storage.get_stats(user_id)
```

### MemoryLoader

```python
loader = MemoryLoader(storage)

# 动态加载
loaded, stats = await loader.load_for_conversation(
    user_id="user123",
    current_input="想聊聊家人",
    token_budget=15000
)
```

### MemoryEvaluator

```python
evaluator = MemoryEvaluator()

# 提取记忆
memories = await evaluator.extract_memories(
    user_input="我叫李明",
    ai_response="知道了！",
    context={"emotion": "平静"}
)

# 评估重要性
evaluation = await evaluator.evaluate_importance(
    content="我对花生严重过敏",
    user_id="user123"
)
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🔗 相关链接

- [设计文档](./DESIGN.md)
- [MCP 官方文档](https://modelcontextprotocol.io/)
- [Anthropic API](https://docs.anthropic.com/)

## 💡 设计哲学

> "让 AI 像人一样记忆，不是冷冰冰的数据库，而是温暖的老朋友"

- ✅ 动态而非固定
- ✅ 语义而非规则
- ✅ 智能而非机械
- ✅ 自然而非生硬

---

Made with ❤️ for digital humans
