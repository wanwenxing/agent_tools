import sys, os
from pathlib import Path
_venv_py = "/Users/admin/Documents/work/RPA/拷贝/agent-tools/.venv312/bin/python"
if sys.executable != _venv_py and os.path.exists(_venv_py):
    os.execv(_venv_py, [_venv_py] + sys.argv)

def main():
    root = Path(__file__).resolve().parents[3]
    p = str(root)
    if p not in sys.path:
        sys.path.insert(0, p)
    from src.agent.middleAndState.index import agent
    from langchain.messages import HumanMessage
    print("=== 阶段1：保修核验 ===")
    res1 = agent.invoke( {"messages": [HumanMessage("我的设备经常崩溃，在保修期内，请问怎么处理呢？")]}, {"configurable": {"thread_id": "middle-flow"}})
    print(res1)
    # print("=== 阶段2：问题分类 ===")
    # res2 = agent.invoke({"input": "设备在保质期内"}, {"configurable": {"thread_id": "middle-flow"}})
    # print(res2)
    # print("=== 阶段3：解决方案 ===")
    # res3 = agent.invoke({"input": "请给出详细的排障步骤"}, {"configurable": {"thread_id": "middle-flow"}})

    # print(res3)

if __name__ == "__main__":
    main()
