from contextlib import asynccontextmanager
from datetime import UTC, datetime
from threading import Lock
from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.routing import APIRoute

from real_estate_agent.config import settings
from real_estate_agent.core.crud_router import CRUDRouter
from real_estate_agent.core.events import (
    InMemoryEventBroker,
    make_inmemory_broker_dependency,
)
from real_estate_agent.core.proto_middleware import (
    PROTO_ALLOW_HEADERS,
    PROTO_EXPOSE_HEADERS,
    ScenarioMiddleware,
)
from real_estate_agent.core.trace import (
    TRACE_HEADER,
    TraceIdMiddleware,
    configure_logging,
)
from real_estate_agent.schemas.items import ItemCreate, ItemPatch, ItemResponse


def _seed_tinydb_if_empty(db) -> None:
    """Seed realistic starter records for immediate UX validation."""
    items = db.table("items")
    if len(items) > 0:
        return

    now = datetime.now(UTC).isoformat()
    seed_rows = [
        {
            "id": str(uuid4()),
            "slug": "public-portal-core",
            "title": "Public Portal Core",
            "summary": "SSR-ready SvelteKit shell styled with Tabler 1.7.5.",
            "price": "149.00",
            "status": "published",
            "featured": True,
            "created_at": now,
            "updated_at": now,
        },
        {
            "id": str(uuid4()),
            "slug": "openapi-contract-kit",
            "title": "OpenAPI 3.1 Contract Kit",
            "summary": "Typed SDK generation with @hey-api/openapi-ts and TanStack Query.",
            "price": "89.50",
            "status": "published",
            "featured": False,
            "created_at": now,
            "updated_at": now,
        },
        {
            "id": str(uuid4()),
            "slug": "draft-analytics-module",
            "title": "Analytics Module (Draft)",
            "summary": "Upcoming telemetry dashboard component.",
            "price": "249.00",
            "status": "draft",
            "featured": False,
            "created_at": now,
            "updated_at": now,
        },
    ]
    items.insert_multiple(seed_rows)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.event_broker = InMemoryEventBroker()
    if settings.db_backend == "tinydb":
        from tinydb import TinyDB

        db = TinyDB(settings.db_path, encoding="utf-8", indent=2, ensure_ascii=False)
        app.state.db = db
        app.state.db_lock = Lock()
        _seed_tinydb_if_empty(db)
        try:
            yield
        finally:
            db.close()
    else:
        from real_estate_agent.db.session import dispose_engine

        try:
            yield
        finally:
            await dispose_engine()


def custom_generate_unique_id(route: APIRoute) -> str:
    """Produce concise OpenAPI operationId values for @hey-api/openapi-ts."""
    tag = route.tags[0].lower() if route.tags else "default"
    return f"{tag}_{route.name}"


def create_app() -> FastAPI:
    app = FastAPI(
        title=f"{settings.app_name} API",
        description="Mobile-First PWA for Polish real-estate monitoring on MyFramework and Hatchet",
        version="0.1.0",
        lifespan=lifespan,
        generate_unique_id_function=custom_generate_unique_id,
    )

    configure_logging()

    # Outermost middleware: every response (including simulated 5xx) carries X-Trace-Id.
    app.add_middleware(TraceIdMiddleware)

    # Register ScenarioMiddleware BEFORE CORSMiddleware (LIFO) so simulated errors carry CORS headers
    if settings.app_env == "prototype":
        app.add_middleware(
            ScenarioMiddleware,
            enabled=True,
            # Contract-derived mocks (L-01): deterministic, DB-free payloads for prototype screens.
            mock_routes={("GET", "/items"): (ItemResponse, True)},
        )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["*"],
        allow_headers=["*", *PROTO_ALLOW_HEADERS],
        expose_headers=[*PROTO_EXPOSE_HEADERS, TRACE_HEADER],
    )

    @app.get("/health", tags=["System"], summary="Health probe")
    async def health() -> dict[str, str]:
        return {
            "status": "ok",
            "env": settings.app_env,
            "backend": settings.db_backend,
        }

    if settings.db_backend == "tinydb":
        from real_estate_agent.repositories.tinydb_repo import (
            make_tinydb_repository_dependency,
        )

        items_repo_dep = make_tinydb_repository_dependency("items")
    else:
        from real_estate_agent.db.models import Item
        from real_estate_agent.db.session import make_sqlalchemy_repository_dependency

        items_repo_dep = make_sqlalchemy_repository_dependency(Item)

    app.include_router(
        CRUDRouter(
            get_repository=items_repo_dep,
            get_event_broker=make_inmemory_broker_dependency(),
            create_schema=ItemCreate,
            patch_schema=ItemPatch,
            response_schema=ItemResponse,
            unique_fields=["slug"],
            prefix="/items",
            tags=["Items"],
        )
    )

    return app


app = create_app()
