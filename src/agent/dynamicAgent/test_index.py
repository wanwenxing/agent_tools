import uuid
import sys, os
from pathlib import Path
_venv_py = "/Users/admin/Documents/work/RPA/拷贝/agent-tools/.venv312/bin/python"
if sys.executable != _venv_py and os.path.exists(_venv_py):
    os.execv(_venv_py, [_venv_py] + sys.argv)
root = Path(__file__).resolve().parents[3]
p = str(root)
if p not in sys.path:
    sys.path.insert(0, p)
from src.agent.dynamicAgent.index import agent

# Configuration for this conversation thread
thread_id = str(uuid.uuid4())
config = {"configurable": {"thread_id": thread_id}}
# Ask for a SQL query
result = agent.invoke(  
    {
        "messages": [
            {
                "role": "user",
                "content": (
                    "请编写一条 SQL 查询，查找所有客户，"
                    "他们在上个月的订单金额超过 $1000"
                ),
            }
        ]
    },
    config
)

# Print the conversation
for message in result["messages"]:
    if hasattr(message, 'pretty_print'):
        message.pretty_print()
    else:
        print(f"{message.type}: {message.content}")
