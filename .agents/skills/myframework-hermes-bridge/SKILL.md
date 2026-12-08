---
name: myframework-hermes-bridge
description: >-
  Implement, wire, and verify the FastAPI domain_api_facade backend in
  apps/api/ and its integration contract with Hermes Agent v0.23.x
  (profiles/real-estate-agent v2 in C:\GitHub\_space_Hermes\hermes-bundle) over
  app-net. Use when building internal ingestion endpoints, RPM budget controls,
  TERYT pg_trgm search, Inverted Filter Matcher, Redis SSE streams, VAPID Web
  Push, Read-Only Filter Assistant, or Hermes profile workflows.
---

# MyFramework FastAPI ↔ Hermes Agent Bridge

Maintain clean architectural boundaries and deterministic contracts between `real-estate-agent/apps/api` (`MyFramework` FastAPI) and `hermes-bundle` (`Hermes Agent v0.23.x`).

Combine this skill with `.agents/skills/myfastapi/SKILL.md` for `CRUDRouter`, `StrictModel`, `EventBroker`, and `AsyncSQLAlchemyRepository` conventions.

## 1. Strict Responsibility Split

| Concern | Owner | Implementation Standard |
|---|---|---|
| Auth `invite-only`, RBAC (`ROL-01`/`ROL-02`), `workspace_id` RLS, quotas | `apps/api` (`MyFramework`) | `PyJWT` cookie `HttpOnly` + `pwdlib[argon2]`, `route_dependencies`, `TenantScopedRepository` |
| Source of Truth DB + Poland Geo Lookup (`Miasto → Dzielnica → Ulica`) | `apps/api` + PostgreSQL 16 | `AsyncSQLAlchemyRepository` + Alembic + TERYT SIMC/ULIC + `pg_trgm` indexes |
| `0 RPM` local filtering & per-workspace matching | `apps/api` | `Inverted Filter Matcher` in PostgreSQL (`<50 ms`, zero portal HTTP, zero LLM calls) |
| Live scan progress & workspace events (SSE) | `apps/api` + Redis 7 | `RedisStreamsEventBroker` implementing `EventBroker` protocol (`Last-Event-ID` replay) |
| Notifications (Web Push VAPID + SMTP HTML reports) | `apps/api` | `pywebpush` (handle `404`/`410 Gone`, quiet hours, `Instant`/`Digest`) + SMTP double opt-in |
| Portal scraping (`<=15 RPM`) + 1×/offer LLM verification | `Hermes Agent` (`profiles/real-estate-agent v2`) | `no_agent` `orchestration_script` (`re_flows.py`, `ORC-01`) + `RPM Budget Governor` + `real-estate-monitor v5` |
| Natural-language Filter Assistant (Read-Only) | `Hermes Agent` → `apps/api` | Hermes parses text/Prompt Chips → JSON validated by Pydantic `StrictModel` in `apps/api`; never mutates DB or triggers scans (`D8`) |

## 2. Internal Integration Contract (`app-net`)

Communication runs strictly over the shared Podman/Docker network `app-net` (declared in `C:\GitHub\_space_Hermes\hermes-bundle\compose.yaml`). Never expose internal ingestion endpoints publicly via Caddy.

1. **Active Cities Pull (`apps/api` → `Hermes`):**
   - `GET /internal/ingestion/active-scope` returns deduplicated `(city_slug, property_type)` pairs ranked by `Hot`/`Warm`/`Cold` tier.
   - **City-Level Ingestion Rule:** Hermes scrapes strictly per `(city_slug, property_type)`, never per street.
2. **RPM Budget & Coalescing:**
   - Enforce global Token Bucket `<= 15 RPM` (buffer under free `~20 RPM` ceiling), system quiet window `R8`, and Redis 7 coalescing locks so concurrent user scans reuse in-flight city jobs.
   - Enforce per-tenant quotas (`max_active_cities`, daily scan tokens) in `apps/api` middleware before enqueuing.
3. **Idempotent Upsert (`Hermes` → `apps/api`):**
   - `POST /internal/ingestion/listings/batch` performs idempotent upsert (`ORC-04`) keyed by canonical `{key}` with deduplicated `sources[]` array, normalized TERYT location/street, price history delta, and LLM verification payload.
   - After upsert, `apps/api` triggers `Inverted Filter Matcher` → publishes workspace-scoped SSE events via `RedisStreamsEventBroker` → queues `NotifyWorker` (Web Push / SMTP).
4. **Filter Assistant Read-Only Guard (`D8`):**
   - `apps/api` sends user prompt + current filter context to Hermes read-only endpoint, validates returned JSON strictly via `StrictModel` (`extra="forbid"`), computes `0 RPM` hit count in PostgreSQL, and returns proposal for explicit 1-tap `Zastosuj`.

## 3. Hermes Profile Changes (`hermes-bundle`)

When changing the Hermes profile (`config.yaml`, `SOUL.md`, `SKILL.md`, `cron/jobs.json`, `scripts/re_flows.py`):

- Follow `C:\GitHub\_space_Hermes\hermes-bundle\workspace\agent-factory-wizard\SKILL.md`:
  - Treat `project.json` as SSoT; use deterministic scripts (`project.py`, `validate.py`, `render.py`, `verify.py`) instead of hand-editing generated Hermes runtime files.
  - Enforce `hermes_arch/architektura_platformy_agentowej_hermes_v3_0.md` invariants: explicit fallback provider on a different provider (`MOD-01/02`), secrets referenced by env var name only (never inline values), and deterministic `no_agent` cron pipelines (`P26`).

## 4. Verification Checklist

- [ ] `cd apps/api; uv run pytest -v` (including `tests/test_contract.py` Schemathesis with `_max_events="1"` on `/events`).
- [ ] `cd apps/api; uv run ruff check .` passes with zero warnings.
- [ ] `ScenarioMiddleware` mounted strictly when `settings.app_env == "prototype"` and registered before `CORSMiddleware`.
- [ ] Internal endpoints (`/internal/ingestion/*`) reject unauthenticated calls and are unreachable through public proxy routes.
- [ ] Any Hermes profile spec passes `python3 workspace/agent-factory-wizard/scripts/validate.py <agent>` before rendering.
