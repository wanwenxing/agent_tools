from langchain.agents.middleware import wrap_model_call, ModelRequest, ModelResponse
from .config import STEP_CONFIG
from typing import Callable

# 用工具定义中间件
@wrap_model_call
def apply_step_config(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    """Configure agent behavior based on the current step."""
    # Get current step (defaults to warranty_collector for first interaction)
    current_step = request.state.get("current_step", "warranty_collector")  

    # Look up step configuration
    stage_config = STEP_CONFIG[current_step]  

    # Validate required state exists
    for key in stage_config["requires"]:
        if request.state.get(key) is None:
            raise ValueError(f"{key} must be set before reaching {current_step}")

    # Extract last user input (optional)
    user_input = ""
    try:
        msgs = getattr(request, "messages", []) or []
        for m in reversed(msgs):
            if getattr(m, "type", "") == "human":
                user_input = getattr(m, "content", "") or ""
                break
    except Exception:
        pass
    # Format prompt with state values and user input
    format_ctx = dict(request.state)
    format_ctx["user_input"] = user_input
    system_prompt = stage_config["prompt"].format(**format_ctx)

    # Inject system prompt and step-specific tools
    # request.override() 方法是关键——它允许我们基于状态动态改变智能体的行为，而无需创建单独的智能体实例。
    request = request.override(  
        system_prompt=system_prompt,  
        tools=stage_config["tools"],  
    )

    return handler(request)
