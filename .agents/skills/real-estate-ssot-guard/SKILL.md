---
name: real-estate-ssot-guard
description: >-
  Validate and reconcile Single Source of Truth (SSoT) consistency across
  openapi.json, requrements_real-estate-agent_for_unity_app.md,
  docs/real-estate-agent/arch/real-estate-agent.case.json, apps/web/screen-map.json,
  and AGENTS.md. Use before or after modifying API endpoints, Pydantic schemas,
  UX screens, database models, or architecture documents in real-estate-agent.
---

# Real Estate SSoT Guard

Enforce strict artifact precedence and eliminate specification drift across backend, frontend, architecture model, and UX mockups.

## 1. Authoritative Precedence Order

Resolve every conflict using this strict hierarchy unless the user explicitly overrides it:

1. `openapi.json` - canonical contract for currently implemented API paths, methods, query params, headers, status codes, and schemas (deterministically exported from `apps/api` via `tools/export_openapi.py`).
2. `requrements_real-estate-agent_for_unity_app.md` - single consolidated specification authored from `requrements_template_for_unity_app.md`: MVP requirements (`ROL-01..05`, `SYS-01..04`, `UC-01..09`, `FN-01..12`, `BR-01..12`), target v2 architecture & API paths (§5: `/auth/*`, `/geo/*`, `/workspaces/{wsId}/*`, `/push/*`, `/admin/*`, **PostgreSQL 16 `pg_trgm` + RLS + Redis 7 Streams SSE + Hatchet `hatchet-bundle` over `hatchet-net` + `Python Worker Pool` + `Instructor + LiteLLM Router`**), `real-estate-ui` UX specification (`R0.1-R4.6`, `A1.1-A1.3`, `S1-S5`), and vertical slices `SL-01..SL-07`.
3. `delivery/slices.yaml` - single source of truth for slice progress, gates (`h1`/`h2`/`h3` with `case_revision`), budget and tests; `docs/STATUS.md` and `*.case.json` progress attributes are projections.
4. `docs/real-estate-agent/arch/real-estate-agent.case.json` - canonical 7-page component/dependency graph (`P0-P6`, managed exclusively via `case-llm` MCP and gated by `task docs:check`).
5. `apps/web/screen-map.json` + `apps/web/src/lib/theme/design-tokens.json` - code-first UX screen map (`SCR` → route → `operationId`, 7 UX states) and Szablon A design tokens (`task screens:check`, `task tokens:check`, `ADR-Unity-009` `v0.4.0`).

## 2. Known Drift Rules (Always Apply)

- **Implemented vs Target v2 endpoints:**
  - `openapi.json` reflects currently deployed routes in `apps/api`; target v2 multi-tenant routes follow `requrements_real-estate-agent_for_unity_app.md` §5 (`/auth/*`, `/geo/suggest`, `/workspaces/{wsId}/searches`, `/workspaces/{wsId}/listings`, `/workspaces/{wsId}/assistant/parse-filters`, `/workspaces/{wsId}/history/reset`, `/admin/*`).
  - `worker` shares `AsyncSQLAlchemyRepository` and `RedisStreamsEventBroker` directly with `api` (no internal HTTP ingestion routes).
- **Database isolation:**
  - Production persistence is **PostgreSQL 16** (`AsyncSQLAlchemyRepository` + Alembic + `pg_trgm` + RLS `workspace_id`), physically separated from `hatchet-postgres` (`UTC`, `SKIP LOCKED`).
  - `TinyDBRepository` is permitted solely when `APP_ENV=prototype DB_BACKEND=tinydb`.
- **MVP vs Phase 2 boundary:**
  - **MVP (build now):** `Owner` (`ROL-02`, 4 tabs: `Oferty`, `Shortlista`, `Wyszukiwania`, `Więcej`) + `PlatformAdmin` (`ROL-01`, `/admin`), invite-only auth, TERYT ULIC autocomplete, `0 RPM` triage, 2-column comparator, Read-Only Filter Assistant (`StrictModel`), Web Push VAPID + SMTP.
  - **Phase 2 (data/API ready only — no UI yet):** `Member`, `Doradca`, `Viewer`, Workspace Switcher, MapLibre full-screen map, voting/`@mention`, Telegram channel. Keep `workspace_id` scoping on all tenant tables and routes from day 1.

## 3. Audit & Reconciliation Procedure

1. **API ↔ Schema check:** Compare target routes/schemas in `apps/api/src/real_estate_agent/` against `openapi.json` and `requrements_real-estate-agent_for_unity_app.md` §4–§5. Flag any missing `operationId`, status code (`401`/`403`/`404`/`409`/`410`/`422`), or `workspace_id` scoping.
2. **Architecture ↔ Graph check:** Run `case-llm` MCP `get_context` + `run_diagnostics` and `task docs:check` (`python tools/check_case_docs.py docs/real-estate-agent/arch/real-estate-agent.case.json --repo-root . --strict-structure`) whenever modifying modules, schemas, or integrations. Record human gates with `task gate:approve … GATE=h1|h2|h3` (SSoT: `delivery/slices.yaml`) instead of editing status tables by hand.
3. **UX ↔ Spec check:** Verify screen IDs (`R0.1–R4.6`, `A1.1–A1.3`, `S1–S5`) in `requrements_real-estate-agent_for_unity_app.md` §8 match implemented SvelteKit routes, `openapi.json` operations, and `apps/web/screen-map.json` (`task screens:check` + `task tokens:check`).
4. **Surface unresolved drift:** Never silently alter `openapi.json` or `requrements_real-estate-agent_for_unity_app.md` to mask a mismatch. List exact conflicting paths/fields and ask the user before changing a contract.

## 4. Verification Checklist

- [ ] Backend lint, unit & Schemathesis contract tests pass: `cd apps/api; uv run ruff check .; uv run pytest -v`.
- [ ] Frontend SDK synced and type-checked: `task contract:sync` (or `npm run sync:api`) and `cd apps/web; npm run check`.
- [ ] `task docs:check` passes (`0` cycles, `0` broken `doc_ref`, `100% Why/What`, `activePageId=page-0`).
- [ ] `task requirements:check`, `task sensitive:check` and `task status:check --strict` pass (`delivery/slices.yaml` aligned with `docs/STATUS.md`).
- [ ] No Phase 2 UI leaked into MVP routes; `workspace_id` enforced on all tenant endpoints.
