from src.agent.common.llm import LLMProvider
from langchain_core.tools import tool
from langchain.agents import create_react_agent, AgentExecutor
from langchain import hub

@tool
def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"

llm = LLMProvider().build()
prompt = hub.pull("hwchase17/react")
agent_graph = create_react_agent(llm, [get_weather], prompt)
agent = AgentExecutor(agent=agent_graph, tools=[get_weather], verbose=False)
