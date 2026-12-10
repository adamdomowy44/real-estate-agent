# Day-0 Bootstrap & Automation Reference (`mdae-vertical-slice-devops`)

## 1. Day-0 Repository Hygiene Checklist

Execute once before starting `SL-01` on any new or migrated project:

1. **Single OpenAPI generation path:** archive any hand-written `openapi.json` to `docs/archive/`, and generate root `openapi.json` exclusively from FastAPI (`tools/export_openapi.py`).
2. **Offline TS SDK config (`apps/web/openapi-ts.config.ts`):**
   - Set `input: '../../openapi.json'` (local file, never live `http://localhost:8000/openapi.json`).
   - Set `output.path: 'src/client'` (align with `AGENTS.md` and UI skills).
3. **Multi-page `CASE-LLM` initialization:** ensure `docs/arch/<app>.case.json` has dedicated pages (`P0` TOC, `P1` use-cases, `P2` scope-c4, `P3` domain-pydantic, `P4` api-openapi, `P5` hatchet-orchestration-topology, `P6+` activity flows) and passes `run_diagnostics` with `0` cycles and `0` orphans.
4. **Shared Hatchet Platform (`$UNITY_PLATFORM_DIR/hatchet-bundle`, default from `Taskfile` var):** isolate `hatchet-lite` (`:8888` Tailscale Serve, `:7077` gRPC), dedicated `hatchet-postgres` (`SKIP LOCKED`), and `hatchet-tailscale` in `hatchet-bundle`, exposing private network `hatchet-net`.
5. **Deterministic DEV Compose (`infra/compose.dev.yml`):**
   - Build images via `Containerfile.api` (shared by `api` and `worker`) and `Containerfile.web` (zero runtime `pip install`).
   Ensure `postgres:16-alpine` (domain DB with RLS/`pg_trgm`), `redis:7-alpine`, `api`, `worker`, `web`, `caddy` (`@sse path_regexp ^/api/.+/events$` with `flush_interval -1`; never proxy Hatchet `:8888`/`:7077`) are defined, and `api`/`worker` read secrets from `apps/api/.env` via `env_file` with `DB_BACKEND=postgres` (TinyDB only for `APP_ENV=prototype`).
   - Attach `api` and `worker` to external network `hatchet-net` created by `hatchet-bundle/compose.yaml`.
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

  worker:dev:
    desc: Run local Hatchet Python worker connected to hatchet-bundle
    cmds:
      - uv run --directory apps/api python -m real_estate_agent.workflows.worker_main

  ci:
    desc: Run all local and CI quality gates
    cmds:
      - task: contract:check
      - task: test:api
      - task: test:web
      - task: docs:check
      - task: requirements:check
      - task: sensitive:check
      - task: status:check
      - task: security:check

  dev:up:
    desc: Build OCI images, start full local DEV stack on hatchet-net, and migrate
    cmds:
      - podman compose -f infra/compose.dev.yml up -d --build
      - task: dev:migrate

  dev:migrate:
    desc: Apply Alembic migrations inside the DEV stack
    cmds:
      - podman compose -f infra/compose.dev.yml run --rm api alembic upgrade head
```

## 4. Platform-Specific Constraints (Windows Podman WSL2 -> OCI ARM64)

- **Windows `podman cp`:** Podman client on Windows rejects `C:\...` paths; transfer files into containers via stdin/tar streams (`Get-Content -Raw ... | podman exec -i ...`).
- **Database isolation (`DEC-05`):** keep Hatchet queue state in dedicated named volume `hatchet-pgdata` inside `hatchet-bundle` (`ext4` in Podman VM), strictly separated from domain `rea-postgres` (`real_estate_agent` RLS).
- **Architecture mismatch (`x86_64` -> `ARM64`):** local Windows Podman builds `linux/amd64` by default, while OCI Ampere A1 runs `linux/arm64`. Build remote DEV images with `podman build --platform linux/arm64` (or in ARM64 CI) and tag with SemVer + Git SHA.
- **Private ops channel:** use `hatchet-tailscale` (`tailscale/serve.json`) for private operator access to Hatchet UI (`:8888`) and never expose `:8888` or gRPC `:7077` publicly via Caddy.
