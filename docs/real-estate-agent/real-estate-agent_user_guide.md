# Przewodnik użytkownika i procesu wytwórczego — `real-estate-agent`

> **Wersja:** `v0.6` (`2026-12-14`) · **Standard platformy:** `unity-platform v0.3.0` (`ADR-Unity-000..011`)

Praktyczny podręcznik obsługi wszystkich narzędzi oraz **kroków decyzji człowieka** w procesie **Unity Lean / MDAE Vertical Slice** (`L0 → Pętla fali L1–L3 → Wydanie HP`) na stosie `CASE-LLM` → `MyFramework` (`FastAPI` + `SvelteKit 2` / `Tabler 1.7.5` / `$lib/components/ux`) → `Hatchet` (`hatchet-bundle`) → `Podman Compose` → `OCI ARM64`.

---

## 1. Mapa procesu (`L0 → L1–L3 → HP`) i narzędzi E2E

Aplikację budujesz **falami (`W1–W3`, po 2–3 powiązane wycinki `SL-*`)**, z **bramkami człowieka opartymi o ryzyko (`HD` na falę, `HR` dla wycinków `R2/R3`, `HP` na wydanie)** oraz **3 poziomami bramek automatycznych (`task quick`, `task ci`, `task nightly` / `task release:check`)**.

```mermaid
flowchart LR
    L0["L0: Fundament i platforma DEV"] --> L1["L1: Discovery fali - prototyp UX na X-Proto-Mock i P0-P1"]
    L1 --> HD{"Bramka HD fali"}
    HD -->|"ZMIANY"| L1
    HD -->|"APPROVE"| L2["L2: contract:freeze - openapi.json i SDK TS"]
    L2 --> Start["slice:start - DoR i klasa R1 R2 R3"]
    Start -->|"R1"| Impl["L3: Backend DB RLS API Web Worker + task quick"]
    Start -->|"R2 lub R3"| HR{"Bramka HR - blast radius i przeplyw"}
    HR -->|"APPROVE"| Impl
    Impl --> CI["task ci + task dev:up + task smoke"]
    CI --> Done["slice:done - state done i deployed_sha"]
    Done -->|"kolejny wycinek"| Start
    Done -->|"koniec fali"| NextWave{"Kolejna fala MVP"}
    NextWave -->|"TAK"| L1
    NextWave -->|"NIE"| Rel["task release:check"]
    Rel --> HP{"Bramka HP wydania"}
    HP -->|"APPROVE"| OCI["OCI ARM64 Quadlet + pyinfra + smoke"]
```

### Szybki indeks narzędzi i adresów lokalnych

| Narzędzie | Adres / Ścieżka | Rola w procesie (SSoT) |
|---|---|---|
| **Agenty kodujące** | `.agents/skills/` + `AGENTS.md` | 7 skilli projektu + zasady SSoT i komendy `Taskfile.yml`. |
| **Postęp i bramki (`v2`)** | `delivery/slices.yaml` → `docs/STATUS.md` | Jedyny SSoT fal (`W1–W3`), klas ryzyka (`R1/R2/R3`), stanu (`state`) i bramek (`HD/HR/HP`). |
| **CASE-LLM** | UI `http://127.0.0.1:4173/` · MCP `case-llm` | 7-stronicowy model HLD/przepływów `docs/real-estate-agent/arch/real-estate-agent.case.json` (`P0–P6`, read-only dla CI wg `ADR-Unity-011`). |
| **OpenPencil** | UI `http://localhost:3100/` · MCP `openpencil-live` | Makieta referencyjna `OpenPencil/exports/real-estate-ui.op` i tokeny `OpenPencil/templates/design-tokens.json` (dokumentacja i tokeny, nie bramka CI wg `ADR-Unity-009`). |
| **MyFramework API** | `apps/api/` · `http://127.0.0.1:8000` (`/docs`) | FastAPI + Pydantic v2 `StrictModel` + `CRUDRouter` + `ScenarioMiddleware` (`X-Proto-Mock: 1`) + Alembic + Schemathesis. SSoT dla `openapi.json`. |
| **MyFramework Web** | `apps/web/` · `http://127.0.0.1:5173` | SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` PWA + komponenty 7 stanów UX (`$lib/components/ux`) + generowany SDK `apps/web/src/client/`. |
| **Hatchet (`hatchet-bundle`)** | `$UNITY_PLATFORM_DIR/hatchet-bundle` · `:8888` (`:7077` gRPC) | Wspólna platforma orkiestracji (`hatchet-lite` + `hatchet-postgres` + opcjonalny `hatchet-tailscale` + sieć `hatchet-net`). |
| **Taskfile & CI** | `Taskfile.yml` · `.github/workflows/ci.yml` | Poziomy bramek `quick` / `ci` / `nightly` / `release:check`, cykl wycinka (`slice:start`, `slice:done`, `gate:approve`) i `smoke` (`G-02-SMOKE`). |
| **Podman Compose / OCI** | `infra/compose.dev.yml` · `http://127.0.0.1:8080` | Lokalny DEV (`postgres`, `redis`, `api`, `worker`, `web`, `caddy` na `hatchet-net`) + zdalny OCI ARM64 (`Quadlet` + `pyinfra`). |

### Macierz Warstwowego SSoT (jeden właściciel każdego faktu)

