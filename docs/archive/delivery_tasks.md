# Backlog wdrożeniowy E2E (`real-estate-agent`) — Vertical Slices (ARCHIWUM)

> ⚠️ **Dokument archiwalny (`2026-12-08`, era Hermes).** Zastąpiony przez `delivery/slices.yaml` oraz generowany raport `docs/STATUS.md` (`task status`).
> Historyczne odwołania: `docs/real-estate-agent/real-estate-agent_user_guide.md`, `docs/real-estate-agent/arch/real-estate-agent.case.json`.

---

## Przegląd postępu

| Slice | Zakres (`UC` / `FN`) | Status | Data zamknięcia |
|---|---|---|---|
| **Dzień 0** | Higiena SSoT, 5-stronicowy `CASE-LLM`, DEV Compose, `Taskfile`, CI, MCP/Skille | ✅ DONE | `2026-12-08` |
| **`SL-01`** | Auth `invite-only`, `WorkspaceGuard`, PostgreSQL 16 + Alembic + RLS (`UC-01`, `FN-01`) | 🔄 IN PROGRESS (Bramka H1) | — |
| **`SL-02`** | TERYT `pg_trgm` + `SearchProfile` CRUD + `0 RPM` preview (`UC-02`, `FN-02`) | ⬜ TODO | — |
| **`SL-03`** | Ingest City-Level `Hermes ↔ API` (`app-net`) + Matcher + Katalog `0 RPM` (`UC-04/05`, `FN-04/05`) | ⬜ TODO | — |
| **`SL-04`** | Detal oferty, `sources[]`, Triage, Shortlista, Porównywarka 2-kol. (`UC-05`, `FN-06`) | ⬜ TODO | — |
| **`SL-05`** | Świadomy Skan Live SSE + Redis Coalescing + Web Push VAPID (`UC-01/04`, `FN-01/04`) | ⬜ TODO | — |
| **`SL-06`** | Asystent Read-Only + Raporty HTML/SMTP + Higiena Workspace (`UC-03/06/07`, `FN-03/07/08`) | ⬜ TODO | — |
| **`SL-07`** | Panel `/admin` (`ROL-01`) + Wdrożenie OCI ARM64 (`Quadlet` + `pyinfra` + `deploy.py`) (`UC-08`, `FN-09`) | ⬜ TODO | — |

---

## Dzień 0 — Fundament SSoT, Automatyzacja i DEV (`DONE`)

* [x] **D0.1** Zarchiwizować legacy v1 `openapi.json` → `docs/archive/openapi_v1_legacy.json` i dodać deterministyczny eksporter `tools/export_openapi.py`.
* [x] **D0.2** Przepiąć `apps/web/openapi-ts.config.ts` na lokalny `../../openapi.json` → `apps/web/src/client/` i wygenerować SDK (`npm run sync:api`).
* [x] **D0.3** Ujednolicić ścieżki wewnętrzne (`/internal/ingestion/active-scope`, `/internal/ingestion/listings/batch`) w skillach i dokumentacji.
* [x] **D0.4** Przebudować `docs/arch/real-estate-agent.case.json` do 5 stron (`P1–P5`) przez MCP `case-llm` (`dependencyCycles: []`, `orphanNodeCount: 0` na `P1/P2/P5`).
* [x] **D0.5** Dodać `infra/Containerfile.api`, `infra/Containerfile.web`, `infra/Caddyfile` (`403` na `/api/internal/*`, SSE flush) oraz `infra/compose.dev.yml` (`postgres`, `redis`, `api`, `web`, `caddy`, sieć `app-net`).
* [x] **D0.6** Dodać `Taskfile.yml`, zaktualizować `.github/workflows/ci.yml`, naprawić starter (`app.d.ts`, `test_contract.py` Schemathesis 4.x, `ruff`).
* [x] **D0.7** Zweryfikować wszystkie bramki bazowe: `ruff` (`0`), `pytest` + `Schemathesis` (`12/12`), `svelte-check` (`0`), `vite build` (`OK`), determinizm `export:api` + `sync:api`.
* [x] **D0.8** Utworzyć skill `mdae-vertical-slice-devops`, wyrównać konfigurację Antigravity Desktop ↔ OpenCode (skille + MCP `case-llm`, `openpencil-live`, `openpencil-w1/w2`, `chrome-devtools`) oraz przewodnik `docs/real-estate-agent_user_guide.md`.

---

