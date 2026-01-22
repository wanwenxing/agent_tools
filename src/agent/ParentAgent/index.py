from typing import *
from langchain_core.tools import tool
from langchain.agents.factory import create_agent as create_react_agent
from src.agent.common.llm import LLMProvider
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import PromptTemplate

@tool
def weather_at_time(query: str) -> str:
    """旅行规划辅助：根据城市与日期给出大致天气判断与出行提示。例如 '上海, 2026-03-15'。"""
    return f"{query} 的天气较为温和，适合出行。"

@tool
def crowd_level(query: str) -> str:
    """旅行规划辅助：估计某城市在给定日期的拥挤程度与排队风险。例如 '上海, 2026-03-15'。"""
    return f"{query} 的拥挤程度为中等，热门景点需排队。"

@tool
def distance_km(route: str) -> str:
    """旅行规划辅助：估算两地间路程与交通建议，格式如 '杭州->上海'。"""
    return f"{route} 的路程为中等距离，建议高铁或自驾。"

@tool
def get_city_info(name: str) -> str:
    """旅行规划辅助：提供城市的简要信息与特点。"""
    return f"{name} is a major city with rich history."

@tool
def plan_route(city: str) -> str:
    """旅行规划辅助：为指定城市给出一日行程示例（早/午/下午/晚）。"""
    return f"{city} itinerary: Morning at the old town, Noon local cuisine, Afternoon landmark museum, Evening riverside walk."

@tool
def econ_outlook(query: str) -> str:
    """宏观视角：给出简要经济形势分析，包含增长、结构、就业、风险四维度的要点。"""
    return (
        "经济形势简析：增长温和（约4.5%-5.5%）；产业向新能源/AI/高端制造转型；就业结构性分化，高技能岗位需求上升；"
        "主要风险为外需波动与地产调整。建议关注新质生产力相关机会。"
    )

@tool
def job_preparation(query: str) -> str:
    """职业准备：给出就业准备建议，包含技能、作品集、行业选择、软实力与灵活就业建议。"""
    return (
        "就业准备建议：打造T型能力（一专多能）；积累可验证作品集；聚焦AI/新能源/医疗/绿色经济等高成长行业；"
        "提升沟通与抗压；布局远程与副业，建立个人品牌。"
    )
# 下面是多个agent的实现类
class DualAgentSystem:
    def __init__(self):
        llm = LLMProvider().build()
        self.llm = llm
        self.prompt = PromptTemplate.from_template(
            "你是一名行程规划助理。根据用户给定的时间与出发/目的地，综合分析天气、城市、距离、拥挤程度，给出最多3个最优方案；每个方案包含交通建议与简要行程。"
        )


    def psychology(self, input_text: str):
        messages = [
            SystemMessage(content="你是一名心理助理。请分析该行为，推断可能的模式与原因，并给出可执行的建议。请按“模式（Patterns）/原因（Causes）/建议（Suggestions）”分段阐述，语气应保持支持且不带评判。"),
            HumanMessage(content=input_text),
        ]
        res = self.llm.invoke(messages)
        return {"input": input_text, "output": getattr(res, "content", str(res))}

    def plan_by_time(self, input_text: str):
        planner_agent = create_react_agent(
            self.llm,
            tools=[weather_at_time, crowd_level, distance_km, get_city_info, plan_route],
            system_prompt=self.prompt.template,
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
        prompt_text = (
            "你是主管代理。请直接解析用户输入，识别其中的子任务，并自主决定是否调用可用工具来获得更准确或更结构化的答案。"
            "当工具能够提升正确性或可行性时，必须调用一个或多个工具；不要进行寒暄或再次询问需求。"
            "若输入已经包含足够参数（如日期、出发地、目的地、分析主题），直接行动：依次调用相关工具并整合输出，生成清晰、可执行的最终回答。\n\n"
            "内部推理格式（可在思考中使用）：\nThought: 你的思考\nAction: 工具名称\nAction Input: 参数\nObservation: 工具返回\nFinal Answer: 结构化总结"
        )
        self.system_message = SystemMessage(content=prompt_text)
        self.agent = create_react_agent(
            self.llm,
            tools=[tool_plan_by_time, tool_psychology, econ_outlook, job_preparation],
            system_prompt=self.system_message,
        )

    def invoke(self, input_text: str):
        user_message = HumanMessage(content=f"用户输入：{input_text}")
        combined = SystemMessage(content=f"{self.system_message.content}\n\n{user_message.content}")
        agent = create_react_agent(
            self.llm,
            tools=[tool_plan_by_time, tool_psychology, econ_outlook, job_preparation],
            system_prompt=combined,
        )
        return agent.invoke({"input": input_text})

supervisor_system = SupervisorSystem()
