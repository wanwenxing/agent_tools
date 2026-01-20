import sys
from pathlib import Path

def main():
    root = Path(__file__).resolve().parents[3]
    p = str(root)
    if p not in sys.path:
        sys.path.insert(0, p)
    from src.agent.common.bootstrap import load_env_from_dotenv
    load_env_from_dotenv()
    from src.agent.ParentAgent.index import dual_system
    query = "2026-03-15 出发地杭州，目的地上海，给我3个最优方案"
    res = dual_system.plan_by_time(query)
    print(res)

if __name__ == "__main__":
    main()
