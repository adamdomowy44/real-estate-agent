---
name: mdae-vertical-slice-devops
description: >-
  Orchestrate end-to-end Model-Driven Agent Engineering (MDAE) Vertical Slice
  iterations across CASE-LLM, OpenPencil, MyFramework (FastAPI, Pydantic v2,
  OpenAPI 3.1, SvelteKit, Tabler), Hatchet (hatchet-bundle, Python Worker Pool,
  Instructor + LiteLLM Router), Podman Compose, and OCI (Quadlet + pyinfra).
  Use when designing or implementing an iterative feature slice, bootstrapping
  Day-0 repository hygiene, enforcing Layered SSoT, running Reverse-Sync into
  *.case.json, or deploying to DEV.
---

# MDAE Vertical Slice DevOps

Deliver iterative, end-to-end (E2E) increments with high velocity and zero specification drift across `CASE-LLM`, `OpenPencil`, `MyFramework`, `Hatchet` (`hatchet-bundle`), `Podman Compose`, and `OCI`.

Load `./references/day0-and-automation.md` when bootstrapping a repository (Day-0), creating `Taskfile.yml` / `tools/export_openapi.py`, or configuring local Podman / OCI ARM64 deployments.

## 1. Layered SSoT Ownership (One Owner per Fact)

| Layer | Single Source of Truth (SSoT) | Derived Projections (Never Hand-Edit) |
|---|---|---|
| **Requirements Intake (Unity Blueprint)** | `requrements_<app>_for_unity_app.md` (authored from `requrements_template_for_unity_app.md`, Sections `0-10`) | Initial `MyFramework` Copier answers, initial 7-page `docs/arch/<app>.case.json` (`P0-P6`), `OpenPencil` screen map, `SL-01..SL-NN` slice backlog |
| **Slice Progress & Gates** | `delivery/slices.yaml` (+ `slices.schema.json`) | `docs/STATUS.md` (`task status`), `implementation_status`/`slice_progress` in `*.case.json`, terminal report |
| **HLD, Scope, Flows, Dependencies** | `docs/arch/<app>.case.json` (`P0`, `P1`, `P2`, `P5`, `P6+`) via `case-llm` MCP | `export_view(format="llm_context")`, `mermaid`, `markdown` (`_NN-nazwa-strony.md`), `bpmn_xml` |
| **Data Entities, Attributes, API Methods** | `apps/api/src/<pkg>/schemas/*.py` (Pydantic v2 `StrictModel`) + FastAPI routers (`CRUDRouter`) | `openapi.json` (`app.openapi()`), `apps/web/src/client/` (`@hey-api/openapi-ts`), `Schemathesis` fuzz tests, `*.case.json` pages `P3` & `P4` (**Reverse-Sync**) |
| **UX Mockups & 7 UI States** | `OpenPencil/exports/<app>.op` + `OpenPencil/screen-map.json` via `openpencil-live` MCP | SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` routes in `apps/web/` |
| **Hatchet Workflows & LLM Gateway** | `apps/api/src/<pkg>/workflows/*.py` + `llm/*.py` (`hatchet-sdk`, `Instructor`, `LiteLLM Router`) | Registered workflows & `RateLimit` in `hatchet-bundle` (`:8888`) via pool `<app_prefix>-python-pool` (`rea-python-pool`), verified by `pytest` |
| **DEV / OCI Runtime Topology** | `$UNITY_PLATFORM_DIR/hatchet-bundle/compose.yaml` (default `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` via `Taskfile` var), `infra/compose.dev.yml`, `infra/Containerfile.*`, `infra/quadlet/`, `infra/pyinfra/` | OCI images (`linux/amd64` / `linux/arm64`) connected over `hatchet-net` + Tailscale |

## 2. Canonical Multi-Page `*.case.json` Structure

Maintain 5 separated page roles inside `docs/arch/<app>.case.json`:

1. **`P1: use-cases`** (`component` / `use_case`): Requirements Traceability Matrix (RTM) — human/system actors (`ROL-*`, `SYS-*`), RBAC edges (`access`, `actor_role`, `abac_guard`), use cases (`UC-*`), functional modules (`FN-*`), business rules (`BR-*`), `slice_id`, `slice_progress`, `test_ids`, `nfr_flags`, and incremental `add_cross_reference` links for the active slice to `P2`/`P3`/`P6+`.
2. **`P2: C4 Container`** (`c4`): runtime containers (`web`, `api`, `worker`, `PostgreSQL 16`, `Redis 7`, `Hatchet Engine` + `hatchet-postgres` in `hatchet-bundle`, external providers), `slice_id`, and `implementation_status` (`not_started` | `in_progress` | `h1_approved` | `h2_approved` | `implemented` | `dev_ready` | `done` | `out_of_scope`) as a projection of `delivery/slices.yaml`. Keep actors off this page so SPOF diagnostics measure real component coupling.
3. **`P3: domain-pydantic`** (`pydantic` / `class_diagram`): domain entities (`uml_class`) with attributes, types, and relations — sketched in F1, then deterministically refreshed from Python code via `import_artifact(format="pydantic")` in F5.
4. **`P4: api-openapi`** (`openapi`): REST/SSE endpoints, HTTP methods, payloads, and error codes — deterministically refreshed from `openapi.json` via `import_artifact(format="openapi")` in F5 and cross-linked to `P3` and `P1`.
5. **`P5: C4 Component - System & Orchestration` & `P6+ flow-<slice>`** (`component` / `activity` / `state` / `bpmn`): full C4 Component view (`Web PWA`, `Backend API`, `Hatchet Orchestration`, `LLM Gateway`, secrets) and step-by-step DAG activities (`P6+`) on Pydantic objects.

**Page Self-Documentation Standard (Hybrid A + B + C1 + `Markdown (ADR/Wiki)` Export):**
- **A + B (every page `P0..Pn`):** author **`pages[].description`** (`set_project_meta` / `create_page`) as a structured `Markdown (ADR/Wiki)` specification (`>` metadata header, `### Cel i zakres strony`, `### Po co jest każdy element (Dlaczego / Co)` table explaining *why* each component/group/lane exists and *what* it does, `### Jak czytać diagram i sekcję Diagram (Mermaid)`, `### Powiązane dokumenty SSoT`) ready for `export_view(format="markdown")` / GUI `Plik -> Eksport -> Markdown (ADR/Wiki)` — **never place triple backticks inside `pages[].description`** because `CASE-LLM` emits `%% @description` inside the auto-generated `## Diagram (Mermaid)` fence. Every node's `attributes.description` MUST follow **`Dlaczego: <po co istnieje / jaki problem lub niezmiennik rozwiązuje>. Co: <co robi / przechowuje / udostępnia>.`** so `## Objects Inventory` clearly explains every element's purpose. Pair each page with **1 canvas guide node** (`type: "note"`, `id: "note-guide-p<n>"`, `attributes: { role: "page-guide", page_code, description, how_to_read, doc_ref }`) without adding orphan/SPOF noise.
- **C1 (`P0: Przewodnik po modelu`, `page-0`):** opening overview page (`activePageId: "page-0"`) with `note-guide-p0` + one `type: "note"` TOC card (`p0-card-p<n>`, `role: "page-toc-card"`) per diagram page `P1..Pn` cross-linked via `add_cross_reference`. When adding a new slice page (`P7+`), update `P0` with its card, cross-reference, and TOC table entry in `P0`'s `pages[].description`. Do not create separate Markdown-only pages inside `.case.json`; link deeper Markdown guides via `doc_ref`.

**Slice Filtering, RBAC & Update-Tracking Attributes (mandatory on all nodes / P1 edges):**
- `releases` (append-only CSV, e.g. `"day-0, SL-01"` or `"SL-01, SL-02"`): never overwrite prior slice IDs when modifying an existing node — always append the new slice ID so filtering by any slice remains intact.
- `last_change` (`"<slice>:<state>"`, e.g. `"SL-01:draft"` before H1, then `"SL-01:new"` or `"SL-01:modified"`): distinguishes newly introduced nodes from updated ones in the active slice.
- On `P1` Actor → UC edges: maintain `access` (CRUD/E mask), `actor_role` (`primary` | `secondary` | `system`), and `abac_guard` so RBAC audits work directly via `FilterPanel` (`access ~ D`) and `1-hop` / `2-hop` neighbor expansion (`Actor -> UC -> Module`).
- On `P1` `UC-*` / `FN-*` nodes: maintain `slice_id`, `slice_progress` (`"SL-01:h1_pending, SL-05:todo"`), `test_ids`, `nfr_flags`, and add `add_cross_reference` links incrementally for the active slice only.
- After F5 `import_artifact(format="pydantic"|"openapi")` on `P3`/`P4`, preserve/re-apply `releases` and `last_change` on affected nodes.

## 3. Vertical Slice E2E Loop (Day-0 Bootstrap + F1–F6)

**Day-0 Bootstrap (`D0.0–D0.6`, start projektu z `requrements_template_for_unity_app.md`):**
1. **`D0.0–D0.1`:** Start platformy (`platform-up.ps1`) i wypełnienie `requrements_<app>_for_unity_app.md` (Sekcje `0–9`, jawne `Dlaczego` + `Co`, luki `[NO DATA]`).
2. **`D0.2–D0.3`:** Scaffold przez `copier copy $UNITY_PLATFORM_DIR/MyFramework <app>`, tenant Hatchet (`register-app-tenant.ps1`), `platform.lock`, inicjalizacja `delivery/slices.yaml` (+ `slices.schema.json`) z Sekcji `9` wymagań → `task status` (`docs/STATUS.md`), `task doctor` + smoke startera (`contract:export`, `contract:sync`, `test:api`, `test:web`, `requirements:check`, `status:check`).
3. **`D0.4`:** Inicjalny 7-stronicowy model `docs/arch/<app>.case.json` (`P0–P6`) wyłącznie przez `case-llm` MCP (`create_document` / `apply_patch` ~15–25 op./partia z `expectedRevision`, `switch_page("page-0")`), `task status` (projekcja do modelu), `run_diagnostics` (`page-0..6`) i `task docs:check` + `task status:project:check`.
4. **`D0.5–D0.6`:** Inicjalna makieta `OpenPencil` (`.op`, `design-tokens.json`, `screen-map.json`) → `task tokens:sync` → bramka wyjścia Day-0: `task db:upgrade` (`Q1`) + pełne `task ci` (`Q2–Q16`, `Q18`).

**Slice budget:** 1 `UC` (or cohesive group), max `1–3` screens, `3–6` endpoints, `1–2` Alembic migrations (`1–3` days).

### F1 — Analysis & HLD in `CASE-LLM` (**Human Gate H1**)
1. Call `get_context` on `docs/arch/<app>.case.json` to capture SHA-256 `revision`.
2. Call `analyze_blast_radius(nodeId, direction="both", maxDepth=0)` for every affected module/integration.
3. Apply one batched `apply_patch` (`expectedRevision`, `autoLayout: false` — layout only for newly created pages): set/append `releases` (append-only CSV) and `last_change="<slice>:draft"` + `slice_id` + `implementation_status="in_progress"` (projection of `delivery/slices.yaml`, the progress SSoT) on every touched node, draft entity/method changes on `P3`, add/update `P5+: flow-<slice>` including structured `Markdown (ADR/Wiki)` `pages[].description` with `### Po co jest każdy element (Dlaczego / Co)` (zero triple backticks) and a `note-guide-p<n>` (`type: "note"`, `role: "page-guide"`) legend card, and append its TOC card `p0-card-p<n>` + `add_cross_reference` + TOC table row on `P0` (set every node's `attributesPatch: { "description": "Dlaczego: ... Co: ..." }`).
4. Run `run_diagnostics`: require `dependencyCycles=[]`, `emptyGroupCount=0`, `undescribedNodeCount=0`, `unlabeledFlowEdgeCount=0`.
5. **Gate H1:** present blast radius + diagram changes to the human and wait for explicit approval; record it with `task gate:approve SLICE=<slice> GATE=h1 STATUS=approved BY=<who> REVISION=<sha256 of reviewed pages> COMMENT="<note>"` before coding.

### F2 — UX Prototyping in `OpenPencil` (**Human Gate H2**, skip if no UI)
1. Use `openpencil-live` MCP (`open_document /workspace/exports/<app>.op`) to edit only the slice's screens using semantic theme tokens (`OpenPencil/templates/design-tokens.json`), `>=48x48 pt` touch targets, and all 7 UX states (`Loading`, `Populated`, `Empty`, `Error`, `Destructive`, `Degraded/Partial`, `Offline/Reconnecting`).
2. Run `lint_document` (`0` errors, `brokenNav: 0`) and `get_screenshot` (Light + Dark).
3. **Gate H2:** obtain human sign-off on screenshots and navigation transitions (`events.onTap`); record with `task gate:approve … GATE=h2`, then map the screens in `OpenPencil/screen-map.json` (`SCR` ↔ `.op` node ↔ SvelteKit route ↔ `operationId[]` ↔ states).

### F3 — Executable Contract (`MyFramework` + `Hatchet Workflows`)
1. Export clean, coordinate-free context via `export_view(format="llm_context")` from `CASE-LLM`.
2. **Backend:** define Pydantic v2 models (`StrictModel`, `AuditFields`, `StrEnum`, `Decimal`, `Field` metadata) in `apps/api/src/<pkg>/schemas/` and mount `CRUDRouter` / typed routes with `workspace_id` scoping and `ErrorResponse`.
3. Run `task contract:export` (writes `openapi.json` from `app.openapi()`) and `task contract:sync` (`@hey-api/openapi-ts` reading local `openapi.json` into `apps/web/src/client/`).
4. **F3b — mandatory for UI slices:** run `APP_ENV=prototype DB_BACKEND=tinydb` with `ScenarioMiddleware` + `UxScenarioBar` (`normal`, `slow`, `empty`, `422`, `409`, `401`, `500`), seed from Pydantic models (`Hypothesis`) instead of hand-written `db.json`.
5. **Hatchet Workflows & LLM Contracts (if affected):** define `StrictInput` workflow payloads (`CityScanInput`, `DeliveryInput`) and `Instructor` `StrictModel` outputs (`VerifiedListingResult`, `FilterProposalStrictModel`) in `apps/api/src/<pkg>/workflows/` and `llm/`.

### F4 — Implementation (DB, API, Web, Hatchet Worker, Tests)
1. Set `phase: F4` in `delivery/slices.yaml` (note: from `phase >= F4`, `Q12` `trace:check` enforces `@pytest.mark.uc`/`@pytest.mark.nfr` markers for all `tests[]`).
2. **Database:** add SQLAlchemy 2.0 models + Alembic migration (PostgreSQL 16, `pg_trgm`, RLS `workspace_id`, expand/contract), wire `AsyncSQLAlchemyRepository` and `RedisStreamsEventBroker`.
3. **Frontend:** build SvelteKit 2 / Svelte 5 / Tabler 1.7.5 views using only generated `src/client/` and `ResourceStream` (SSE + `Last-Event-ID`), covering all 7 UX states and bypassing `/api/*` + SSE in `service-worker.ts`; add Playwright E2E coverage (`Q5`: 7 states, `axe-core`, `>=48×48 px`).
4. **Hatchet Workflows, LLM Gateway & Tests:** implement deterministic workflow tasks (`RateLimit <=15 RPM`, `ConcurrencyExpression`, `durable_task` + `aio_sleep_for`, idempotent upserts), `LiteLLM Router` (`MOD-01 -> MOD-02`), `pytest` tests with `@pytest.mark.uc`/`@pytest.mark.nfr` (`Q12`), and golden-set cases in `apps/api/tests/fixtures/llm_golden.json` (`Q15`, if LLM touched). Update `delivery/slices.yaml` to `status: implemented`, `phase: F5`.

### F5 — Automated Quality Gates (`Q1–Q18`) + Reverse-Sync to `CASE-LLM`
Execute in strict order so final CI validates post-sync state:
1. Run code & contract gates (`Q1–Q5`, `Q12–Q18`: `db:upgrade`, `contract:check`, `test:api`, `test:web`, `test:web:e2e`, `trace:check`, `screens:check`, `tokens:check`, `eval:llm`, `sensitive:check`, `contract:diff`, `security:check`).
2. **Reverse-Sync (`CASE-LLM`):** refresh `P3: domain-pydantic` (`targetPageId="page-4"`) and `P4: api-openapi` (`targetPageId="page-5"`) via `import_artifact(mode="merge_page", autoLayout=false)` (never `new_page`), preserve `pages[].description` (`Dlaczego / Co`, zero triple backticks), `note-guide-p<n>` cards, and `releases` (append-only CSV), review `mergeReport {added, changed, removed, edgesAdded, edgesUpdated, edgesPreserved}`, verify `export_view(format="markdown")` and `run_diagnostics` (`0` cycles, `0` undescribed, `0` orphans).
3. Update `delivery/slices.yaml` (`status: dev_ready`, `phase: F6`, `gates.h3.status: pending`) and run `task status` (renders `docs/STATUS.md` and projects `implementation_status`/`slice_progress`/`last_change` into `*.case.json`).
4. **Final Gate Pass:** run full `task ci` (`Q2–Q16`, `Q18`) + `task db:upgrade` (`Q1`) + `task contract:diff` (`Q17`) and require 100% PASS before requesting Gate H3.

### F6 — OCI Packaging & DEV Deployment (**Human Gate H3 before deploy**, `ADR-Unity-006`)
1. **Gate H3 (before migration/deploy):** show Alembic migration diff + deployment plan + PG backup status; wait for explicit human confirmation and record it immediately via `task gate:approve SLICE=<slice> GATE=h3 STATUS=approved BY=<who> REVISION=<sha256> COMMENT="<note>"`.
2. **Local DEV (Podman Compose):** start shared `$UNITY_PLATFORM_DIR/hatchet-bundle` (`task platform:up`; creates `hatchet-net`, `hatchet-postgres`, `hatchet-lite`), build deterministic OCI images (`Containerfile.api` for both `api` and `worker`, `Containerfile.web` — zero runtime `pip install`), run `task dev:up` (`podman compose -f infra/compose.dev.yml up -d --build` + `dev:migrate`), and run smoke tests (SSE flush, worker registration in Hatchet UI `:8888`, zero public exposure of `:8888`/`:7077`).
3. **Remote DEV / Staging (OCI ARM64):**
   - Pre-deploy backups of both PostgreSQL instances (`rea-postgres` and `hatchet-postgres`: `pg_dump | zstd + age`).
   - Build/push `linux/arm64` OCI images tagged `vX.Y.Z-<gitsha>`, apply Rootless Podman Quadlet via `pyinfra` for `hatchet-bundle` (Tailscale Serve `:8888` + `hatchet-net.network`) and `real-estate-agent` (`caddy`, `web`, `api`, `worker 1..N`, `postgres`, `redis`).
   - Verify worker pool registration, `<app_prefix>:external-global-rpm = 15/min` (`HATCHET_RPM_LIMIT_KEY`), `LiteLLM` failover, and HTTPS/SSE smoke checks; only after PASS enable cron schedules and set `status: done`, `deployed_sha`, `done_at` in `delivery/slices.yaml` + `task status` (no second human gate).
   - On failure: revert Quadlet image tag to previous SemVer+SHA tag and restore DB backup if migration ran.

## 4. Non-Negotiable Rules

1. **Never hand-edit generated artifacts:** `openapi.json`, `apps/web/src/client/`, `docs/arch/*.case.json` (MCP only with `expectedRevision`), `OpenPencil/exports/*.op` (MCP/generator only).
2. **Deterministic gates over prose:** contracts, permissions, rate limits, and structural checks are enforced by code/scripts, never by prompt instructions alone.
3. **Always read & audit before mutating any `CASE-LLM` file (`Pre-Edit External Change Audit`):** For any `.case.json` file modified via `case-llm` MCP (`<filePath>`), always call `get_context` → `expectedRevision` on every write. Before the first mutation in a session — and whenever `revision` from `get_context` differs from the last revision written by the agent in this session (detecting manual/external edits) — run `get_context` (Zod validation + fresh `SHA-256`) and `run_diagnostics` on the target page (or `page-0..page-N` if the scope of manual edits is unknown). Report any Zod errors, cycles, or hygiene issues (excluding documented exceptions; `spofNodes` is informational) before calling `apply_patch`, and never silently overwrite manual human edits.
4. **Never commit secrets or `.env`:** reference secrets by env var name only; enforce `chmod 600` on host `.env`.
5. **No `ScenarioMiddleware` outside `APP_ENV=prototype`.**
6. **Progress SSoT = `delivery/slices.yaml`:** slice phase/status/gates/budget/tests live there (`slices.schema.json`), `docs/STATUS.md` is generated (`task status`), and `*.case.json` attributes are derived projections. Human gates are recorded with `task gate:approve` including `case_revision`; never hand-edit status tables in requirements/process docs.
7. **Reverse-Sync never creates pages:** use `import_artifact(mode="merge_page", targetPageId=…)`; `mode="new_page"` is reserved for a genuinely new page. Run `autoLayout` only for new pages (`apply_patch` default is `false`).
