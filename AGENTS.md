# AGENTS.md — Coding Agent Collaboration Guide (`real-estate-agent`)

<!-- Last updated: 2026-12-10. Section 1 is authoritative human policy. -->

**Precedence (highest first):**
1. Explicit instructions from the user in the current session.
2. Nearest nested `AGENTS.md`.
3. Section 1 of this file.
4. Section 2 of this file.

No instruction authorizes exposing secrets, disabling security controls, or bypassing review requirements.

## 1. User-Provided Instructions & SSoT Precedence

[//]: # (USER_SECTION_START)
- **Hierarchia SSoT (od najwyższego priorytetu):**
  1. `openapi.json` — jedyne źródło prawdy dla aktualnie wdrożonych ścieżek, metod, parametrów i schematów API (generowane deterministycznie z `apps/api` przez `tools/export_openapi.py`).
  2. `docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md` — jedyne skonsolidowane źródło prawdy dla wymagań funkcjonalnych MVP (`Owner` + `PlatformAdmin` `/admin`, `UC-01..09`, `FN-01..12`, `BR-01..12`), architektury docelowej v2 (ścieżki `/auth/*`, `/geo/*`, `/workspaces/{wsId}/*`, `/admin/*`, **PostgreSQL 16 `pg_trgm` + RLS + Redis 7 Streams SSE** + **Hatchet `hatchet-bundle` po `hatchet-net`, `<=15 RPM`, `Python Worker Pool`, `Instructor + LiteLLM Router`**), specyfikacji UX `real-estate-ui` (`R0.1–R4.6`, `A1.1–A1.3`, `S1–S5`) oraz planu wycinków `SL-01..SL-07`.
  3. `docs/real-estate-agent/arch/real-estate-agent.case.json` — 7-stronicowy model komponentów (`P0–P6`, standard `A + B + C1` + `Dlaczego / Co`) zarządzany wyłącznie przez serwer MCP `case-llm` i weryfikowany przez `task docs:check`.
  4. `OpenPencil/exports/real-estate-ui.op` — kanoniczna makieta UX (Szablon A + Admin App). Nie edytować ręcznie; odczytywać/walidować przez OpenPencil MCP lub generator `OpenPencil/templates/generate_szablon_a.mjs`.
- **Stos docelowy:** `MyFramework` (FastAPI + Pydantic v2 + `CRUDRouter` + `AsyncSQLAlchemyRepository` + SSE; SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` + `@hey-api/openapi-ts` PWA) + **Hatchet** (`C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` po sieci `hatchet-net`, `Python Worker Pool`, `Instructor` + `LiteLLM Router`).
[//]: # (USER_SECTION_END)

## 2. Project Structure & Workflow

### 2.0 Quick Reference — Commands

| Task | Command |
|---|---|
| Backend tests & contract (FastAPI) | `cd apps/api; uv run pytest -v` (w tym `tests/test_contract.py` Schemathesis) |
| Backend lint | `cd apps/api; uv run ruff check .` |
| Export OpenAPI 3.1 from FastAPI | `task contract:export` (`tools/export_openapi.py`; alias `npm run export:api`) |
| Regenerate TS SDK from OpenAPI | `task contract:sync` (`apps/web/src/client/`) |
| Full local CI gates (Taskfile) | `task ci` (16 bramek `Q2–Q16`, `Q18`: `contract:check`, `test:api`, `test:web`, `test:web:e2e`, `docs:check`, `docs:test`, `docs:links`, `requirements:check`, `sensitive:check`, `status:check`, `status:project:check`, `screens:check`, `tokens:check`, `eval:llm`, `trace:check`, `security:check`) |
| Test traceability (slice tests → pytest markers) | `task trace:check` · `task trace:check:slice SLICE=SL-01a` (`tools/trace_check.py`) |
| CASE_LLM docs gate (`Dlaczego / Co`) | `task docs:check` (`--strict-structure`, 7 stron/152 węzły/`activePageId=page-0`) |
| Slice progress SSoT (`delivery/slices.yaml`) | `task status` (render `docs/STATUS.md`) · `task status:check --strict` · `task gate:approve SLICE=… GATE=h1\|h2\|h3 STATUS=… BY=… REVISION=… COMMENT=…` |
| Requirements & sensitive fields | `task requirements:check` · `task sensitive:check` |
| Preflight DEV workbench | `task doctor` (Podman, `hatchet-net`, porty, `.env`/token, `platform.lock`) |
| Shared Unity DEV platform | `task platform:status` / `task platform:up` |
| Start local DEV stack (`hatchet-net`) | `task dev:up` (`podman compose -f infra/compose.dev.yml up -d --build`) |
| Run Hatchet worker locally (DEV) | `task worker:dev` (`uv run --directory apps/api python -m real_estate_agent.workflows.worker_main`) |
| Frontend check / build (SvelteKit) | `task test:web` (`npm run check` + `npm run build`) |
| Generate Szablon A `.op` mockup | `cd OpenPencil/templates; node generate_szablon_a.mjs` (`"brokenNav": 0`) |
| OpenPencil UI / MCP | `http://localhost:3100/` · serwer MCP `openpencil-live` (`open_document /workspace/exports/real-estate-ui.op`) |
| CASE_LLM model diagnostics | MCP `case-llm`: `get_context`, `run_diagnostics`, `analyze_blast_radius` na `docs/real-estate-agent/arch/real-estate-agent.case.json` |

### 2.1 Directory Layout

| Path | Purpose |
|---|---|
| `apps/api/` | Backend FastAPI (`MyFramework`: `CRUDRouter`, `AsyncSQLAlchemyRepository`, SSE, `domain_api_facade`, `workflows/` Hatchet, `llm/` `Instructor + LiteLLM Router`) |
| `apps/web/` | Mobile-First PWA SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` (4 zakładki Szablon A + `/admin`) |
| `infra/` | Stack DEV Podman/Docker (`compose.dev.yml`, `Containerfile.api` [API + worker], `Containerfile.web`, `Caddyfile`, `postgres:16-alpine`, `redis:7-alpine`, `hatchet-net`) |
| `.agents/skills/` | Lokalne skille: `mdae-vertical-slice-devops`, `myfastapi`, `tabler`, `real-estate-ssot-guard`, `openpencil-svelte-tabler`, `myframework-hatchet-bridge`, `case-llm-mdae-sync` |
| `openapi.json` | Kanoniczny kontrakt OpenAPI 3.1.0 generowany deterministycznie z `apps/api` przez `tools/export_openapi.py` (nie edytować ręcznie) |
| `Taskfile.yml` | Wspólne komendy automatyzacji kontraktu, testów CI, `docs:check` i DEV (`task ci`, `task dev:up`, `task platform:up`) |
| `../unity-platform/docs/unity/` | Dokumentacja ogólna ekosystemu Unity/MDAE (`README.md`, `unity_adr_register.md`, `unity_process_standard.md`, `unity_platform_reference.md`, `unity_new_app_guide.md`, `requrements_template_for_unity_app.md`, `usprawnienia_Unity.md`, `ops_log_20261211.md`) |
| `docs/real-estate-agent/` | Dokumentacja specyficzna dla `real-estate-agent`: `requrements_real-estate-agent_for_unity_app.md` (skonsolidowane wymagania, architektura v2, `real-estate-ui`, `SL-01..SL-07`), `real-estate-agent_user_guide.md` (podręcznik E2E MDAE), `arch/real-estate-agent.case.json` (7-stronicowy model `P0–P6`, format `Dlaczego / Co`) |
| `OpenPencil/` | `exports/real-estate-ui.op` (kanoniczna makieta, montowana w kontenerze OpenPencil) + `templates/` (Szablon A) |

### 2.2 Boundaries & Definition of Done

- ✅ **Always:** utrzymuj `workspace_id` scoping (gotowość na Fazę 2); pokrywaj 7 stanów UX (`Loading`, `Populated`, `Empty`, `422/409/403`, `Destructive`, `Degraded/Partial`, `Offline/Reconnecting`); trzymaj cele dotykowe `>=48×48 px` i bypass `/api/*` + SSE w `service-worker.ts`; po zmianie API uruchamiaj `pytest` + `Schemathesis` + `sync:api`; postęp i bramki prowadź w `delivery/slices.yaml` (`task status`, `task gate:approve`), a `*.case.json` traktuj jako projekcję.
- ⚠️ **Ask first:** łamiące zmiany w `openapi.json`, schematach migracji Alembic, lub w `docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md`.
- 🚫 **Never:** nie commituj `.env` ani sekretów; nie włączaj `ScenarioMiddleware` poza `APP_ENV=prototype`; nie edytuj ręcznie `.op` ani wygenerowanego `src/client/`.
