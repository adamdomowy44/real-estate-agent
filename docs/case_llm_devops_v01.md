# Proces DevOps i Model-Driven Agent Engineering (MDAE) dla ekosystemu `CASE-LLM` + `OpenPencil` + `MyFramework` + `Hermes Agent`

> **Status dokumentu:** Zatwierdzone (Opcja C) — prace porządkowe „Dnia 0” (§6.1) zostały wdrożone `2026-12-08`. Sekcja 1.1 utrwala historyczny stan bazowy sprzed Dnia 0; bieżący postęp iteracji (`SL-01..SL-07`) śledzony jest w [docs/delivery_tasks.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/delivery_tasks.md), a aktualna instrukcja obsługi w [docs/real-estate-agent_user_guide.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent_user_guide.md).

## TL;DR

Rekomendowanym podejściem jest **Hybrydowy MDAE w rytmie Vertical Slice (Opcja C)**: wielostronicowy plik `*.case.json` w `CASE-LLM` pełni rolę żywej mapy HLD/przepływów i analizy wpływu (`blast radius`, Tarjan SCC), podczas gdy wykonywalnym źródłem prawdy kontraktu są modele **Pydantic v2 → OpenAPI 3.1** (`MyFramework`) oraz **`project.json`** (`agent-factory-wizard`), synchronizowane z powrotem (*Reverse-Sync*) do `CASE-LLM` na końcu każdej iteracji. Każda iteracja dostarcza **1 pionowy wycinek E2E** (HLD → prototyp ekranu w `OpenPencil` → kontrakt i implementacja → testy automatyczne → kontener OCI na DEV) z **3 bramkami decyzyjnymi człowieka** i **6 automatycznymi bramkami jakości**, bez dokładania ciężkich platform spoza obecnego stosu.

---

## 1. Diagnoza stanu obecnego `real-estate-agent` i `hermes-bundle`

Audyt obu repozytoriów ujawnia dojrzały zestaw narzędzi, ale też **realny dryft specyfikacyjny** wynikający z projektowania „poziomego” (cały FRD, cały `openapi.json`, cała architektura v2 przed uruchomieniem pierwszego pionowego wycinka E2E).

### 1.1 Wykryte rozbieżności i luki w bieżącym środowisku