| Warstwa systemu | Jedyny SSoT | Narzędzie / Artefakt | Projekcje pochodne (nigdy nie edytuj ręcznie) |
|---|---|---|---|
| **Wymagania MVP i plan wycinków** | `docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md` | Sekcje `0–9` (`UC-01..09`, `FN-01..12`, `BR-01..12`, `N5–N9`, `OPEN-*`) | Walidacja `task requirements:check` |
| **Postęp, fale i bramki człowieka** | `delivery/slices.yaml` (`version: 2`, `slices.schema.json`) | `task gate:approve`, `task slice:start`, `task slice:done`, `task status` | `docs/STATUS.md` (brak projekcji do `*.case.json`, `ADR-Unity-011`) |
| **HLD: Zakres, Aktorzy, Przepływy** | `docs/real-estate-agent/arch/real-estate-agent.case.json` (`P0–P6`) | MCP `case-llm` (`apply_patch`, `analyze_blast_radius`, `run_diagnostics`) | `export_view(format="llm_context")`, `markdown`, read-only `--diff-openapi` |
| **Kontrakt API i modele danych** | `apps/api/src/real_estate_agent/schemas/*.py` + routery FastAPI | Pydantic v2 `StrictModel`, Alembic | `openapi.json`, `apps/web/src/client/`, `Schemathesis`, mocki `X-Proto-Mock: 1` |
| **UX i 7 stanów ekranu (`ADR-Unity-007`)** | Kod `apps/web/src/routes/**/+page.svelte` + `$lib/components/ux` + `OpenPencil/templates/design-tokens.json` | Svelte 5 + Tabler 1.7.5 + `OpenPencil/screen-map.json` (code-first `Q13`) | `apps/web/src/lib/theme/tokens.css`, testy Playwright (`states`, `axe`, `48×48`) |
| **Orkiestracja i Brama LLM** | `apps/api/src/real_estate_agent/workflows/*.py` + `llm/*.py` | `hatchet-sdk`, `instructor`, `litellm`, `pytest` | Rejestracja workflowów i `RateLimit` w `hatchet-bundle` (`rea-python-pool`) |
| **Topologia DEV / OCI** | `$UNITY_PLATFORM_DIR/hatchet-bundle/compose.yaml`, `infra/*` | Podman Compose / Quadlet / `pyinfra` | Obrazy OCI (`linux/amd64` / `linux/arm64`) na sieci `hatchet-net` |

---

## 2. Kroki człowieka — kiedy zatrzymujesz się i co dokładnie robisz

W standardzie `Unity v0.6` człowiek nie zatwierdza każdego kroku technicznego osobno. Twoja uwaga jest skupiona wyłącznie w **5 konkretnych punktach decyzyjnych**:

| Moment | Co robisz jako człowiek | Dokładna komenda kończąca krok |
|---|---|---|
| **0. Start dnia / preflight** | Uruchamiasz wspólną platformę DEV i sprawdzasz, czy stacja robocza ma zielony preflight. | `task platform:up` → `task doctor` |
| **1. Bramka `HD` (raz na falę `W1/W2/W3`)** | Klikasz prototyp fali w przeglądarce/telefonie (`UxScenarioBar` + `X-Proto-Mock: 1`), sprawdzasz zrzuty Light/Dark, przegląd `openapi.json` i zakres `P0+P1` w `CASE-LLM`, zamykasz lub świadomie odraczasz `OPEN-*` fali. | `task gate:approve GATE=hd WAVE=W1 STATUS=approved BY="<imię>" COMMENT="OK"` następnie `task status` |
| **2. Start wycinka (DoR)** | Uruchamiasz automatyczną kontrolę DoR (brak otwartych `OPEN-*`, budżet, `HD=approved`, `WIP < 2`, podpowiedź klasy `R1/R2/R3`). | `task slice:start SL=SL-01a` *(z odroczonym blokerem: `uv run --project apps/api python tools/slice_lifecycle.py start --slice SL-01a --allow-deferred` + `task status`)* |
| **3. Bramka `HR` (tylko wycinki `R2` i `R3`)** | Dla `R1` **pomijasz**. Dla `R2/R3` (auth, RLS, Hatchet, LLM, TERYT, migracje destrukcyjne) sprawdzasz `analyze_blast_radius`, przepływ `CASE-LLM` (ok. 15 min), a dla `R3` również diff Alembic przed migracją. | `task gate:approve GATE=hr SLICE=SL-01a STATUS=approved BY="<imię>" REVISION=<sha256> ADVANCE=1 COMMENT="OK"` następnie `task status` |
| **4. Zamknięcie wycinka na DEV** | Po zielonym `task ci` i uruchomieniu lokalnego stosu (`task dev:up`) sprawdzasz działanie na `http://127.0.0.1:8080` i zamykasz wycinek z SHA commita. | `task slice:done SL=SL-01a SHA=<git-sha>` *(automatycznie uruchamia `task smoke` i `task status`)* |
| **5. Bramka `HP` (raz na wydanie MVP / OCI)** | Przeglądasz wynik `task release:check` (`ci` + `nightly` + read-only diff model ↔ OpenAPI), potwierdzasz świeży backup obu baz PG (`< 24 h`), `task vps:restore-drill` oraz plan rollbacku. | `task gate:approve GATE=hp STATUS=approved BY="<imię>" COMMENT="Gotowe do OCI"` → `task vps:deploy` → `task smoke` |

### Jak czytać klasy ryzyka wycinków w `real-estate-agent` (`delivery/slices.yaml`)

