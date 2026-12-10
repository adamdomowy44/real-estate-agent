---
name: openpencil-svelte-tabler
description: >-
  Inspect Szablon A mobile PWA and Admin App screens in
  OpenPencil/exports/real-estate-ui.op through the openpencil-live MCP server
  and translate them into SvelteKit 2 + Svelte 5 + @tabler/core@1.7.5 views in
  apps/web/ wired to the generated @hey-api/openapi-ts SDK. Use when
  implementing, refining, or auditing UI screens, layouts, components, or UX
  states for real-estate-agent.
---

# OpenPencil to SvelteKit + Tabler Workflow

Translate the canonical OpenPencil canvas (`OpenPencil/exports/real-estate-ui.op`) into contract-accurate SvelteKit 2 + Svelte 5 + Tabler 1.7.5 views without parsing raw `.op` JSON files directly.

Combine this skill with `.agents/skills/tabler/SKILL.md` for verified Tabler 1.7.5 CSS classes and `OpenPencil/screen-map.json` for screen-to-route/`operationId` mapping.

## 1. Inspecting Mockups via `openpencil-live` MCP

Never read `OpenPencil/exports/real-estate-ui.op` directly with file tools (560 KB JSON). Always use the `openpencil-live` MCP server:

1. Load the canonical canvas if not already open:
   - `open_document` with `/workspace/exports/real-estate-ui.op` (bind-mounted by `OpenPencil/compose.yaml` to `real-estate-agent/OpenPencil/exports/`).
2. Inspect structure and tokens:
   - `get_document_info`, `list_pages`, `get_variables` (Light/Dark tokens `$primary`, `$surface`, `$text`, `$outline`, `$danger`, `$warning`, `$success`).
3. Locate target screens by layer convention:
   - Mobile PWA (`390×844`): `find_node_by_name` matching `TabBar/<Ekran>/<Komponent>` (`R0.1–R4.6`).
   - Admin App (`1440×900` + `390×844` fallback): `find_node_by_name` matching `Admin/<Ekran>/<Komponent>` (`A1.1–A1.3`).
4. Read hierarchy and visual layout:
   - `read_nodes` / `get_node_children` + `snapshot_layout` (and `get_screenshot` when verifying visual fidelity).
5. Validate canvas integrity before coding:
   - `lint_document` — report layout/navigation issues before copying broken structure into code.

## 2. Shell & Navigation Architecture (`apps/web/`)

- **Auth (`R0.1` / `SCR-01`):** Full-screen layout without `TabBar` (`/invite/[token]`, `/login`, `/reset-password`).
- **Owner PWA (`R1.1–R4.6`):** Fixed 4-tab bottom navigation (`Oferty`, `Shortlista`, `Wyszukiwania`, `Więcej`) with max 3-level drill-down (`Lista → Szczegóły → Edycja`).
  - Enforce `hide_tabbar_on_edit: true` on edit screens (`R1.5` Triage, `R3.2` Kreator 3-krokowy).
  - Reserve `env(safe-area-inset-bottom)` + `viewport-fit=cover` on fixed bottom `TabBar` and `ToastHost`.
- **Admin App (`/admin/*`, `A1.1–A1.3`):** Separate `AdminShell` (desktop sidebar + topbar, no `TabBar`), gated strictly by `PlatformAdmin` (`ROL-01`); return `403` state (`S5`) for other roles.

## 3. Translation Rules (OpenPencil → Svelte 5 + Tabler 1.7.5)

1. **Contract-first data layer:** Call only generated functions/types from `apps/web/src/client/` (`npm run sync:api` from `openapi.json`) and `ResourceStream` (`src/lib/api/sse.svelte.ts`) for live 4-stage scan steppers (`R3.5`). Zero raw `fetch()` in components.
2. **Verified Tabler classes only:** Consult `.agents/skills/tabler/llms.txt` and `.agents/skills/tabler/docs/ui/...` before writing markup. Load `@tabler/core/dist/js/tabler.min.js` only inside `onMount()` in `+layout.svelte` (SSR-safe).
3. **Mobile ergonomics & WCAG 2.2 AA:**
   - All triage and primary touch controls `>= 48×48 px`.
   - Use `.modal-fullscreen-sm-down` for mobile overlays/modals (`R1.2` Offcanvas filtrów `0 RPM`, `R1.3` Asystent Prompt Chips, `R3.3` Location & Street Picker TERYT).
   - Pair desktop `.table-responsive.d-none.d-md-block` with mobile `.list-group.list-group-flush.d-md-none` (e.g., `sources[]` table on `R1.4` and Admin tables on `A1.1`/`A1.2`).
4. **All 7 mandatory UX states per screen (`S1-S5` + PWA/SSE):**
   - `Loading`: `.placeholder-glow` skeletons + `.btn-loading` on mutations.
   - `Populated`: domain data cards/lists/datagrids.
   - `Empty`: `.empty` (Inbox Zero on `R1.1`, empty shortlist on `R2.1`, no alerts on `A1.1`).
   - `Error`: map FastAPI `422` `detail[].loc` to `.is-invalid` + `aria-invalid="true"` + `.invalid-feedback` (`aria-describedby`) + focus first invalid field; handle `403`, `409`, `410` (expired invite).
   - `Destructive`: `.modal` with `.modal-status.bg-danger` + explicit confirmation (`R4.5` Reset historii `confirm=true`, `A1.3` ZIP `restore` / RODO deactivation).
   - `Degraded/Partial`: partial sources (`3/7`) and LLM failover (`MOD-02`) — banner with scope of the degradation.
   - `Offline/Reconnecting`: PWA offline + SSE reconnect with `Last-Event-ID` replay indicator.
5. **PWA Service Worker (`apps/web/src/service-worker.ts`):**
   - Always bypass `/api/*` and `text/event-stream` (SSE).
   - Implement `push` and `notificationclick` deep-link handlers for VAPID Web Push (`R4.2`, `R4.6` iOS `standalone` Soft-Prompt).
6. **Zero prototype leakage:** Keep `UxScenarioBar` and `X-Proto-*` interceptors behind `import.meta.env.DEV`.

## 4. Verification Checklist

- [ ] `openpencil-live` `lint_document` checked for target screens.
- [ ] `npm run sync:api` executed if `openapi.json` changed.
- [ ] `cd apps/web; npm run check` passes with zero Svelte/TypeScript errors.
- [ ] `cd apps/web; npm run build` succeeds (SSR-safe, no top-level `document`/`window` imports).
- [ ] All 7 UX states verified on both `390×844` (mobile PWA) and `1440×900` (`/admin`), and every `SCR` is mapped in `OpenPencil/screen-map.json` to an existing route and `operationId`.
