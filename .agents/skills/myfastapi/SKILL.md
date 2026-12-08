---
name: myfastapi-openapi-backend
description: >-
  Build, extend, and graduate FastAPI + Pydantic v2 backends on MyFastApi
  (CRUDRouter, CRUDRepository, TinyDBRepository, AsyncSQLAlchemyRepository,
  EventBroker SSE, and ScenarioMiddleware) with strict OpenAPI 3.1 contract
  conformance verified by pytest and Schemathesis. Use when adding API
  resources, Pydantic schemas, custom routes, SSE streams, or migrating from
  TinyDB prototyping to PostgreSQL production.
---

# MyFastApi Backend Conventions (`Real Estate Agent`)

Follow these exact `MyFastApi` architecture rules under `apps/api/src/real_estate_agent/` to preserve zero-rewrite graduation from `TinyDBRepository` to `AsyncSQLAlchemyRepository` and 100% compatibility with `@hey-api/openapi-ts` and `.agents/skills/tabler/`.

---

## 1. Schema Contract (`apps/api/src/real_estate_agent/schemas/<resource>.py`)

Pydantic v2 models are the Single Source of Truth for OpenAPI 3.1 (JSON Schema 2020-12), dynamic `CRUDRouter` query filters, and generated frontend SDK types.

1. **Inherit from `schemas/base.py`:**
   - Input models (`<Resource>Create`, `<Resource>Patch`, optional `<Resource>Update`) MUST inherit from `StrictModel` (`ConfigDict(extra="forbid", str_strip_whitespace=True)`).
   - Output model (`<Resource>Response`) MUST inherit from both `<Resource>Create` and `AuditFields` (`id: UUID`, `created_at: datetime`, `updated_at: datetime`) — `CRUDRouter` populates and relies on these three fields.
2. **Patch model rules:** Every field in `<Resource>Patch` MUST be optional with `default=None` (`field: T | None = None`) while keeping the same validation constraints (`min_length`, `pattern`, `gt`, `max_digits`, `decimal_places`).
3. **OpenAPI 3.1 fidelity:**
   - Use `enum.StrEnum` for discrete states, `decimal.Decimal` (with `max_digits` and `decimal_places`) for currency/exact numbers, and `Field(..., description=..., examples=[...])` for every field.
   - `CRUDRouter` auto-generates query parameters from scalar fields on `response_schema`: exact match `<field>`, `<field>_ne`, range `<field>_gt`/`_gte`/`_lt`/`_lte` (for `int`, `float`, `Decimal`, `datetime`, `date` — never `bool`), substring `<field>_like` (for `str`), plus `_sort`, `_order` (`asc`|`desc`), `_start`, `_limit`.

---

## 2. Adding a Resource via `CRUDRouter`

Never hand-write standard CRUD or resource SSE endpoints. Mount `CRUDRouter` (`real_estate_agent.core.crud_router`, requires `fastapi>=0.115.0` for `Annotated[QueryModel, Query()]`):

```python
app.include_router(
    CRUDRouter(
        get_repository=resource_repo_dep,
        get_event_broker=make_inmemory_broker_dependency(),
        create_schema=OrderCreate,
        patch_schema=OrderPatch,
        response_schema=OrderResponse,
        unique_fields=["code"],
        prefix="/orders",
        tags=["Orders"],
    )
)
```

- **Generated contract:** `GET /` (`200` + `X-Total-Count` header), `POST /` (`201`), `GET /{item_id}` (`200`), `PUT /{item_id}` (`200`), `PATCH /{item_id}` (`200`), `DELETE /{item_id}` (`204`), and `GET /events` (`text/event-stream` with `<Resource>Event` schema, `Last-Event-ID` replay, `_max_events` test limit, and periodic `heartbeat`).
- **Error payloads:** Keep `ErrorResponse(detail: str)` for `404`/`409` (raised from `UniqueConstraintError`) and standard FastAPI `HTTPValidationError` for `422`.
- **Custom routes:** When adding non-CRUD actions, always declare explicit `tags`, `summary`, `response_model`, and typed `responses={...}` using `ErrorResponse` so `@hey-api/openapi-ts` and `Schemathesis` stay deterministic.

