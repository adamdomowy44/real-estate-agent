"""Entrypoint for the Hatchet Python Worker Pool container (`HATCHET_WORKER_POOL`)."""

import asyncio
from typing import Any

from real_estate_agent.workflows.delivery_workflow import register_delivery_workflow
from real_estate_agent.workflows.hatchet_client import (
    WORKER_POOL_NAME,
    bootstrap_hatchet_limits,
    create_hatchet_client,
)
from real_estate_agent.workflows.health_workflow import register_health_workflow
from real_estate_agent.workflows.ingest_workflow import register_ingest_workflows


def build_worker(hatchet: Any | None = None) -> tuple[Any, Any]:
    """Instantiate Hatchet client, register all domain workflows, and build worker pool."""
    client = hatchet or create_hatchet_client()
    city_ingest_wf, global_scheduler_wf = register_ingest_workflows(client)
    portal_health_wf = register_health_workflow(client)
    delivery_wf = register_delivery_workflow(client)

    worker = client.worker(
        WORKER_POOL_NAME,
        workflows=[
            city_ingest_wf,
            global_scheduler_wf,
            portal_health_wf,
            delivery_wf,
        ],
    )
    return client, worker


def main() -> None:
    """Bootstrap global RPM rate limits and start blocking Hatchet worker loop."""
    client, worker = build_worker()
    asyncio.run(bootstrap_hatchet_limits(client))
    worker.start()


if __name__ == "__main__":
    main()
