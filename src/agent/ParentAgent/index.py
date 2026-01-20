from typing import *
from langchain_core.tools import tool
from langchain.agents import create_react_agent, AgentExecutor
from src.agent.common.llm import LLMProvider
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import PromptTemplate

@tool
def weather_at_time(query: str) -> str:
    """Assess likely weather for a city at a given time, e.g. '上海, 2026-03-15'."""
    return f"{query} 的天气较为温和，适合出行。"

@tool
def crowd_level(query: str) -> str:
    """Estimate crowd level for a city at a given time, e.g. '上海, 2026-03-15'."""
    return f"{query} 的拥挤程度为中等，热门景点需排队。"

@tool
def distance_km(route: str) -> str:
    """Estimate travel distance and transport suggestion, route format like '杭州->上海'."""
    return f"{route} 的路程为中等距离，建议高铁或自驾。"

@tool
def get_city_info(name: str) -> str:
    """Get basic information for a city."""
    return f"{name} is a major city with rich history."

@tool
def plan_route(city: str) -> str:
    """Plan a reasonable travel route for a given city."""
    return f"{city} itinerary: Morning at the old town, Noon local cuisine, Afternoon landmark museum, Evening riverside walk."
# 下面是多个agent的实现类
class DualAgentSystem:
    def __init__(self):
        llm = LLMProvider().build()
        self.llm = llm
        self.prompt = PromptTemplate.from_template(
            "你是一名行程规划助理。根据用户给定的时间与出发/目的地，综合分析天气、城市、距离、拥挤程度，输出不超过3个最优方案。每个方案包含交通建议与简要行程。\n\n可用工具：\n{tools}\n可选工具名称：{tool_names}\n\n严格使用以下交互格式进行推理与调用：\nThought: 你的思考\nAction: 工具名称\nAction Input: 传入该工具的参数\nObservation: 工具返回的结果\n...（可重复上述循环，直到得到最终答案）\nFinal Answer: 给出最多3个最优方案的总结\n\n用户输入：\n{input}\n\n{agent_scratchpad}"
        )


    def psychology(self, input_text: str):
        messages = [
            SystemMessage(content="你是一名心理助理。请分析该行为，推断可能的模式与原因，并给出可执行的建议。请按“模式（Patterns）/原因（Causes）/建议（Suggestions）”分段阐述，语气应保持支持且不带评判。"),
            HumanMessage(content=input_text),
        ]
        res = self.llm.invoke(messages)
        return {"input": input_text, "output": getattr(res, "content", str(res))}

    def plan_by_time(self, input_text: str):
        planner_agent = AgentExecutor(
            agent=create_react_agent(self.llm, [weather_at_time, crowd_level, distance_km, get_city_info, plan_route], self.prompt),
            tools=[weather_at_time, crowd_level, distance_km, get_city_info, plan_route],
            verbose=False,
            max_iterations=8,
        )
        return planner_agent.invoke({"input": input_text})
dual_system = DualAgentSystem()

# 下面是主从式架构的示例代码：
# 将子agent封装成工具，作为主管agent的工具集合
@tool
def tool_plan_by_time(text: str) -> str:
    """基于给定时间与出发/目的地生成最多3个最优旅行方案。"""
    res = dual_system.plan_by_time(text)
    return str(res.get("output", res))

@tool
def tool_psychology(text: str) -> str:
    """分析用户描述行为背后的心理模式、原因与建议。"""
    res = dual_system.psychology(text)
    return str(res.get("output", res))

class SupervisorSystem:
    def __init__(self):
        llm = LLMProvider().build()
        self.llm = llm
        prompt_text = """
你是“主管”角色。目标很简单：读懂用户的需求，选用最合适的子工具（必要时组合多个），把得到的信息整合成简洁、结构化、可执行的答案。

可用工具（系统自动注入）：
{tools}
工具名列表：
{tool_names}

请严格按下面的交互格式工作：
Thought: 先想清楚要怎么做、为什么选这个工具
Action: 要调用的工具名称
Action Input: 传给工具的参数
Observation: 工具返回的结果
...（如有需要，重复上面的循环）
Final Answer: 给出最终整合后的结论（分点表达、简洁明了、可执行）

用户输入：
{input}

过程记录（系统会在此填入你的思考与调用轨迹）：
{agent_scratchpad}
"""
        self.prompt = PromptTemplate.from_template(prompt_text)
        self.agent = AgentExecutor(
            agent=create_react_agent(self.llm, [tool_plan_by_time, tool_psychology], self.prompt),
            tools=[tool_plan_by_time, tool_psychology],
            verbose=False,
        )

    def invoke(self, input_text: str):
        return self.agent.invoke({"input": input_text})

supervisor_system = SupervisorSystem()
