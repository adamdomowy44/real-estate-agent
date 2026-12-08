---
name: case-llm-mdae-sync
description: >-
  Synchronize docs/arch/real-estate-agent.case.json with openapi.json, FastAPI
  Pydantic schemas, and Hermes Agent profile components through the case-llm
  MCP server (case-llm_case-llm). Use before structural backend/Hermes changes,
  to compute blast radius, to run Tarjan SCC/SPOF diagnostics, or to export
  geometry-free LlmContextProjection inputs for Model-Driven Agent Engineering
  (MDAE).
---

# CASE-LLM Model-Driven Agent Engineering (MDAE) Sync

Keep `docs/arch/real-estate-agent.case.json` synchronized with `openapi.json`, `apps/api/src/real_estate_agent/schemas/`, and the `Hermes Agent` profile using the `case-llm` MCP server (`case-llm_case-llm`).

Combine this skill with the installed `case-llm` plugin skill for full parameter enumerations.

## 1. Non-Negotiable Rules

1. **Never hand-edit `docs/arch/real-estate-agent.case.json`.** Always mutate via `case-llm` MCP (`apply_patch`, `import_artifact`, `apply_auto_layout`) to preserve Zod validation, atomic writes, and SHA-256 optimistic locking.
2. **Always read before writing:** Call `get_context` first on `docs/arch/real-estate-agent.case.json`, capture `revision`, and pass it as `expectedRevision` to every mutating call.
3. **MDAE boundary:**
   - **Deterministic artifacts** (`config.yaml`, `cron/jobs.json`, FastAPI `CRUDRouter` schemas, `@hey-api/openapi-ts` client, contract tests) → generated/validated by deterministic scripts (`agent-factory-wizard`, `copier`, `openapi-ts`, `pytest`).
   - **Cognitive/procedural artifacts** (`SOUL.md`, `SKILL.md`, architecture reviews) → derived from geometry-free `export_view(format="llm_context")`.

## 2. Standard Synchronization Workflows

### A. Pre-Change Impact Analysis (Before Refactoring Schemas or Routes)
1. Call `get_context(filePath="C:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/real-estate-agent.case.json")`.
2. Call `analyze_blast_radius(filePath=..., nodeId="<target>", direction="both", maxDepth=0)` for every module/actor/system node affected by the planned edit.
3. Report downstream/upstream impact (including `apps/api`, `apps/web`, and `Hermes Agent` `SYS-01..SYS-04` nodes) before applying breaking changes.

### B. Syncing `openapi.json` or Pydantic Schemas into a Dedicated Page
1. Call `get_context` to obtain `expectedRevision` and check existing pages.
2. Call `import_artifact` with:
   - `mode="new_page"` (never `replace` on the main domain model unless explicitly requested),
   - `format="openapi"` (from `openapi.json`, `diagramProfile="openapi"`) or `format="pydantic"` (from `apps/api/src/real_estate_agent/schemas/*.py`, `diagramProfile="pydantic"`),
   - `autoLayout=true`, `expectedRevision="<sha256>"`.
3. Cross-link imported API/schema nodes to domain modules (`group-33`) using batched `apply_patch` (`add_cross_reference` / `add_edge`).

### C. Exporting Context for Hermes Profile Design (`agent-factory-wizard`)
1. Run `run_diagnostics` on `docs/arch/real-estate-agent.case.json` and fix any cycles (Tarjan SCC), SPOF warnings, orphan nodes, or undescribed nodes first.
2. Call `export_view(filePath=..., format="llm_context")` to obtain a clean, coordinate-free JSON projection.
3. Feed that projection into `agent-factory-wizard` (`project.py set` / `import_add.py`) and into `SOUL.md`/`SKILL.md` drafting.

## 3. Verification Checklist

- [ ] `get_context` succeeds with valid `schemaVersion` and `projectName: "real-estate-agent"`.
- [ ] `run_diagnostics` reports zero unintended Tarjan SCC cycles, zero empty groups, and zero undescribed nodes on modified pages.
- [ ] `analyze_blast_radius` reviewed before any breaking change to `openapi.json`, database models, or `/internal/ingestion/*`.
- [ ] Modified `.case.json` saved atomically via MCP (browser SPA at `http://127.0.0.1:4173/` auto-reloads cleanly).