| Obszar | Stan faktyczny w repozytoriach | Skutek dla kontroli projektu |
|---|---|---|
| **Kontrakt `openapi.json` vs FRD v2 vs Architektura v2** | `openapi.json` (7686 linii, 28 ścieżek, 72 schematy) opisuje starszą wersję **single-tenant / 18 dzielnic Warszawy / SQLite `real-estate-ui.db` / Tailscale Serve**. Brak w nim `/auth/*`, `/workspaces/{wsId}/*`, `/geo/*`, `/push/*`, `/assistant/*`, `/internal/ingestion/*`, `/admin/*`, mimo że `AGENTS.md` stawia `openapi.json` na 1. miejscu w hierarchii SSoT. | Sprzeczność między priorytetem SSoT #1 (`openapi.json`) a zakresem MVP (`docs/frd_real-estate-agent_v2.md` i `docs/arch/architektura_real-estate-agent.md`). |
| **Rozbieżność ścieżek API w 4 źródłach** | Ten sam obszar ma różne ścieżki: `/maintenance/history/reset` (`openapi.json`) vs `/history/maintenance/reset` (`FRD` i `real-estate-agent.case.json`) vs `/workspaces/{wsId}/history/reset` (`architektura_real-estate-agent.md`); oraz `/internal/ingestion/active-scope` + `/listings/batch` (`architektura`) vs `/internal/ingestion/active-cities` + `/offers` (`myframework-hermes-bridge/SKILL.md`). | LLM generujący kod na podstawie losowo przeczytanego pliku tworzy niekompatybilne endpointy. |
| **Model `docs/arch/real-estate-agent.case.json`** | Pojedyncza strona `component` (34 węzły: Aktorzy, UC, Moduły + 1 notatka `ui-phase-0`), bez stron `pydantic`, `openapi`, `activity`/`state` ani warstwy runtime Hermesa. `run_diagnostics` wykrywa **2 węzły osierocone** (`FN-10`, `FN-12`) i **12 kandydatów SPOF** (mieszanie aktorów z komponentami). Wszystkie węzły MVP mają `implementation_status: "not_started"`. | Model nie odzwierciedla ani encji/metod/atrybutów, ani faktycznego stanu kodu. |
| **Kod `apps/api` i `apps/web`** | Oba katalogi to czysty starter Copier z `MyFramework` (`ItemCreate`/`ItemPatch`/`ItemResponse` na `/items`, `TinyDBRepository`). `apps/web/openapi-ts.config.ts` czyta live URL `http://localhost:8000/openapi.json` i zapisuje SDK do `src/lib/api/generated`, podczas gdy `AGENTS.md` i `openpencil-svelte-tabler/SKILL.md` wskazują `src/client/`. | `npm run sync:api` generuje klienta ze startera `/items` do innego katalogu niż oczekiwany przez instrukcje. |
| **Infrastruktura lokalna DEV (`infra/docker-compose.yml`)** | Zawiera wyłącznie `postgres:16-alpine` i `api` uruchamiane z `pip install` w runtime. Brak `Containerfile`, `redis:7-alpine`, `web`, `caddy` oraz podpięcia do sieci `app-net` z `hermes-bundle/compose.yaml`. | Brak powtarzalnego środowiska DEV łączącego `MyFramework` z `Hermes Agent`. |
| **Makieta `OpenPencil` vs parametry** | `OpenPencil/exports/real-estate-ui.op` ma fazę 0 (`779` węzłów), ale `OpenPencil/templates/szablon-a-params.json` zawiera nadal dane generycznego szablonu (`serwis terenowy / Zlecenie`). Brak bramki `lint_document` w CI. | Ryzyko przypadkowego nadpisania makiety lub rozjazdu z ekranami `R0.1–R4.6` i `A1.1–A1.3`. |
| **Fabryka `hermes-bundle/workspace/agent-factory-wizard`** | Najbardziej dojrzały element ekosystemu: deterministyczny cykl `project.json` (`specHash`) → `validate.py` → `render.py` (`treeHash`) → `deploy.py --confirm <TOKEN>` → `verify.py` (na kopii DB) → `rollback.py`. Zidentyfikowane ograniczenia runtime: obraz Windows to `x86_64` (OCI docelowo `ARM64`), `podman cp` nie obsługuje ścieżek `C:\`, a trwały stan musi leżeć w wolumenie `HERMES_HOME=/opt/data` (`K-12`), nie w bind-mouncie `workspace`. | Gotowy wzorzec deterministycznej kontroli zmian, który należy rozszerzyć na warstwę `CASE-LLM` + `MyFramework`. |

### 1.2 Ujednolicenie terminologii

| Termin w prompcie / starszych plikach | Standard kanoniczny w ekosystemie | Uwaga |
|---|---|---|
| `Agent Hertmes` | **Hermes Agent** (`v0.23.1` w lokalnym obrazie, dokumentacja do `v0.23.6`) | Profil domenowy: `profiles/real-estate-agent`. |
| `case_llm` | **CASE-LLM** (serwer MCP `case-llm_case-llm`, pliki `*.case.json`) | Mutacje wyłącznie przez MCP (`get_context` + `expectedRevision`). |
| `real-estate-ui.db` (SQLite w `openapi.json`) | **PostgreSQL 16** (`AsyncSQLAlchemyRepository` + Alembic + `pg_trgm` + RLS `workspace_id`) | `TinyDBRepository` wyłącznie w `APP_ENV=prototype`; SQLite `data/<name>.db` wyłącznie jako lokalny stan pomocniczy wewnątrz profilu Hermesa (`DATA-02`). |
| `domain_api_facade` vs kanał API | **`domain_api_facade`** = zewnętrzne API `MyFramework` (`apps/api`) po sieci `app-net` | Zgodnie z `ORC-05` w `implementation-rules.md` to integracja REST Hermesa, nie kanał konwersacyjny. |

---

## 2. Porównanie opcji podejścia DevOps (Pros & Cons)

| Kryterium | Opcja A: Document-Driven (Status Quo) | Opcja B: Pełne Round-Trip MDE + Ciężkie CI/CD | Opcja C: Hybrydowy MDAE + Vertical Slice (Rekomendowana) |
|---|---|---|---|
| **Zasada działania** | Ręczny FRD + ręczny `openapi.json` + 1-stronicowy diagram `CASE-LLM` + cała makieta `OpenPencil` przed kodowaniem. | Jeden meta-model generujący 100% kodu FastAPI, SQLAlchemy, Svelte i Hermesa + orkiestrator (np. Kubernetes / ArgoCD / Temporal). | **Warstwowy SSoT:** HLD i przepływy w wielostronicowym `CASE-LLM`, kontrakt w Pydantic v2 → OpenAPI 3.1, konfiguracja Hermesa w `project.json`, UX w `OpenPencil` per slice, **Reverse-Sync** encji/API z kodu do `CASE-LLM`. |
| **Zalety (Pros)** | Zerowy narzut na skrypty klejące na starcie; pełna swoboda edycji prozy. | Teoretycznie 100% automatyczna zgodność modelu i kodu; centralna orkiestracja wdrożeń. | **Minimalny stos narzędzi** (wyłącznie już posiadane + `Taskfile.yml`); brak dryftu dzięki jednokierunkowej kompilacji i Reverse-Sync; pełna widoczność HLD na poziomie encji/metod/atrybutów w `CASE-LLM`; szybkie przyrosty E2E na DEV (1–3 dni/slice); silna kontrola człowieka w 3 bramkach. |
| **Wady (Cons)** | Udowodniony dryft między 4 plikami SSoT; brak odzwierciedlenia działającego systemu w `CASE-LLM`; wysokie ryzyko halucynacji LLM na dużym kontekście. | Ogromny koszt budowy i utrzymania generatorów; łamliwy round-trip przy niestandardowej logice (`Inverted Filter Matcher`, `RPM Budget Governor`, `Web Push VAPID`); nadmiarowa infrastruktura dla małego zespołu. | Wymaga jednorazowego porządku „Dnia 0” (~1–2 dni) i twardej dyscypliny nieedytowania artefaktów generowanych (`openapi.json`, `src/client/`, `dist/`, `*.case.json`). |
| **Kontrola nad LLM** | Niska (proza dopuszcza interpretacje). | Wysoka, ale kosztem paraliżu zmian. | **Bardzo wysoka** — ścisły rozdział: LLM pracuje na `llm_context` i kodzie w obrębie 1 slice'a, a deterministyczne skrypty weryfikują każdy kontrakt. |

**Uzasadnienie wyboru Opcji C:** W ekosystemie istnieje już pełny fundament pod MDAE (`CASE-LLM` ma natywne kodeki `import_artifact` dla `pydantic` i `openapi` oraz `export_view(format="llm_context")`; `MyFramework` ma `CRUDRouter` + `ScenarioMiddleware` + `Schemathesis` + `@hey-api/openapi-ts`; `hermes-bundle` ma `agent-factory-wizard` z `specHash`/`treeHash`). Opcja C spina te istniejące mechanizmy w zamkniętą pętlę bez wprowadzania ani jednego ciężkiego narzędzia zewnętrznego.

---

## 3. Wzorzec architektoniczny: Warstwowy SSoT i Wielostronicowy `CASE-LLM`

Aby projekt i działający system zawsze się pokrywały, **każdy fakt ma dokładnie jednego właściciela (SSoT)**, a pozostałe artefakty są jego deterministyczną projekcją.

### 3.1 Macierz własności SSoT (Zero nakładających się źródeł prawdy)

| Warstwa systemu | Jedyny SSoT | Narzędzie / Artefakt | Projekcje pochodne (generowane / synchronizowane) |
|---|---|---|---|
| **HLD: Zakres, Aktorzy, UC, Moduły, Przepływy, Zależności** | `docs/arch/<app>.case.json` (strony `scope-c4`, `flows-*`, `hermes-topology`) | `CASE-LLM` MCP (`apply_patch`, `analyze_blast_radius`, `run_diagnostics`) | `export_view(format="llm_context")` (wejście dla LLM i `agent-factory-wizard`), `mermaid`, `markdown`, `bpmn_xml` |
| **Model Danych, Encje, Atrybuty, Metody API (Kontrakt)** | `apps/api/src/<pkg>/schemas/*.py` (Pydantic v2 `StrictModel`) + routery FastAPI (`CRUDRouter`) | Python / FastAPI / Alembic | `openapi.json` (eksport z `app.openapi()`), `apps/web/src/client/` (`@hey-api/openapi-ts`), testy fuzzingowe `Schemathesis`, strony `domain-pydantic` i `api-openapi` w `*.case.json` (**Reverse-Sync**) |
| **Makieta UX i Stany UI (`S1–S5`)** | `OpenPencil/exports/<app>.op` | `openpencil-live` MCP (`insert_node`, `lint_document`, `get_screenshot`) | Widoki `apps/web/src/routes/*` (Svelte 5 + Tabler 1.7.5) |
| **Konfiguracja i Procedury Agenta Hermes** | `factory/<agent>/project.json` (`specHash`) | `agent-factory-wizard` (`project.py`, `validate.py`, `render.py`) | `config.yaml`, `SOUL.md`, `SKILL.md`, `cron/jobs.json`, `scripts/*`, `distribution.yaml` (`treeHash`) |
| **Topologia DEV / OCI** | `infra/compose.dev.yml` + `infra/quadlet/*.container` + `infra/pyinfra/` + `hermes-bundle/compose.yaml` | Podman Compose / Quadlet / `pyinfra` | Kontenery OCI połączone siecią `app-net` + prywatny kanał Tailscale |

### 3.2 Kanoniczna struktura wielostronicowa pliku `*.case.json` (Granulacja: Encje, Metody, Atrybuty)

Zamiast 1 strony mieszającej role biznesowe z komponentami, model `CASE-LLM` utrzymuje **5 wyraźnie rozdzielonych typów stron** w jednym pliku `docs/arch/<app>.case.json`:

1. **`P1: scope-c4` (`diagramProfile: "c4"` lub `"component"`):** Kontenery runtime (`apps/web`, `apps/api`, `PostgreSQL 16`, `Redis 7`, `Hermes Agent`, portale zewnętrzne), moduły `FN-*` i przypisanie do `slice_id` oraz `implementation_status` (`planned` | `in_progress` | `dev_deployed` | `done`). Brak luźnych węzłów aktorów mieszanych z analizą SPOF komponentów.
2. **`P2: use-cases` (`diagramProfile: "use_case"`):** Aktorzy (`ROL-*`, `SYS-*`), przypadki użycia (`UC-*`), reguły biznesowe (`BR-*`) oraz cross-referencje (`add_cross_reference`) do modułów na `P1` i ekranów `SCR-*`.
3. **`P3: domain-pydantic` (`diagramProfile: "pydantic"` / `"class_diagram"`):** Encje domenowe (`uml_class`) z **atrybutami, typami, walidatorami i relacjami** (`composition`, `aggregation`, `association`). W fazie projektowania slice'a powstaje szkic, a po implementacji jest nadpisywany/aktualizowany deterministycznie przez `import_artifact(format="pydantic", mode="new_page" / sync)`.
4. **`P4: api-openapi` (`diagramProfile: "openapi"`):** Endpointy REST i SSE (metody HTTP, ścieżki, schematy żądań/odpowiedzi, kody `401/403/409/410/422`) importowane deterministycznie z wygenerowanego `openapi.json` przez `import_artifact(format="openapi")` i powiązane cross-referencjami z encjami na `P3` oraz modułami na `P1`.
5. **`P5+: flow-<slice>` (`diagramProfile: "activity"` / `"state"` / `"bpmn"`) oraz `hermes-topology` (`component`):** Aktywności na obiektach Pydantic (krok po kroku, w tym `ScanRun` `state`, `City-Level Ingest`, `Filter Assistant Read-Only`) oraz inwentarz obiektów Hermesa (`profile`, `skill`, `cron_job`, `flow`, `integration`, `secret`) sprzężony 1:1 z `project.json`.

---

## 4. Proces DevOps E2E — Pętla Iteracyjna Vertical Slice (6 Faz, 3 Bramki Człowieka)

**Reguła rozmiaru iteracji (Slice Budget):** 1 iteracja = **1 `UC` lub spójna podgrupa wymagań**, maks. `1–3` ekrany, `3–6` endpointów, `1–2` migracje Alembic. Zapobiega to rozrostowi kontekstu LLM i utrzymuje krótki czas dostarczenia na DEV (`1–3` dni).

```mermaid
flowchart LR
    F1["F1: Analiza i HLD w CASE-LLM"] --> G1{"Bramka H1: Akceptacja HLD i Blast Radius"}
    G1 -->|"poprawki"| F1
    G1 -->|"OK"| F2["F2: Prototyp ekranu w OpenPencil"]
    F2 --> G2{"Bramka H2: Akceptacja UX i lint 0"}
    G2 -->|"poprawki"| F2
    G2 -->|"OK"| F3["F3: Kontrakt Pydantic OpenAPI i Hermes project.json"]
    F3 --> F4["F4: Implementacja API DB Web Hermes"]
    F4 --> F5["F5: 6 Bramek CI i Reverse-Sync do CASE-LLM"]
    F5 -->|"blad bramki"| F4
    F5 -->|"PASS"| G3{"Bramka H3: Plan wdrozenia i token deploy"}
    G3 -->|"confirm"| F6["F6: Obraz OCI i wdrozenie DEV plus verify"]
    F6 -->|"FAIL"| Rollback["Rollback Quadlet i rollback.py"]
    F6 -->|"PASS"| Done["Slice DONE na DEV"]
```

### Faza 1 — Analiza i HLD iteracji w `CASE-LLM` (Design-First)
1. **Odczyt i wpływ:** agent wywołuje `get_context` na `docs/arch/<app>.case.json` (pobiera `revision` SHA-256) oraz `analyze_blast_radius(nodeId, direction="both", maxDepth=0)` dla wszystkich dotykanych modułów i integracji (`apps/api`, `apps/web`, `Hermes Agent`).
2. **Projekt przyrostu:** w jednym atomowym `apply_patch` (z `expectedRevision` i `autoLayout: true`) agent:
   - oznacza cel na `P1`/`P2` (`implementation_status: "in_progress"`, `slice_id: "SL-NN"`),
   - modeluje lub modyfikuje docelowe encje, atrybuty i operacje na `P3` (`uml_class`),
   - modeluje przepływ aktywności / maszynę stanów slice'a na stronie `P5: flow-<slice>` (np. interakcje użytkownika, walidacja Pydantic `StrictModel`, zapis PostgreSQL, zdarzenie SSE, akcja Hermesa).
3. **Diagnostyka deterministyczna:** `run_diagnostics` musi zwrócić `dependencyCycles: []`, `emptyGroupCount: 0`, `undescribedNodeCount: 0`, `unlabeledFlowEdgeCount: 0`.
4. **Bramka Człowieka H1:** człowiek przegląda diagram w SPA `CASE-LLM` (`http://127.0.0.1:4173/`), raport `blast radius` i zatwierdza zakres slice'a.

### Faza 2 — Prototypowanie UX wycinka w `OpenPencil` (tylko dotknięte ekrany)
*Pomijana dla slice'ów czysto backendowych/agentowych.*
1. **Edycja przez MCP:** przez `openpencil-live` (`open_document /workspace/exports/<app>.op`) agent dokłada lub aktualizuje wyłącznie ekrany slice'a (np. `R3.1–R3.3`) z użyciem tokenów `$primary/$surface/$text/$outline`, celów dotykowych `>=48×48 pt` oraz wariantów 5 stanów (`Loading`, `Populated`, `Empty`, `Error`, `Destructive`).
2. **Walidacja:** `lint_document` (`0` błędów, `brokenNav: 0`) + `get_screenshot` dla Light i Dark Mode.
3. **Bramka Człowieka H2:** człowiek akceptuje zrzuty i przepływ nawigacji `events.onTap`.

### Faza 3 — Kontrakt Wykonywalny (Pydantic v2 → OpenAPI 3.1 + `project.json`)
1. **Kontekst wejściowy:** agent pobiera bezgeometryczny kontekst `export_view(format="llm_context")` z `CASE-LLM` jako specyfikację wejściową dla kodu i profilu Hermesa.
2. **Backend (`MyFramework`):**
   - Implementacja schematów Pydantic v2 (`StrictModel`, `AuditFields`, `StrEnum`, `Decimal`, `Field(..., description=..., examples=[...])`) w `apps/api/src/<pkg>/schemas/`.
   - Podpięcie zasobu przez `CRUDRouter` lub jawnie otypowane routery niestandardowe z `workspace_id` scoping i `ErrorResponse`.
   - Automatyczny eksport `openapi.json` wprost z `app.openapi()` (`task contract:export`) — **zakaz ręcznej edycji `openapi.json`**.
   - Wygenerowanie SDK TypeScript z pliku lokalnego (`task contract:sync` → `@hey-api/openapi-ts` → `apps/web/src/client/`).
   - Opcjonalna szybka walidacja UX na `DB_BACKEND=tinydb` + `ScenarioMiddleware` (`UxScenarioBar`: `normal`, `slow`, `empty`, `422`, `409`, `401`, `500`) przed pisaniem pełnej logiki SQL.
3. **Hermes Agent (`agent-factory-wizard`):**
   - Jeśli slice zmienia zachowanie/narzędzia/harmonogram agenta: aktualizacja `project.json` przez `project.py set` (lub `import_add.py`), podbicie SemVer (`VER-01`), `validate.py`, zatwierdzenie (`project.py approve` → `specHash`), deterministyczny `render.py` (`treeHash`).
   - Rozdział odpowiedzialności (`SPL-01..03`, `I-H2`): logika deterministyczna (scraping `<=15 RPM`, walidacje, idempotentne upserty) wyłącznie w kodzie Python (`no_agent`, `re_flows.py`), a instrukcje poznawcze (`SOUL.md`, `SKILL.md`) zasilane z `llm_context`.

### Faza 4 — Implementacja Produkcyjna (DB, API, Web, Hermes)
1. **Baza danych:** modele SQLAlchemy 2.0 + migracja **Alembic** (PostgreSQL 16, indeksy `pg_trgm`, polityki RLS `SET LOCAL app.current_workspace_id`) + podmiana zależności na `AsyncSQLAlchemyRepository` oraz `RedisStreamsEventBroker` (zero zmian w kontrakcie API ani UI).
2. **Frontend (`apps/web`):** widoki SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` korzystające wyłącznie z `src/client/` i `ResourceStream` (SSE z `Last-Event-ID`), z pełnymi 5 stanami UX i bypass `/api/*` + SSE w `service-worker.ts`.
3. **Hermes (`hermes-bundle`):** skrypty integracyjne `app-net` (`GET /internal/ingestion/active-scope`, `POST /internal/ingestion/listings/batch` z tokenem `HERMES_INGEST_TOKEN`) z obsługą retry/429 i testem lokalnym na kopii DB.

### Faza 5 — 6 Automatycznych Bramek Jakości + Reverse-Sync do `CASE-LLM`
Przed mergem do `main` / wdrożeniem na DEV musi przejść deterministyczny zestaw `task ci`:
1. **Lint i statyczna analiza:** `uv run ruff check .` (backend) + `npm run check` (`svelte-check`, frontend).
2. **Testy jednostkowe, integracyjne i bezpieczeństwa:** `uv run pytest -v` (w tym testy izolacji multi-tenant i budżetu `N5–N9` na kontenerze PostgreSQL 16 + Redis 7).
3. **Bramka kontraktowa OpenAPI 3.1:** `uv run pytest tests/test_contract.py` (**Schemathesis** z hookiem `_max_events="1"` dla SSE) + test braku dryftu (`task contract:check` — ponowny eksport `openapi.json` i `sync:api` musi dać pusty `git diff`).
4. **Build produkcyjny PWA:** `cd apps/web && npm run build` (gwarancja SSR-safe i usunięcia `UxScenarioBar` przez `import.meta.env.DEV`).
5. **Weryfikacja Hermesa:** `validate.py` + `tests/selftest.py` (dla zmian fabryki) + `verify.py` (uruchamiane na kopii bazy `TST-03`).
6. **Reverse-Sync i bramka `CASE-LLM`:**
   - Odświeżenie strony `P3: domain-pydantic` (`import_artifact(format="pydantic")`) oraz `P4: api-openapi` (`import_artifact(format="openapi")`) na bazie **faktycznego kodu i `openapi.json`**.
   - Aktualizacja cross-referencji (`add_cross_reference`) i statusu `implementation_status: "dev_ready"` na `P1`/`P2`.
   - `run_diagnostics` jako bramka końcowa (zero cykli SCC, zero sierot, zero nieopisanych węzłów).

### Faza 6 — Pakowanie OCI i Wdrożenie na DEV (Lokalny Podman + Zdalny OCI ARM64)
1. **Bramka Człowieka H3:** człowiek przegląda plan wdrożenia (diff migracji Alembic + `deploy.py <agent>` plan + token potwierdzenia).
2. **Lokalny DEV (Windows 11 + Podman Machine WSL2):**
   - Budowa deterministycznych obrazów OCI (`Containerfile.api`, `Containerfile.web` — zero `pip install` przy starcie).
   - `podman compose -f infra/compose.dev.yml up -d --build` (usługi: `postgres`, `redis`, `api`, `web`, `caddy`) podłączony do istniejącej sieci zewnętrznej `app-net` z `hermes-bundle/compose.yaml`.
   - Automatyczne `alembic upgrade head` + smoke-testy (`/health`, SSE, `/internal/ingestion/*` z kontenera `hermes`, blokada `/api/internal/*` w Caddy).
3. **Zdalny DEV / Staging (OCI VPS ARM64):**
   - **Pre-deploy backup (`DEP-02`):** `pg_dump | zstd + age` (PostgreSQL) oraz `hermes backup -o` / `scripts/backup-hermes.ps1` (wolumen `hermes-data`).
   - **Warstwa `MyFramework`:** obrazy `linux/arm64` (budowane w CI lub `podman build --platform linux/arm64`, tagowane `vX.Y.Z-<gitsha>`) → dystrybucja przez rejestr OCI (OCIR / GHCR) → deklaratywne wdrożenie przez **`pyinfra` + Rootless Podman Quadlet** (`caddy`, `web`, `api`, `postgres`, `redis` w sieci `app-net.network`).
   - **Warstwa `Hermes Agent`:** `deploy.py <agent> --version X.Y.Z --confirm <TOKEN> --upgrade` (lub delegowane `fleet-deploy.sh` po `TS_SOCKS5_SERVER: 127.0.0.1:1055` i `ssh hermes-oci`). Crony instalują się **wstrzymane** (`AUT-04`).
   - **Weryfikacja post-deploy:** `verify.py <agent>` + `hermes config check` + `hermes -p <agent> fallback check` + smoke-test HTTPS/SSE przez Caddy → po PASS ręczne wznowienie cronów (`DEP-05`) i ustawienie `implementation_status: "done"` w `*.case.json`.
   - **Rollback:** przy błędzie — cofnięcie tagu obrazu w Quadlet + `alembic downgrade -1` (dla bezpiecznych migracji) oraz `rollback.py <agent> --to <prev_version>`.

---

## 5. Architektura Automatyzacji (Minimalny Zestaw Narzędzi)

Nie wprowadzamy żadnych nowych serwerów CI/CD ani ciężkich orkiestratorów. Całą automatyzację spina **jeden plik `Taskfile.yml`** (uruchamiany lokalnie i identycznie z `.github/workflows/ci.yml`) oraz **jeden lekki skrypt Python `tools/export_openapi.py`**.

### 5.1 Minimalny zestaw narzędzi i rola każdego elementu

| Narzędzie | Warstwa | Dlaczego wystarczy (brak duplikacji) |
|---|---|---|
| **CASE-LLM** (`case-llm_case-llm` MCP) | HLD, encje, przepływy, impact analysis | Natywne kodeki `pydantic`/`openapi`/`mermaid`/`bpmn_xml`, deterministyczne Tarjan SCC/SPOF, `LlmContextProjection`, optymistyczne blokowanie SHA-256. |
| **OpenPencil** (`openpencil-live` MCP) | Prototyp UX (Szablon A + Admin) | Natywne `lint_document`, `get_screenshot`, tokeny Light/Dark, brak potrzeby Figmy. |
| **MyFramework** (`FastAPI` + `SvelteKit` + `Tabler` + `Schemathesis` + `openapi-ts`) | Aplikacja web/API + kontrakt | `CRUDRouter` + `TinyDB -> PostgreSQL 16` + `ScenarioMiddleware` + automatyczny SDK TS + fuzzing OpenAPI 3.1. |
| **Hermes Agent** + **`agent-factory-wizard`** | Agenty, scraping, weryfikacja LLM | Deterministyczne `project.json` (`specHash`/`treeHash`), `validate`/`render`/`deploy`/`verify`/`rollback`, wzorzec P26 `no_agent`. |
| **Podman Compose** + **Quadlet** + **`pyinfra`** + **Tailscale** | DEV lokalny i DEV/Prod na OCI | Rootless OCI na Windows WSL2 i OCI ARM64; zero k8s; bezpieczny kanał ops po Tailnecie bez wystawiania portów administracyjnych. |
| **`Taskfile.yml`** + **GitHub Actions** | Automatyzacja lokalna i CI | Te same komendy `task ...` działają u developera, u agenta kodującego i w CI. |

### 5.2 Kontrakt komend automatyzacji (`Taskfile.yml`)

| Komenda | Co wykonuje deterministycznie | Kiedy uruchamiana |
|---|---|---|
| `task contract:export` | Uruchamia `apps/api` w trybie offline (`python tools/export_openapi.py`) i zapisuje deterministycznie posortowany `openapi.json` z `app.openapi()`. | Po każdej zmianie `schemas/` lub routerów. |
| `task contract:sync` | Uruchamia `openapi-ts` z wejściem `../../openapi.json` do `apps/web/src/client/`. | Zaraz po `contract:export`. |
| `task contract:check` | Uruchamia `contract:export` + `contract:sync` i weryfikuje `git diff --exit-code openapi.json apps/web/src/client`. | Bramka CI (wykrywa ręczną edycję lub brak synchronizacji). |
| `task test:api` | `uv run ruff check .` + `uv run pytest -v` (w tym `tests/test_contract.py` Schemathesis i testy `N5–N9`). | Lokalnie i w CI. |
| `task test:web` | `cd apps/web && npm run check && npm run build`. | Lokalnie i w CI. |
| `task hermes:check` | Uruchamia `validate.py <agent>`, `render.py <agent> --draft`, sprawdza spójność `specHash`/`treeHash`. | Po każdej zmianie profilu Hermesa i w CI. |
| `task ci` | Kolejno: `contract:check` → `test:api` → `test:web` → `hermes:check`. | Przed każdym PR i wdrożeniem na DEV. |
| `task dev:up` | Buduje obrazy OCI (`Containerfile.api`, `Containerfile.web`), stawia `podman compose -f infra/compose.dev.yml up -d`, wykonuje `alembic upgrade head` i smoke-testy. | Na końcu każdego slice'a (DEV lokalny). |
| `task deploy:oci-dev` | Buduje/wypycha obrazy `linux/arm64` (tag `git sha`), odpala backup, aktualizuje Quadlet przez `pyinfra`, uruchamia smoke-testy; dla Hermesa drukuje plan `deploy.py` do ręcznego `--confirm`. | Wdrożenie slice'a na zdalny DEV OCI. |

### 5.3 Topologia sieciowa środowiska DEV (Lokalny Podman ↔ Zdalny OCI)

```mermaid
flowchart TB
    subgraph LocalDev["Lokalny DEV (Windows 11 Podman Machine WSL2)"]
        CaddyDev["caddy :8080 (Auto-Proxy, blokada /api/internal/*, SSE flush)"]
        WebDev["web :3000 (SvelteKit 2 SSR + Tabler 1.7.5)"]
        ApiDev["api :8000 (FastAPI MyFramework + Alembic)"]
        PgDev["postgres:16-alpine (pg_trgm + RLS)"]
        RedisDev["redis:7-alpine (Streams SSE + Coalescing)"]
        subgraph HermesStack["hermes-bundle/compose.yaml"]
            TsSidecar["hermes-tailscale (netns + SOCKS5 :1055)"]
            HermesDev["hermes v0.23.x (network_mode service:tailscale)"]
        end
    end

    CaddyDev --> WebDev
    CaddyDev --> ApiDev
    WebDev --> ApiDev
    ApiDev --> PgDev
    ApiDev --> RedisDev
    HermesDev <-->|"app-net (HERMES_INGEST_TOKEN)"| ApiDev

    subgraph OciDev["Zdalny DEV / Staging (OCI VPS ARM64 — Rootless Podman Quadlet)"]
        OciCaddy["caddy.container :443 (Auto-TLS)"]
        OciStack["web + api + postgres + redis + hermes (app-net.network)"]
    end

    TsSidecar -.->|"Tailnet + ssh hermes-oci / pyinfra"| OciStack
    OciCaddy --> OciStack
```

### 5.4 Zasady współpracy z LLM utrzymujące kontrolę nad projektem

1. **Kontekst minimalny i deterministyczny:** na starcie iteracji LLM dostaje **wyłącznie** `export_view(format="llm_context")` z `CASE-LLM`, wycinek `OpenPencil` dla bieżącego slice'a oraz reguły z `AGENTS.md` i lokalnych skilli — nigdy całych archiwów (`docs/archive/`).
2. **Zakaz ręcznej edycji artefaktów generowanych:** `openapi.json`, `apps/web/src/client/`, `docs/arch/*.case.json` (tylko przez MCP z `expectedRevision`), `OpenPencil/exports/*.op` (tylko przez MCP/generator), `hermes-bundle/.../dist/` (tylko przez `render.py`).
3. **Bramki wykonawcze w kodzie, nie w promptach:** model nie „deklaruje”, że kontrakt działa — przechodzi `Schemathesis`, `svelte-check`, `validate.py`, `verify.py` i `run_diagnostics`.
4. **Reguła 1-do-1 przy zmianach łamiących:** zmiana kontraktu OpenAPI lub migracja destrukcyjna w bazie/Hermesie (`R-DATA-01`) wymaga najpierw `analyze_blast_radius` w `CASE-LLM` i jawnej zgody człowieka.

---

## 6. Plan wdrożenia procesu w `real-estate-agent` (Dzień 0 + Pierwsze 3 Slice'y)

### 6.1 Prace porządkowe „Dnia 0” (likwidacja istniejącego dryftu)

1. **Uporządkowanie SSoT OpenAPI:** przenieść obecny legacy `openapi.json` (single-tenant / Warszawa / SQLite) do `docs/archive/openapi_v1_legacy.json`. Dodać `tools/export_openapi.py` generujący nowy `openapi.json` v2 wprost z `apps/api`.
2. **Naprawa konfiguracji SDK TS:** w `apps/web/openapi-ts.config.ts` zmienić `input` na `'../../openapi.json'` oraz `output.path` na `'src/client'` (spójnie z `AGENTS.md` i `openpencil-svelte-tabler/SKILL.md`).
3. **Ujednolicenie ścieżek wewnętrznych:** w `docs/arch/architektura_real-estate-agent.md` i `.agents/skills/myframework-hermes-bridge/SKILL.md` przyjąć jeden zestaw ścieżek `/internal/ingestion/active-scope` oraz `/internal/ingestion/listings/batch` i wpisać go do `CASE-LLM`.
4. **Przebudowa `docs/arch/real-estate-agent.case.json` na układ wielostronicowy:** wydzielić strony `scope-c4`, `use-cases`, `domain-pydantic`, `api-openapi`, `hermes-topology` (poprzez `apply_patch` / `create_page`), usunąć sieroty `FN-10` i `FN-12` (podpiąć jako relacje fazy 2 lub przenieść na stronę roadmapy) tak, aby `run_diagnostics` dawało `orphanNodeCount: 0`.
5. **Spójny DEV `infra/compose.dev.yml` + `Containerfile`:** dodać `Containerfile.api`, `Containerfile.web`, usługi `redis:7-alpine`, `web`, `caddy` (z regułą `respond /api/internal/* 403` i `@sse path_regexp ^/api/.+/events$`) oraz `networks: app-net: external: true`.
6. **Dodanie `Taskfile.yml` i rozszerzenie `.github/workflows/ci.yml`:** spiąć 6 bramek (`contract:check`, `ruff`, `pytest` + `Schemathesis`, `svelte-check` + `build`, `hermes:check`).

### 6.2 Sugerowana kolejność pierwszych 3 pionowych iteracji (Vertical Slices)

| Slice | Zakres (`UC` / `FN`) | Encje Pydantic i Migracja DB | Ekrany `OpenPencil` | Integracja `Hermes Agent` | Efekt działający na DEV |
|---|---|---|---|---|---|
| **`SL-01`** | `UC-01` / `FN-01` (Auth `invite-only`, `WorkspaceGuard`, RLS) | `User`, `Workspace`, `WorkspaceMember`, `Invitation` + polityki RLS | `R0.1` (`SCR-01`) + shell 4 zakładek | Brak (czysty `MyFramework`) | Działające logowanie `HttpOnly PyJWT`, izolacja `workspace_id`, przechodzący test `N5`/`N7`. |
| **`SL-02`** | `UC-02` / `FN-02` (TERYT `pg_trgm` + `SearchProfile` CRUD + `0 RPM` preview) | `GeoCity`, `GeoDistrict`, `GeoStreet`, `SearchProfile`, `TenantQuota` | `R3.1`, `R3.2`, `R3.3` (`SCR-04`, `SCR-10`) | Brak (baza lokalna `0 RPM`) | Kreator wyszukiwań na całą Polskę, limity `max_active_cities`, pełny Reverse-Sync `pydantic` + `openapi` w `CASE-LLM`. |
| **`SL-03`** | `UC-04` / `FN-04` + `UC-05` / `FN-05` (Ingest `app-net` + Matcher + Inbox `0 RPM` + SSE) | `CanonicalListing`, `ListingSource`, `WorkspaceListingState`, `ScanRun` | `R1.1`, `R1.4`, `R1.5`, `R3.4`, `R3.5` | Profil `real-estate-agent v2` w `agent-factory-wizard` (`split-pipeline`, `re_flows.py`, `<=15 RPM`) | Pierwszy pełny obieg E2E: Hermes → `/internal/ingestion/*` → PostgreSQL Matcher → Redis SSE → Mobile PWA na DEV. |

---

## 7. Wnioski kluczowe

1. **Kontrola nad projektem z udziałem LLM wymaga zamiany dokumentów opisowych na wykonywalne kontrakty.** W `real-estate-agent` dokumentacja wyprzedziła kod i rozjechała się w 4 miejscach — przejście na pętlę **Vertical Slice + Reverse-Sync do `CASE-LLM`** eliminuje to zjawisko strukturalnie.
2. **Największą dźwignią szybkości z jakością jest rozdział strefy deterministycznej i kognitywnej:** generatory i testy (`Pydantic → OpenAPI → openapi-ts → Schemathesis`, `agent-factory-wizard`, `CASE-LLM` diagnostics, `OpenPencil` lint) pilnują poprawności, dzięki czemu człowiek zatwierdza jedynie HLD, UX i plan wdrożenia.
3. **Ekosystem nie potrzebuje nowych platform.** Połączenie posiadanych narzędzi przez `Taskfile.yml`, wielostronicowy `*.case.json`, `Containerfile` + `podman compose` (DEV lokalny) i Quadlet + `pyinfra` + `deploy.py` (DEV/Prod OCI ARM64) daje kompletny, lekki i powtarzalny proces DevOps gotowy do replikacji w kolejnych aplikacjach agentowych.

---

## Źródła

* [AGENTS.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/AGENTS.md)
* [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json)
* [docs/arch/architektura_real-estate-agent.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/architektura_real-estate-agent.md)
* [docs/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/real-estate-agent.case.json)
* [docs/frd_real-estate-agent_v2.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/frd_real-estate-agent_v2.md)
* [docs/real-estate-ui_tasks.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-ui_tasks.md)
* [.agents/skills/case-llm-mdae-sync/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/case-llm-mdae-sync/SKILL.md)
* [.agents/skills/real-estate-ssot-guard/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/real-estate-ssot-guard/SKILL.md)
* [.agents/skills/myfastapi/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/myfastapi/SKILL.md)
* [.agents/skills/myframework-hermes-bridge/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/myframework-hermes-bridge/SKILL.md)
* [.agents/skills/openpencil-svelte-tabler/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/openpencil-svelte-tabler/SKILL.md)
* [apps/api/src/real_estate_agent/main.py](file:///c:/GitHub/_space_Antigravity/real-estate-agent/apps/api/src/real_estate_agent/main.py)
* [apps/web/openapi-ts.config.ts](file:///c:/GitHub/_space_Antigravity/real-estate-agent/apps/web/openapi-ts.config.ts)
* [infra/docker-compose.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/docker-compose.yml)
* [.github/workflows/ci.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.github/workflows/ci.yml)
* [OpenPencil/templates/user_guide_szablon_a.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/OpenPencil/templates/user_guide_szablon_a.md)
* [hermes-bundle/compose.yaml](file:///c:/GitHub/_space_Hermes/hermes-bundle/compose.yaml)
* [hermes-bundle/README.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/README.md)
* [hermes-bundle/hermes_arch/architektura_platformy_agentowej_hermes_v3_0.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/hermes_arch/architektura_platformy_agentowej_hermes_v3_0.md)
* [hermes-bundle/hermes_arch/hermes-wzorce-architektoniczne_v3.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/hermes_arch/hermes-wzorce-architektoniczne_v3.md)
* [hermes-bundle/workspace/agent-factory-wizard/SKILL.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/SKILL.md)
* [hermes-bundle/workspace/agent-factory-wizard/references/implementation-rules.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/implementation-rules.md)
* [hermes-bundle/workspace/agent-factory-wizard/references/object-model.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/object-model.md)
* [hermes-bundle/workspace/agent-factory-wizard/references/deployment.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/deployment.md)
* [hermes-bundle/workspace/agent-factory-wizard/KNOWN_ISSUES.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/KNOWN_ISSUES.md)
* [hermes-bundle/scripts/backup-hermes.ps1](file:///c:/GitHub/_space_Hermes/hermes-bundle/scripts/backup-hermes.ps1)
