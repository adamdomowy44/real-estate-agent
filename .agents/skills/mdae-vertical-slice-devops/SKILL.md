---
name: mdae-vertical-slice-devops
description: >-
  Orchestrate end-to-end Model-Driven Agent Engineering (MDAE) Vertical Slice
  iterations across CASE-LLM, OpenPencil, MyFramework (FastAPI, Pydantic v2,
  OpenAPI 3.1, SvelteKit, Tabler), Hermes Agent (agent-factory-wizard), Podman
  Compose, and OCI (Quadlet + pyinfra). Use when designing or implementing an
  iterative feature slice, bootstrapping Day-0 repository hygiene, enforcing
  Layered SSoT, running Reverse-Sync into *.case.json, or deploying to DEV.
---

# MDAE Vertical Slice DevOps

Deliver iterative, end-to-end (E2E) increments with high velocity and zero specification drift across `CASE-LLM`, `OpenPencil`, `MyFramework`, `Hermes Agent`, `Podman Compose`, and `OCI`.

Load `./references/day0-and-automation.md` when bootstrapping a repository (Day-0), creating `Taskfile.yml` / `tools/export_openapi.py`, or configuring local Podman / OCI ARM64 deployments.

## 1. Layered SSoT Ownership (One Owner per Fact)

| Layer | Single Source of Truth (SSoT) | Derived Projections (Never Hand-Edit) |
|---|---|---|
| **HLD, Scope, Flows, Dependencies** | `docs/arch/<app>.case.json` (`P1`, `P2`, `P5+`) via `case-llm` MCP | `export_view(format="llm_context")`, `mermaid`, `markdown`, `bpmn_xml` |
| **Data Entities, Attributes, API Methods** | `apps/api/src/<pkg>/schemas/*.py` (Pydantic v2 `StrictModel`) + FastAPI routers (`CRUDRouter`) | `openapi.json` (`app.openapi()`), `apps/web/src/client/` (`@hey-api/openapi-ts`), `Schemathesis` fuzz tests, `*.case.json` pages `P3` & `P4` (**Reverse-Sync**) |
| **UX Mockups & 5 UI States** | `OpenPencil/exports/<app>.op` via `openpencil-live` MCP | SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` routes in `apps/web/` |
| **Hermes Agent Profile & Automation** | `factory/<agent>/project.json` (`specHash`) via `agent-factory-wizard` | `config.yaml`, `SOUL.md`, `SKILL.md`, `cron/jobs.json`, `scripts/*`, `distribution.yaml` (`treeHash`) |
| **DEV / OCI Runtime Topology** | `infra/compose.dev.yml`, `infra/Containerfile.*`, `infra/quadlet/`, `infra/pyinfra/`, `hermes-bundle/compose.yaml` | OCI images (`linux/amd64` / `linux/arm64`) connected over `app-net` + Tailscale |

## 2. Canonical Multi-Page `*.case.json` Structure

Maintain 5 separated page roles inside `docs/arch/<app>.case.json`:

1. **`P1: scope-c4`** (`c4` / `component`): runtime containers (`web`, `api`, `PostgreSQL 16`, `Redis 7`, `Hermes Agent`), modules (`FN-*`), `slice_id`, and `implementation_status` (`planned` | `in_progress` | `dev_ready` | `done`). Keep actors off this page so SPOF diagnostics measure real component coupling.
2. **`P2: use-cases`** (`use_case`): human/system actors (`ROL-*`, `SYS-*`), use cases (`UC-*`), business rules (`BR-*`), cross-referenced (`add_cross_reference`) to `P1`.
3. **`P3: domain-pydantic`** (`pydantic` / `class_diagram`): domain entities (`uml_class`) with attributes, types, and relations — sketched in F1, then deterministically refreshed from Python code via `import_artifact(format="pydantic")` in F5.
4. **`P4: api-openapi`** (`openapi`): REST/SSE endpoints, HTTP methods, payloads, and error codes — deterministically refreshed from `openapi.json` via `import_artifact(format="openapi")` in F5 and cross-linked to `P3` and `P1`.
5. **`P5+: flow-<slice>` & `hermes-topology`** (`activity` / `state` / `bpmn` / `component`): step-by-step activities on Pydantic objects, state machines, and Hermes object inventory mapped 1:1 to `project.json`.

## 3. Vertical Slice E2E Loop (F1–F6)

**Slice budget:** 1 `UC` (or cohesive group), max `1–3` screens, `3–6` endpoints, `1–2` Alembic migrations (`1–3` days).

### F1 — Analysis & HLD in `CASE-LLM` (**Human Gate H1**)
1. Call `get_context` on `docs/arch/<app>.case.json` to capture SHA-256 `revision`.
2. Call `analyze_blast_radius(nodeId, direction="both", maxDepth=0)` for every affected module/integration.
3. Apply one batched `apply_patch` (`expectedRevision`, `autoLayout: true`): tag target `slice_id` + `implementation_status="in_progress"`, draft entity/method changes on `P3`, and add/update `P5: flow-<slice>`.
4. Run `run_diagnostics`: require `dependencyCycles=[]`, `emptyGroupCount=0`, `undescribedNodeCount=0`, `unlabeledFlowEdgeCount=0`.
5. **Gate H1:** present blast radius + diagram changes to the human and wait for explicit approval before coding.

### F2 — UX Prototyping in `OpenPencil` (**Human Gate H2**, skip if no UI)
1. Use `openpencil-live` MCP (`open_document /workspace/exports/<app>.op`) to edit only the slice's screens using semantic theme tokens, `>=48x48 pt` touch targets, and all 5 UX states (`Loading`, `Populated`, `Empty`, `Error`, `Destructive`).
2. Run `lint_document` (`0` errors, `brokenNav: 0`) and `get_screenshot` (Light + Dark).
3. **Gate H2:** obtain human sign-off on screenshots and navigation transitions (`events.onTap`).

### F3 — Executable Contract (`MyFramework` + `Hermes Agent`)
1. Export clean, coordinate-free context via `export_view(format="llm_context")` from `CASE-LLM`.
2. **Backend:** define Pydantic v2 models (`StrictModel`, `AuditFields`, `StrEnum`, `Decimal`, `Field` metadata) in `apps/api/src/<pkg>/schemas/` and mount `CRUDRouter` / typed routes with `workspace_id` scoping and `ErrorResponse`.
3. Run `task contract:export` (writes `openapi.json` from `app.openapi()`) and `task contract:sync` (`@hey-api/openapi-ts` reading local `openapi.json` into `apps/web/src/client/`).
4. Optional rapid UX check: run `APP_ENV=prototype DB_BACKEND=tinydb` with `ScenarioMiddleware` + `UxScenarioBar` (`normal`, `slow`, `empty`, `422`, `409`, `401`, `500`).
5. **Hermes Agent (if affected):** update `project.json` via `project.py set` / `import_add.py` → bump SemVer → `validate.py` → human approval (`project.py approve` → `specHash`) → `render.py` (`treeHash`). Keep deterministic logic in Python (`no_agent`, `*_flows.py`) and cognitive instructions in `SOUL.md`/`SKILL.md`.

### F4 — Implementation (DB, API, Web, Hermes)
1. **Database:** add SQLAlchemy 2.0 models + Alembic migration (PostgreSQL 16, `pg_trgm`, RLS `workspace_id`), wire `AsyncSQLAlchemyRepository` and `RedisStreamsEventBroker`.
2. **Frontend:** build SvelteKit 2 / Svelte 5 / Tabler 1.7.5 views using only generated `src/client/` and `ResourceStream` (SSE + `Last-Event-ID`), covering all 5 UX states and bypassing `/api/*` + SSE in `service-worker.ts`.
3. **Hermes Integration:** implement/update deterministic scripts communicating over internal `app-net` (never exposed via Caddy), respecting rate limits, retries (no retry on `4xx` except `429`), and idempotent upserts.

### F5 — 6 Automated Quality Gates + Reverse-Sync to `CASE-LLM`
Run `task ci` and require all 6 gates to pass:
1. `task contract:check` — re-export `openapi.json` + re-run `openapi-ts`; require empty `git diff`.
2. Backend lint & tests — `uv run ruff check .` + `uv run pytest -v` (including multi-tenant / quota / security tests `N5–N9`).
3. OpenAPI 3.1 contract fuzzing — `uv run pytest tests/test_contract.py` (`Schemathesis` with `_max_events="1"` on `/events`).
4. Frontend check & SSR build — `npm run check` (`svelte-check`) + `npm run build` (verifies `UxScenarioBar` stripped via `import.meta.env.DEV`).
5. Hermes verification — `validate.py` + `verify.py` (executed against a DB copy, never live data).
6. **Reverse-Sync (`CASE-LLM`):** refresh `P3: domain-pydantic` (`import_artifact(format="pydantic")`) and `P4: api-openapi` (`import_artifact(format="openapi")`) from live code/spec, update cross-references and `implementation_status="dev_ready"`, and pass `run_diagnostics` with `0` cycles and `0` orphans.

### F6 — OCI Packaging & DEV Deployment (**Human Gate H3**)
1. **Gate H3:** show Alembic migration diff + `deploy.py <agent>` plan/token; wait for explicit human confirmation.
2. **Local DEV (Podman Compose):** build deterministic OCI images (`Containerfile.api`, `Containerfile.web` — no runtime `pip install`), run `podman compose -f infra/compose.dev.yml up -d --build` attached to external network `app-net` (`hermes-bundle/compose.yaml`), execute `alembic upgrade head` and smoke tests (including Caddy `403` on `/api/internal/*` and SSE flush).
3. **Remote DEV / Staging (OCI ARM64):**
   - Pre-deploy backups (`pg_dump | zstd + age`, `hermes backup -o` / `backup-hermes.ps1`).
   - Build/push `linux/arm64` OCI images tagged `vX.Y.Z-<gitsha>`, apply Rootless Podman Quadlet via `pyinfra`.
   - Deploy Hermes profile via `deploy.py <agent> --version X.Y.Z --confirm <TOKEN> --upgrade` (cron jobs install paused).
   - Run `verify.py <agent>`, `hermes config check`, `fallback check`, and HTTPS/SSE smoke checks; only after PASS resume cron jobs and set `implementation_status="done"` in `*.case.json`.
   - On failure: revert Quadlet image tag + run `rollback.py <agent> --to <prev_version>`.

## 4. Non-Negotiable Rules

1. **Never hand-edit generated artifacts:** `openapi.json`, `apps/web/src/client/`, `docs/arch/*.case.json` (MCP only with `expectedRevision`), `OpenPencil/exports/*.op` (MCP/generator only), `hermes-bundle/.../dist/` (`render.py` only).
2. **Deterministic gates over prose:** contracts, permissions, rate limits, and structural checks are enforced by code/scripts, never by prompt instructions alone.
3. **Always read before mutating `CASE-LLM`:** `get_context` → `expectedRevision` on every write.
4. **Never commit secrets or `.env`:** reference secrets by env var name only; enforce `chmod 600` on host `.env`.
5. **No `ScenarioMiddleware` outside `APP_ENV=prototype`.**
