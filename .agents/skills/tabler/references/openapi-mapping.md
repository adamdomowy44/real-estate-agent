# OpenAPI 3.1 (MyFastApi / JSON Schema 2020-12) -> Tabler 1.7.5 & SvelteKit Mapping Reference

Use this reference to translate **MyFastApi OpenAPI 3.1** contracts (`openapi: 3.1.0` / `3.1.1`) into consistent **Tabler 1.7.5** screens and **SvelteKit (Svelte 5 + `@hey-api/openapi-ts` + `@tanstack/svelte-query`)** components. Before writing HTML for any listed component, inspect its local documentation file under `docs/`.

---

## 1. HTTP Operations & Webhooks -> Screens, Containers & Query Hooks

| OpenAPI 3.1 Construct | UX Pattern | Tabler Components & Classes | SvelteKit / Query Layer | Local Doc |
| :--- | :--- | :--- | :--- | :--- |
| `GET /resources` (+ `X-Total-Count`) | Index / list view | `.card`, `.card-header` (filters), desktop `.table-responsive.d-none.d-md-block` (`.table.card-table.table-vcenter`) + mobile `.list-group.list-group-flush.d-md-none` (`<768px`), `.card-footer` + `.pagination` | `createQuery` using generated `*ListItemsOptions`; read `X-Total-Count` response header for pagination total | `docs/ui/components/table.md`, `docs/ui/components/list-group.md`, `docs/ui/components/pagination.md` |
| `GET /resources/{id}` | Detail view / inspector | `.breadcrumb`, `.card`, `.datagrid` (`.datagrid-item`, `.datagrid-title`, `.datagrid-content`), `.status`, `.badge` | `createQuery` using generated `*GetItemOptions` (or SSR `+page.ts` load for public SEO detail pages) | `docs/ui/components/datagrid.md`, `docs/ui/components/breadcrumb.md` |
| `POST /resources` | Create flow | Primary `.btn.btn-primary` in `.page-header` opening `.modal.modal-blur` (`.modal-dialog.modal-lg.modal-fullscreen-sm-down`) or `.offcanvas.offcanvas-end` (multi-section form) or dedicated route | `createMutation` -> invalidate resource list query key -> show `.toast` | `docs/ui/components/modal.md`, `docs/ui/components/offcanvas.md` |
| `PUT` / `PATCH /resources/{id}` | Edit flow | Same form structure as `POST`, pre-filled from `GET /resources/{id}`, honoring `readOnly` fields (`id`, `created_at`, `updated_at`) as disabled/plain text | `createMutation` -> optimistic update or invalidate list + detail query keys | `docs/ui/forms/elements.md`, `docs/ui/forms/fieldset.md` |
| `DELETE /resources/{id}` | Destructive action | `.modal.modal-sm` with `.modal-status.bg-danger`, resource identifier in body, `.btn.btn-danger` confirm | `createMutation` -> invalidate list query key -> show `.toast` | `docs/ui/components/modal.md` |
| `POST /resources/{id}/<action>` | State transition / RPC | `.btn-list` or row `.dropdown` action with `.btn-loading` while pending + `.toast` result | `createMutation` targeting custom action endpoint | `docs/ui/components/button.md`, `docs/ui/components/dropdown.md`, `docs/ui/components/toast.md` |
| `GET /resources/events` (`text/event-stream`, `<Resource>Event`) | Real-time SSE stream | `.status.status-green` + `.status-dot.status-dot-animated` (`Live`) / `.status-yellow` (`Reconnecting`) / `.status-red` (`Offline`), `.toast` notifications, or `.timeline` live feed | Client-only `EventSource` in `onMount()` with cleanup, `Last-Event-ID` reconnect, and `queryClient.invalidateQueries()` on `created`/`updated`/`deleted` | `docs/ui/components/status.md`, `docs/ui/components/timeline.md`, `docs/ui/components/toast.md` |
| `webhooks.<eventName>` | Event / delivery log | `.timeline` or `.table` of deliveries + `.card-code` payload preview + `.status` delivery badge | Read-only delivery log query or live SSE/WebSocket feed | `docs/ui/components/timeline.md`, `docs/ui/components/card.md` |

---

## 2. Query Parameters (`MyFastApi` / `json-server` & Standard REST) -> Filter & Toolbar Controls

