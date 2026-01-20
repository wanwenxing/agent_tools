import os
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

def ensure_global_tracing(default_project: str = "agent-tools"):
    load_env_from_dotenv()
    if not (os.getenv("LANGCHAIN_TRACING_V2") or os.getenv("LANGCHAIN_TRACING")):
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
    if not os.getenv("LANGCHAIN_PROJECT"):
        os.environ["LANGCHAIN_PROJECT"] = default_project
    if not os.getenv("LANGCHAIN_ENDPOINT"):
        os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
