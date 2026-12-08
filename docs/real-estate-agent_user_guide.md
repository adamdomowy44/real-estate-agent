# Przewodnik użytkownika i procesu wytwórczego — `real-estate-agent`

Praktyczny podręcznik obsługi wszystkich narzędzi w iteracyjnym procesie **MDAE Vertical Slice** (`CASE-LLM` → `OpenPencil` → `MyFramework` → `Hermes Agent` → `Podman Compose` → `OCI`).

---

## 1. Mapa procesu i narzędzi E2E

Każdą funkcjonalność (1 `UC` lub mała grupa wymagań = 1 *Vertical Slice*) przeprowadzasz przez **6 faz** z **3 bramkami decyzji człowieka (`H1–H3`)** i **6 automatycznymi bramkami jakości**.

```mermaid
flowchart LR
    P1["1. CASE-LLM: HLD i Blast Radius"] --> H1{"Bramka H1"}
    H1 --> P2["2. OpenPencil: Makieta slice"]
    P2 --> H2{"Bramka H2"}
    H2 --> P3["3. MyFramework: Pydantic -> OpenAPI -> TS SDK"]
    P3 --> P4["4. Implementacja: API DB Web Hermes"]
    P4 --> P5["5. Taskfile CI + Reverse-Sync CASE-LLM"]
    P5 --> H3{"Bramka H3"}
    H3 --> P6["6. Podman DEV i OCI ARM64"]
```

### Szybki indeks narzędzi i adresów lokalnych

