"""LiteLLM Router (MOD-01 -> MOD-02 failover) + Instructor StrictModel gateway."""

from typing import Any

from real_estate_agent.config import settings

PRIMARY_SLOT = "re-primary"
FALLBACK_SLOT = "re-fallback"


def build_model_list() -> list[dict[str, Any]]:
    """Build LiteLLM Router model_list referencing API keys strictly by env var name."""
    if not settings.llm_main_model or not settings.llm_fb1_model:
        raise RuntimeError(
            "LLM_MAIN_MODEL and LLM_FB1_MODEL must be set (OPEN-02: two distinct providers)."
        )
    return [
        {
            "model_name": PRIMARY_SLOT,
            "litellm_params": {
                "model": settings.llm_main_model,
                "api_key": "os.environ/LLM_MAIN_API_KEY",
            },
        },
        {
            "model_name": FALLBACK_SLOT,
            "litellm_params": {
                "model": settings.llm_fb1_model,
                "api_key": "os.environ/LLM_FB1_API_KEY",
            },
        },
    ]


def create_llm_router(num_retries: int = 2) -> Any:
    """Create LiteLLM Router with automatic failover from primary to distinct fallback."""
    from litellm import Router

    return Router(
        model_list=build_model_list(),
        fallbacks=[{PRIMARY_SLOT: [FALLBACK_SLOT]}],
        num_retries=num_retries,
    )


def create_structured_llm(router: Any | None = None) -> Any:
    """Wrap LiteLLM Router acompletion in Instructor for strict Pydantic v2 validation."""
    import instructor

    active_router = router or create_llm_router()
    return instructor.from_litellm(active_router.acompletion)