`MyFastApi` (`CRUDRouter`) automatically generates strict query parameters (`extra="forbid"`) for every scalar field in `response_schema`. Map them deterministically and omit empty values so unknown or blank keys are never sent.

| Parameter Pattern | Tabler Control | Behavior | Local Doc |
| :--- | :--- | :--- | :--- |
| `<field>_like` (or `q`, `search`, `query`) | `.input-icon` with search SVG + `.form-control` | Debounced (`300ms`) case-insensitive substring search; resets `_start=0` | `docs/ui/forms/elements.md` |
| `<field>=val` / `<field>_ne=val` (`enum` or `bool`) | `.form-select`, `.nav-segmented` (`<= 4` values), or `.form-check.form-switch` | Exact match or exclusion filter; resets `_start=0` | `docs/ui/components/segmented-control.md` |
| `<field>_gt`, `_gte`, `_lt`, `_lte` (`int`, `float`, `Decimal`) | Paired `.input-group` min/max numeric inputs | Numeric range filter; send `Decimal` as canonical string | `docs/ui/forms/number-input.md` |
| `<field>_gt`, `_gte`, `_lt`, `_lte` (`date` / `date-time`) | Paired `<input type="date" class="form-control">` or Tabler Date Picker | Range filter; serialize `datetime` in ISO-8601 UTC (`Z` / `+00:00`) | `docs/ui/plugins/date-picker.md` |
| `_sort` + `_order=asc\|desc` (or `sort`, `orderBy`, `direction`) | `.table-sort` column headers or `.form-select` | Bound strictly to OpenAPI `_sort` enum values | `docs/ui/components/table.md` |
| `_start` + `_limit` + `X-Total-Count` header (or `page`, `offset`, `cursor`) | `.pagination` inside `.card-footer` with "Showing X to Y of Z" counter | Compute `pageCount = Math.ceil(total / limit)` from `X-Total-Count` | `docs/ui/components/pagination.md` |
| Active filter chips | `.tag-list` + `.tag` with dismiss button | Sync active filters with URL query string (`$page.url.searchParams`) for shareable links | `docs/ui/components/tag.md` |

---

## 3. OpenAPI 3.1 Schema Types (JSON Schema 2020-12 & Pydantic v2) -> Form Controls & Display Cells

| JSON Schema 2020-12 / Pydantic v2 Construct | Form Input (Write) | Table / Datagrid Cell (Read) | Local Doc |
| :--- | :--- | :--- | :--- |
| `type: "string"` | `<input type="text" class="form-control">` | Plain text (`.text-truncate` if long) | `docs/ui/forms/elements.md` |
| `type: ["<T>", "null"]` **or** Pydantic v2 `anyOf: [{"type": "<T>"}, {"type": "null"}]` | Optional control with clearable empty value (send `null` when cleared, omit on untouched `PATCH`) | Render `null` as `.text-secondary` dash (`—`) | `docs/ui/forms/elements.md` |
| `const` (3.1 fixed literal) | Hidden or `readonly` field (e.g., discriminator value) | `.badge` or `.tag` | `docs/ui/components/badge.md` |
| `string` (`maxLength > 200` or multiline) | `<textarea class="form-control" rows="4">` | Clamped text or `.prose` in detail view | `docs/ui/base/prose.md` |
| `string` (`format: email` / `uri` / `password`) | Matching HTML5 `type` + `.form-control` | `mailto:` / external link / masked value | `docs/ui/forms/elements.md` |
| `string` (`format: date` / `date-time`) | `type="date"` / `type="datetime-local"` | Formatted date + `.text-secondary` time | `docs/ui/forms/elements.md` |
| `string` (`format: uuid`) | Hidden or `readonly` (if `readOnly: true` / audit `id`) | `<code>` shortened + clipboard button | `docs/ui/plugins/clipboard.md` |
| `string` (`enum`, `<= 4` items) | `.form-selectgroup` or radio `.form-check` | `.badge` or `.status` with semantic color | `docs/ui/forms/select-group.md`, `docs/ui/components/status.md` |
| `string` (`enum`, `> 4` items) | `<select class="form-select">` | `.badge.bg-{color}-lt` | `docs/ui/components/badge.md` |
| `integer` / `number` / Pydantic `Decimal` (`anyOf: [number, string]` with `pattern`) | `.number-input` or `<input type="number" class="form-control">` honoring `minimum`, `maximum`, `exclusiveMinimum`/`exclusiveMaximum`, `multipleOf` | Right-aligned `.text-end.font-monospace` | `docs/ui/forms/number-input.md` |
| `boolean` | `.form-check.form-switch` | `.status` (`Active` / `Inactive`) or check icon | `docs/ui/forms/elements.md` |
| `array` of `enum` / `string` | Checkboxes / `.form-selectgroup` / Tom Select | `.badge-list` or `.tag-list` | `docs/ui/plugins/advanced-select.md` |
| `array` with `prefixItems` (3.1 tuple) | Inline `.row.g-2` positional inputs with labels | Formatted tuple (e.g., `lat, lng`) | `docs/ui/forms/elements.md` |
| `object` (nested) | `.form-fieldset` section with heading | Nested `.datagrid` or `.accordion` item | `docs/ui/forms/fieldset.md`, `docs/ui/components/accordion.md` |
| `oneOf` / `anyOf` (+ `discriminator`) | `.nav-segmented` or `.form-select` variant picker switching `.form-fieldset` | Variant `.badge` + matching `.datagrid` fields | `docs/ui/components/segmented-control.md`, `docs/ui/forms/fieldset.md` |
| `contentMediaType` / `contentEncoding` (3.1 files) | `<input type="file" class="form-control" accept="<contentMediaType>">` or Dropzone | Filename + download link / `.avatar` thumbnail | `docs/ui/plugins/dropzone.md` |
| `required` property | Add `.required` to `.form-label` + HTML `required` | Highlight missing data with `.text-secondary` dash (`—`) | `docs/ui/forms/helpers.md` |
| `description` / `examples[]` | `<small class="form-hint">` for `description`; `placeholder` from `examples[0]` | Tooltip (`data-bs-toggle="tooltip"`) on column/label | `docs/ui/forms/helpers.md`, `docs/ui/components/tooltip.md` |

