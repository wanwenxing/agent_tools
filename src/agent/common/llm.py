import os
from typing import Optional, Tuple
from langchain_openai import ChatOpenAI

_CACHED_INSTANCE: Optional[ChatOpenAI] = None
_CACHED_CONFIG: Optional[Tuple[Optional[str], Optional[str], str, float]] = None

class LLMProvider:
    def __init__(self, api_key: str = None, base_url: str = None, model: str = "qwen-plus", temperature: float = 0.3):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL")
        self.model = model
        self.temperature = temperature

    def build(self) -> ChatOpenAI:
        global _CACHED_INSTANCE, _CACHED_CONFIG
        if not isinstance(self.api_key, str) or not self.api_key:
            raise ValueError("OPENAI_API_KEY 未设置或类型不正确，请在 .env 中配置为字符串，例如 OPENAI_API_KEY=sk-...")
        cfg = (self.api_key, self.base_url, self.model, float(self.temperature))
        if _CACHED_INSTANCE is not None and _CACHED_CONFIG == cfg:
            return _CACHED_INSTANCE
        _CACHED_INSTANCE = ChatOpenAI(api_key=self.api_key, base_url=self.base_url, model=self.model, temperature=self.temperature)
        _CACHED_CONFIG = cfg
        return _CACHED_INSTANCE