| Fala | Wycinki | Klasy ryzyka | Co wymaga Twojej bramki `HR` |
|---|---|---|---|
| **`W1`** | `SL-01a`, `SL-01b` (Auth invite-only, sesja, `AdminShell`) | `R3`, `R3` | Oba (uwierzytelnianie, uprawnienia, rewokacja `N7`) + decyzja `OPEN-01` (SMTP) |
| **`W2`** | `SL-02` (TERYT/SearchProfile), `SL-03` (Ingest/Matcher/SSE), `SL-04` (Detail/Compare) | `R2`, `R2`, `R1` | `SL-02` i `SL-03` (`pg_trgm`, Hatchet, SSE, `OPEN-03`); **`SL-04` bez `HR`** |
| **`W3`** | `SL-05` (Live SSE/VAPID), `SL-06` (Asystent/Raporty), `SL-07` (`/admin` + OCI) | `R2`, `R2`, `R3` | Wszystkie trzy (VAPID, LLM/SMTP, `/admin` + OCI) |

> **Zasada dla agenta i człowieka:** nigdy nie edytuj ręcznie pól `state`, `deployed_sha`, `done_at` ani `gates.*` w `delivery/slices.yaml` — używaj wyłącznie `task gate:approve`, `task slice:start` i `task slice:done`. Wszelkie próby cofnięcia `done` lub zamknięcia `not_started` są automatycznie blokowane kodem wyjścia `1`.

---

## 3. Kompletny scenariusz E2E (prompty, komendy, akcje krok po kroku)

Poniższa sekwencja prowadzi od startu dnia roboczego aż po wdrożenie produkcyjne na OCI ARM64. Każdy krok zawiera: **kto wykonuje**, **gotowy prompt dla agenta** (`LP1–LP6`, spójny z [unity_new_app_guide.md](../../../unity-platform/docs/unity/unity_new_app_guide.md)), **dokładną komendę terminala** oraz **akcję człowieka i warunek `PASS`**.

### Krok 0 — Start dnia i preflight środowiska (`⚙️ Terminal` + `👤 Człowiek`)

1. **Komenda** (w katalogu `real-estate-agent`):
   ```powershell
   task platform:up
   task doctor
   ```
2. **Akcja człowieka:** sprawdź, że `hatchet-net` i `:8888` są `UP`, a `task doctor` zwraca `0` błędów wymaganych (`MCP bundle SHA-256: match`).
3. **Warunek `PASS`:** `task doctor` = `exit 0`.

---

### Krok 1 (`LP1`) — Przygotowanie fali: wymagania, decyzje `OPEN-*` i `slices.yaml` (`👤 Człowiek` + `🧠 Agent`)

1. **Akcja człowieka:** rozstrzygnij (lub świadomie odrocz) otwarte decyzje `OPEN-*` dla bieżącej fali (np. `OPEN-01` dla `W1` w `docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md` §9.4).
2. **Prompt dla agenta (`LP1`):**
   ```text
   Pracujemy nad falą W1 (SL-01a, SL-01b) w real-estate-agent.
   Przeczytaj docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md (§2, §4, §5, §7, §8, §9) oraz delivery/slices.yaml.
   1. Zapisz moją decyzję dla OPEN-01: <wpisz dostawcę SMTP lub "ODROCZONE na DEV — logowanie linków do konsoli">.
   2. Zweryfikuj kompletność wymagań dla fali W1 (encje, RLS, błędy HTTP, 7 stanów UX) oraz przypisanie wave/risk/budget w delivery/slices.yaml.
   3. Uruchom task requirements:check i task status:check.
   ```
3. **Komenda weryfikująca:**
   ```powershell
   task requirements:check
   task status:check
   ```
4. **Warunek `PASS`:** `requirements:check PASS`, `status:check PASS`.

---

### Krok 2 (`LP2`) — Prototyp ekranów fali w `apps/web/` + kontrakt Pydantic + `CASE-LLM P0/P1` (`🧠 Agent`)

1. **Prompt dla agenta (`LP2`):**
   ```text
   Wykonaj Discovery fali W1 (SL-01a, SL-01b) w real-estate-agent zgodnie z AGENTS.md:
   1. Zdefiniuj schematy Pydantic v2 (StrictModel) i routery dla fali W1 w apps/api/src/real_estate_agent/schemas/ oraz zarejestruj trasy mocków w ScenarioMiddleware (mock_routes, X-Proto-Mock: 1) w main.py.
   2. Wyeksportuj kontrakt (task contract:export) i wygeneruj SDK TS (task contract:sync).
   3. Zbuduj klikalne ekrany fali W1 w apps/web/src/routes/ z użyciem wyłącznie $lib/components/ux (DataView, FormView, ActionConfirm, ConnectionBadge) i wygenerowanego SDK src/client/, pokrywając 7 stanów UX i cele >=48x48 px.
   4. Zaktualizuj OpenPencil/screen-map.json o nowe wdrożone trasy i operationIds.
   5. Zaktualizuj P0/P1 w docs/real-estate-agent/arch/real-estate-agent.case.json przez MCP case-llm (Dlaczego / Co, 0 cykli).
   6. Uruchom task quick, task docs:check i task screens:check.
   ```
2. **Komenda weryfikująca:**
   ```powershell
   task quick
   task docs:check
   task screens:check
   ```
3. **Warunek `PASS`:** `task quick`, `task docs:check` i `task screens:check` = `PASS`.

---

### Krok 3 (`LP3`) — Przegląd prototypu przez człowieka, Bramka `HD` i zamrożenie kontraktu (`👤 Człowiek` + `⚙️ Terminal`)

1. **Uruchomienie podglądu lokalnego** (2 terminale w `real-estate-agent`):
   ```powershell
   # Terminal 1 — API w trybie prototypu (mocki z Pydantic bez bazy danych)
   $env:APP_ENV="prototype"; $env:DB_BACKEND="tinydb"
   uv run --directory apps/api uvicorn real_estate_agent.main:app --reload --port 8000

   # Terminal 2 — Frontend PWA
   npm --prefix apps/web run dev
   ```