| Narzędzie | Adres / Ścieżka | Rola w procesie (SSoT) |
|---|---|---|
| **Antigravity / OpenCode** | `.agents/skills/` + [AGENTS.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/AGENTS.md) | Agenty kodujące współdzielące 7 skilli projektu + globalne `mdae-vertical-slice-devops` i `case-llm`. |
| **CASE-LLM** | UI `http://127.0.0.1:4173/` · MCP `case-llm` | Wielostronicowy model HLD/przepływów [docs/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/real-estate-agent.case.json) (`P1–P6`, z aktywnym `P6: flow-sl01-auth`). |
| **OpenPencil** | UI `http://localhost:3100/` · MCP `openpencil-live` | Kanoniczna makieta UX [OpenPencil/exports/real-estate-ui.op](file:///c:/GitHub/_space_Antigravity/real-estate-agent/OpenPencil/exports/real-estate-ui.op) (Szablon A + `/admin`). |
| **MyFramework API** | `apps/api/` · `http://127.0.0.1:8000` (`/docs`) | FastAPI + Pydantic v2 `StrictModel` + `CRUDRouter` + Alembic + Schemathesis 4.x. Źródło prawdy dla [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json). |
| **MyFramework Web** | `apps/web/` · `http://127.0.0.1:5173` | SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` PWA + generowany SDK `apps/web/src/client/`. |
| **Hermes Agent** | `C:\GitHub\_space_Hermes\hermes-bundle` · `:9119` | Profil `real-estate-agent` + deterministyczna fabryka `agent-factory-wizard` (`project.json`). |
| **Taskfile & CI** | [Taskfile.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/Taskfile.yml) · [.github/workflows/ci.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.github/workflows/ci.yml) | Jednolite bramki kontraktu, lintu, testów, builda i startu DEV. |
| **Podman Compose / OCI** | [infra/compose.dev.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/compose.dev.yml) · `http://127.0.0.1:8080` | Lokalny DEV (`postgres`, `redis`, `api`, `web`, `caddy` na `app-net`) + zdalny OCI ARM64 (`Quadlet` + `pyinfra` + `Tailscale`). |

---

## 2. Konfiguracja środowiska roboczego (jednorazowo)

### Wymagane narzędzia na hoście (Windows 11)
* Python `3.11+` i `uv` (`apps/api/.venv` — już utworzone przez `uv pip install -e ".[prototype,dev]"`).
* Node.js `22+` i `npm` (`apps/web/node_modules` — już zainstalowane).
* Podman + Podman Machine (WSL2) dla lokalnych kontenerów (`hermes-bundle` + `infra/compose.dev.yml`).
* Opcjonalnie `task` (go-task) dla krótkich komend `task ci` / `task dev:up` (poniżej podano także bezpośrednie odpowiedniki PowerShell).

### Konfiguracja Antigravity i OpenCode
Oba środowiska korzystają z identycznego zestawu skilli i serwerów MCP:
* **Skille projektowe (`.agents/skills/`):** `mdae-vertical-slice-devops`, `case-llm-mdae-sync`, `real-estate-ssot-guard`, `myfastapi`, `myframework-hermes-bridge`, `openpencil-svelte-tabler`, `tabler`.
* **Skille globalne:** `mdae-vertical-slice-devops` i `case-llm` (w `~/.gemini/config/skills/` dla Antigravity oraz `~/.config/opencode/skills/` dla OpenCode).
* **Serwery MCP w OpenCode ([opencode.json](file:///C:/Users/MaciejMartusewicz/.config/opencode/opencode.json)):** `case-llm` (local) i `openpencil-live` (`http://localhost:3100/mcp`).

---

## 3. Przewodnik po każdym narzędziu w procesie

### 3.1 `CASE-LLM` — Analiza, HLD, Blast Radius i Reverse-Sync

**Plik modelu:** [docs/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/real-estate-agent.case.json) (nigdy nie edytuj ręcznie — wyłącznie przez MCP `case-llm`, aby zachować walidację Zod, zapis atomowy i optymistyczne blokowanie SHA-256).

**Układ 6 stron modelu (bazowe `P1–P5` + bieżący slice `P6`):**
1. `P1: Scope & Runtime C4` (`page-2`, profil `c4`) — kontenery runtime (`Caddy`, `Web`, `API`, `PostgreSQL 16`, `Redis 7`, `Hermes`, portale, LLM, Push/SMTP).
2. `P2: Use Cases & Modules (FRD)` (`page-1`, profil `component`) — aktorzy `ROL-01..05`, `SYS-01..04`, przypadki użycia `UC-01..09`, moduły `FN-01..12`.
3. `P3: Domain Pydantic` (`page-4`, profil `class_diagram`) — encje, atrybuty i relacje z `apps/api/src/real_estate_agent/schemas/` oraz szkic encji IAM dla `SL-01`.
4. `P4: API OpenAPI` (`page-5`, profil `openapi`) — endpointy, metody i schematy z [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json).
5. `P5: Hermes Topology` (`page-3`, profil `component`) — inwentarz obiektów profilu Hermesa (`profile`, `cron_job`, `flow`, `skill`, `model`, `integration`, `secret`).
6. `P6: flow-sl01-auth` (`page-6`, profil `activity`) — przepływ aktywacji `invite-only`, sesji `PyJWT`, logowania, resetu hasła i wylogowania dla `SL-01`.

**Jak używać w każdej iteracji:**
1. **Odczyt i token wersji:** wywołaj `get_context(filePath=".../real-estate-agent.case.json")` i pobierz `revision` (SHA-256).
2. **Analiza wpływu (przed zmianą):** wywołaj `analyze_blast_radius(filePath=..., nodeId="<id>", direction="both", maxDepth=0)`.
3. **Projektowanie przyrostu (F1):** jedną paczką `apply_patch(..., expectedRevision="<sha256>", autoLayout=true)` oznacz `slice_id` i `implementation_status="in_progress"`, naszkicuj nowe encje/metody (`uml_class`) oraz dodaj stronę przepływu (`create_page`, `diagramProfile="activity"` lub `"state"`).
4. **Bramka diagnostyczna:** wywołaj `run_diagnostics` na zmienionych stronach — wymagane: `dependencyCycles: []`, `orphanNodeCount: 0`, `emptyGroupCount: 0`, `unlabeledFlowEdgeCount: 0`.
5. **Przegląd wizualny (Bramka H1):** otwórz `http://127.0.0.1:4173/` (SPA przeładowuje plik automatycznie po zapisie MCP) i zatwierdź zakres (procedura dla `SL-01`: [H1_acceptance-modification_user_guide_v2.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/H1_acceptance-modification_user_guide_v2.md)).
6. **Eksport kontekstu dla kodu i Hermesa (F3):** `export_view(filePath=..., format="llm_context")` (czysty JSON bez współrzędnych X/Y).
7. **Reverse-Sync po implementacji (F5):** po zmianie schematów i `openapi.json` odśwież strony przez `import_artifact(format="pydantic")` i `import_artifact(format="openapi")` oraz zaktualizuj `implementation_status` na `dev_ready` / `done`.

---

### 3.2 `OpenPencil` — Prototypowanie UX wycinka

**Kanoniczny plik:** [OpenPencil/exports/real-estate-ui.op](file:///c:/GitHub/_space_Antigravity/real-estate-agent/OpenPencil/exports/real-estate-ui.op) (montowany w kontenerze OpenPencil jako `/workspace/exports/real-estate-ui.op`). Nigdy nie edytuj surowego JSON-a ręcznie.

**Jak używać (F2):**
1. Otwórz edytor wizualny: `http://localhost:3100/`.
2. Przez MCP `openpencil-live`:
   * `open_document` → `/workspace/exports/real-estate-ui.op`.
   * `get_variables` → używaj wyłącznie tokenów `$primary`, `$surface`, `$text`, `$outline`, `$danger`, `$warning`, `$success` (zachowuje Light/Dark Mode).
   * `find_node_by_name` → konwencja warstw `TabBar/<Ekran>/<Komponent>` (`R0.1–R4.6`) oraz `Admin/<Ekran>/<Komponent>` (`A1.1–A1.3`).
   * `insert_node` / `update_node` / `duplicate_node` → buduj tylko ekrany bieżącego slice'a, pilnując celów dotykowych `>=48×48 pt`, `hide_tabbar_on_edit: true` na ekranach edycji oraz 5 stanów UX (`Loading`, `Populated`, `Empty`, `Error`, `Destructive`).
3. **Bramka UX (H2):** uruchom `lint_document` (`0` błędów, `brokenNav: 0`) oraz `get_screenshot` w trybach Light i Dark (`set_active_axis_value`).
4. **Uwaga o generatorze:** skrypt [OpenPencil/templates/generate_szablon_a.mjs](file:///c:/GitHub/_space_Antigravity/real-estate-agent/OpenPencil/templates/generate_szablon_a.mjs) służy do generowania nowego czystego szkieletu Szablonu A z JSON-a; istniejącą makietę `real-estate-ui.op` modyfikuj przez `openpencil-live` MCP lub UI, aby nie nadpisać ręcznych ekranów.

---

### 3.3 `MyFramework` Backend (`FastAPI` + `Pydantic v2` + `Schemathesis`)

**Katalog:** `apps/api/` (kod źródłowy w `apps/api/src/real_estate_agent/`).

**Jak używać (F3–F5):**
1. **Definicja kontraktu (SSoT):** dodaj/zmień modele Pydantic v2 w `apps/api/src/real_estate_agent/schemas/<zasob>.py` dziedziczące po `StrictModel` i `AuditFields` (z `StrEnum`, `Decimal`, `Field(description=..., examples=[...])`).
2. **Routing:** montuj standardowe zasoby przez `CRUDRouter` (`apps/api/src/real_estate_agent/core/crud_router.py`), a operacje domenowe jako jawnie otypowane routery z `workspace_id` scoping i `ErrorResponse`.
3. **Tryb szybkiego prototypu UX (`TinyDB` + `ScenarioMiddleware`):**
   ```powershell
   cd apps/api
   .\.venv\Scripts\uvicorn.exe real_estate_agent.main:app --reload --port 8000
   ```
   * Swagger UI: `http://127.0.0.1:8000/docs`, SSE: `http://127.0.0.1:8000/items/events`.
   * `ScenarioMiddleware` działa wyłącznie przy `APP_ENV=prototype` (nigdy w `staging`/`production`).
4. **Migracja na PostgreSQL 16 (F4):** zdefiniuj modele SQLAlchemy 2.0 + migrację Alembic (`pg_trgm`, polityki RLS `workspace_id`), podmień zależność na `AsyncSQLAlchemyRepository` i `RedisStreamsEventBroker` bez zmian w routerach ani UI.
5. **Eksport kontraktu OpenAPI 3.1 (po każdej zmianie schematu/routera):**
   ```powershell
   npm run export:api
   # albo: task contract:export
   ```
   Generuje deterministyczny [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json) bez uruchamiania serwera.
6. **Lint, testy jednostkowe i fuzzing kontraktowy OpenAPI 3.1:**
   ```powershell
   cd apps/api
   .\.venv\Scripts\ruff.exe check .
   .\.venv\Scripts\pytest.exe -v
   ```
   Test [tests/test_contract.py](file:///c:/GitHub/_space_Antigravity/real-estate-agent/apps/api/tests/test_contract.py) uruchamia **Schemathesis 4.x** dla wszystkich ścieżek OpenAPI (w tym SSE z `_max_events=1`).

---

### 3.4 `MyFramework` Frontend (`SvelteKit 2` + `Svelte 5` + `Tabler 1.7.5`)

**Katalog:** `apps/web/`.

**Jak używać (F3–F5):**
1. **Regeneracja typowanego klienta TS z lokalnego `openapi.json`:**
   ```powershell
   npm run sync:api
   # albo: task contract:sync
   ```
   Zapisuje klienta w `apps/web/src/client/` (konfiguracja: [apps/web/openapi-ts.config.ts](file:///c:/GitHub/_space_Antigravity/real-estate-agent/apps/web/openapi-ts.config.ts)). Nie edytuj plików w `src/client/` ręcznie i nie pisz surowego `fetch()` w komponentach.
2. **Praca deweloperska z testem 5 stanów UX:**
   ```powershell
   cd apps/web
   npm run dev
   ```
   * Aplikacja: `http://127.0.0.1:5173`.
   * Pasek `UxScenarioBar` w lewym dolnym rogu (widoczny tylko w `DEV`, usuwany automatycznie w `vite build`) pozwala symulować `normal`, `slow`, `empty`, `422`, `409`, `401`, `500` oraz przełączać motyw Light/Dark.
   * Strumienie SSE obsługuje `ResourceStream` (`src/lib/api/sse.svelte.ts`) z `Last-Event-ID`; [src/service-worker.ts](file:///c:/GitHub/_space_Antigravity/real-estate-agent/apps/web/src/service-worker.ts) twardo omija `/api/*` i `text/event-stream`.
3. **Bramka typów i build produkcyjny SSR:**
   ```powershell
   cd apps/web
   npm run check
   npm run build
   ```

---

### 3.5 `Hermes Agent` i `agent-factory-wizard` (`hermes-bundle`)

**Katalog:** `C:\GitHub\_space_Hermes\hermes-bundle`.

**Uruchomienie lokalnej instancji Hermesa (tworzy sieć `app-net`):**
```powershell
cd C:\GitHub\_space_Hermes\hermes-bundle
podman machine start
podman compose -f compose.yaml up -d
podman ps
curl.exe -s -o NUL -w "%{http_code}`n" http://127.0.0.1:9119/
```
* Dashboard lokalny: `http://127.0.0.1:9119/` (w Tailnecie: `https://hermes.<tailnet>.ts.net/`).
* Sidecar `hermes-tailscale` wystawia SOCKS5 na `127.0.0.1:1055` (do `ssh hermes-oci`).

**Deterministyczny cykl tworzenia/aktualizacji profilu (`agent-factory-wizard`):**
Pliki generowane w `dist/` oraz w profilu są **niemodyfikowalne ręcznie** — jedynym SSoT jest `project.json` w `HERMES_HOME/factory/<agent>/`.

```powershell
$AFW = "C:\GitHub\_space_Hermes\hermes-bundle\workspace\agent-factory-wizard\scripts"

# 0. Sprawdzenie środowiska
python "$AFW\preflight.py"

# 1. Inicjalizacja (lub import ADD.md) i zapis odpowiedzi (zmiana resetuje status do draft)
python "$AFW\project.py" init real-estate-agent --template split-pipeline
python "$AFW\project.py" set real-estate-agent agent.version '"2.0.0"' --q Q-R1-OBS-002

# 2. Walidacja reguł (NAM, DIR, CFG, SPL, TLS, SEC, DATA, ORC, AUT, MOD, VER, TST)
python "$AFW\validate.py" real-estate-agent

# 3. Zatwierdzenie specyfikacji (liczy SHA-256 specHash) i deterministyczny render (treeHash)
python "$AFW\project.py" approve real-estate-agent --by "Operator"
python "$AFW\render.py" real-estate-agent

# 4. Plan wdrożenia (Bramka H3 — drukuje token --confirm)
python "$AFW\deploy.py" real-estate-agent

# 5. Wdrożenie po akceptacji (tworzy backup, instaluje dystrybucję, crony zostają wstrzymane)
python "$AFW\deploy.py" real-estate-agent --version 2.0.0 --confirm <TOKEN> --upgrade

# 6. Weryfikacja na kopii DB (nigdy nie mutuje żywych danych)
python "$AFW\verify.py" real-estate-agent

# 7. Awaryjny rollback do poprzedniego buildu
python "$AFW\rollback.py" real-estate-agent --to <prev_version>
```

**Backup spójny wolumenu `hermes-data` (przed aktualizacją lub migracją na OCI):**
```powershell
cd C:\GitHub\_space_Hermes\hermes-bundle
.\scripts\backup-hermes.ps1          # online (snapshot SQLite + .tar + .sha256)
.\scripts\backup-hermes.ps1 -Final   # offline (zatrzymuje kontenery, pełny eksport do migracji)
```

---

### 3.6 `Taskfile.yml` i GitHub Actions — Automatyzacja Bramek CI

Wszystkie lokalne bramki zdefiniowano w [Taskfile.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/Taskfile.yml) i zsynchronizowano z [.github/workflows/ci.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.github/workflows/ci.yml):

| Cel | Z `task` | Bez `task` (PowerShell) |
|---|---|---|
| Eksport `openapi.json` | `task contract:export` | `npm run export:api` |
| Regeneracja SDK TS | `task contract:sync` | `npm run sync:api` |
| Bramka braku dryftu kontraktu | `task contract:check` | `npm run export:api; npm run sync:api; git diff --exit-code openapi.json apps/web/src/client` |
| Lint + testy + Schemathesis | `task test:api` | `cd apps/api; .\.venv\Scripts\ruff.exe check .; .\.venv\Scripts\pytest.exe -v` |
| Type-check + build PWA | `task test:web` | `cd apps/web; npm run check; npm run build` |
| Walidacja profilu Hermesa | `task hermes:check` | `python ..\hermes-bundle\workspace\agent-factory-wizard\scripts\validate.py real-estate-agent` |
| Pełne bramki CI | `task ci` | Kolejno: `contract:check` → `test:api` → `test:web` |
| Start / Stop lokalnego DEV | `task dev:up` / `task dev:down` | `podman compose -f infra/compose.dev.yml up -d --build` |

---

### 3.7 `Podman Compose` (DEV lokalny) i `OCI ARM64` (Quadlet + `pyinfra`)

#### Lokalny stos DEV (Windows 11 + Podman Machine WSL2)
Pliki: [infra/compose.dev.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/compose.dev.yml), [infra/Containerfile.api](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/Containerfile.api), [infra/Containerfile.web](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/Containerfile.web), [infra/Caddyfile](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/Caddyfile).

1. **Upewnij się, że sieć `app-net` istnieje** (uruchom `hermes-bundle/compose.yaml` albo utwórz sieć raz: `podman network create app-net`).
2. **Zbuduj obrazy OCI i uruchom stos DEV:**
   ```powershell
   podman compose -f infra/compose.dev.yml up -d --build
   podman ps
   ```
3. **Szybkie smoke-testy po starcie:**
   ```powershell
   # Publiczne proxy Caddy (:8080) -> API /health (200)
   curl.exe -s http://127.0.0.1:8080/api/health

   # Blokada wewnętrznego API Hermesa z zewnątrz (musi zwrócić 403)
   curl.exe -s -o NUL -w "%{http_code}`n" http://127.0.0.1:8080/api/internal/ingestion/active-scope

   # Strumień SSE bez buforowania przez Caddy (1 zdarzenie heartbeat)
   curl.exe -N "http://127.0.0.1:8080/api/items/events?_max_events=1"

   # Test widoczności API z wnętrza kontenera Hermes po sieci app-net
   podman exec hermes curl -s http://api:8000/health
   ```

#### Wdrożenie na zdalny DEV / Staging (OCI VPS ARM64)
Zgodnie z [docs/arch/architektura_real-estate-agent.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/architektura_real-estate-agent.md) §7 i [docs/case_llm_devops_v01.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/case_llm_devops_v01.md) §4:
1. **Pre-deploy backup (`DEP-02`):** kopia PostgreSQL (`pg_dump | zstd + age`) oraz Hermesa (`hermes backup -o`).
2. **Obrazy `linux/arm64`:** lokalny Windows Podman buduje domyślnie `linux/amd64`; pod OCI Ampere A1 buduj z `--platform linux/arm64` (lub w CI ARM64) i taguj `vX.Y.Z-<gitsha>`.
3. **Warstwa `MyFramework`:** wdrożenie Rootless Podman Quadlet (`caddy`, `web`, `api`, `postgres`, `redis` w `app-net.network`) przez `pyinfra` + migracja `alembic upgrade head`.
4. **Warstwa `Hermes Agent`:** `deploy.py real-estate-agent --version X.Y.Z --confirm <TOKEN> --upgrade` (lub delegowane `fleet-deploy.sh` po `TS_SOCKS5_SERVER: 127.0.0.1:1055` i `ssh hermes-oci`).
5. **Weryfikacja post-deploy:** `verify.py`, `hermes config check`, `hermes -p real-estate-agent fallback check`, smoke-test HTTPS/SSE przez Caddy → dopiero po `PASS` ręcznie wznów zadania cron (`DEP-05`) i zaktualizuj `implementation_status="done"` w `CASE-LLM`.

---

## 4. Checklista jednej iteracji (Vertical Slice)

* [ ] **F1 (`CASE-LLM`):** `get_context` → `analyze_blast_radius` → `apply_patch` (`slice_id`, encje, przepływ) → `run_diagnostics` (`0` cykli/sierot) → **Bramka H1**.
* [ ] **F2 (`OpenPencil`):** tylko ekrany slice'a → 5 stanów UX + cele `>=48×48 pt` → `lint_document` (`0` błędów) + `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** Pydantic v2 + `CRUDRouter` → `npm run export:api` → `npm run sync:api` → opcjonalnie `agent-factory-wizard` (`validate` → `approve` → `render`).
* [ ] **F4 (Kod):** migracja Alembic + PostgreSQL 16 (RLS/`pg_trgm`) + widoki Svelte 5 / Tabler (`src/client/`) + skrypty `no_agent` Hermesa.
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` (`contract:check`, `ruff`, `pytest` + `Schemathesis`, `svelte-check`, `vite build`) + `import_artifact(pydantic + openapi)` do `CASE-LLM` + `run_diagnostics`.
* [ ] **F6 (DEV / OCI):** **Bramka H3** (diff Alembic + plan/token `deploy.py`) → `podman compose -f infra/compose.dev.yml up -d --build` / OCI Quadlet + `verify.py` → status `done` w `CASE-LLM`.

---

## 5. Rozwiązywanie typowych problemów (Troubleshooting)

| Objaw | Przyczyna | Rozwiązanie |
|---|---|---|
| `network app-net not found` przy `compose.dev.yml` | Sieć zewnętrzna `app-net` nie została jeszcze utworzona. | Uruchom `hermes-bundle/compose.yaml` albo wykonaj `podman network create app-net`. |
| Konflikt `expectedRevision` w `CASE-LLM` | Plik `.case.json` zmienił się od ostatniego odczytu. | Wywołaj ponownie `get_context`, pobierz nowy `revision` i ponów `apply_patch`. |
| `podman cp` zwraca błąd `container "C" does not exist` | Klient Podman na Windows odrzuca ścieżki `C:\...`. | Przesyłaj pliki przez strumień stdin/tar (`Get-Content -Raw plik \| podman exec -i kontener sh -c "cat > /tmp/plik"`). |
| Utrata stanu fabryki Hermesa po restarcie | Dane zapisane w bind-mouncie `workspace` (`9p`) zamiast wolumenu `ext4`. | Trzymaj stan fabryki i profile wyłącznie w `HERMES_HOME=/opt/data` (`KNOWN_ISSUES.md` `K-12`). |
| `git diff` wykrywa zmiany w `openapi.json` lub `src/client/` w CI | Zaktualizowano schemat Pydantic bez uruchomienia eksportu/synchronizacji. | Uruchom `npm run export:api` i `npm run sync:api`, a następnie zacommituj wygenerowane pliki. |
| `EPERM: operation not permitted, mkdir` w `vite build` na Windows | Przejściowa blokada systemu plików podczas zapisu `.svelte-kit/output`. | Ponów `npm run build` (lub usuń `.svelte-kit/output` przed buildem). |
| Błąd `401` na `/api/plugins/...` w Hermesie | Oczekiwana bramka bezpieczeństwa `S-01`. | Zaloguj się do Hermes Dashboard (`:9119`) lub użyj sesji Tailscale Serve. |

---

## Źródła

* [docs/case_llm_devops_v01.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/case_llm_devops_v01.md) — pełna analiza opcji i architektura procesu MDAE DevOps.
* [H1_acceptance-modification_user_guide_v2.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/H1_acceptance-modification_user_guide_v2.md) — przewodnik akceptacji i modyfikacji Bramki H1 (`v2.0`) dla `SL-01`.
* [AGENTS.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/AGENTS.md) — zasady SSoT i szybka referencja komend.
* [Taskfile.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/Taskfile.yml) i [.github/workflows/ci.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.github/workflows/ci.yml) — definicje bramek automatyzacji.
* [.agents/skills/mdae-vertical-slice-devops/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/mdae-vertical-slice-devops/SKILL.md) — skill operacyjny pętli F1–F6.
* [docs/arch/architektura_real-estate-agent.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/architektura_real-estate-agent.md) i [docs/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/real-estate-agent.case.json) — architektura docelowa i wielostronicowy model `CASE-LLM` (`P1–P6`).
* [hermes-bundle/compose.yaml](file:///c:/GitHub/_space_Hermes/hermes-bundle/compose.yaml), [hermes-bundle/hermes-start_up.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/hermes-start_up.md) i [hermes-bundle/workspace/agent-factory-wizard/SKILL.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/SKILL.md) — operacje Hermesa i fabryki profili.
