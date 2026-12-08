---
name: real-estate-ssot-guard
description: >-
  Validate and reconcile Single Source of Truth (SSoT) consistency across
  openapi.json, docs/arch/architektura_real-estate-agent.md,
  docs/frd_real-estate-agent_v2.md, docs/arch/real-estate-agent.case.json,
  OpenPencil/exports/real-estate-ui.op, and AGENTS.md. Use before or after
  modifying API endpoints, Pydantic schemas, UX screens, database models, or
  architecture documents in real-estate-agent.
---

# Real Estate SSoT Guard

Enforce strict artifact precedence and eliminate specification drift across backend, frontend, architecture model, and UX mockups.

## 1. Authoritative Precedence Order

Resolve every conflict using this strict hierarchy unless the user explicitly overrides it:

1. `openapi.json` — canonical API contract (paths, methods, query params, headers, status codes, schemas).
2. `docs/arch/architektura_real-estate-agent.md` — canonical runtime architecture (**PostgreSQL 16 + `pg_trgm` + RLS `workspace_id` + Redis 7 + Hermes Agent v0.23.x**).
3. `docs/frd_real-estate-agent_v2.md` — canonical MVP (Phase 1) functional requirements and decisions `D1–D10`.
4. `docs/arch/real-estate-agent.case.json` — canonical component/dependency graph (managed via `case-llm` MCP).
5. `OpenPencil/exports/real-estate-ui.op` — canonical Szablon A + Admin App UX mockup (inspected via `openpencil-live` MCP).

Ignore `docs/archive/` (`szablony_mobile.md`, `analiza_funkcjonalna.md`, `real-estate-agent-user_scope.md`) when making implementation decisions.

## 2. Known Drift Rules (Always Apply)

- **Endpoint paths (`openapi.json` for implemented routes; `architektura_real-estate-agent.md` §6 for target v2 routes):**
  - `openapi.json` is deterministically exported from `apps/api` (`tools/export_openapi.py`); legacy single-tenant v1 paths (`/maintenance/history/reset`, `/maintenance/backups`, `/searches/{searchId}/toggle`) belong solely to the archived `docs/archive/openapi_v1_legacy.json`.
  - Target v2 routes follow `docs/arch/architektura_real-estate-agent.md` §6 (`/auth/*`, `/geo/suggest`, `/workspaces/{wsId}/searches`, `/workspaces/{wsId}/listings`, `/workspaces/{wsId}/assistant/parse-filters`, `/workspaces/{wsId}/history/reset`, `/internal/ingestion/active-scope`, `/internal/ingestion/listings/batch`, `/internal/ingestion/portal-health`, `/admin/*`), superseding legacy single-tenant paths in `docs/frd_real-estate-agent_v2.md`.
- **Database engine (`architektura_real-estate-agent.md` wins over legacy `docs/archive/openapi_v1_legacy.json`):**
  - Production persistence is **PostgreSQL 16** (`AsyncSQLAlchemyRepository` + Alembic + `pg_trgm`), never SQLite `real-estate-ui.db`.
  - Local UX prototyping uses `MyFramework` `TinyDBRepository` only when `DB_BACKEND=tinydb`.
- **MVP vs Phase 2 boundary:**
  - **MVP (build now):** `Owner` (`ROL-02`, 4 tabs: `Oferty`, `Shortlista`, `Wyszukiwania`, `Więcej`) + `PlatformAdmin` (`ROL-01`, `/admin`), invite-only auth, TERYT ULIC autocomplete, `0 RPM` triage, 2-column comparator, Read-Only Filter Assistant (`StrictModel`), Web Push VAPID + SMTP.
  - **Phase 2 (data/API ready only — no UI yet):** `Member`, `Doradca`, `Viewer`, Workspace Switcher, MapLibre full-screen map, voting/`@mention`, Telegram channel. Keep `workspace_id` scoping on all tenant tables and routes from day 1.

## 3. Audit & Reconciliation Procedure

1. **API ↔ Schema check:** Compare target routes/schemas in `apps/api/src/real_estate_agent/` against `openapi.json`. Flag any missing `operationId`, status code (`401`/`403`/`404`/`409`/`410`/`422`), or `workspace_id` scoping.
2. **API ↔ FRD check:** Verify every new or changed endpoint maps to an active MVP requirement (`FN-01..FN-09`, `UC-01..UC-08`) in `docs/frd_real-estate-agent_v2.md`.
3. **Architecture ↔ Graph check:** Run `case-llm` MCP `get_context` + `run_diagnostics` on `docs/arch/real-estate-agent.case.json` whenever adding/removing modules or external integrations.
4. **UX ↔ Tasks check:** Verify screen IDs (`R0.1–R4.6`, `A1.1–A1.3`, `S1–S5`) in `docs/real-estate-ui_tasks.md` match both `openapi.json` operations and `openpencil-live` nodes.
5. **Surface unresolved drift:** Never silently alter `openapi.json` or `docs/frd_real-estate-agent_v2.md` to mask a mismatch. List exact conflicting paths/fields and ask the user before changing a contract.

## 4. Verification Checklist

- [ ] Backend unit & Schemathesis contract tests pass: `cd apps/api; uv run pytest -v`.
- [ ] Frontend SDK synced and type-checked: `npm run sync:api` and `cd apps/web; npm run check`.
- [ ] `case-llm` MCP `run_diagnostics` reports zero cycles and zero orphan nodes.
- [ ] No Phase 2 UI leaked into MVP routes; `workspace_id` enforced on all tenant endpoints.
