"""Hatchet SDK client factory and global RPM rate-limit bootstrap."""

from typing import Any

from real_estate_agent.config import settings

GLOBAL_RPM_KEY = settings.hatchet_rpm_limit_key
WORKER_POOL_NAME = settings.hatchet_worker_pool


def create_hatchet_client() -> Any:
    """Create a Hatchet client lazily so module imports stay side-effect free."""
    from hatchet_sdk import Hatchet

    return Hatchet()


async def bootstrap_hatchet_limits(hatchet: Any) -> None:
    """Register hard global rate limit (<=15 RPM buffer under ~20 RPM ceiling)."""
    from hatchet_sdk import RateLimitDuration

    await hatchet.rate_limits.aio_put(
        key=GLOBAL_RPM_KEY,
        limit=settings.external_global_rpm_limit,
        duration=RateLimitDuration.MINUTE,
    )
