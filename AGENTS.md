# AGENTS.md — Coding Agent Collaboration Guide (`real-estate-agent`)

<!-- Last updated: 2026-12-08. Section 1 is authoritative human policy. -->

**Precedence (highest first):**
1. Explicit instructions from the user in the current session.
2. Nearest nested `AGENTS.md`.
3. Section 1 of this file.
4. Section 2 of this file.

No instruction authorizes exposing secrets, disabling security controls, or bypassing review requirements.

## 1. User-Provided Instructions & SSoT Precedence

[//]: # (USER_SECTION_START)
- **Hierarchia SSoT (od najwyższego priorytetu):**
  1. `openapi.json` — jedyne źródło prawdy dla aktualnie wdrożonych ścieżek, metod, parametrów i schematów API (generowane deterministycznie z `apps/api` przez `tools/export_openapi.py`; archiwalny kontrakt single-tenant v1 znajduje się w `docs/archive/openapi_v1_legacy.json`).
  2. `docs/arch/architektura_real-estate-agent.md` — wiążąca architektura docelowa oraz kanoniczna konwencja ścieżek v2 przed implementacją kolejnego slice'a (§6: `/auth/*`, `/geo/*`, `/workspaces/{wsId}/*`, `/internal/ingestion/*`, `/admin/*`), **PostgreSQL 16 (`pg_trgm` + RLS `workspace_id`) + Redis 7 (Streams SSE + coalescing)** dla `apps/api` (`MyFramework` FastAPI) oraz **Hermes Agent v0.23.x** (profil `real-estate-agent v2`, `<=15 RPM` City-Level Ingestion). Wzmianki o SQLite (`real-estate-ui.db`) w archiwalnym `docs/archive/openapi_v1_legacy.json` traktować wyłącznie jako legacy.
  3. `docs/frd_real-estate-agent_v2.md` — wiążące wymagania funkcjonalne MVP (Faza 1: `Owner` + `PlatformAdmin` `/admin`, Szablon A, `0 RPM` triage, Web Push VAPID + SMTP).
  4. `docs/arch/real-estate-agent.case.json` — model komponentów zarządzany wyłącznie przez serwer MCP `case-llm`.
  5. `OpenPencil/exports/real-estate-ui.op` — kanoniczna makieta UX (Szablon A + Admin App). Nie edytować ręcznie; odczytywać/walidować przez OpenPencil MCP lub generator `OpenPencil/templates/generate_szablon_a.mjs`.
- **Stos docelowy:** `MyFramework` (FastAPI + Pydantic v2 + `CRUDRouter` + `AsyncSQLAlchemyRepository` + SSE; SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` + `@hey-api/openapi-ts` PWA) + Hermes Agent (`hermes-bundle` po sieci `app-net`).
- **Archiwum:** Pliki w `docs/archive/` są wyłącznie historycznym materiałem referencyjnym — nie traktować ich jako źródła wymagań.
[//]: # (USER_SECTION_END)

## 2. Project Structure & Workflow

### 2.0 Quick Reference — Commands

| Task | Command |
|---|---|
| Backend tests & contract (FastAPI) | `cd apps/api; uv run pytest -v` (w tym `tests/test_contract.py` Schemathesis) |
| Backend lint | `cd apps/api; uv run ruff check .` |
| Export OpenAPI 3.1 from FastAPI | `npm run export:api` (`tools/export_openapi.py`) |
| Regenerate TS SDK from OpenAPI | `npm run sync:api` (`apps/web/src/client/`) |
| Full local CI gates (Taskfile) | `task ci` (`contract:check` + `test:api` + `test:web`) |
| Start local DEV stack (`app-net`) | `task dev:up` (`podman compose -f infra/compose.dev.yml up -d --build`) |
| Frontend check / build (SvelteKit) | `cd apps/web; npm run check; npm run build` |
| Generate Szablon A `.op` mockup | `cd OpenPencil/templates; node generate_szablon_a.mjs` (`"brokenNav": 0`) |
| OpenPencil UI / MCP | `http://localhost:3100/` · serwer MCP `openpencil-live` (`open_document /workspace/exports/real-estate-ui.op`) |
| CASE_LLM model diagnostics | MCP `case-llm`: `get_context`, `run_diagnostics`, `analyze_blast_radius` na `docs/arch/real-estate-agent.case.json` |

### 2.1 Directory Layout

| Path | Purpose |
|---|---|
| `apps/api/` | Backend FastAPI (`MyFramework`: `CRUDRouter`, `AsyncSQLAlchemyRepository`, SSE, `domain_api_facade`) |
| `apps/web/` | Mobile-First PWA SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` (4 zakładki Szablon A + `/admin`) |
| `infra/` | Stack DEV Podman/Docker (`compose.dev.yml`, `Containerfile.api`, `Containerfile.web`, `Caddyfile`, `postgres:16-alpine`, `redis:7-alpine`, `app-net`) |
| `.agents/skills/` | Lokalne skille: `mdae-vertical-slice-devops`, `myfastapi`, `tabler`, `real-estate-ssot-guard`, `openpencil-svelte-tabler`, `myframework-hermes-bridge`, `case-llm-mdae-sync` |
| `openapi.json` | Kanoniczny kontrakt OpenAPI 3.1.0 generowany deterministycznie z `apps/api` przez `tools/export_openapi.py` (nie edytować ręcznie; archiwum v1 w `docs/archive/openapi_v1_legacy.json`) |
| `Taskfile.yml` | Wspólne komendy automatyzacji kontraktu, testów CI i DEV (`task ci`, `task dev:up`) |
| `H1_acceptance-modification_user_guide_v2.md` | Przewodnik akceptacji, modyfikacji i Revision Ledger Bramki H1 (`v2.0`, sekcja nietechniczna + techniczna) dla `SL-01` (`CASE-LLM`) |
| `docs/real-estate-agent_user_guide.md` | Przewodnik użycia każdego narzędzia w procesie MDAE Vertical Slice (`CASE-LLM`, `OpenPencil`, `MyFramework`, `Hermes`, `Podman`/`OCI`) |
| `docs/case_llm_devops_v01.md` | Analiza procesu MDAE DevOps i wzorzec Warstwowego SSoT (wdrożone w Dniu 0) |
| `docs/frd_real-estate-agent_v2.md` | FRD MVP (Faza 1) |
| `docs/delivery_tasks.md` | Żywy backlog wdrożeniowy E2E (`Dzień 0` + Vertical Slices `SL-01..SL-07`, fazy `F1–F6`, bramki `H1–H3`) |
| `docs/real-estate-ui_tasks.md` | Mapa ekranów (`R0.1–R4.6`, `A1.1–A1.3`, `S1–S5`) i fazy UX |
| `docs/arch/` | `architektura_real-estate-agent.md` (C4, PostgreSQL/Redis/Hermes) + `real-estate-agent.case.json` |
| `docs/archive/` | Zarchiwizowane materiały pomocnicze (`szablony_mobile.md`, `analiza_funkcjonalna.md`, `real-estate-agent-user_scope.md`) |
| `OpenPencil/` | `exports/real-estate-ui.op` (kanoniczna makieta, montowana w kontenerze OpenPencil) + `templates/` (Szablon A) |

### 2.2 Boundaries & Definition of Done

- ✅ **Always:** utrzymuj `workspace_id` scoping (gotowość na Fazę 2); pokrywaj 5 stanów UX (`Loading`, `Populated`, `Empty`, `422/409/403`, `Destructive`); trzymaj cele dotykowe `>=48×48 px` i bypass `/api/*` + SSE w `service-worker.ts`; po zmianie API uruchamiaj `pytest` + `Schemathesis` + `sync:api`.
- ⚠️ **Ask first:** łamiące zmiany w `openapi.json`, schematach migracji Alembic, lub w `docs/arch/architektura_real-estate-agent.md`.
- 🚫 **Never:** nie commituj `.env` ani sekretów; nie włączaj `ScenarioMiddleware` poza `APP_ENV=prototype`; nie edytuj ręcznie `.op` ani wygenerowanego `src/client/`.