## `SL-01` — Auth `invite-only`, `WorkspaceGuard` i RLS (`UC-01` cz. 1 · `FN-01` · `SCR-01`)

*Zakres:* Encje DB `«entity»` (`User` z `token_version`, `Workspace`, `WorkspaceMember`, `Invitation` z opcjonalnym `workspace_id: UUID | None`, `EmailRecipient` z `is_protected=true` dla `BR-09`, `PasswordResetToken`), bezpieczne DTO `StrictModel` `«dto»`, `PyJWT` cookie `HttpOnly` (`tv=token_version`), `pwdlib[argon2]`, `/auth/*` (`GET /invite/{token}`, `POST /accept-invite` z atomowym `SELECT ... FOR UPDATE`, `POST /login`, `POST /logout`, `GET /me`, 2-etapowy reset hasła `/password-reset/request` + `/confirm`), pełne błędy `401`/`403_ADMIN_ONLY`/`410`/`422`, PostgreSQL 16 + Alembic + RLS `workspace_id`, rozdział przekierowań `ROL-01` (`/admin`) vs `ROL-02` (4-zakładkowy shell PWA `/offers`).

* [ ] **F1 (`CASE-LLM`):** `analyze_blast_radius`, encje auth/workspace/`EmailRecipient` (`«entity»`) i DTO (`«dto»`) na `P3`, 4-pasowy przepływ UML 2.5 `P6: flow-sl01-auth` (`activity`), `run_diagnostics` (`0` błędów na `P0–P6`) → **Bramka H1** *(HLD, strona otwierająca `P0`, opisy stron `A + B + C1`, macierz RTM/RBAC na `P1`, audyt analityczny i poprawki `MODIFY` wg `docs/SL-01_Activitys.md` wdrożone — rewizja `f0c79b5288d0919e14d0835af5e6b095c799b86627026503698a2a0937ea2264`, oczekuje na finalne `APPROVE` człowieka; zob. `H1_acceptance-modification_user_guide_v2.md`)*.
* [ ] **F2 (`OpenPencil`):** weryfikacja/doprecyzowanie `R0.1` (`SCR-01`: Invite/Login/Reset + stany `401`, `410`, `422`, `.btn-loading`), `lint_document` (`0`), `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** schematy Pydantic v2 (`StrictModel` `«dto»`: `InvitePreviewResponse`, `AcceptInviteRequest`, `LoginRequest`, `PasswordResetRequest`, `PasswordResetConfirmRequest`, `AuthMeResponse` + `HealthResponse`) + routery `/auth/*` + `npm run export:api` + `npm run sync:api`.
* [ ] **F4 (Implementacja):** konfiguracja Alembic + pierwsza migracja PostgreSQL 16 (tabele `users` z `token_version`, `workspaces`, `workspace_members`, `invitations` z opcjonalnym `workspace_id`, `email_recipients` z `BR-09`, `password_reset_tokens` + polityki RLS `SET LOCAL app.current_workspace_id`), `AsyncSQLAlchemyRepository`, atomowy `SELECT ... FOR UPDATE`, `WorkspaceGuard` (`is_active` + `token_version` + strażnik `/admin` `403_ADMIN_ONLY`), widoki Svelte 5 (`/invite/[token]`, `/login`, `/reset`, 4-tab shell).
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` + testy bezpieczeństwa `N5` (Cross-Tenant Read `403/404`, `403_ADMIN_ONLY`) i `N7` (brak publicznego `/register`, wygasły/użyty/wyścigowy token `410`, `422`, revokacja `token_version++` po resecie hasła / `is_active=false`, blokada `/api/internal/*`) + Reverse-Sync `P3`/`P4` w `CASE-LLM`.
* [ ] **F6 (DEV):** **Bramka H3** (diff Alembic) → `podman compose -f infra/compose.dev.yml up -d --build` + `alembic upgrade head` + smoke-test `/api/health` i logowania → `implementation_status="done"` w `CASE-LLM`.

---

## `SL-02` — Słownik Polski TERYT (`pg_trgm`) i Profile Wyszukiwania (`UC-02` · `FN-02` · `SCR-04`, `SCR-10`)

*Zakres:* `GeoCity`, `GeoDistrict`, `GeoStreet` (`pg_trgm` GIN), `SearchProfile`, `TenantQuota` (`max_active_cities`), `/geo/suggest`, `/workspaces/{wsId}/searches` (CRUD + `POST /preview-count` `0 RPM` + toggle + soft-delete `archived_at`), 3-krokowy kreator + Location & Street Picker (`R3.1–R3.3`).

* [ ] **F1 (`CASE-LLM`):** `analyze_blast_radius`, encje Geo/Search/Quota na `P3`, przepływ `flow-sl02-searches`, `run_diagnostics` → **Bramka H1**.
* [ ] **F2 (`OpenPencil`):** ekrany `R3.1`, `R3.2`, `R3.3` + stany `403 Quota` i `422`, `lint_document` (`0`), `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** schematy Pydantic v2 + `CRUDRouter` (`/workspaces/{wsId}/searches`) + `/geo/suggest` + `export:api` + `sync:api`.
* [ ] **F4 (Implementacja):** migracja Alembic (rozszerzenie `pg_trgm`, seed TERYT SIMC/ULIC, indeksy GIN na `street_norm`, `QuotaGuard`), widoki `Wyszukiwania`, 3-krokowy kreator (`.steps`, `hide_tabbar_on_edit`) i Location Picker.
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` + testy kwoty `max_active_cities` (`403`) i zwalniania slotu przy `archived_at` + Reverse-Sync `P3`/`P4` w `CASE-LLM`.
* [ ] **F6 (DEV):** **Bramka H3** → migracja i wdrożenie na lokalny DEV + smoke-test autouzupełniania ulic (`<50 ms`) → `done` w `CASE-LLM`.

---

## `SL-03` — Ingest City-Level `Hermes ↔ API` (`app-net`), Matcher i Katalog `0 RPM` (`UC-04/05` · `FN-04/05` · `SCR-02`, `SCR-06`)

*Zakres:* `CanonicalListing`, `ListingSource`, `ListingPriceHistory`, `WorkspaceListingState`, wewnętrzne API `/internal/ingestion/active-scope` i `/internal/ingestion/listings/batch` (`HERMES_INGEST_TOKEN`), `Inverted Filter Matcher` (`<50 ms`, `0 RPM`), profil `real-estate-agent v2` w `agent-factory-wizard` (`split-pipeline`, `re_flows.py` `<=15 RPM`), Inbox `Nowe`/`Wszystkie` + `Offcanvas` filtrów (`R1.1–R1.2`).

* [ ] **F1 (`CASE-LLM`):** `analyze_blast_radius` (`c4-api`, `c4-hermes`), encje katalogu na `P3`, przepływ `flow-sl03-ingest-match`, aktualizacja `P5: Hermes Topology`, `run_diagnostics` → **Bramka H1**.
* [ ] **F2 (`OpenPencil`):** ekrany `R1.1` (Inbox-Zero, karty 4-danowe, `+N portale`) i `R1.2` (`Offcanvas` `0 RPM`) + stany `S1–S3`, `lint_document` (`0`), `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** schematy Pydantic v2 + `/internal/ingestion/*` + `/workspaces/{wsId}/listings` + `export:api` + `sync:api` + inicjalizacja `project.json` w `agent-factory-wizard` (`validate.py` → `approve` → `render.py`).
* [ ] **F4 (Implementacja):** migracja Alembic (tabele ofert + RLS na `workspace_listing_states`), `Inverted Filter Matcher` w PostgreSQL, skrypt `re_flows.py` (Token Bucket `<=15 RPM`, `street_norm`, idempotentny upsert `ORC-04`), widoki Svelte `Oferty` i `Offcanvas`.
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` + `verify.py real-estate-agent` (na kopii DB) + test `N7` (`403` przez Caddy na `/api/internal/*`) + test `N8` (limit `<=15 RPM`) + Reverse-Sync `P3`/`P4` w `CASE-LLM`.
* [ ] **F6 (DEV):** **Bramka H3** (diff Alembic + plan i token `deploy.py`) → wdrożenie DEV `compose.dev.yml` + `deploy.py --confirm <TOKEN>` (crony wstrzymane) + ręczny test 1 cyklu po `app-net` → `done` w `CASE-LLM`.

---

## `SL-04` — Detal Oferty, Triage, Shortlista i Porównywarka 2-kol. (`UC-05` · `FN-06` · `SCR-03`, `SCR-08`, `SCR-09`)

*Zakres:* `GET /listings/{key}` (`sources[]`, historia cen), `PATCH /listings/{key}/triage` (`1–5`, notatka, `mute_future`), `GET /listings/compare`, badge `Wycofana`, zakładka `Shortlista` (`Ulubione` / `Kontakt-Wizyty` / `Odrzucone`), Porównywarka 2-kolumnowa (`0 RPM`, `R1.4–R1.5`, `R2.1–R2.2`).

* [ ] **F1 (`CASE-LLM`):** `analyze_blast_radius`, przepływ `flow-sl04-triage`, `run_diagnostics` → **Bramka H1**.
* [ ] **F2 (`OpenPencil`):** ekrany `R1.4`, `R1.5` (`hide_tabbar_on_edit`), `R2.1`, `R2.2`, `lint_document` (`0`), `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** schematy Triage/Compare + `export:api` + `sync:api`.
* [ ] **F4 (Implementacja):** endpointy detalu/triage/compare, widoki `.carousel`, `.datagrid`, `.timeline`/`.sparkline`, `.nav-segmented`, Shortlista i Porównywarka (cele `>=48×48 px`, zero scrolla poziomego).
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` + testy `BR-08` (`0 RPM`) i `BR-12` (najniższa cena z `sources[]`, `Wycofana`, `mute_future`) + Reverse-Sync w `CASE-LLM`.
* [ ] **F6 (DEV):** **Bramka H3** → deploy DEV + weryfikacja ergonomii mobilnej `390×844` → `done` w `CASE-LLM`.

---

## `SL-05` — Świadomy Skan Live SSE, Redis Coalescing i Web Push VAPID (`UC-01` cz. 2 · `UC-04` · `FN-01/04` · `SCR-12`, `SCR-13`)

*Zakres:* `ScanRun`, `PushSubscription`, `DeliveryJob`, `RedisStreamsEventBroker` (`Last-Event-ID`), Redis coalescing + pula żetonów/dzień + blokada okna R8, 4-etapowy Live Stepper SSE (`R3.4–R3.5`), `pywebpush` VAPID (`404/410 Gone`, cisza nocna, `Instant/Digest`), `service-worker.ts` `push`/`notificationclick`, iOS `standalone` Soft-Prompt (`R4.2`, `R4.6`).

* [ ] **F1 (`CASE-LLM`):** `analyze_blast_radius`, maszyna stanów `ScanRun` (`state` diagram `flow-sl05-scan-push`), `run_diagnostics` → **Bramka H1**.
* [ ] **F2 (`OpenPencil`):** ekrany `R3.4`, `R3.5`, `R4.2`, `R4.6` + stany `409_R8_WINDOW` i `403_SCAN_QUOTA`, `lint_document` (`0`), `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** `/workspaces/{wsId}/searches/{id}/runs`, `/workspaces/{wsId}/events`, `/push/*` + `export:api` + `sync:api`.
* [ ] **F4 (Implementacja):** migracja Alembic (`scan_runs`, `push_subscriptions`, `delivery_jobs`), `RedisStreamsEventBroker`, `DeliveryWorker` (`pywebpush`), `service-worker.ts` (`push`, `notificationclick`), widoki Live Stepper SSE i Push settings.
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` + testy `N8` (coalescing 5 żądań → 1 skan, limit żetonów) i `N9` (`410 Gone` → `revoked_at`, cisza nocna) + Reverse-Sync w `CASE-LLM`.
* [ ] **F6 (DEV):** **Bramka H3** → deploy DEV + weryfikacja SSE przez Caddy (`flush_interval -1`) i testowy Push → `done` w `CASE-LLM`.

---

## `SL-06` — Asystent Read-Only, Raporty HTML/SMTP i Higiena Workspace (`UC-03/06/07` · `FN-03/07/08` · `SCR-05`, `SCR-07`, `SCR-11`)

*Zakres:* `ReportSnapshot`, CRUD dodatkowych odbiorców na tabeli `EmailRecipient` *(utworzonej w `SL-01` z pierwszym chronionym odbiorcą `BR-09`)* — *double opt-in* + kłódka ostatniego adresu `409`, proxy Read-Only do Hermes Filter Assistant (`StrictModel` + licznik `0 RPM` + 1-tap `Zastosuj`), raporty natywne/`iframe` + `resend` (`force_unmark`), izolowany reset historii Workspace (`confirm=true` + snapshot ZIP).

* [ ] **F1 (`CASE-LLM`):** `analyze_blast_radius`, przepływ `flow-sl06-assistant-reports`, aktualizacja `P5` (Filter Assistant), `run_diagnostics` → **Bramka H1**.
* [ ] **F2 (`OpenPencil`):** ekrany `R1.3` (Asystent Prompt Chips), `R1.6` (Raport), `R4.1`, `R4.3`, `R4.4`, `R4.5` (Reset destructive), `lint_document` (`0`), `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** `/workspaces/{wsId}/assistant/parse-filters`, `/reports/*`, `/email-recipients/*`, `/history/reset` + `export:api` + `sync:api`.
* [ ] **F4 (Implementacja):** migracja Alembic, proxy Asystenta (`extra="forbid"`, brak mutacji), wysyłka SMTP + *double opt-in*, generator snapshotu ZIP + izolowany reset, widoki `Więcej`, Asystent i Raporty.
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` + test `N6` (reset Workspace A nie narusza Workspace B ani `canonical_listings`) + test `409_LAST_RECIPIENT` + test `BR-05` (Asystent Read-Only) + Reverse-Sync w `CASE-LLM`.
* [ ] **F6 (DEV):** **Bramka H3** → deploy DEV + test SMTP i resetu historii → `done` w `CASE-LLM`.

---

## `SL-07` — Panel `/admin` (`ROL-01`) i Wdrożenie OCI ARM64 (`UC-08` · `FN-09` · `SCR-14`, `SCR-15`)

*Zakres:* Odseparowany `AdminShell` (`/admin/*`, wyłącznie `ROL-01`): zaproszenia `Owner`, awaryjny reset hasła, RODO dezaktywacja/anonimizacja 30d, kondycja 7 portali (`.tracking`), alerty `ack`, budżet `~20 RPM`, kwoty, tryby `preview`/`pre_sweep`/`cron_expr`, kopie ZIP `restore`, append-only `GET /audit`, pełne wdrożenie OCI ARM64 (`Quadlet` + `pyinfra` + `deploy.py` + backupy).

* [ ] **F1 (`CASE-LLM`):** `analyze_blast_radius`, przepływ `flow-sl07-admin-ops`, weryfikacja kompletności całego modelu `P1–P5`, `run_diagnostics` (`0` błędów) → **Bramka H1**.
* [ ] **F2 (`OpenPencil`):** ekrany `A1.1`, `A1.2`, `A1.3` (`1440×900` + `390×844`) + stan `S5` (`403`, brak alertów), `lint_document` (`0`), `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** routery `/admin/*`, `/portals/health`, `/alerts/*`, `/audit` (`require_role(PLATFORM_ADMIN)`) + `export:api` + `sync:api`.
* [ ] **F4 (Implementacja):** migracja Alembic (`audit_logs` append-only, `portal_health_checks`), endpointy administracyjne (z twardym brakiem wglądu w prywatne notatki `BR-11`), `AdminShell` + widoki Operacje i Zarządzanie, definicje `infra/quadlet/` + `infra/pyinfra/`.
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` + testy RBAC `ROL-01` vs `ROL-02` (`403_ADMIN_ONLY`, `403_MODE_FORBIDDEN`) + prywatność notatek (`BR-11`) + pełny Reverse-Sync `P1–P5` w `CASE-LLM`.
* [ ] **F6 (DEV + OCI ARM64):** **Bramka H3** (backupy przed zmianą + diff Alembic + plan/token `deploy.py`) → build obrazów `linux/arm64` → `pyinfra` + Podman Quadlet (`caddy` Auto-TLS) → `deploy.py --confirm <TOKEN> --upgrade` → `verify.py` + `config check` + `fallback check` → wznowienie cronów (`DEP-05`) → `done` w `CASE-LLM`.

---

## Backlog odroczony — Faza 2 (po zamknięciu MVP `SL-01..SL-07`)

* [ ] **`F2-01` (`FN-10`):** Pełnoekranowa Mapa Polski (`tabler-map.js` + MapLibre GL JS v6 + 3-stanowy Bottom Sheet, opcjonalny PostGIS).
* [ ] **`F2-02` (`FN-11`, `UC-09`):** Role `Member` (`ROL-03`), `Doradca` (`ROL-04`), `Viewer` (`ROL-05`), *Workspace Switcher*, Tablica Decyzyjna (*Agreement Meter*, głosy, `@mention`, *Activity Feed*).
* [ ] **`F2-03` (`FN-12`):** Porównywarka 3. oferty + kalkulator raty oraz opcjonalny kanał `Telegram`.
