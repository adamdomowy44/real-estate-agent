---
name: case-llm-mdae-sync
description: >-
  Synchronize docs/real-estate-agent/arch/real-estate-agent.case.json with openapi.json, FastAPI
  Pydantic schemas, and Hatchet workflow / LLM gateway components through the
  case-llm MCP server (case-llm_case-llm). Use before structural backend or
  Hatchet workflow changes, to compute blast radius, to run Tarjan SCC/SPOF
  diagnostics, or to export geometry-free LlmContextProjection inputs for
  Model-Driven Agent Engineering (MDAE).
---

# CASE-LLM Model-Driven Agent Engineering (MDAE) Sync

Keep `docs/real-estate-agent/arch/real-estate-agent.case.json` synchronized with `openapi.json`, `apps/api/src/real_estate_agent/schemas/`, and the `Hatchet` orchestration topology (`workflows/` + `llm/` + `hatchet-bundle`) using the `case-llm` MCP server (`case-llm_case-llm`).

Combine this skill with the installed `case-llm` plugin skill for full parameter enumerations.

## 1. Non-Negotiable Rules

1. **Never hand-edit `docs/real-estate-agent/arch/real-estate-agent.case.json`.** Always mutate via `case-llm` MCP (`apply_patch`, `import_artifact`, `apply_auto_layout`) to preserve Zod validation, atomic writes, and SHA-256 optimistic locking.
2. **Always read & audit before writing (`Pre-Edit External Change Audit`):** Applies to **any** `.case.json` file modified via `case-llm` MCP (`<filePath>`, e.g. `docs/real-estate-agent/arch/real-estate-agent.case.json`). Call `get_context` first, capture `revision`, and pass it as `expectedRevision` to every mutating call. Before the first mutation in a session — and whenever `revision` differs from the last revision written by the agent in this session (manual/external edit) — run `get_context` (Zod validation + fresh `SHA-256`) and `run_diagnostics` on the target page (or all pages `page-0..page-N` if the scope of manual edits is unknown). Report any Zod errors, cycles, or hygiene gaps (excluding documented exceptions; `spofNodes` is informational) before `apply_patch`, and never silently overwrite manual human edits.
3. **Node descriptions live in `attributes.description` and MUST address `Dlaczego` (Why) + `Co` (What):** When creating or updating any node via `apply_patch`, always pass `attributesPatch: { "description": "Dlaczego: <po co istnieje / jaki problem lub niezmiennik rozwiązuje>. Co: <co konkretnie robi, przechowuje lub udostępnia>." }` (not a top-level `description` key on `update_node`). Because `CASE-LLM` renders `attributes.description` verbatim into `## Objects Inventory` and `## Notes & Annotations` during `Markdown (ADR/Wiki)` export, every element must make its purpose immediately clear without reading code.
4. **Page Self-Documentation Standard (Hybrid A + B + C1 + `Markdown (ADR/Wiki)` Export — mandatory on `P0..Pn`):**
   - **A (`pages[].description` as `Markdown (ADR/Wiki)`):** Set a structured multi-section Markdown description via `switch_page` + `set_project_meta(description=...)` (or on `create_page`) so every page exports cleanly via `export_view(format="markdown")` / GUI `Plik -> Eksport -> Markdown (ADR/Wiki)` (which renders `pages[].description` verbatim under `## Purpose & Context`, followed automatically by `## Objects Inventory`, `## Relations & Flows`, `## Notes & Annotations`, and `## Diagram (Mermaid)`). Use this canonical structure:
     - Metadata blockquote (`> **Strona:** ... · **Profil:** ... · **Status:** ...`)
     - `### Cel i zakres strony`
     - `### Po co jest każdy element (Dlaczego / Co)` — mandatory Markdown table (`| Element | Dlaczego (po co istnieje) | Co (co robi / zawiera) |`) explaining the rationale (`Dlaczego`) and responsibility (`Co`) of every component, container, workflow, entity, or lane on the page
     - `### Jak czytać diagram i sekcję Diagram (Mermaid)` (direction, legend, `FilterPanel` queries)
     - `### Powiązane dokumenty SSoT`
     - **CRITICAL MERMAID FENCE RULE:** Never place triple backticks inside `pages[].description` — `CASE-LLM` emits `%% @description` inside the auto-generated `## Diagram (Mermaid)` code fence, so nested triple backticks prematurely close the outer Mermaid fence. Use headings, tables, bullets, blockquotes, and single-backtick inline code only; rely on `CASE-LLM`'s auto-generated `## Diagram (Mermaid)` block for the diagram.
   - **B (`note-guide-p<n>` canvas card):** Maintain exactly one `type: "note"` legend node per page (`id: "note-guide-p<n>"`, `attributes: { role: "page-guide", page_code, description, how_to_read, doc_ref }`) placed outside the diagram bounding box. `type: "note"` is visible directly in the CASE-LLM SPA (`http://127.0.0.1:4173/`) and does **not** trigger `orphanNodeCount` or SPOF noise.
   - **C1 (`P0: Przewodnik po modelu`, `page-0`):** Opening index page (`activePageId: "page-0"`) for non-technical readers containing `note-guide-p0` + one `type: "note"` TOC card (`p0-card-p<n>`, `role: "page-toc-card"`) per page `P1..Pn`, cross-referenced (`add_cross_reference`) to each page's `note-guide-p<n>`. Whenever a new flow page (`P7+`) is added in F1, append a corresponding `p0-card-p<n>` + cross-reference on `P0` and update the TOC table in `P0`'s `pages[].description`.
   - **No separate Markdown-only pages in `.case.json`:** CASE-LLM supports 12 graph profiles only (no standalone Markdown profile). Embed per-page ADR/Wiki prose in `pages[].description` and link deeper repo `.md` docs via `doc_ref`.
