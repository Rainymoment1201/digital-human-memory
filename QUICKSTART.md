# 🚀 快速开始指南

## 5分钟上手数字人记忆系统

### 步骤1: 安装依赖

```bash
cd /Users/mac017/.claude/skills/digital-human-memory

# 安装 Python 依赖
pip install -r requirements.txt
```

### 步骤2: 配置 API Key

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，添加你的 API Key
nano .env
```

在 `.env` 中添加:
```
ANTHROPIC_API_KEY=your-api-key-here
```

### 步骤3: 运行示例

```bash
# 运行使用示例
python example_usage.py
```

你会看到：
- ✅ 记忆提取演示
- ✅ 动态加载演示
- ✅ 冲突检测演示
- ✅ 压缩演示

### 步骤4: 集成到 Claude Desktop

编辑 Claude Desktop 配置文件:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

添加配置:

```json
{
  "mcpServers": {
    "digital-human-memory": {
      "command": "python",
      "args": ["-m", "src.memory_mcp_server"],
      "cwd": "/Users/mac017/.claude/skills/digital-human-memory",
      "env": {
        "ANTHROPIC_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

### 步骤5: 重启 Claude Desktop

重启后，记忆系统会自动工作！

## 🧪 测试记忆系统

在 Claude 中对话:

```
你: 你好！我叫李明，今年28岁，是个程序员。我对花生严重过敏！
Claude: 你好李明！...（会自动记住这些信息）

你: 今天想吃点零食
Claude: 小明，记得你对花生过敏，选零食要注意哦！
（自动提取了相关记忆）
```

## 📊 查看记忆统计

```python
from src.memory_mcp_server import MemoryMCPServer
import asyncio

async def check_stats():
    server = MemoryMCPServer()
    result = await server.get_memory_stats(user_id="your_user_id")
    print(result['stats'])

asyncio.run(check_stats())
```

## 🔍 搜索记忆

```python
async def search():
    server = MemoryMCPServer()
    result = await server.search_memories(
        user_id="your_user_id",
        query="妈妈"
    )
    print(result['memories'])

asyncio.run(search())
```

## 💡 常见问题

### Q: 没有 ANTHROPIC_API_KEY 可以用吗？
A: 可以，但功能受限：
- ✅ 记忆存储和加载正常
- ❌ LLM 提取功能不可用
- ❌ 冲突检测不可用
- ❌ 智能压缩不可用

### Q: 成本多少？
A: 每次对话约 $0.001-0.003，月成本约 $5-10

### Q: 数据存储在哪里？
A: 默认在 `./memory_data` 目录，SQLite 数据库

### Q: 如何备份记忆？
A: 复制 `memory_data` 目录即可

### Q: 支持多用户吗？
A: 支持，通过 user_id 区分

## 📚 下一步

- 阅读 [README.md](README.md) 了解完整功能
- 查看 [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) 了解技术细节
- 运行 `example_usage.py` 查看更多示例

## 🎉 开始使用吧！

现在你的 AI 有了长期记忆，可以像真正的朋友一样陪伴你了！