2. **Akcja człowieka (przeglądarka `http://127.0.0.1:5173` i widok mobilny `390×844`):**
   * Przeklikaj wszystkie ekrany fali `W1`.
   * W pasku `UxScenarioBar` (lewy dolny róg) sprawdź stany: `normal`, `slow`, `empty`, `422`, `409`, `401`, `500` oraz motyw `Light` i `Dark`.
   * Jeśli chcesz zmian w UI — opisz je agentowi po polsku i wróć do ponownego podglądu (bez ruszania bazy danych).
3. **Akceptacja Bramki `HD` i zamrożenie kontraktu (`L2`):**
   ```powershell
   task gate:approve GATE=hd WAVE=W1 STATUS=approved BY="<twoje-imie>" COMMENT="UX i kontrakt W1 OK"
   task status
   task contract:freeze
   ```
4. **Warunek `PASS`:** `docs/STATUS.md` pokazuje `W1 | approved`, `task contract:freeze` kończy się bez dryfu (`exit 0`).

---

### Krok 4 (`LP4`) — Start wycinka (`DoR`), analiza `R2/R3` (`HR`) i implementacja backendu (`👤 Człowiek` + `🧠 Agent`)

1. **Start wycinka (automatyczna kontrola DoR):**
   ```powershell
   task slice:start SL=SL-01a
   ```
   *(Jeśli `OPEN-01` został jawnie odroczony na DEV: `uv run --project apps/api python tools/slice_lifecycle.py start --slice SL-01a --allow-deferred` oraz `task status`.)*
2. **Przegląd `HR` *(wyłącznie dla wycinków `R2` i `R3`; dla `R1` przejdź od razu do pkt 3)*:**
   * **Prompt dla agenta (przepływ i wpływ `HR`):**
     ```text
     Wycinek SL-01a ma klasę ryzyka R3.
     Wywołaj get_context i analyze_blast_radius na docs/real-estate-agent/arch/real-estate-agent.case.json dla wszystkich węzłów dotykanych przez SL-01a, sprawdź przepływ na P6 (run_diagnostics = 0 błędów) i podaj mi:
     1. Tabelę wpływu direct/indirect,
     2. Plan migracji Alembic (expand -> deploy -> contract) oraz polityki RLS,
     3. Aktualną rewizję SHA-256 modelu CASE-LLM do wpisania w bramce HR.
     ```
   * **Akcja człowieka:** przejrzyj raport wpływu i plan migracji (oraz wizualnie stronę przepływu na `http://127.0.0.1:4173/`).
   * **Komenda akceptacji `HR`:**
     ```powershell
     task gate:approve GATE=hr SLICE=SL-01a STATUS=approved BY="<twoje-imie>" REVISION=<sha256-z-get_context> ADVANCE=1 COMMENT="Blast radius i migracje OK"
     task status
     ```
3. **Prompt dla agenta (`LP4` — implementacja wycinka):**
   ```text
   Zaimplementuj backend wycinka SL-01a i przepnij ekrany fali W1 z mocków na realne API:
   1. Dodaj modele SQLAlchemy 2.0, migrację Alembic (PostgreSQL 16 + RLS workspace_id) oraz repozytoria/serwisy w apps/api/src/real_estate_agent/.
   2. Przepnij widoki apps/web/src/routes/ dla SL-01a na realne endpointy SDK (z zachowaniem 7 stanów UX z $lib/components/ux).
   3. Dodaj deterministyczne testy pytest z markerami @pytest.mark.uc / @pytest.mark.nfr dla wszystkich tests[] z delivery/slices.yaml (N5, N7) oraz testy Playwright E2E dla nowych ekranów.
   4. Po każdej zmianie uruchamiaj task quick i nie łam zamrożonego kontraktu (sprawdź task contract:diff).
   ```
4. **Komenda weryfikująca w pętli:**
   ```powershell
   task quick
   ```
5. **Warunek `PASS`:** `task quick` = `exit 0` (`ruff`, `pytest`, `svelte-check`, `vite build`, `contract:check`, `sensitive:check`).

---

### Krok 5 (`LP5`) — Pełne bramki CI, wdrożenie na lokalny DEV, smoke i zamknięcie wycinka (`⚙️ Terminal` + `👤 Człowiek`)

1. **Pełny zestaw 15 bramek CI + migracje:**
   ```powershell
   task db:upgrade
   task ci
   ```
2. **Start pełnego stosu DEV w kontenerach Podman (`hatchet-net`) i smoke:**
   ```powershell
   task dev:up
   task smoke
   ```
3. **Akcja człowieka:** otwórz `http://127.0.0.1:8080`, wykonaj ręcznie ścieżkę główną wycinka na prawdziwym PostgreSQL 16 / Redis / Hatchet, zacommituj kod i odczytaj krótki hash commita (`git rev-parse --short HEAD`).
4. **Zamknięcie wycinka w SSoT (`delivery/slices.yaml` → `docs/STATUS.md`):**
   ```powershell
   $sha = git rev-parse --short HEAD
   task slice:done SL=SL-01a SHA=$sha
   ```
5. **Commit i push zmian (lub prompt do agenta):**
   ```powershell
   git status -sb
   git add -A
   git commit -m "feat(sl-01a): <krótki opis wycinka>"
   git push origin master
   ```
6. **Warunek `PASS`:** `task ci` = `PASS`, `task smoke` = `PASS`, `docs/STATUS.md` pokazuje `SL-01a | done`. Następnie powtórz **Krok 4–5** dla kolejnego wycinka fali (`SL-01b`), a po zakończeniu fali przejdź do **Kroku 1** dla kolejnej fali (`W2`, `W3`).

