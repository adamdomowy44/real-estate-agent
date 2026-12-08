# Day-0 Bootstrap & Automation Reference (`mdae-vertical-slice-devops`)

## 1. Day-0 Repository Hygiene Checklist

Execute once before starting `SL-01` on any new or migrated project:

1. **Single OpenAPI generation path:** archive any hand-written `openapi.json` to `docs/archive/`, and generate root `openapi.json` exclusively from FastAPI (`tools/export_openapi.py`).
2. **Offline TS SDK config (`apps/web/openapi-ts.config.ts`):**
   - Set `input: '../../openapi.json'` (local file, never live `http://localhost:8000/openapi.json`).
   - Set `output.path: 'src/client'` (align with `AGENTS.md` and UI skills).
3. **Multi-page `CASE-LLM` initialization:** ensure `docs/arch/<app>.case.json` has dedicated pages (`scope-c4`, `use-cases`, `domain-pydantic`, `api-openapi`, `hermes-topology`) and passes `run_diagnostics` with `0` cycles and `0` orphans.
4. **Unified internal contract:** align `/internal/ingestion/*` paths across architecture docs, FastAPI router, `CASE-LLM`, and Hermes `project.json`.
5. **Deterministic DEV Compose (`infra/compose.dev.yml`):**
   - Build images via `Containerfile.api` and `Containerfile.web` (zero runtime `pip install`).
   - Include `postgres:16-alpine`, `redis:7-alpine`, `api`, `web`, `caddy` (`@sse path_regexp ^/api/.+/events$` with `flush_interval -1` and `respond /api/internal/* 403`).
   - Attach to external network `app-net` shared with `hermes-bundle/compose.yaml`.
6. **Automation parity:** add `Taskfile.yml` and call the same verification steps in `.github/workflows/ci.yml`.

## 2. Minimal `tools/export_openapi.py`

```python
"""Deterministically export OpenAPI 3.1 JSON from FastAPI without starting a server."""
import json
from pathlib import Path

from <python_package>.main import app

OUT = Path(__file__).resolve().parent.parent / "openapi.json"
spec = app.openapi()
OUT.write_text(
    json.dumps(spec, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
    encoding="utf-8",
)
print(f"Exported {OUT} ({len(spec.get('paths', {}))} paths)")
```

## 3. Reference `Taskfile.yml`

```yaml
version: "3"

tasks:
  contract:export:
    desc: Export canonical openapi.json from FastAPI Pydantic schemas
    cmds:
      - uv run --directory apps/api python ../../tools/export_openapi.py

  contract:sync:
    desc: Generate typed TypeScript SDK from local openapi.json
    cmds:
      - npm --prefix apps/web run sync:api

  contract:check:
    desc: Fail if openapi.json or generated TS SDK has uncommitted drift
    deps: [contract:export, contract:sync]
    cmds:
      - git diff --exit-code openapi.json apps/web/src/client

  test:api:
    desc: Lint and test FastAPI backend including Schemathesis contract fuzzing
    dir: apps/api
    cmds:
      - uv run ruff check .
      - uv run pytest -v

  test:web:
    desc: Type-check and SSR-build SvelteKit PWA
    dir: apps/web
    cmds:
      - npm run check
      - npm run build

  hermes:check:
    desc: Validate Hermes profile project.json and dry-run render
    vars:
      AGENT: '{{.AGENT | default "real-estate-agent"}}'
      AFW: '{{.AFW | default "../hermes-bundle/workspace/agent-factory-wizard/scripts"}}'
    cmds:
      - python "{{.AFW}}/validate.py" "{{.AGENT}}"
      - python "{{.AFW}}/render.py" "{{.AGENT}}" --draft

  ci:
    desc: Run all local and CI quality gates
    cmds:
      - task: contract:check
      - task: test:api
      - task: test:web
      - task: hermes:check

  dev:up:
    desc: Build OCI images and start full local DEV stack on app-net
    cmds:
      - podman compose -f infra/compose.dev.yml up -d --build
      - podman exec <api_container> alembic upgrade head
```

## 4. Platform-Specific Constraints (Windows Podman WSL2 -> OCI ARM64)

- **Windows `podman cp`:** Podman client on Windows rejects `C:\...` paths; transfer files into containers via stdin/tar streams (`Get-Content -Raw ... | podman exec -i ...`).
- **Hermes storage boundary:** keep persistent factory state and profiles inside named volume `HERMES_HOME=/opt/data` (ext4 inside Podman VM), not inside Windows host bind-mounts (`9p`).
- **Architecture mismatch (`x86_64` -> `ARM64`):** local Windows Podman builds `linux/amd64` by default, while OCI Ampere A1 runs `linux/arm64`. Build remote DEV images with `podman build --platform linux/arm64` (or in ARM64 CI) and tag with SemVer + Git SHA.
- **Private ops channel:** use Tailscale sidecar (`TS_SOCKS5_SERVER: 127.0.0.1:1055`) for `ssh hermes-oci` / `pyinfra` and never expose Hermes Dashboard (`:9119`) or `/internal/ingestion/*` publicly via Caddy.
