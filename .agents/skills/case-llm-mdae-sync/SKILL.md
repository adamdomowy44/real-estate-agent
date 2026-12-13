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

# CASE-LLM MDAE Sync (`real-estate-agent`)

Keep `docs/real-estate-agent/arch/real-estate-agent.case.json` synchronized with `openapi.json`, `apps/api/src/real_estate_agent/schemas/`, and the `Hatchet` orchestration topology (`workflows/` + `llm/` + `hatchet-bundle`) exclusively through the `case-llm` MCP server (`case-llm_case-llm`).

## Non-Negotiable Rules (`v0.6`, `ADR-Unity-011`)

1. **Never hand-edit `docs/real-estate-agent/arch/real-estate-agent.case.json`.** Always mutate via `case-llm` MCP (`get_context` → `expectedRevision` → `apply_patch` / `import_artifact`).
2. **Read-only from CI (`ADR-Unity-011`):** nothing writes to `*.case.json` except this MCP flow — `tools/project_status.py` and `task status:project:check` were removed. Report code/model drift with `check_case_docs.py docs/real-estate-agent/arch/real-estate-agent.case.json --repo-root . --diff-openapi openapi.json` (informational; exit `1` only with `--fail-on-diff`).
3. **Pre-Edit External Change Audit:** Before mutating an existing `.case.json` file, run `get_context` + `run_diagnostics` so manual GUI edits are never silently overwritten.
4. **Why / What (`Dlaczego / Co`) standard:**
   - Every node's `attributes.description` MUST follow `Dlaczego: <cel / niezmiennik>. Co: <zakres / odpowiedzialność>.` (via `attributesPatch: { "description": "..." }`).
   - Every page's `pages[].description` MUST include a Markdown `### Po co jest każdy element (Dlaczego / Co)` table and ZERO triple backticks (Mermaid fence safety).
   - Every page MUST keep one `type: "note"` card (`role: "page-guide"`) and stay indexed on `page-0` (`activePageId: "page-0"`).
5. **Pre-Change Impact Analysis:** Run `analyze_blast_radius(filePath="docs/real-estate-agent/arch/real-estate-agent.case.json", nodeId="<target>", direction="both", maxDepth=0)` before `R2`/`R3` or breaking changes.
6. **CI Gate:** Run `task docs:check` before every commit.
