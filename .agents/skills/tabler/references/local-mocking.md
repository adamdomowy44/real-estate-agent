# Local OpenAPI 3.1 Prototyping & Scenario Testing for Tabler + SvelteKit

Choose the prototyping backend mode that matches your workflow. **Mode A (`MyFastApi`)** is the default for the `MyFramework` starter kit because it provides real stateful CRUD, strict Pydantic v2 validation, and live UX scenario simulation without duplicating mocks.

---

## Mode A (Default / Recommended): Live Stateful `MyFastApi` (`TinyDBRepository` + `ScenarioMiddleware`)

Best for day-to-day UX prototyping and seamless transition to production. Runs real FastAPI + Pydantic v2 + TinyDB locally while simulating every edge UX state on demand.

### 1. Start `MyFastApi` in prototype mode

```powershell
$env:APP_ENV="prototype"
$env:DB_PATH="db_scenario_a.json"
uvicorn main:app --reload --port 8000
```

- **Live OpenAPI 3.1 contract:** `http://localhost:8000/openapi.json`
- **CORS:** `MyFastApi` exposes `X-Total-Count` and `X-Proto-Active-Scenario` and allows `X-Proto-*` headers.
- **Multiple UX datasets:** Swap `DB_PATH` (`db_empty.json`, `db_demo.json`, `db_long_text.json`) to switch realistic seeded datasets without altering code.

### 2. Generate the typed SvelteKit SDK from `/openapi.json`

Run `@hey-api/openapi-ts` whenever `schemas.py` changes:

```shell
pnpm exec openapi-ts -i http://localhost:8000/openapi.json -o ./src/client
```

Point the generated client at `VITE_API_BASE_URL` (default `http://localhost:8000`). Graduating from prototype to staging/production is a configuration change (`VITE_API_BASE_URL` + swapping `TinyDBRepository` -> `AsyncSQLAlchemyRepository` on the backend) with zero UI rewrite.

### 3. Force UX edge states via `ScenarioMiddleware` headers

Attach a dev-only request interceptor (`if (import.meta.env.DEV)`) to the generated `@hey-api/openapi-ts` client to inject `X-Proto-*` headers from the UX State Switcher toolbar:

| Header | Optional Query Equivalent | Effect |
| :--- | :--- | :--- |
| `X-Proto-Scenario: normal` | `_proto_scenario=normal` | Normal stateful `TinyDBRepository` execution |
| `X-Proto-Scenario: slow` | `_proto_scenario=slow` | Delays request (`1200ms` default) to verify `.placeholder-glow` and `.btn-loading` |
| `X-Proto-Delay: <ms>` | `_proto_delay=<ms>` | Custom latency in milliseconds (capped at `10000ms`) |
| `X-Proto-Scenario: empty` | `_proto_scenario=empty` | Returns `200 []` + `X-Total-Count: 0` on `GET` without wiping `db.json` |
| `X-Proto-Scenario: 422` + `X-Proto-Error-Field: <field>` | `_proto_status=422&_proto_error_field=<field>` | Returns FastAPI `HTTPValidationError` targeting `<field>` to test `.is-invalid` + ARIA |
| `X-Proto-Force-Status: 401\|403\|404\|409\|500` | `_proto_status=500` | Returns `ErrorResponse` (`{"detail": "..."}`) to test error states |

- `/openapi.json`, `/docs`, `/redoc`, and `/health` are automatically bypassed by `ScenarioMiddleware`.
- `_proto_*` query parameters are stripped by the ASGI middleware before hitting `CRUDRouter`'s `extra="forbid"` validator.
- **SSE (`GET /{resource}/events`):** `ScenarioMiddleware` is pure ASGI (zero response buffering). `X-Proto-Scenario: empty` does not break active SSE streams, while `_proto_status=401|403|500` on the `EventSource` URL lets reviewers test `Reconnecting` and `Offline` `.status` indicators interactively.
- On production (`APP_ENV=production`), `ScenarioMiddleware` is not mounted and all `X-Proto-*` headers are ignored.

---

## Mode B: Zero-Dependency In-Browser Mock (`mock-api.js`) — Offline Standalone Exports

Use when a static prototype must be shared as a self-contained folder/ZIP with reviewers who have no Python or Node.js runtime.

### Design Rules

1. **Match the generated SDK interface:** Expose the same async client methods (`list`, `get`, `create`, `replace`, `patch`, `remove`) so screens stay decoupled.
2. **Seed from OpenAPI 3.1 examples:** Populate the initial in-memory store strictly from `examples[]`, `default`, and `const` keywords in `openapi.json` (minimum 5–10 realistic records for pagination, sorting, and filtering).
3. **Stateful CRUD + reset:** Persist mutations in `sessionStorage` or `localStorage` under a contract-versioned key (`tabler-proto:<api-title>:<version>`) and provide a "Reset mock data" button in the prototype toolbar.
4. **FastAPI-aligned `422` validation:** Return `{"detail": [{"loc": ["body", "<field>"], "msg": "...", "type": "value_error"}]}` on schema violations so `.is-invalid` and `.invalid-feedback` behave identically to `MyFastApi`.

---

## Mode C: Stateless Local Mock Server (`@stoplight/prism-cli` v5+) — Fallback Without Python

Use only when prototyping against an external OpenAPI 3.1 file before a `MyFastApi` backend exists:

```shell
npx @stoplight/prism-cli@^5 mock ./openapi.yaml --port 4010 --dynamic --cors
```

- Use Prism's `Prefer: code=422`, `Prefer: code=500`, or `Prefer: example=emptyList` headers for error testing.
- Note: Prism is stateless (mutations are not persisted, uniqueness `409` is not enforced, and top-level `webhooks` are not served as HTTP routes).

---

## Dev-Only Prototype UX State Switcher (SvelteKit Guardrail)

Mount a subtle, non-intrusive `UxScenarioBar.svelte` toolbar in `src/routes/+layout.svelte` **strictly guarded by `import.meta.env.DEV`** so Vite tree-shakes it completely out of production builds:

- **Scenario selector:** `Normal` | `Empty (0 items)` | `Slow (1200ms loading)` | `Validation Error (422)` | `Conflict (409)` | `Unauthorized (401)` | `Server Error (500)` -> sets active `X-Proto-Scenario` header on the generated SDK client and invalidates active TanStack Query caches.
- **Target validation field:** Optional input for `X-Proto-Error-Field` when `422` is selected.
- **Theme switcher:** `Light` | `Dark` | `Auto` (`data-bs-theme` on `<html>`).
- **URL query overrides:** Support `?scenario=empty`, `?scenario=500`, `?delay=800` on frontend routes so UX reviewers can share direct links to any edge state.
- **Viewport check:** Verify `.table-responsive` horizontal scroll and `.modal`/`.offcanvas` scrollability across desktop and mobile breakpoints.