5. **MDAE boundary:**
   - **Deterministic artifacts** (FastAPI `CRUDRouter` schemas, Hatchet `StrictInput` workflow contracts, `@hey-api/openapi-ts` client, `Schemathesis` & `pytest` tests) → generated/validated by deterministic scripts (`export_openapi.py`, `openapi-ts`, `ruff`, `pytest`).
   - **Cognitive/procedural artifacts** (architecture reviews, prompt specifications for `listing_verifier` / `filter_assistant`) → derived from geometry-free `export_view(format="llm_context")`.
6. **Slice Filtering, RBAC & RTM Attributes (`P1` + all pages):**
   - Maintain `releases` (append-only CSV, e.g. `"day-0, SL-01"`, `"SL-01, SL-02"` — never overwrite prior slices on update) and `last_change` (`"<slice>:draft"` before H1, `"<slice>:new"` or `"<slice>:modified"` after H1/F6) on nodes so diagrams can be filtered by slice without losing history.
   - On `P1: Use Cases & Modules (FRD)` (`page-1`): maintain RBAC attributes (`access`, `actor_role`, `abac_guard`) on Actor → UC edges, RTM attributes (`slice_id`, `slice_progress`, `test_ids`, `nfr_flags`) on `UC-*`/`FN-*` nodes, and incremental `add_cross_reference` links for the active slice (`P2`/`P3`/`P6+`). `FilterPanel` supports multi-value/range `~ contains` and `1-hop` / `2-hop` neighbor expansion (`Actor -> UC -> Module`).
   - After `import_artifact(format="pydantic"|"openapi")`, re-apply `releases` and `last_change` on affected nodes.
7. **Progress attributes are a projection, not SSoT:** `implementation_status`, `slice_progress` and gate state come from `delivery/slices.yaml` (rendered to `docs/STATUS.md` by `task status`); never hand-edit them in `*.case.json`. Record human gates with `task gate:approve SLICE=… GATE=h1|h2|h3 STATUS=approved|modify|not_started BY=… REVISION=… COMMENT=…`, then project the result. Vocabulary: `not_started|in_progress|h1_approved|h2_approved|implemented|dev_ready|done|out_of_scope` (`n/a` and `<slice>:h1-modify` are retired).

## 2. Standard Synchronization Workflows

