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
    from src.agent.routerAgent.index import workflow
    query = "如何在项目中进行接口认证？请同时给出代码实现要点、文档说明与团队讨论结论"
    res = workflow.invoke({"query": query})
    print("final_answer:", res.get("final_answer"))
    print("results:", res.get("results"))

if __name__ == "__main__":
    main()
