# AGENTS.md — Coding Agent Collaboration Guide (`real-estate-agent`)

<!-- Last updated: 2026-12-14. Section 1 is authoritative human policy. -->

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
  3. `docs/real-estate-agent/arch/real-estate-agent.case.json` — 7-stronicowy model komponentów (`P0–P6`, standard `A + B + C1` + `Dlaczego / Co`) zarządzany wyłącznie przez serwer MCP `case-llm` (read-only dla CI, `ADR-Unity-011`) i weryfikowany przez `task docs:check`.
  4. `apps/web/screen-map.json` + `apps/web/src/lib/theme/design-tokens.json` — code-first mapa ekranów (7 stanów UX, trasy `+page.svelte`, `operationId`, walidowana przez `task screens:check`) oraz tokeny motywu Szablonu A (`task tokens:check` / `task tokens:sync`, `ADR-Unity-009` `v0.4.0`).
- **Stos docelowy:** `MyFramework` (FastAPI + Pydantic v2 + `CRUDRouter` + `AsyncSQLAlchemyRepository` + SSE; SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` + `@hey-api/openapi-ts` PWA) + **Hatchet** (`C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` po sieci `hatchet-net`, `Python Worker Pool`, `Instructor` + `LiteLLM Router`).
[//]: # (USER_SECTION_END)

## 2. Project Structure & Workflow (`Unity v0.6`)

### 2.0 Quick Reference — Commands

| Task | Command |
|---|---|
| Fast inner loop (`L-05`) | `task quick` (`contract:check`, `test:api:quick`, `test:web`, `sensitive:check`) |
| Full local CI gates (`Taskfile`) | `task ci` (15 bramek: `contract:check`, `test:api`, `test:web`, `test:web:e2e`, `docs:check`, `docs:test`, `docs:links`, `requirements:check`, `sensitive:check`, `status:check`, `screens:check`, `tokens:check`, `eval:llm`, `trace:check`, `security:check`) |
| Pre-release gate (`L-07`) | `task release:check` (`ci` + `nightly` + read-only `--diff-openapi openapi.json`) |
| Freeze wave contract | `task contract:freeze` |
| Start / close a slice | `task slice:start SL=SL-01a` / `task slice:done SL=SL-01a SHA=<sha>` |
| Human gates `HD` / `HR` / `HP` | `task gate:approve GATE=hd WAVE=W1 STATUS=approved BY=…` · `task gate:approve GATE=hr SLICE=SL-01a STATUS=approved BY=… ADVANCE=1` · `task gate:approve GATE=hp STATUS=approved BY=…` |
| Slice progress SSoT (`delivery/slices.yaml` `v2`) | `task status` (render `docs/STATUS.md`) · `task status:check` |
| HTTP + SSE + Caddy smoke (`G-02-SMOKE`) | `task smoke` |
| Export OpenAPI 3.1 / sync TS SDK | `task contract:export` · `task contract:sync` |
| CASE-LLM model hygiene & diff | `task docs:check` (read-only `--diff-openapi openapi.json`) |
| Preflight DEV workbench | `task doctor` |
| Shared Unity DEV platform | `task platform:status` / `task platform:up` |
| Start local DEV stack (`hatchet-net`) | `task dev:up` (`podman compose -f infra/compose.dev.yml up -d --build` + `dev:migrate`) |
| Run Hatchet worker locally (DEV) | `task worker:dev` |

> `delivery/slices.yaml` is `version: 2`: `waves[]` (`hd`), `release_gate.hp`, and per slice `wave`, `risk` (`R1/R2/R3`), one `state`, `gates.hr`. Never edit `state`/`deployed_sha` by hand — use `task slice:start` / `task slice:done`.

### 2.1 Boundaries & Definition of Done

- ✅ **Always:** utrzymuj `workspace_id` scoping; 7 stanów UX implementuj przez `$lib/components/ux` (`DataView`, `FormView`, `ActionConfirm`, `ConnectionBadge`); trzymaj cele dotykowe `>=48×48 px` i bypass `/api/*` + SSE w `service-worker.ts`; po każdej zmianie uruchamiaj `task quick`, a przed zamknięciem wycinka `task ci`.
- ⚠️ **Ask first:** łamiące zmiany w `openapi.json`, schematach migracji Alembic, lub w `docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md`.
- 🚫 **Never:** nie commituj `.env` ani sekretów; nie włączaj `ScenarioMiddleware` poza `APP_ENV=prototype` (wewnątrz `prototype` `X-Proto-Mock: 1` zwraca deterministyczne payloady z modeli Pydantic bez DB); nie zapisuj `*.case.json` ze skryptów CI (`ADR-Unity-011`); nie edytuj ręcznie `openapi.json`, `apps/web/src/client/`, `docs/STATUS.md` ani `apps/web/src/lib/theme/tokens.css` (używaj `task tokens:sync`).