---

### Krok 6 (`LP6`) — Zamknięcie MVP, Bramka wydania `HP` i wdrożenie OCI ARM64 (`🧠 Agent` + `👤 Człowiek` + `⚙️ Terminal`)

1. **Bramka przedwydaniowa (pełne CI + nightly + read-only diff model ↔ OpenAPI):**
   ```powershell
   task release:check
   ```
2. **Prompt dla agenta (`LP6` — plan wydania i rollbacku):**
   ```text
   Przygotuj krótki plan wydania MVP na OCI ARM64:
   1. Podsumuj wynik task release:check (w tym ewentualne różnice z --diff-openapi).
   2. Wypisz listę migracji Alembic od ostatniego wydania i potwierdź brak migracji destrukcyjnych bez expand->deploy->contract.
   3. Podaj dokładną komendę rollbacku (task vps:rollback ROLLBACK_TAG=<poprzedni-sha> i ewentualny db:rollback).
   ```
3. **Backup obu baz PostgreSQL i ćwiczebne odtworzenie na hoście OCI:**
   ```powershell
   task vps:backup
   task vps:restore-drill
   ```
4. **Akcja człowieka — zatwierdzenie Bramki `HP`:**
   ```powershell
   task gate:approve GATE=hp STATUS=approved BY="<twoje-imie>" COMMENT="release:check + backup + restore-drill PASS"
   task status
   ```
5. **Wdrożenie produkcyjne OCI ARM64 i końcowy smoke:**
   ```powershell
   task vps:deploy
   task smoke -- --base-url https://<twoja-domena>
   ```
6. **Procedura awaryjna (gdy `smoke` na OCI zwróci `FAIL`):**
   ```powershell
   task vps:rollback ROLLBACK_TAG=<poprzedni-dobry-sha>
   # jeśli migracja wymaga cofnięcia (najpierw dry-run, potem --yes):
   task db:rollback -- --steps 1
   ```
7. **Warunek `PASS`:** `task smoke -- --base-url https://<twoja-domena>` = `exit 0`, `HP = approved` w `docs/STATUS.md`.

---

## 4. Konfiguracja środowiska roboczego (jednorazowo)

### Wymagane narzędzia na hoście (Windows 11)
* Python `3.11+` i `uv` (`apps/api/.venv` utworzone przez `uv pip install -e ".[prototype,postgres,workflows,dev]"`).
* Node.js `22+` i `npm` (`apps/web/node_modules` + przeglądarka Chromium dla Playwrighta: `npx playwright install chromium`).
* Podman + Podman Machine (WSL2) dla lokalnych kontenerów (`$UNITY_PLATFORM_DIR/hatchet-bundle` + `infra/compose.dev.yml`).
* `task` (go-task) dla jednolitych komend z `Taskfile.yml`.
* Weryfikacja gotowości jednym poleceniem: `task doctor` (sprawdza narzędzia, porty, `hatchet-net`, token i SHA-256 bundla MCP z `platform.lock`).

---

## 5. Przewodnik po narzędziach w procesie

### 5.1 `CASE-LLM` — Model HLD, Blast Radius i raport różnic (`ADR-Unity-011`)

**Plik modelu:** `docs/real-estate-agent/arch/real-estate-agent.case.json` · **Serwer MCP:** `case-llm` (`case-llm_case-llm`) · **Podgląd GUI:** `http://127.0.0.1:4173/`.

| Strefa | Kto wykonuje | Narzędzie | Zasada |
|---|---|---|---|
| **Odczyt, analiza wpływu, mutacje, diagnostyka, eksport** | **Wyłącznie agent przez MCP** | `get_context`, `analyze_blast_radius`, `apply_patch`, `run_diagnostics`, `export_view`, `import_artifact` | Walidacja Zod, atomowy zapis, `expectedRevision` (SHA-256). |
| **Przegląd wizualny i decyzje (`HD`/`HR`)** | **Człowiek** | SPA `http://127.0.0.1:4173/` (`Plik ▾`, `Odczytaj`, `FilterPanel`, `Analiza → Heatmap`) | Model otwiera się na `P0: Przewodnik po modelu` (`activePageId: "page-0"`). |
| **Kontrola w CI i przed wydaniem** | **Automat (read-only)** | `task docs:check` oraz `--diff-openapi openapi.json` w `task release:check` | CI **nigdy nie zapisuje** `*.case.json` (`tools/project_status.py` wycofane). |
| **Ręczna edycja `.case.json` w edytorze tekstu** | **ZABRONIONE** | — | Grozi uszkodzeniem schematu Zod i konfliktem `expectedRevision`. |

#### Operacje MCP używane w pętli fali (`L1`, `HR`, wydanie)
1. **Odczyt i rewizja (`get_context`):** ścieżka względna repozytorium `docs/real-estate-agent/arch/real-estate-agent.case.json` (zawsze pobieraj świeży `revision` przed zapisem).
2. **Analiza wpływu dla `R2/R3` (`analyze_blast_radius`):** `direction="both"`, `maxDepth=0` dla dotykanych węzłów na `page-1` (`P1`) i `page-2` (`P2`) — wyniki trafiają do przeglądu bramki `HR`.
3. **Aktualizacja `P0+P1` i przepływów `R2/R3` (`apply_patch`):** opisy węzłów zapisuj zawsze w `attributesPatch: { "description": "Dlaczego: ... Co: ..." }`; opis strony (`pages[].description`) wymaga tabeli `### Po co jest każdy element (Dlaczego / Co)` i **zera potrójnych backticków** (ochrona bloku Mermaid); każda strona ma 1 węzeł `note-guide-p<n>` (`role: "page-guide"`).
4. **Diagnostyka (`run_diagnostics`):** wymagane `0` cykli Tarjana SCC, `0` pustych grup, `0` nieopisanych węzłów na `page-0..page-N`.
5. **Kontrola przed wydaniem (`task release:check`):** uruchamia `check_case_docs.py docs/real-estate-agent/arch/real-estate-agent.case.json --repo-root . --diff-openapi openapi.json` (raport nieodwołanych endpointów bez modyfikacji modelu).

