---
name: tabler-openapi-prototype
description: >-
  Build local, offline-ready UX prototypes and production SvelteKit frontends with Tabler
  (@tabler/core 1.7.5, Bootstrap 5) directly from MyFastApi OpenAPI 3.1 (JSON Schema 2020-12)
  specifications. Use when designing or implementing public high-interactivity web apps,
  dashboards, CRUD screens, forms, detail views, or webhook logs backed by MyFastApi
  (TinyDBRepository + ScenarioMiddleware), generated @hey-api/openapi-ts SDKs, or offline
  mock layers.
---

# Tabler UX/UI Prototyping & SvelteKit Production Path on OpenAPI 3.1

Build interactive, contract-accurate **Tabler (`@tabler/core@1.7.5`)** interfaces from **MyFastApi OpenAPI 3.1** specifications with zero guessed CSS classes and zero UI rewrite between UX prototyping and production.

---

## 1. Offline-First Documentation (No Guessing, No Network)

All Tabler documentation is stored locally inside this skill directory. Never fetch `https://docs.tabler.io` during prototyping or implementation — read local files instead:

- **Component & class index:** `llms.txt` (read first to verify exact class names and find the right doc path).
- **SvelteKit integration guide:** `docs/ui/getting-started/frameworks/sveltekit.md` (mandatory reference for SSR-safe loading of `tabler.min.js`).
- **Per-component markup:** `docs/<path>.md` (171 local Markdown files with exact copy-ready HTML examples):
  - Layouts: `docs/ui/layout/page-layouts.md`, `docs/ui/layout/navbars.md`, `docs/ui/layout/page-headers.md`
  - Core UI: `docs/ui/components/card.md`, `docs/ui/components/table.md`, `docs/ui/components/datagrid.md`, `docs/ui/components/modal.md`, `docs/ui/components/offcanvas.md`, `docs/ui/components/empty.md`, `docs/ui/components/placeholder.md`, `docs/ui/components/pagination.md`, `docs/ui/components/status.md`, `docs/ui/components/toast.md`, `docs/ui/components/alert.md`
  - Forms & validation: `docs/ui/forms/elements.md`, `docs/ui/forms/validation.md`, `docs/ui/forms/select-group.md`, `docs/ui/forms/number-input.md`
  - Theming: `docs/ui/getting-started/color-modes.md`, `docs/ui/getting-started/customize.md`

### Local Asset & SvelteKit SSR Rules

1. **Prefer installed `@tabler/core` package** in SvelteKit / Vite apps:
   - Install with `pnpm add @tabler/core` (or `npm install @tabler/core`).
   - Import CSS globally in `src/app.css` (`@import '@tabler/core/dist/css/tabler.min.css';`) or customize via SCSS (`@use '@tabler/core/scss/tabler';`).
   - **SSR-safe JS loading (SvelteKit):** `tabler.min.js` accesses `document`. Always load it dynamically inside `onMount()` in `src/routes/+layout.svelte` (`onMount(() => { import('@tabler/core/dist/js/tabler.min.js'); });`) — never import it at module top level during SSR.
   - Only fall back to jsDelivr CDN (`@tabler/core@1.7.5`) when explicitly building a single standalone static HTML file.
2. **Never double-load Bootstrap JS:** `tabler.min.js` already bundles Bootstrap 5 JavaScript. Loading `bootstrap.bundle.js` alongside it duplicates `data-bs-toggle` handlers and breaks modals, offcanvas, and dropdowns.
3. **Only use verified classes** from `llms.txt`, `docs/**/*.md`, or Bootstrap 5 utilities. Never invent `tabler-*` class names.

---

## 2. Prototyping & Production Workflow: MyFastApi OpenAPI 3.1 -> Tabler + SvelteKit

Follow this exact sequence whenever given an OpenAPI 3.1 (`openapi: 3.1.0` / `3.1.1`) contract (live `http://localhost:8000/openapi.json` from `MyFastApi` or static `openapi.json`/`openapi.yaml`):

1. **Parse the OpenAPI 3.1 contract (JSON Schema Draft 2020-12 & Pydantic v2):**
   - Extract `tags` (primary navigation items), `paths` (screens, actions, and `text/event-stream` SSE streams like `GET /{resource}/events`), `webhooks` (optional event/activity views), `components.schemas` (fields, SSE event envelopes `<Resource>Event`, nullable shapes both `type: ["T", "null"]` and Pydantic v2 `anyOf: [{"type": "T"}, {"type": "null"}]`, `format`, `required`, `enum`, `const`, `examples`, `contentMediaType`, `readOnly`, `writeOnly`, `oneOf`/`anyOf`/`discriminator`), `MyFastApi` query parameters (`<field>`, `_ne`, `_gt`/`_gte`/`_lt`/`_lte`, `_like`, `_sort`, `_order`, `_start`, `_limit`), response headers (`X-Total-Count`), and error schemas (`HTTPValidationError` `422`, `ErrorResponse` `401`/`403`/`404`/`409`/`500`).
2. **Generate the typed client (Contract-First — Zero Raw `fetch`):**
   - Generate TypeScript types, fetch SDK, Zod validators, and TanStack Query options from `/openapi.json` via `@hey-api/openapi-ts` into `src/client/`.
   - **Transport isolation rule:** UI components MUST call generated SDK / `@tanstack/svelte-query` functions from `src/client/` and never hardcode backend URLs or raw `fetch()` calls.
