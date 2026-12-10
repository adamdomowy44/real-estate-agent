---
name: myframework-hatchet-bridge
description: >-
  Implement, wire, and verify the FastAPI domain_api_facade backend in
  apps/api/, its Python Worker Pool (workflows/) and Instructor + LiteLLM Router
  gateway (llm/), and their integration with the shared Hatchet platform
  ($UNITY_PLATFORM_DIR/hatchet-bundle) over hatchet-net. Use when
  building Hatchet workflows, RPM rate limits, ConcurrencyExpression coalescing,
  TERYT pg_trgm search, Inverted Filter Matcher, Redis SSE streams, durable
  VAPID Web Push delivery, or the Read-Only Filter Assistant.
---

# MyFramework FastAPI + Hatchet Bridge

Maintain clean architectural boundaries and deterministic contracts between `real-estate-agent/apps/api` (`MyFramework` FastAPI + `Python Worker Pool` + `Instructor/LiteLLM`) and the shared orchestration platform `$UNITY_PLATFORM_DIR/hatchet-bundle` (`Hatchet Engine` + `hatchet-postgres` + `hatchet-tailscale`) over `hatchet-net`.

Combine this skill with `.agents/skills/myfastapi/SKILL.md` for `CRUDRouter`, `StrictModel`, `EventBroker`, and `AsyncSQLAlchemyRepository` conventions.

## 1. Strict Responsibility Split

| Concern | Owner | Implementation Standard |
|---|---|---|
| Auth `invite-only`, RBAC (`ROL-01`/`ROL-02`), `workspace_id` RLS, quotas | `apps/api` (`MyFramework`) | `PyJWT` cookie `HttpOnly` + `pwdlib[argon2]`, `route_dependencies`, `TenantScopedRepository` |
| Source of Truth DB + Poland Geo Lookup (`Miasto -> Dzielnica -> Ulica`) | `apps/api` + `rea-postgres` (PostgreSQL 16) | `AsyncSQLAlchemyRepository` + Alembic + TERYT SIMC/ULIC + `pg_trgm` GIN indexes + RLS |
| Multi-tenant queue scheduling, cron triggers, `RateLimit <=15 RPM`, `CANCEL_NEWEST`, `GROUP_ROUND_ROBIN`, durable sleep | `hatchet-bundle` (`Hatchet Engine` + `hatchet-postgres`) | Shared platform (`$UNITY_PLATFORM_DIR/hatchet-bundle`): `hatchet-lite` (`:8888` Tailscale Serve only, `:7077` gRPC on `hatchet-net`) + dedicated `hatchet-postgres` (`SKIP LOCKED`) |
| Portal scraping (`<=15 RPM`), TERYT `street_norm`, `Inverted Filter Matcher` (`<50 ms`), 1x/offer LLM verification, VAPID/SMTP delivery | `apps/api` (`workflows/` + `worker` container) | Same OCI image (`Containerfile.api`), scaled `1..N` (pool `rea-python-pool` via `HATCHET_WORKER_POOL`), shares `AsyncSQLAlchemyRepository` and `RedisStreamsEventBroker` directly (no `/internal/ingestion/*` boundary per `DEC-02`) |
| Structured LLM extraction & failover (`MOD-01 -> MOD-02`) | `apps/api/src/real_estate_agent/llm/` | `Instructor` (`Pydantic v2 StrictModel`, zero OS/browser tools) + `LiteLLM Router` automatic failover on `429`/`5xx`/timeout |
| Natural-language Filter Assistant (Read-Only, `0 RPM`, `UC-03`) | `apps/api` (`llm/filter_assistant.py`) | Synchronous call from `POST /workspaces/{wsId}/assistant/parse-filters` -> `FilterProposalStrictModel` (`extra="forbid"`) + `0 RPM` PostgreSQL hit count; never mutates DB or triggers scans (`BR-05`) |
| Live scan progress & workspace events (SSE) | `apps/api` + `worker` + `rea-redis` (Redis 7) | `RedisStreamsEventBroker` implementing `EventBroker` protocol (`Last-Event-ID` replay) |