---

### 5.2 `OpenPencil` — Tokeny motywu i makieta referencyjna (`ADR-Unity-009`)

**Kanoniczny plik:** `OpenPencil/exports/real-estate-ui.op` (montowany w kontenerze OpenPencil jako `/workspace/exports/real-estate-ui.op`).

1. **Rola w `v0.6`:** źródło tokenów motywu (`OpenPencil/templates/design-tokens.json` → `task tokens:sync` → `apps/web/src/lib/theme/tokens.css`) oraz opcjonalna makieta koncepcyjna dla nowych ekranów. Nie jest bramką CI i nie blokuje wdrożenia.
2. **Podgląd przez MCP `openpencil-live` (`http://localhost:3100/`):** `open_document` → `/workspace/exports/real-estate-ui.op`, `find_node_by_name` (`TabBar/<Ekran>/<Komponent>`, `Admin/<Ekran>/<Komponent>`), `get_variables`, `get_screenshot`. Nigdy nie czytaj surowego pliku `.op` narzędziami tekstowymi.
3. **Mapa ekranów (`OpenPencil/screen-map.json`):** w `v0.6` działa w trybie **code-first** (`task screens:check` wymaga, aby każdy zadeklarowany ekran miał realną trasę `+page.svelte`, istniejące `operationId` w `openapi.json` oraz 7 stanów z `apps/web/src/lib/components/ux/index.ts`; pole `openpencilNode` jest opcjonalne, brak stanu `[PENDING]`).

---

### 5.3 `MyFramework` Backend (`FastAPI` + `Pydantic v2` + `X-Proto-Mock` + `Schemathesis`)

**Katalog:** `apps/api/` (kod w `apps/api/src/real_estate_agent/`).

1. **Kontrakt (SSoT):** definiuj modele Pydantic v2 (`StrictModel`, `AuditFields`, `StrEnum`, `Decimal`, `Field(examples=[...])`) w `apps/api/src/real_estate_agent/schemas/`.
2. **Prototyp fali bez bazy danych (`L-01`, `X-Proto-Mock: 1`):**
   * Przy `APP_ENV=prototype` `ScenarioMiddleware` (`core/proto_middleware.py` + `core/proto_factory.py`) obsługuje trasy z `mock_routes` i generuje deterministyczne, zwalidowane przez `model_validate(...).model_dump(mode="json")` payloady wprost z modeli Pydantic — bez ręcznych plików JSON i bez bazy danych.
   * Scenariusze `slow`, `empty`, `401`, `403`, `404`, `409`, `422`, `500` mają wyższy priorytet niż `mock` (możesz symulować np. `slow` + `mock`).
   * `ScenarioMiddleware` działa **wyłącznie** przy `APP_ENV=prototype` (nigdy na `staging`/`production`).
3. **Zamrożenie kontraktu fali (`L2`):**
   ```powershell
   task contract:freeze
   ```
   Eksportuje `openapi.json`, regeneruje klienta TS (`apps/web/src/client/`) i weryfikuje brak dryfu (`git diff --exit-code`).
4. **Szybkie testy vs pełne testy:**
   * W pętli kodowania: `task quick` (uruchamia `ruff`, `pytest` bez fuzzingu na `tinydb`, `svelte-check`, `vite build`, `sensitive:check` — ok. 30 s, działa też bez uruchomionego PG16).
   * Przed zamknięciem wycinka: `task ci` (pełny `pytest` ze `Schemathesis`, Playwright E2E, `docs:check`, `status:check`, `screens:check`, `tokens:check`, `eval:llm`, `trace:check`, `security:check`).

---

### 5.4 `MyFramework` Frontend (`SvelteKit 2` + `Svelte 5` + `Tabler 1.7.5` + `$lib/components/ux`)

**Katalog:** `apps/web/`.

1. **Współdzielone komponenty 7 stanów UX (`L-06`, `ADR-Unity-007`):**
   * Wszystkie 7 obowiązkowych stanów (`loading`, `populated`, `empty`, `error`, `destructive`, `degraded`, `offline`) implementuj przez komponenty z `apps/web/src/lib/components/ux/` (`DataView`, `FormView`, `ActionConfirm`, `ConnectionBadge`, `UX_STATES`) zamiast pisać powtarzalny markup per ekran.
   * Na ekranach mobilnych (`<768px`) zachowuj cele dotykowe `>=48×48 px` (`app.css`), przełączanie tabel na `.list-group`, `.modal-fullscreen-sm-down` oraz bypass `/api/*` + SSE w `src/service-worker.ts`.
2. **Klient API i SSE:** korzystaj wyłącznie z wygenerowanego SDK (`apps/web/src/client/`) oraz `ResourceStream` (`src/lib/api/sse.svelte.ts`) z obsługą `Last-Event-ID`.
3. **Podgląd prototypu fali (dla bramki `HD`):**
   ```powershell
   cd apps/web
   npm run dev
   ```
   Otwórz `http://127.0.0.1:5173` i użyj paska `UxScenarioBar` w lewym dolnym rogu (usuwanego automatycznie w `vite build`), aby przeklikać `normal`, `slow`, `empty`, `422`, `409`, `401`, `500` oraz motyw Light/Dark.