---

## 3. Application Wiring & Middleware Invariants (`apps/api/src/real_estate_agent/main.py`)

1. **Stable `operationId`:** Always pass `generate_unique_id_function=custom_generate_unique_id` (`f"{tag}_{route.name}"`) to `FastAPI(...)` so generated TypeScript SDK method names remain concise and stable.
2. **LIFO Middleware Order (Critical):** Register `ScenarioMiddleware` **BEFORE** `CORSMiddleware`. Starlette wraps middleware in reverse order; registering `ScenarioMiddleware` first ensures simulated `401`/`403`/`404`/`409`/`422`/`500` and `empty` responses still include CORS headers.
3. **Prototype-Only Guard:** Mount `ScenarioMiddleware` **ONLY** when `settings.app_env == "prototype"`. Never enable `X-Proto-*` / `_proto_*` overrides in `staging` or `production`.
4. **CORS Headers:** Always include `*PROTO_ALLOW_HEADERS` in `allow_headers` (in prototype mode) and `list(PROTO_EXPOSE_HEADERS)` (`X-Total-Count`, `X-Proto-Active-Scenario`) in `expose_headers` so browser pagination and UX tooling can read `X-Total-Count`.
5. **Lifespan Resources:** Initialize `app.state.event_broker`, `app.state.db` + `app.state.db_lock` (for TinyDB), or SQLAlchemy `async_sessionmaker` (for PostgreSQL) strictly inside `@asynccontextmanager async def lifespan(app: FastAPI)` — never at module import time.

---

## 4. Storage Abstraction & PostgreSQL Graduation

Keep all routers decoupled from persistence behind `CRUDRepository` (`real_estate_agent.core.repository`):

- **Prototype (`DB_BACKEND=tinydb`):**
  - Use `make_tinydb_repository_dependency("<table_name>")` (`real_estate_agent.repositories.tinydb_repo`).
  - Seed sample records idempotently in `lifespan` only when `len(db.table("...")) == 0`.
- **Production (`DB_BACKEND=postgres`):**
  - Install `uv pip install -e ".[postgres]"` (do not ship `tinydb` in production images).
  - Define SQLAlchemy 2.0 ORM models matching `AuditFields` + response schema columns, with DB-level unique constraints matching `unique_fields`.
  - Swap only the `get_repository` dependency to yield `AsyncSQLAlchemyRepository(session, Model)` (`real_estate_agent.repositories.sqlalchemy_repo`), which translates `IntegrityError` to `UniqueConstraintError` (`409`).
  - Manage schema migrations with `alembic`. Zero changes to routes, Pydantic schemas, or frontend code.

---

## 5. Realtime SSE & `EventBroker`

- Use `EventBroker` (`real_estate_agent.core.events`) and `SSEResponse` (`media_type="text/event-stream"`).
- Default single-process mode uses `InMemoryEventBroker` (bounded `deque` replay for `Last-Event-ID`).
- For multi-worker production deployments, implement the `EventBroker` protocol backed by Redis Pub/Sub or PostgreSQL `LISTEN/NOTIFY` and swap only `get_event_broker` — keep the `<Resource>Event` JSON envelope (`id`, `event`, `resource`, `timestamp`, `data`, `deleted_id`) unchanged.

---

## 6. Verification Checklist (After Every Backend Change)

1. Run unit and CRUD tests: `cd apps/api && uv run pytest -v`.
2. Verify OpenAPI 3.1 contract conformance with Schemathesis: `cd apps/api && uv run pytest tests/test_contract.py` (keep the `before_call` hook setting `_max_events="1"` on `/events` endpoints so SSE streams terminate during fuzzing).
3. Lint check: `cd apps/api && uv run ruff check .`.
4. Regenerate the typed frontend client (`cd apps/web && npm run sync:api`) whenever `schemas/` or route signatures change.
