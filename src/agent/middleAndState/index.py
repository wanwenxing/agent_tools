import sys, os
_venv_py = "/Users/admin/Documents/work/RPA/拷贝/agent-tools/.venv312/bin/python"
if sys.executable != _venv_py and os.path.exists(_venv_py):
    os.execv(_venv_py, [_venv_py] + sys.argv)
from langchain.agents.factory import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from .utils.state import SupportState
from .utils.middleware import apply_step_config
from .utils.tools import record_warranty_status, record_issue_type, provide_solution, escalate_to_human
from src.agent.common.llm import LLMProvider
# Collect all tools from all step configurations
all_tools = [
    record_warranty_status,
    record_issue_type,
    provide_solution,
    escalate_to_human,
]

# Create the agent with step-based configuration
model = LLMProvider().build()
agent = create_agent(
    model,
    tools=all_tools,
    state_schema=SupportState,  
    middleware=[apply_step_config],  
    checkpointer=InMemorySaver(),  
)