4. **Testy E2E i regresja wizualna:** `task test:web:e2e` (mobile `390×844` + desktop `1440×900`, WCAG AA `axe`, cele `48×48`, snapshoty wizualne i kontrakt komponentów `ux/`).

---

### 5.5 `hatchet-bundle` (`Hatchet Engine`), `Python Worker Pool` i `LiteLLM + Instructor`

**Katalog wspólnej platformy:** `$UNITY_PLATFORM_DIR/hatchet-bundle` · **Kod workflowów i bramy LLM:** `apps/api/src/real_estate_agent/workflows/` i `llm/`.

1. **Start platformy DEV (tworzy sieć `hatchet-net` i uruchamia `:8888`):**
   ```powershell
   task platform:up
   task platform:status
   ```
2. **Lokalny worker (`rea-python-pool`, limit `<=15 RPM`):**
   ```powershell
   task worker:dev
   ```
3. **Weryfikacja bramy LLM:** `task eval:llm` (offline golden set `11/11 = 1.000`) oraz `task eval:llm:live` (z kluczami dostawcy w harmonogramie nocnym).
4. **Backup `hatchet-postgres` (przed aktualizacją / OCI):** w `$UNITY_PLATFORM_DIR/hatchet-bundle` uruchom `.\scripts\backup-hatchet.ps1` (online + `.sha256`).

---

### 5.6 `Taskfile.yml` — Kompletna mapa komend (`v0.6`)

| Cel | Komenda `task` | Kiedy używać |
|---|---|---|
| Preflight stacji roboczej | `task doctor` | Start dnia / problemy środowiskowe |
| Start / status platformy DEV | `task platform:up` · `task platform:status` | Raz dziennie przed DEV |
| Szybka pętla wewnętrzna (`L-05`) | `task quick` | Po każdym kroku agenta (~30 s) |
| Pełne bramki CI (15 bramek) | `task ci` | Raz przed zamknięciem wycinka |
| Ciężkie bramki nocne (`L-05`) | `task nightly` · `task nightly:live` | Nocny CI / przed `HP` |
| Bramka przed wydaniem (`L-07`) | `task release:check` | Przed zatwierdzeniem bramki `HP` |
| Zamrożenie kontraktu fali | `task contract:freeze` | Koniec `L1` / wejście do `L2` |
| Eksport OpenAPI / sync SDK TS | `task contract:export` · `task contract:sync` | Po zmianie schematów Pydantic |
| Wykrywanie łamiących zmian API | `task contract:diff` | Przed zmianami w zamrożonej fali |
| Zatwierdzenie bramek `HD`/`HR`/`HP` | `task gate:approve GATE=hd WAVE=W1 STATUS=approved BY=...` | Decyzje człowieka (`HD`/`HR`/`HP`) |
| Start wycinka (DoR) | `task slice:start SL=SL-01a` | Rozpoczęcie wycinka w fali |
| Zamknięcie wycinka (smoke + `done`) | `task slice:done SL=SL-01a SHA=<git-sha>` | Po wdrożeniu na DEV i smoke |
| Status i walidacja `slices.yaml` | `task status` · `task status:check` | Po zmianach wycinków |
| Smoke HTTP + SSE + Caddy (`G-02`) | `task smoke` · `task smoke -- --dry-run` | Po `task dev:up` i `vps:deploy` |
| Migracje Alembic | `task db:upgrade` · `task db:rollback` | Zmiany schematu PostgreSQL 16 |
| Start / stop / logi DEV (`Podman`) | `task dev:up` · `task dev:down` · `task dev:logs` | Weryfikacja kontenerów lokalnie |
| Operacje OCI ARM64 (`pyinfra`) | `task vps:backup` · `task vps:restore-drill` · `task vps:deploy` · `task vps:rollback ROLLBACK_TAG=<sha>` | Wydanie MVP po bramce `HP` |

---

### 5.7 `Podman Compose` (DEV lokalny) i `OCI ARM64` (Quadlet + `pyinfra`)

#### Lokalny stos DEV (`http://127.0.0.1:8080`)
1. Upewnij się, że `hatchet-net` działa (`task platform:status`).
2. Zbuduj obrazy, uruchom kontenery i migracje: `task dev:up`.
3. Uruchom deterministyczny smoke-test (`G-02-SMOKE`):
   ```powershell
   task smoke
   ```
   Sprawdza kolejno `/api/health` (`200`, `status=ok`), bezbuforowe SSE (`X-Accel-Buffering: no`) oraz brak portów `:8888`/`:7077` w `infra/Caddyfile`.
4. Zamknij wycinek w SSoT: `task slice:done SL=SL-01a SHA=<git-sha>`.

#### Wydanie MVP na zdalny OCI ARM64 (dopiero po bramce `HP`)
1. Uruchom `task release:check` (pełne `ci` + `nightly` + read-only `--diff-openapi`).
2. Wykonaj backup obu baz PostgreSQL (`task vps:backup`) oraz ćwiczebne odtworzenie (`task vps:restore-drill`).
3. Zatwierdź bramkę wydania: `task gate:approve GATE=hp STATUS=approved BY="<imię>" COMMENT="..."`.
4. Wdróż przez Quadlet/`pyinfra`: `task vps:deploy`, a następnie zweryfikuj `task smoke -- --base-url https://<domena>`.
5. W razie regresji cofnij tag obrazu: `task vps:rollback ROLLBACK_TAG=<poprzedni-sha>` (oraz w razie potrzeby `task db:rollback`).

