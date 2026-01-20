import os
import sys
from importlib import import_module
from pathlib import Path

def load_env_from_dotenv():
    root = Path(__file__).resolve().parents[3]
    dotenv = root / ".env"
    if dotenv.exists():
        for line in dotenv.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            v = v.strip().strip('"').strip("'")
            if k and v and k not in os.environ:
                os.environ[k] = v

def main():
    load_env_from_dotenv()
    root = Path(__file__).resolve().parents[3]
    p = str(root)
    if p not in sys.path:
        sys.path.insert(0, p)
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    if not api_key or not base_url:
        print("Missing OPENAI_API_KEY or OPENAI_BASE_URL")
        return
    try:
        mod = import_module("src.agent.basicAgent.index")
        agent = getattr(mod, "agent")
    except Exception as e:
        print("Failed to import agent from index.py:", e)
        return
    question = "what is the weather in sf" if len(sys.argv) < 2 else " ".join(sys.argv[1:])
    try:
        res = agent.invoke({"input": question})
        print(res)
    except Exception as e:
        print("Agent invocation error:", e)

if __name__ == "__main__":
    main()
