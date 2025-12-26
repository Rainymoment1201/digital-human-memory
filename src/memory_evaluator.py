"""
记忆评估模块 - 纯 LLM 实现
包括：记忆提取、7维重要性评估、embedding 生成
"""

import json
import os
from typing import List, Dict, Any
import anthropic


class MemoryEvaluator:
    """记忆评估器 - 使用 LLM 进行语义理解"""

    def __init__(self):
        # 初始化 Anthropic 客户端
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("需要设置 ANTHROPIC_API_KEY 环境变量")

        self.client = anthropic.Anthropic(api_key=api_key)

        # 使用 Haiku 来节省成本（评估任务不需要最强模型）
        self.model = "claude-3-5-haiku-20241022"

    async def extract_memories(
        self,
        user_input: str,
        ai_response: str,
        context: Dict[str, Any]
    ) -> List[str]:
        """
        从对话中提取值得记住的信息
        使用纯 LLM 语义理解
        """

        prompt = f"""你是一个专业的记忆提取助手。从用户的对话中提取值得长期记住的信息。

对话内容：
用户：{user_input}
AI：{ai_response}

当前情境：
- 情绪：{context.get('emotion', '未知')}
- 话题：{', '.join(context.get('topics', []))}

请提取以下类型的信息（如果有的话）：
1. 身份信息：姓名、年龄、职业、身份等
2. 关系信息：家人、朋友、同事等重要关系
3. 个人特质：性格、爱好、习惯、价值观
4. 重要事件：人生大事、重要决定、成就
5. 核心目标：追求、梦想、计划
6. 禁忌事项：过敏、禁忌、不喜欢的事物
7. 情感记忆：强烈的情感体验
8. 持续状态：正在做的事、当前状况

注意：
- 不要提取没有价值的琐事（如"今天天气不错"）
- 不要提取一次性信息（如"今天有点累"）
- 只提取对未来对话有价值的信息
- 每条记忆应该是独立的、完整的语句

以 JSON 数组格式返回，每个元素是一条记忆：
["记忆1", "记忆2", "记忆3"]

如果没有值得记录的信息，返回空数组：[]"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # 解析返回的 JSON
            content = message.content[0].text.strip()

            # 提取 JSON（可能被包在代码块里）
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            memories = json.loads(content)

            return memories if isinstance(memories, list) else []

        except Exception as e:
            print(f"记忆提取失败: {e}")
            return []

    async def evaluate_importance(
        self,
        content: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        评估记忆的重要性（7维评估）
        返回权重和各维度分数
        """

        prompt = f"""你是一个记忆重要性评估专家。请从7个维度评估以下记忆的重要性。

记忆内容：
{content}

请从以下7个维度打分（每个维度 0-10分）：

1. 自我相关性（Self-Relevance）：这个信息多大程度定义了用户是谁？
   - 10分：核心身份（如"我是程序员"、"我叫李明"）
   - 5分：一般特征（如"我喜欢咖啡"）
   - 0分：与用户无关

2. 不可变性（Immutability）：这个信息改变的可能性有多大？
   - 10分：几乎不会改变（如"生日"、"出生地"）
   - 5分：可能改变（如"职业"、"住址"）
   - 0分：经常改变（如"心情"）

3. 影响范围（Impact Scope）：这个信息影响多少未来场景？
   - 10分：影响所有场景（如"花生过敏"）
   - 5分：影响部分场景（如"喜欢某个品牌"）
   - 0分：影响极少（如"今天穿蓝色衣服"）

4. 情感权重（Emotional Weight）：用户说这话时的情感强度？
   - 10分：极强情感（如"爸爸去世了"）
   - 5分：中等情感（如"我喜欢她"）
   - 0分：无情感（如"我住北京"）

5. 用户强调（User Emphasis）：用户有多强调这件事？
   - 10分：明确强调（如"一定要记住"、"非常重要"）
   - 5分：正常提及
   - 0分：随口一说

6. 未来效用（Future Utility）：这个信息未来会用到吗？
   - 10分：经常会用（如"我想被叫小明"）
   - 5分：偶尔会用（如"我在学Python"）
   - 0分：基本不用（如"今天吃了面"）

7. 独特性（Uniqueness）：这个信息有多特殊？
   - 10分：非常特殊（如"我有社交恐惧症"）
   - 5分：较普通（如"我喜欢运动"）
   - 0分：太普通（如"我是人类"）

同时，请提取：
- entities：提到的实体（人名、地点等）
- emotion：情感标签
- tags：主题标签

以 JSON 格式返回：
{{
  "dimension_scores": {{
    "self_relevance": 8,
    "immutability": 9,
    "impact_scope": 7,
    "emotional_weight": 6,
    "user_emphasis": 5,
    "future_utility": 9,
    "uniqueness": 7
  }},
  "weight": 0.85,
  "entities": ["实体1", "实体2"],
  "emotion": "情感标签",
  "tags": ["标签1", "标签2"],
  "reasoning": "简短说明为什么这么评分"
}}

其中 weight 是综合权重（0-1），计算方式：
weight = (所有维度分数的平均值) / 10"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=800,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # 解析返回的 JSON
            content = message.content[0].text.strip()

            # 提取 JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            result = json.loads(content)

            # 确保返回值完整
            if "dimension_scores" not in result:
                result["dimension_scores"] = {}
            if "weight" not in result:
                # 根据维度分数计算权重
                scores = result.get("dimension_scores", {})
                if scores:
                    avg_score = sum(scores.values()) / len(scores)
                    result["weight"] = avg_score / 10
                else:
                    result["weight"] = 0.5

            return result

        except Exception as e:
            print(f"重要性评估失败: {e}")
            # 返回默认值
            return {
                "dimension_scores": {},
                "weight": 0.5,
                "entities": [],
                "emotion": "",
                "tags": [],
                "reasoning": "评估失败，使用默认值"
            }

    async def get_embedding(self, text: str) -> List[float]:
        """
        生成文本的 embedding 向量
        用于语义搜索
        """

        # TODO: 使用 Anthropic 或 OpenAI 的 embedding API
        # 目前返回空列表

        # 可以使用 OpenAI 的 text-embedding-3-small
        # 或者使用开源模型如 sentence-transformers

        return []

    async def detect_context(self, user_input: str) -> Dict[str, Any]:
        """
        检测对话上下文
        包括情绪、话题、意图等
        """

        prompt = f"""分析以下用户输入的上下文信息：

用户输入：{user_input}

请提取：
1. emotion: 情绪（开心/悲伤/愤怒/担心/平静等）
2. topics: 话题列表
3. intent: 意图（倾诉/询问/闲聊/抱怨等）
4. is_important: 是否重要对话

以 JSON 格式返回：
{{
  "emotion": "情绪",
  "topics": ["话题1", "话题2"],
  "intent": "意图",
  "is_important": true/false
}}"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            content = message.content[0].text.strip()

            # 提取 JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            return json.loads(content)

        except Exception as e:
            print(f"上下文检测失败: {e}")
            return {
                "emotion": "平静",
                "topics": [],
                "intent": "闲聊",
                "is_important": False
            }