---

## 6. Checklista jednej fali i wycinka (`v0.6`)

* [ ] **L0 / Preflight:** `task platform:up` + `task doctor` = `0` błędów wymaganych.
* [ ] **L1 (Discovery fali):** kompletne wymagania fali, prototyp ekranów fali w `apps/web/` (`$lib/components/ux` + `X-Proto-Mock: 1`), `P0+P1` aktualne w `CASE-LLM`, `task quick` PASS.
* [ ] **👤 Bramka `HD` fali:** przegląd prototypu + `openapi.json` → `task gate:approve GATE=hd WAVE=W<n> STATUS=approved BY=...` → `task status` → `task contract:freeze`.
* [ ] **L3 Start wycinka:** `task slice:start SL=SL-0X` (DoR PASS).
* [ ] **👤 Bramka `HR` *(tylko `R2/R3`)*:** przegląd `analyze_blast_radius` i przepływu `CASE-LLM` → `task gate:approve GATE=hr SLICE=SL-0X STATUS=approved BY=... REVISION=<sha256> ADVANCE=1`.
* [ ] **L3 Implementacja:** Alembic + PG 16 (RLS) + API + przełączenie ekranów z mocka na SDK + Worker/LLM + testy (`@pytest.mark.uc`/`nfr`) → `task quick` po każdym kroku.
* [ ] **L3 Zamknięcie wycinka:** `task ci` (15/15 bramek PASS) → `task dev:up` → `task slice:done SL=SL-0X SHA=<sha>` (uruchamia `task smoke` i aktualizuje `docs/STATUS.md`).
* [ ] **👤 Bramka `HP` (wydanie MVP):** `task release:check` + `task vps:backup` + `task vps:restore-drill` → `task gate:approve GATE=hp STATUS=approved BY=...` → `task vps:deploy` + `task smoke`.

---

## 7. Rozwiązywanie typowych problemów (Troubleshooting)

| Objaw | Przyczyna | Rozwiązanie |
|---|---|---|
| `slice: DoR failed: W1.hd is pending` przy `task slice:start` | Fala nie ma jeszcze zatwierdzonej bramki `HD`. | Zatwierdź falę: `task gate:approve GATE=hd WAVE=W1 STATUS=approved BY=...` i uruchom `task status`. |
| `slice: cannot start SL-01a: current state is 'done'` | Ochrona przed cichym cofnięciem zamkniętego wycinka (`D2`). | Nie uruchamiaj `slice:start` na wycinku poza `not_started`; nowe prace dodaj jako kolejny wycinek. |
| `slice: cannot close SL-01a: current state is 'not_started'` | Ochrona DoR w `slice:done` (`D3`). | Wycinek musi przejść przez `task slice:start` (stan `in_progress`/`implemented`/`dev_ready`). |
| `screens:check FAIL` po dodaniu nowej trasy | W `v0.6` nie ma stanu `[PENDING]` — brakuje `+page.svelte` lub `operationId` w `openapi.json`. | Zsynchronizuj `OpenPencil/screen-map.json` ze stanem wdrożonych tras i `task contract:export`. |
| `network hatchet-net not found` przy `compose.dev.yml` | Wspólna platforma `hatchet-bundle` nie została uruchomiona. | Uruchom `task platform:up` (lub `podman network create hatchet-net`). |
| Konflikt `expectedRevision` w `CASE-LLM` | Plik `.case.json` zmienił się od ostatniego odczytu. | Wywołaj ponownie `get_context`, pobierz nowy `revision` i ponów `apply_patch`. |
| `git diff` wykrywa zmiany w `openapi.json` lub `src/client/` | Zmieniono schemat Pydantic bez eksportu/synchronizacji. | Uruchom `task contract:freeze` (lub `contract:export` + `contract:sync`) i zacommituj wynik. |
| `EPERM: operation not permitted, mkdir` w `vite build` na Windows | Przejściowa blokada systemu plików podczas zapisu `.svelte-kit/output`. | Ponów `npm run build` (lub usuń `.svelte-kit/output` przed buildem). |
| Błąd `429` lub timeout od głównego dostawcy LLM | Przeciążenie `provider:main` (`MOD-01`). | Zweryfikuj konfigurację `LiteLLM Router` (`fallbacks` do `MOD-02`) oraz klucze `LLM_MAIN_API_KEY` / `LLM_FB1_API_KEY` w `.env`. |

---

## Źródła

* [requrements_real-estate-agent_for_unity_app.md](requrements_real-estate-agent_for_unity_app.md) — skonsolidowana specyfikacja wymagań MVP, architektury v2, `Hatchet`, `real-estate-ui` i planu wycinków `SL-01..SL-07`.
* [AGENTS.md](../../AGENTS.md) — hierarchia SSoT i szybka referencja komend `Unity v0.6`.
* [Taskfile.yml](../../Taskfile.yml) i [ci.yml](../../.github/workflows/ci.yml) — definicje bramek `quick` / `ci` / `nightly` / `release:check`.
* [slices.yaml](../../delivery/slices.yaml) i [STATUS.md](../STATUS.md) — SSoT postępu fal `W1–W3` i bramek `HD/HR/HP`.
* [unity_process_standard.md](../../../unity-platform/docs/unity/unity_process_standard.md), [unity_adr_register.md](../../../unity-platform/docs/unity/unity_adr_register.md) (`ADR-Unity-000..011`) oraz [unity_platform_reference.md](../../../unity-platform/docs/unity/unity_platform_reference.md) — standard procesu `v0.6` i dokumentacja platformy Unity `v0.3.0`.