3. **Design the information architecture:**
   - Map `tags` to `<aside class="navbar navbar-vertical navbar-expand-lg">` (back-office/app shell) or top `.navbar` (public web apps).
   - Keep every screen inside `.page` -> `.page-wrapper` -> `.page-header` (`.page-pretitle`, `.page-title`, `.btn-list` actions) -> `.page-body` -> `.container-xl` (or `.container-fluid` for wide data tables).
4. **Map endpoints and schemas deterministically:**
   - Read `references/openapi-mapping.md` for the complete OpenAPI 3.1, `MyFastApi` query/error, JSON Schema 2020-12, `webhooks`, and SvelteKit + Tabler mapping rules.
   - Always check the corresponding local file in `docs/ui/.../*.md` before writing markup for any component.
5. **Cover all 5 mandatory UX states per screen:**
   - **Loading:** `.placeholder-glow` skeleton rows/cards matching real layout height (and `.btn-loading` on in-flight mutations).
   - **Populated:** `.table-responsive` + `.card-table` (lists) or `.datagrid` (details).
   - **Empty:** `.empty` with clear title, subtitle, and primary CTA button.
   - **Validation error (`422`/`400`):** Map FastAPI `detail[].loc` entries to `.is-invalid`, `aria-invalid="true"`, `.invalid-feedback` linked via `aria-describedby`, moving focus to the first invalid field on submit.
   - **Destructive confirmation (`DELETE`):** `.modal` with `.modal-status.bg-danger`, explicit resource name, and `.toast` / `.alert` feedback after completion.
6. **Wire live stateful prototyping (with dev-only UX switcher):**
   - Read `references/local-mocking.md`. Default to **Mode A (Live Stateful `MyFastApi` + `ScenarioMiddleware`)**, injecting `X-Proto-*` headers via the generated SDK interceptor only inside `if (import.meta.env.DEV)` so production builds tree-shake all prototype controls cleanly.

---

## 3. Page Skeleton & Core Tabler Rules

```html
<div class="page">
  <aside class="navbar navbar-vertical navbar-expand-lg" data-bs-theme="dark">
    <!-- OpenAPI tags mapped to navigation items -->
  </aside>
  <div class="page-wrapper">
    <div class="page-header d-print-none">
      <div class="container-xl">
        <div class="row g-2 align-items-center">
          <div class="col">
            <div class="page-pretitle">Resource Group</div>
            <h2 class="page-title">Resource List</h2>
          </div>
          <div class="col-auto ms-auto d-print-none">
            <div class="btn-list">
              <!-- Primary CTA (POST) -->
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="page-body">
      <div class="container-xl">
        <div class="row row-deck row-cards">
          <!-- Cards, tables, datagrids -->
        </div>
      </div>
    </div>
    <footer class="footer footer-transparent d-print-none">
      <div class="container-xl"><!-- App footer; dev-only UX scenario bar mounts separately --></div>
    </footer>
  </div>
</div>
```

### Consistency, Accessibility & Production Guardrails

- **Component-first:** Use Tabler components and Bootstrap 5 utilities (`mb-3`, `text-secondary`, `fw-bold`) before writing custom CSS.
- **Grouping wrappers:** Wrap groups of buttons, badges, avatars, or tags in `.btn-list`, `.badge-list`, `.avatar-list`, or `.tag-list`.
- **Icons:** Inline SVG from Tabler Icons (`@tabler/icons-svelte` or inline SVG) with class `icon` (plus `icon-sm`, `icon-md`, `icon-lg`). Put the icon before text inside buttons/links; add `aria-hidden="true"` on decorative icons and `aria-label` on icon-only buttons.
- **Interactive data API:** Use `data-bs-toggle`, `data-bs-target`, `data-bs-dismiss`. Use `tabler.Modal` / `tabler.Offcanvas` / `tabler.Toast` inside client-only lifecycle hooks (`onMount` / `$effect`) for programmatic control.
- **Colour modes:** Toggle `data-bs-theme="light" | "dark" | "auto"` on `<html>`. Support base palette and radius overrides via `data-bs-theme-base`, `data-bs-theme-primary`, `data-bs-theme-radius`.
- **Validation accessibility:** Never rely on color alone. Pair `.is-invalid` with `aria-invalid="true"` and `<div class="invalid-feedback" id="...">` referenced by `aria-describedby`. Validate on blur/submit, not on every keystroke.
- **Mobile & PWA guardrails:** Pair desktop `.table-responsive.d-none.d-md-block` with mobile `.list-group.list-group-flush.d-md-none` for `>= 4`-column tables, use `.modal-fullscreen-sm-down` on form modals, keep `viewport-fit=cover` + `env(safe-area-inset-bottom)` on fixed bottom UI (`ToastHost`), bypass `/api/*` and `text/event-stream` (SSE) in `src/service-worker.ts`, and add a bottom navigation bar only once main top-level views exceed 2.
- **Zero prototype leakage into production:** Wrap `UxScenarioBar` and `X-Proto-*` request interceptors behind `import.meta.env.DEV` so production bundles contain zero mock/scenario code.

---

## 4. Bundled References

- `references/openapi-mapping.md` — Deterministic mapping from `MyFastApi` OpenAPI 3.1 paths, `json-server` query parameters, Pydantic v2 JSON Schema 2020-12 types, and FastAPI error payloads to Tabler 1.7.5 + SvelteKit components.
- `references/local-mocking.md` — Live stateful `MyFastApi` (`TinyDBRepository` + `ScenarioMiddleware`) setup, `@hey-api/openapi-ts` client sync, dev-only UX State Switcher, plus offline `mock-api.js` and Prism fallback modes.
- `SKILL.upstream.md` — Untouched upstream Tabler skill snapshot (`v1.7.5`) for reference and diffing.
