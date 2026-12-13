---
name: openpencil-svelte-tabler
description: >-
  Inspect Szablon A mobile PWA and Admin App screens in
  OpenPencil/exports/real-estate-ui.op through the openpencil-live MCP server
  and translate them into SvelteKit 2 + Svelte 5 + @tabler/core@1.7.5 views in
  apps/web/ wired to the generated @hey-api/openapi-ts SDK.
---

# OpenPencil → SvelteKit + Tabler (`real-estate-agent`)

1. Inspect Szablon A screens via `openpencil-live` MCP (`open_document /workspace/exports/real-estate-ui.op`). Never read raw `.op` JSON directly.
2. Implement all 7 mandatory UX states (`loading`, `populated`, `empty`, `error`, `destructive`, `degraded`, `offline`) using the shared components from `$lib/components/ux` (`DataView`, `FormView`, `ActionConfirm`, `ConnectionBadge`, `UX_STATES`), not ad-hoc markup (`ADR-Unity-007`, `ADR-Unity-009`).
3. `OpenPencil/screen-map.json` is code-first documentation (`v0.6`, `ADR-Unity-009`): `openpencilNode` is optional, there is no `[PENDING]` state, and `task screens:check` fails on any route/`operationId`/state mismatch.
4. Enforce `>=48×48 px` touch targets on mobile (`390×844`), `env(safe-area-inset-bottom)` + `viewport-fit=cover`, `.modal-fullscreen-sm-down`, and bypass `/api/*` + SSE in `apps/web/src/service-worker.ts`.
5. Consume backend routes strictly via generated `apps/web/src/client/` (`task contract:sync`) and `ResourceStream` (`src/lib/api/sse.svelte.ts`). Keep `UxScenarioBar` and `X-Proto-*` behind `import.meta.env.DEV`.
6. Verify with `task quick`, `task screens:check`, and `task test:web:e2e`.
