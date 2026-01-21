import sys
from pathlib import Path

def main():
    root = Path(__file__).resolve().parents[3]
    p = str(root)
    if p not in sys.path:
        sys.path.insert(0, p)
    from src.agent.common.bootstrap import load_env_from_dotenv
    load_env_from_dotenv()
    from src.agent.ParentAgent.index import supervisor_system
    query = "我最近总是拖延，请分析原因，并且根据 2026-03-15 从杭州到上海给我3个最优旅行方案，另外我想知道一下2026年的经济形势，请给出一个简单的分析和就业准备建议"
    res = supervisor_system.invoke(query)
    print(res)

if __name__ == "__main__":
    main()
