# Przewodnik Tworzenia Wymagań i Nowej Aplikacji w Ekosystemie Unity (`v0.1`)

> **Wersja:** `v0.1` (`2026-12-10`) · **Zgodność procesu:** [case_llm_devops_v02.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/case_llm_devops_v02.md) · **Szablon wymagań:** [requrements_template_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/requrements_template_for_unity_app.md) · **Blueprint:** [MyFramework/copier.yml](file:///c:/GitHub/_space_Antigravity/unity-platform/MyFramework/copier.yml)  
> **Cel:** Praktyczny przewodnik krok po kroku prowadzący **od pustego pomysłu (0) do działającej aplikacji i pierwszego wycinka `SL-01` na lokalnym DEV (1)** w jednolitym stosie `MyFramework` + `CASE-LLM v0.2.0` + `OpenPencil` + `hatchet-bundle` + `Podman`.

---

### 🗺️ Ścieżka startu nowej aplikacji (`0 → 1`)

```mermaid
flowchart LR
    K0["Krok 0: Start platformy platform-up.ps1"] --> K1["Krok 1: Wymagania requrements_slug_for_unity_app.md"]
    K1 --> K2["Krok 2: copier copy MyFramework + register-app-tenant"]
    K2 --> K3["Krok 3: Inicjalny model CASE-LLM P0-P6 + docs:check"]
    K3 --> K4["Krok 4: Makieta UX OpenPencil Phase 0 + R0.1"]
    K4 --> K5["Krok 5: Pierwszy slice SL-01 F1-F6 Bramki H1-H3"]
    K5 --> Dev["Dzialajaca aplikacja na DEV: task ci + task dev:up"]
```

---

### ⚙️ Krok 0 — Uruchomienie wspólnej stacji roboczej Unity DEV (raz dziennie)

Przed rozpoczęciem pracy nad nową aplikacją sprawdź lub uruchom narzędzia współdzielone (`CASE_LLM :4173`, `OpenPencil :3100`, `hatchet-bundle :8888 / hatchet-net`):

```powershell
# Szybki podgląd stanu (read-only)
C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle\scripts\platform-up.ps1 -StatusOnly

# Pełny start lokalnej platformy DEV (opcjonalnie z -WithTailscale)
C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle\scripts\platform-up.ps1
```

* **Kryterium PASS:** `CASE_LLM SPA` (`http://127.0.0.1:4173/`), `Hatchet Engine UI` (`http://localhost:8888/`) oraz sieć `hatchet-net` mają status **`UP`** (jeśli projektujesz ekrany, uruchom również kontener `OpenPencil` na `:3100`).

---

### 📋 Krok 1 — Opracowanie jednolitego dokumentu wymagań (`requrements_<slug>_for_unity_app.md`)

Zamiast pisać osobne pliki FRD, architektury, UX i backlogu, wypełnij **jeden dokument wejściowy** na bazie [requrements_template_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/requrements_template_for_unity_app.md) (wzorzec wypełniony: [requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md)).

#### 1.1 Zasady warsztatowe podczas wypełniania Sekcji `0–9`
1. **Sekcja 0 (Metadane i prefiks Multi-App):** ustal `project_slug` (kebab-case), `python_package` (snake_case) oraz unikalny `app_prefix` (`2–8` znaków, np. `flp`, `inv`, `rea`) — gwarantuje brak kolizji kluczy `RateLimit` i zdarzeń między aplikacjami na wspólnym `hatchet-bundle`.
2. **Sekcja 1 (MVP vs Faza 2 vs Non-Goals):** odetnij funkcje Fazy 2 od UI MVP, ale zachowaj scoping `workspace_id` + PostgreSQL RLS od Dnia 0.
3. **Sekcja 2 (RTM + RBAC + `BR-*`):**
   * nadawaj spójne kody `ROL-01..NN`, `SYS-01..NN`, `UC-01..NN`, `FN-01..NN`, `BR-01..NN`,
   * dla każdej pary `Actor → UC` określ `access` (`C/R/U/D/E`), `actor_role` i `abac_guard`,
   * w **każdym wierszu** wypełnij kolumny **`Dlaczego`** (jaki problem/niezmiennik rozwiązuje) oraz **`Co`** (co robi/zawiera).
4. **Sekcja 3 (C4 i sieci):** oddziel bazę domenową `PostgreSQL 16` (`RLS`) od `hatchet-postgres` (`UTC`, `SKIP LOCKED`) i zapisz wprost, że porty Hatchet (`:8888`, `:7077`) nigdy nie przechodzą przez `Caddy`.
5. **Sekcja 4 (Encje `<<entity>>` vs DTO `<<dto>>`):** przy każdej tabeli bazodanowej wskaż wprost **pola wrażliwe zakazane w DTO** (`password_hash`, `token_hash`, `token_version`, klucze Push).
6. **Sekcja 5 (API v2 i SSE):** stosuj ścieżki multi-tenant (`/workspaces/{wsId}/...`), kody błędów `401/403/404/409/410/422/429` oraz matcher SSE `^/api/.+/events$` (`Last-Event-ID`, `flush_interval -1`).
7. **Sekcja 6 (Hatchet i LLM):** dla każdego workflowu zdefiniuj wyzwalacz (`on_crons`/`on_events`), `RateLimit`, `ConcurrencyExpression` (`CANCEL_NEWEST` / `GROUP_ROUND_ROBIN`) i `StrictInput`; dla modułów LLM wymuś **`Instructor` + `StrictModel`**, brak narzędzi OS/browser oraz 2 odrębnych dostawców (`MOD-01 -> MOD-02`). W sekcji sekretów wpisuj **wyłącznie nazwy zmiennych `.env`**.
8. **Sekcja 7 (Przepływ `SL-01` dla `P6`):** opisz 4 pasy jako czysty DAG (`0` cykli) z blokadami `SELECT ... FOR UPDATE`, atomowymi transakcjami i wszystkimi ścieżkami błędów zbiegającymi do jednego węzła końcowego.
9. **Sekcja 8 (UX i 5 stanów):** dla każdego ekranu wypełnij wszystkie 5 stanów UX (`Loading`, `Populated`, `Empty`, `Error`, `Destructive`), cele `>=48×48 pt` oraz regułę bypass `/api/*` + SSE w `service-worker.ts`.
10. **Sekcja 9 (Budżet wycinków i `[NO DATA]`):** pilnuj **Slice Budget** (`1 UC`, `1–3` ekrany, `3–6` endpointów, `1–2` migracje Alembic). Każdą nierozstrzygniętą decyzję (np. dostawca SMTP, konkretne modele `MOD-01/02`) wpisz jawnie jako `[NO DATA]` w Sekcji 9.4 — nie zgaduj.

#### 1.2 Gotowy prompt wspomagający dla agenta (wywiad i redakcja wymagań)
> *„Na podstawie szablonu `requrements_template_for_unity_app.md` pomóż mi przygotować `requrements_<slug>_for_unity_app.md` dla aplikacji `<krótki opis pomysłu>`. Zadaj mi maksymalnie 5 kluczowych pytań doprecyzowujących (role, granica MVP vs Faza 2, źródła zewnętrzne/RPM, model dostępu `invite-only` vs otwarty, główne encje), a następnie wygeneruj pełny dokument z kolumnami `Dlaczego / Co` i jawnym oznaczeniem braków jako `[NO DATA]`.”*

---

### 🏗️ Krok 2 — Wygenerowanie repozytorium (`MyFramework` Copier v4) i rejestracja w `hatchet-bundle`

#### 2.1 Bootstrap projektu z szablonu `MyFramework`
```powershell
uvx copier copy C:\GitHub\_space_Antigravity\unity-platform\MyFramework C:\GitHub\_space_Antigravity\<project_slug>
cd C:\GitHub\_space_Antigravity\<project_slug>
git init
```
Podczas pytań Copier wpisz wartości z Sekcji 0 dokumentu wymagań (`project_name`, `project_slug`, `python_package`, `app_prefix`, włącz flagi `include_taskfile`, `include_case_llm_mdae`, `include_hatchet_orchestration`, `include_openpencil_ux`, `include_oci_quadlet`). Następnie skopiuj gotowy plik `requrements_<project_slug>_for_unity_app.md` do katalogu głównego nowego repozytorium.

#### 2.2 Izolacja Multi-App w `hatchet-bundle`
```powershell
C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle\scripts\register-app-tenant.ps1 `
  -AppSlug <project_slug> `
  -AppPrefix <app_prefix> `
  -GlobalRpmLimit 15
```
1. Otwórz `http://localhost:8888/`, utwórz/wybierz tenant `<project_slug>-dev` i w **Settings → API Tokens** wygeneruj token.
2. Wklej wygenerowany blok do `apps/api/.env` (nigdy nie commituj `.env` do Git).

#### 2.3 Bazowy test Dnia 0 (przed pisaniem kodu domenowego)
```powershell
task contract:export
task contract:sync
task ci
```
* **Kryterium PASS:** zielone `contract:check`, `ruff`, `pytest` + `Schemathesis`, `svelte-check`, `vite build` oraz `docs:check` na starterze `.case.json`.

---

### 📐 Krok 3 — Wygenerowanie inicjalnego 7-stronicowego modelu `CASE-LLM` (`P0–P6`)

Model `docs/arch/<project_slug>.case.json` buduje **wyłącznie agent przez serwer MCP `case-llm`** (nigdy ręcznie w JSON) w oparciu o Sekcje `1–7` dokumentu wymagań (`~15–25` operacji na partię `apply_patch` z `expectedRevision`):

* **Sekcja 2 → `page-1`** (`P1: Use Cases & Modules`, `component`, `LR`) — aktorzy, UC, moduły, krawędzie RBAC, `ui-phase-0`.
* **Sekcja 3 → `page-2`** (`P2: Scope & Runtime C4`, `c4`, `LR`) — kontenery aplikacji, `hatchet-bundle`, integracje zewnętrzne.
* **Sekcja 6 → `page-3`** (`P5: Hatchet Orchestration Topology`, `component`, `LR`) — silnik, pula workerów, workflowy, LLM `MOD-01 -> MOD-02`, sekrety `.env` + `crossReferences` do `P2`.
* **Sekcja 4 → `page-4`** (`P3: Domain Pydantic`, `class_diagram`, `TD`) — `StrictModel`, `AuditFields`, enumeracje, `<<entity>>`, bezpieczne `<<dto>>`, relacje UML.
* **Sekcja 5 + `openapi.json` → `page-5`** (`P4: API OpenAPI`, `openapi`, `LR`) — `import_artifact(format="openapi", mode="new_page")` + opis docelowych tras v2.
* **Sekcja 7 → `page-6`** (`P6: flow-sl01-*`, `activity`, `TD`) — 4 pasy, `FOR UPDATE`, błędy `401/403/410/422`, `0` cykli SCC.
* **Sekcja 1 → `page-0`** (`P0: Przewodnik po modelu`, `component`, `LR`) — `note-guide-p0` + karty TOC `p0-card-p1..p6` z `add_cross_reference` + końcowe `switch_page(pageId="page-0")`.

#### Gotowy prompt dla agenta
> *„Zgodnie ze skillem `case-llm-mdae-sync` i dokumentem `requrements_<project_slug>_for_unity_app.md` wygeneruj przez MCP `case-llm` inicjalny 7-stronicowy model `docs/arch/<project_slug>.case.json` (`P0–P6`) w standardzie `A + B + C1` z opisami `Dlaczego / Co` na wszystkich stronach i węzłach (zero potrójnych backticków w `pages[].description`). Zakończ na `page-0`, uruchom `run_diagnostics` na `page-0..page-6` oraz `task docs:check`.”*

#### Weryfikacja Kroku 3 (`PASS`)
```powershell
task docs:check
```
* Otwórz `http://127.0.0.1:4173/` → **Plik ▾ → Wczytaj** (`Ctrl+O`) → wskaż `docs/arch/<project_slug>.case.json` i sprawdź wzrokowo `P0–P6` (eksport **Plik ▾ → Eksport → Markdown (ADR / Wiki) → Zapisz plik na dysk** dodaje sufiks `_NN-nazwa-strony.md`).

---

### 🎨 Krok 4 — Inicjalna makieta UX w `OpenPencil` (`Phase 0` + ekrany `SL-01`)

1. Utwórz bazowy plik `OpenPencil/exports/<project_slug>.op` przez MCP `openpencil-live` (`http://localhost:3100/`) wg Sekcji 8 dokumentu wymagań (tokeny Light/Dark, komponenty master, shell zakładek + ewentualny `AdminShell`).
2. Zamodeluj ekrany pierwszego wycinka `SL-01` (np. `R0.1` Invite/Login/Reset) z 5 stanami UX (`Loading`, `Populated`, `Empty`, `Error`, `Destructive`) i celami dotykowymi `>=48×48 pt`.
3. Uruchom `lint_document` (`0` błędów, `brokenNav: 0`) oraz `get_screenshot` w Light i Dark Mode.

---

### 🔄 Krok 5 — Realizacja pierwszego pionowego wycinka `SL-01` (`F1–F6`, Bramki `H1–H3`)

Każdy wycinek (`SL-01`, `SL-02`, …) realizujesz w tej samej 6-fazowej pętli z [case_llm_devops_v02.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/case_llm_devops_v02.md):

| Faza | Co się dzieje | Bramka wyjścia |
|---|---|---|
| **F1 — HLD i Wpływ (`CASE-LLM`)** | `get_context` → `analyze_blast_radius` → doprecyzowanie `P3` i `P6` (`Dlaczego / Co`, `releases`, `last_change`) → `run_diagnostics` | **Bramka Człowieka H1** (`APPROVE` przed kodowaniem!) |
| **F2 — Prototyp ekranu (`OpenPencil`)** | Ekrany tylko bieżącego wycinka + 5 stanów UX + `lint_document` + zrzuty Light/Dark | **Bramka Człowieka H2** (`APPROVE`) |
| **F3 — Kontrakt Wykonywalny** | `export_view(format="llm_context")` → `StrictModel` w `apps/api/src/<pkg>/schemas/` → `task contract:export` → `task contract:sync` | Zsynchronizowany `openapi.json` i `apps/web/src/client/` |
| **F4 — Implementacja** | Migracja Alembic (PostgreSQL 16 + RLS), routery FastAPI, widoki Svelte 5 na `src/client/`, workflowy Hatchet / brama LLM (gdy dotyczy wycinka) | Działające testy jednostkowe i bezpieczeństwa (`N5–N9`) |
| **F5 — Bramki CI + Reverse-Sync** | `task ci` (`contract:check` + `ruff` + `pytest` + `Schemathesis` + `svelte-check` + `vite build` + `docs:check`) + odświeżenie `P3`/`P4` w `CASE-LLM` | Wszystkie bramki CI zielone + `0` błędów w `run_diagnostics` |
| **F6 — Pakowanie OCI i DEV** | Diff migracji Alembic → `task dev:up` (lokalny DEV w `hatchet-net`) → `alembic upgrade head` → smoke-testy (`/api/health`, SSE, rejestracja workera w `:8888`) | **Bramka Człowieka H3** + `implementation_status = "done"` w `CASE-LLM` |

*Po zamknięciu `SL-01` powtarzasz Krok 5 dla `SL-02..SL-NN`, a usprawnienia szablonu z `MyFramework` pobierasz w dowolnym momencie poleceniem `uvx copier update`.*

---

### 📚 Źródła

* [docs/unity/case_llm_devops_v02.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/case_llm_devops_v02.md)
* [docs/unity/requrements_template_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/requrements_template_for_unity_app.md)
* [docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md)
* [MyFramework/copier.yml](file:///c:/GitHub/_space_Antigravity/unity-platform/MyFramework/copier.yml)
* [hatchet-bundle/README.md](file:///c:/GitHub/_space_Antigravity/unity-platform/hatchet-bundle/README.md)
* [CASE_LLM/case_llm_mcp_guide.md](file:///c:/GitHub/_space_Antigravity/unity-platform/CASE_LLM/case_llm_mcp_guide.md)
