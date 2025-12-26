"""
使用示例 - 展示如何使用数字人记忆系统
"""

import asyncio
import json
from src.memory_mcp_server import MemoryMCPServer


async def example_conversation():
    """模拟一段对话流程"""

    # 初始化服务器
    server = MemoryMCPServer(data_dir="./example_data")

    user_id = "user_demo_001"

    print("=" * 60)
    print("🧠 数字人记忆系统 - 使用示例")
    print("=" * 60)
    print()

    # ========== 第1轮对话 ==========
    print("📝 第1轮对话 - 自我介绍")
    print("-" * 60)

    result1 = await server.process_conversation(
        user_id=user_id,
        user_input="你好！我叫李明，今年28岁，是个程序员。我对花生严重过敏，这点一定要记住！",
        ai_response="你好李明！很高兴认识你。我会记住你是28岁的程序员，还有你对花生过敏这个重要信息。",
        context={
            "emotion": "友好",
            "topics": ["自我介绍", "健康"]
        }
    )

    print(f"✅ 提取了 {result1['extracted_count']} 条记忆")
    print(f"✅ 存储了 {result1['stored_count']} 条记忆")
    print()

    for memory in result1['memories']:
        print(f"  记忆: {memory['content']}")
        print(f"  权重: {memory['weight']:.2f}")
        print(f"  维度: {json.dumps(memory['dimension_scores'], ensure_ascii=False)}")
        print()

    # ========== 第2轮对话 ==========
    await asyncio.sleep(1)

    print("📝 第2轮对话 - 分享日常")
    print("-" * 60)

    result2 = await server.process_conversation(
        user_id=user_id,
        user_input="我最近在学Python，想转行做AI工程师。我妈妈身体不太好，有高血压，我很担心她。",
        ai_response="加油！学Python转AI工程师是个不错的选择。妈妈的健康很重要，你要经常关心她。",
        context={
            "emotion": "担心",
            "topics": ["学习", "家人", "健康"]
        }
    )

    print(f"✅ 提取了 {result2['extracted_count']} 条记忆")
    print(f"✅ 存储了 {result2['stored_count']} 条记忆")
    print()

    # ========== 第3轮对话 - 智能加载 ==========
    await asyncio.sleep(1)

    print("📝 第3轮对话 - 测试记忆加载")
    print("-" * 60)
    print("用户输入: '今天想吃点零食，有什么推荐吗？'")
    print()

    # 加载相关记忆
    load_result = await server.load_memories(
        user_id=user_id,
        current_input="今天想吃点零食，有什么推荐吗？",
        token_budget=15000
    )

    print(f"✅ 加载了 {load_result['loaded_count']} 条记忆")
    print(f"✅ 使用了 {load_result['total_tokens']} tokens")
    print()

    print("加载的记忆（按相关性排序）：")
    for mem in load_result['memories'][:5]:  # 只显示前5条
        print(f"  [{mem['loading_score']:.2f}] {mem['content']} (权重: {mem['weight']:.2f})")

    print()
    print("💡 AI 应该会提醒: '小明，记得你对花生过敏，选零食要注意哦！'")
    print()

    # ========== 搜索记忆 ==========
    print("🔍 搜索记忆 - 查找关于'妈妈'的记忆")
    print("-" * 60)

    search_result = await server.search_memories(
        user_id=user_id,
        query="妈妈",
        limit=5
    )

    print(f"✅ 找到 {search_result['count']} 条相关记忆")
    print()

    for mem in search_result['memories']:
        print(f"  {mem['content']} (权重: {mem['weight']:.2f})")
    print()

    # ========== 记忆统计 ==========
    print("📊 记忆统计")
    print("-" * 60)

    stats_result = await server.get_memory_stats(user_id=user_id)
    stats = stats_result['stats']

    print(f"  总记忆数: {stats['total_memories']}")
    print(f"  权重分布:")
    print(f"    - 核心记忆 (≥0.90): {stats['weight_distribution']['core']}")
    print(f"    - 高权重 (0.70-0.90): {stats['weight_distribution']['high']}")
    print(f"    - 中权重 (0.50-0.70): {stats['weight_distribution']['medium']}")
    print(f"    - 低权重 (<0.50): {stats['weight_distribution']['low']}")
    print(f"  最近7天活跃: {stats['active_last_7_days']}")
    print(f"  已压缩: {stats['compressed_count']} ({stats['compression_rate']})")
    print()

    print("=" * 60)
    print("✨ 示例完成！")
    print("=" * 60)


async def example_conflict():
    """演示冲突检测"""

    server = MemoryMCPServer(data_dir="./example_data")
    user_id = "user_conflict_demo"

    print("\n" + "=" * 60)
    print("🔄 冲突检测示例")
    print("=" * 60)
    print()

    # 第一次说
    print("第1次: '我生日是10月11号'")
    await server.process_conversation(
        user_id=user_id,
        user_input="对了，我生日是10月11号",
        ai_response="好的，10月11号是你的生日，我记住了！",
        context={}
    )

    await asyncio.sleep(1)

    # 第二次说矛盾的信息
    print("第2次: '不对，我生日是12月11号'")
    result = await server.process_conversation(
        user_id=user_id,
        user_input="等等，我记错了，我生日其实是12月11号",
        ai_response="好的，更正一下，你的生日是12月11号。",
        context={}
    )

    if result['conflicts_detected'] > 0:
        print(f"\n✅ 检测到 {result['conflicts_detected']} 个冲突")
        for conflict in result['conflicts']:
            print(f"  类型: {conflict.get('conflict_type', '未知')}")
            print(f"  说明: {conflict.get('reasoning', '无')}")
    else:
        print("\n⚠️  未检测到冲突（可能是 API key 未配置）")

    print()


async def example_compression():
    """演示记忆压缩"""

    server = MemoryMCPServer(data_dir="./example_data")
    user_id = "user_compression_demo"

    print("\n" + "=" * 60)
    print("🗜️  记忆压缩示例")
    print("=" * 60)
    print()

    # 添加一些相似的记忆
    print("添加4条关于咖啡的记忆...")

    conversations = [
        "我很喜欢喝咖啡",
        "每天早上都要喝一杯咖啡",
        "我最喜欢拿铁",
        "我对咖啡的品质很讲究"
    ]

    for conv in conversations:
        await server.process_conversation(
            user_id=user_id,
            user_input=conv,
            ai_response="知道了",
            context={}
        )

    # 执行压缩
    print("\n执行压缩...")
    compress_result = await server.compress_memories(user_id=user_id)

    print(f"\n✅ 压缩完成")
    print(f"  压缩数量: {compress_result['compressed_count']}")
    print(f"  节省空间: {compress_result['space_saved']} 字符")

    for detail in compress_result['details']:
        if detail['count'] > 0:
            print(f"  {detail['name']}: {detail['message']}")

    print()


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║         🧠 数字人记忆系统 - 使用示例                           ║
║                                                              ║
║         基于完全动态加载的记忆管理                             ║
║         让 AI 像人一样拥有长期记忆                             ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # 运行示例
    asyncio.run(example_conversation())

    # 运行冲突检测示例
    asyncio.run(example_conflict())

    # 运行压缩示例
    asyncio.run(example_compression())

    print("""
💡 提示:
  - 这是一个完整的 MCP Server 实现
  - 可以直接集成到 Claude Desktop 使用
  - 需要配置 ANTHROPIC_API_KEY 才能使用 LLM 功能
  - 查看 README.md 了解更多使用方法
    """)