---

## 4. HTTP Status Codes & FastAPI Error Payloads -> UX Feedback States

| Status Code | Payload Shape (`MyFastApi`) | UX Behavior | Tabler Component | Local Doc |
| :--- | :--- | :--- | :--- | :--- |
| Loading (in-flight) | — | Disable submit with `.btn-loading`; show skeleton matching table/card geometry | `.btn-loading`, `.placeholder-glow`, `.spinner-border` | `docs/ui/components/placeholder.md`, `docs/ui/components/spinner.md` |
| `200` / `201` / `204` | Resource JSON or empty `204` | Close modal/offcanvas, invalidate TanStack Query cache, announce result | `.toast` (`.toast-container.position-fixed.bottom-0.end-0.p-3`) | `docs/ui/components/toast.md` |
| `200` (empty list) | `[]` + `X-Total-Count: 0` | Replace table body with actionable empty state (distinguish "no items yet" vs "no filter matches") | `.empty` (`.empty-icon`, `.empty-title`, `.empty-subtitle`, `.empty-action`) | `docs/ui/components/empty.md` |
| `422` (FastAPI Pydantic) | `{"detail": [{"loc": ["body", "<field>"], "msg": "...", "type": "..."}]}` | Map `String(err.loc.at(-1))` to input `.is-invalid` + `aria-invalid="true"` + `.invalid-feedback` (`err.msg`); focus first invalid control; show top `.alert.alert-danger` if `loc` has no matching field | `.is-invalid`, `aria-invalid="true"`, `.invalid-feedback` + `aria-describedby` | `docs/ui/forms/validation.md` |
| `400` / `409` (Conflict) | `ErrorResponse`: `{"detail": "Field '<field>' value (...) already exists."}` | Display non-destructive error banner inside open modal/form (highlighting conflicting field if parsed) without clearing user input | `.alert.alert-danger` / `.is-invalid` | `docs/ui/components/alert.md` |
| `401` / `403` | `ErrorResponse`: `{"detail": "..."}` | Show permission explanation + return/re-auth CTA | `.empty` or `.alert.alert-warning` | `docs/ui/components/alert.md` |
| `404` | `ErrorResponse`: `{"detail": "Resource <uuid> not found."}` | Resource-not-found state with back link | `.empty` with `.empty-header` (`404`) | `docs/ui/components/empty.md` |
| `500` / network | `ErrorResponse` or network failure | Non-destructive error banner with retry button triggering query `refetch()` | `.alert.alert-danger.alert-dismissible` | `docs/ui/components/alert.md` |
