from langchain.agents.factory import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from .utils.middle import SkillMiddleware
from src.agent.common.llm import LLMProvider
# Create the agent with skill support
model = LLMProvider().build()
agent = create_agent(
    model,
    system_prompt=(
        "你是一名 SQL 查询助手，帮助用户针对业务数据库编写查询语句。"
    ),
    middleware=[SkillMiddleware],  
    checkpointer=InMemorySaver(),
)