### 0. Day-0 Bootstrap: Creating an Initial `*.case.json` Model from `requrements_template_for_unity_app.md`
Use this procedure whenever bootstrapping a new Unity application model (`docs/arch/<project_slug>.case.json`) from a filled requirements document following `requrements_template_for_unity_app.md` (e.g., `requrements_real-estate-agent_for_unity_app.md`):
1. **Validate intake completeness first:** Confirm Sections `0–9` are filled (`project_slug`, `app_prefix`, explicit `Dlaczego` + `Co` on every row, RBAC `access`/`actor_role`/`abac_guard`, sensitive DB fields separated from `<<dto>>`, zero literal secrets in Section 6.4, open decisions explicitly marked `[NO DATA]` in Section 9.4).
2. **Initialize or open the target file via MCP:** Call `create_document` (or `get_context` on an existing `MyFramework` starter `.case.json`) and capture the SHA-256 `revision`.
3. **Generate all 7 pages (`P0–P6`) in crisp batched `apply_patch` calls (~15–25 operations per batch, always passing fresh `expectedRevision`):**
   - **Section 2 → `page-1` (`P1: Use Cases & Modules`, `component`, `LR`):** `group-31..33`, actors (`ROL-*`, `SYS-*`), `UC-*`, `FN-*`, `ui-phase-0`, RBAC edges (`access`, `actor_role`, `abac_guard`), `realization` edges (`UC -> FN`), `note-guide-p1`, and `pages[].description` with `### Po co jest każdy element (Dlaczego / Co)`.
   - **Section 3 → `page-2` (`P2: Scope & Runtime C4`, `c4`, `LR`):** app containers, `hatchet-bundle` (`c4-hatchet`, `c4-hatchet-pg`), external services, `sync_arrow`/`async_arrow` edges, `note-guide-p2`, and `pages[].description`.
   - **Section 6 → `page-3` (`P5: Hatchet Orchestration Topology`, `component`, `LR`):** `ht-engine`, `ht-worker`, workflows (`ht-wf-*`), LLM modules (`ht-prompt-*`, zero OS/browser tools), `service:llm-gateway` (`MOD-01 -> MOD-02`), `.env` secret nodes (env var names only), `crossReferences` to `P2`, `note-guide-p5`, and `pages[].description`.
   - **Section 4 → `page-4` (`P3: Domain Pydantic`, `class_diagram`, `TD`):** `StrictModel`, `AuditFields`, enums, `<<entity>>` tables, safe `<<dto>>` contracts, explicit UML multiplicities, `note-guide-p3`, and `pages[].description`.
   - **Section 5 → `page-5` (`P4: API OpenAPI`, `openapi`, `LR`):** deterministic `import_artifact(format="openapi", mode="new_page")` from live `openapi.json`, `note-guide-p4`, and `pages[].description` summarizing target v2 route groups.
   - **Section 7 → `page-6` (`P6: flow-sl01-*`, `activity`, `TD`):** `initial_state`, `entry_choice` + invariant, swimlane groups, actions, decision diamonds with `[guard]` labels, `FOR UPDATE` locks, atomic PG transactions, all HTTP error paths (`401/403/410/422`), single `final_state` (`0` Tarjan SCC cycles), `note-guide-p6`, and `pages[].description`.
   - **Section 1 → `page-0` (`P0: Przewodnik po modelu`, `component`, `LR`):** `note-guide-p0` + 6 TOC cards `p0-card-p1..p6` with `add_cross_reference` to `note-guide-p1..p6` + `pages[].description` TOC table.
4. **Always end with `switch_page(pageId="page-0")`** so the opening page is `P0`.
5. **Run all Day-0 gates:** `run_diagnostics` on `page-0..page-6` (`0` cycles, `0` undescribed, `0` empty groups, `0` unlabeled flow edges), `export_view(format="markdown")` (intact Mermaid fence), and `task docs:check` (`python tools/check_case_docs.py docs/arch/<project_slug>.case.json --repo-root . --strict-structure` → `100% Why/What`, `0 broken doc_refs`).

### A. Pre-Change Impact Analysis (Before Refactoring Schemas or Routes)
1. Call `get_context(filePath="docs/real-estate-agent/arch/real-estate-agent.case.json")` (repo-relative path; never hardcode `C:\…`).
2. Call `analyze_blast_radius(filePath=..., nodeId="<target>", direction="both", maxDepth=0)` for every module/actor/system node affected by the planned edit.
3. Report downstream/upstream impact (including `apps/api`, `apps/web`, `hatchet-bundle` `c4-hatchet`/`c4-worker`, and `SYS-01..SYS-04` nodes) before applying breaking changes.

