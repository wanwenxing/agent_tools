from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from src.agent.common.llm import LLMProvider
from .agents import github_agent, notion_agent, slack_agent
from .state import RouterState, Classification, AgentInput
router_llm = LLMProvider().build()


# Define structured output schema for the classifier
class ClassificationResult(BaseModel):  
    """Result of classifying a user query into agent-specific sub-questions."""
    classifications: list[Classification] = Field(
        description="List of agents to invoke with their targeted sub-questions"
    )


def classify_query(state: RouterState) -> dict:
    """Classify query and determine which agents to invoke."""
    structured_llm = router_llm.with_structured_output(ClassificationResult)  

    result = structured_llm.invoke([
        {
            "role": "system",
            "content": """请分析该问题并确定需要咨询的知识库。
对每个相关来源，生成一个针对该来源优化的子问题。

可用来源：
- github：代码、API 参考、实现细节、问题与拉取请求
- notion：内部文档、流程、政策、团队知识库
- slack：团队讨论、非正式知识共享、近期对话

仅返回与该问题相关的来源。每个来源都需要有
一个针对其领域优化的子问题。

示例（“如何为 API 请求进行认证？”）：
- github：“现有的认证代码是什么？搜索认证中间件、JWT 处理”
- notion：“有哪些认证文档？查找 API 认证指南”
（此示例中省略 slack，因为该技术问题不相关）"""
        },
        {"role": "user", "content": state["query"]}
    ])

    planned = [c["source"] for c in result.classifications]
    return {"classifications": result.classifications, "planned_sources": planned}


def route_to_agents(state: RouterState) -> list[Send]:
    """Fan out to agents based on classifications."""
    return [
        Send(c["source"], {"query": c["query"]})  
        for c in state["classifications"]
    ]


def query_github(state: AgentInput) -> dict:
    """Query the GitHub agent."""
    result = github_agent.invoke({
        "messages": [{"role": "user", "content": state["query"]}]  
    })
    return {"results": [{"source": "github", "result": result["messages"][-1].content}]}


def query_notion(state: AgentInput) -> dict:
    """Query the Notion agent."""
    result = notion_agent.invoke({
        "messages": [{"role": "user", "content": state["query"]}]  
    })
    return {"results": [{"source": "notion", "result": result["messages"][-1].content}]}


def query_slack(state: AgentInput) -> dict:
    """Query the Slack agent."""
    result = slack_agent.invoke({
        "messages": [{"role": "user", "content": state["query"]}]  
    })
    return {"results": [{"source": "slack", "result": result["messages"][-1].content}]}


def synthesize_results(state: RouterState) -> dict:
    """Combine results from all agents into a coherent answer."""
    planned = set(state.get("planned_sources", []))
    done = set(r["source"] for r in state.get("results", []))
    if planned and not planned.issubset(done):
        return {"results": state.get("results", [])}
    if not state.get("results"):
        return {"final_answer": "未从任何知识源获取到结果。"}

    # Format results for synthesis
    formatted = [
        f"**From {r['source'].title()}:**\n{r['result']}"
        for r in state.get("results", [])
    ]

    synthesis_response = router_llm.invoke([
        {
            "role": "system",
            "content": f"""请综合以下搜索结果来回答原始问题：“{state['query']}”

- 结合多来源信息，避免重复
- 突出最相关且可执行的要点
- 标注来源间可能存在的差异
- 保持回答简洁且结构清晰"""
        },
        {"role": "user", "content": "\n\n".join(formatted)}
    ])

    return {"final_answer": synthesis_response.content}