## 2. Hatchet Workflow & LLM Gateway Standards

Communication with `Hatchet Engine` runs strictly over the shared Podman/Docker network `hatchet-net` (`HATCHET_CLIENT_HOST_PORT=hatchet:7077`, authenticated via `HATCHET_CLIENT_TOKEN` in `.env` `chmod 600`). Never expose Hatchet UI (`:8888`) or gRPC (`:7077`) publicly via Caddy.

1. **Global RPM Budget & Coalescing (`workflows/hatchet_client.py`, `workflows/ingest_workflow.py`):**
   - Register hard global rate limit `rea:external-global-rpm = 15/min` (`HATCHET_RPM_LIMIT_KEY`, prefix from `HATCHET_APP_PREFIX`) on worker bootstrap (`bootstrap_hatchet_limits()`).
   - Enforce `ConcurrencyExpression(expression="input.city_slug + ':' + input.property_type", max_runs=1, limit_strategy=ConcurrencyLimitStrategy.CANCEL_NEWEST)` on `workflow:city-ingest` so concurrent manual tenant scans coalesce into 1 city scrape (`BR-06`, `N8`).
   - **City-Level Ingestion Rule:** scrape strictly per `(city_slug, property_type)`, never per street.
   - Check system quiet window `R8` in `workflow:global-ingest-scheduler` (`0 RPM` when active).
   - Refund tenant `daily_scan_quota` token and raise `/admin` alert when `0/7` portals are reachable (`BR-06`).
   - Skip LLM verification completely in diagnostic modes `preview` / `pre_sweep` (`BR-07`, `ROL-01`).
2. **Multi-Tenant Durable Delivery (`workflows/delivery_workflow.py`):**
   - Use `ConcurrencyExpression(expression="input.workspace_id", max_runs=2, limit_strategy=ConcurrencyLimitStrategy.GROUP_ROUND_ROBIN)` for fair queuing across 1000+ tenants.
   - Use `@delivery_wf.durable_task` + `await ctx.aio_sleep_for(...)` for quiet hours (`22:00–07:00`) so zero worker slots are held overnight.
   - Handle `404`/`410 Gone` from Web Push gateways by marking `push_subscriptions.revoked_at = now()` (`N9`).
3. **StrictModel Inputs & LLM Gateway (`llm/gateway.py`, `llm/listing_verifier.py`, `llm/filter_assistant.py`):**
   - All workflow inputs (`CityScanInput`, `DeliveryInput`) and LLM outputs (`VerifiedListingResult`, `FilterProposalStrictModel`) inherit from `StrictModel` / `ConfigDict(extra="forbid")`.
   - Configure two distinct external LLM providers in `LiteLLM Router` (`MOD-01` primary -> `MOD-02` fallback); reference API keys by env var name (`os.environ/LLM_MAIN_API_KEY`, `os.environ/LLM_FB1_API_KEY`), never inline values.

## 3. Verification Checklist

- [ ] `cd apps/api; uv run ruff check .` passes (`ruff==0.17.6`, pinned in `pyproject.toml`/`uv.lock`).
- [ ] `cd apps/api; uv run pytest -v` passes (including `tests/test_contract.py` Schemathesis with `_max_events="1"` on `/events`, workflow contract tests, and mocked `LiteLLM` failover tests).
- [ ] `task ci` passes end-to-end (`contract:check`, `test:api`, `test:web`, `docs:check`, `requirements:check`, `sensitive:check`, `status:check --strict`, `security:check`).
- [ ] `ScenarioMiddleware` mounted strictly when `settings.app_env == "prototype"` and registered before `CORSMiddleware`.
- [ ] Hatchet UI (`:8888`) and gRPC (`:7077`) are unreachable through Caddy; `HATCHET_CLIENT_TOKEN` and `LLM_*_API_KEY` are never committed.
- [ ] Importing `workflows/*` and `llm/*` modules in unit tests does not require a live Hatchet or LLM network connection.