### B. Syncing `openapi.json` or Pydantic Schemas into a Dedicated Page
1. Call `get_context` to obtain `expectedRevision` and check existing pages.
2. Call `import_artifact` with:
   - `mode="merge_page"` + `targetPageId` (P3 → `page-4`, P4 → `page-5`) — never create a new page in F5; `mode="new_page"` only for a genuinely new page,
   - `format="openapi"` (from `openapi.json`, `diagramProfile="openapi"`) or `format="pydantic"` (from `apps/api/src/real_estate_agent/schemas/*.py`, `diagramProfile="pydantic"`),
   - `autoLayout=false` (import applies ELK to imported nodes by default; do not re-layout the whole page), `expectedRevision="<sha256>"`.
3. Cross-link imported API/schema nodes to domain modules (`group-33`) using batched `apply_patch` (`add_cross_reference` / `add_edge`) and ensure the page retains `pages[].description`, its `note-guide-p<n>` card (`role: "page-guide"`), and slice attributes (`releases` append-only CSV + `last_change`). `merge_page` preserves `PROCESS_ATTR_KEYS`, marks missing nodes `status=removed` and returns `mergeReport {added, changed, removed}` — review it before commit.

### C. Exporting Context (`llm_context`) and `Markdown (ADR/Wiki)` Documentation
1. Run `run_diagnostics` on `docs/real-estate-agent/arch/real-estate-agent.case.json` and fix any cycles (Tarjan SCC), SPOF warnings, orphan nodes, or undescribed nodes first.
2. Call `export_view(filePath=..., format="llm_context")` to obtain a clean, coordinate-free JSON projection for Pydantic/FastAPI schema design, Hatchet DAG workflows (`apps/api/src/real_estate_agent/workflows/`), and LLM gateway modules (`apps/api/src/real_estate_agent/llm/`).
3. Call `export_view(filePath=..., format="markdown")` (or GUI `Plik -> Eksport -> Markdown (ADR/Wiki)` on any page `P0..Pn`) to produce a complete ADR/Wiki document combining `pages[].description` (`## Purpose & Context`), `## Objects Inventory`, `## Relations & Flows`, `## Notes & Annotations`, and `## Diagram (Mermaid)`.

## 3. Verification Checklist

- [ ] `get_context` succeeds with valid `schemaVersion` and `projectName: "real-estate-agent"`.
- [ ] Every page (`P0..Pn`) has a structured `Markdown (ADR/Wiki)` `pages[].description` containing `### Po co jest każdy element (Dlaczego / Co)` (with zero triple backticks so the exported `## Diagram (Mermaid)` fence stays intact), every node's `attributes.description` follows the `Dlaczego: ... Co: ...` format, and each page has a `note-guide-p<n>` (`type: "note"`, `role: "page-guide"`) canvas guide with `how_to_read` and `doc_ref`; `P0: Przewodnik po modelu` (`page-0`) lists all active pages `P1..Pn` via `p0-card-p<n>` + `crossReferences`.
- [ ] `export_view(format="markdown")` produces valid ADR/Wiki output with an unbroken `## Diagram (Mermaid)` block.
- [ ] `run_diagnostics` reports zero unintended Tarjan SCC cycles, zero empty groups, and zero undescribed nodes on all pages (`page-0`..`page-N`).
- [ ] `analyze_blast_radius` reviewed before any breaking change to `openapi.json`, database models, or Hatchet workflow input contracts (`CityScanInput`, `DeliveryInput`).
- [ ] `task docs:check` (`python tools/check_case_docs.py docs/real-estate-agent/arch/real-estate-agent.case.json --repo-root . --strict-structure`) returns `PASS` (`0` cycles, `0` broken `doc_ref`, `100% Why/What`, `activePageId=page-0`).
- [ ] `task status:check --strict` `PASS` (`docs/STATUS.md` current, no budget exceeded) and `task requirements:check` / `task sensitive:check` `PASS`.
- [ ] Modified `.case.json` saved atomically via MCP (browser SPA at `http://127.0.0.1:4173/` auto-reloads cleanly).
