# Proces DevOps i Model-Driven Agent Engineering (MDAE) dla ekosystemu `CASE-LLM` + `OpenPencil` + `MyFramework` + `Hatchet` (`v0.2`)

> **Wersja:** `v0.2` (`2026-12-10`) · **Status dokumentu:** Aktywny standard procesu MDAE (Opcja C — Vertical Slice)  
> **Powiązane dokumenty operacyjne:** skonsolidowana specyfikacja wymagań i architektury [requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md) · podręcznik E2E [docs/real-estate-agent/real-estate-agent_user_guide.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/real-estate-agent_user_guide.md) · model [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json).

---

### ⚡ TL;DR

Standardem pracy dla ekosystemu `real-estate-agent` jest **Hybrydowy MDAE w rytmie Vertical Slice (Opcja C)**:
* wielostronicowy model [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json) w **`CASE-LLM v0.2.0`** (`7` stron `P0–P6`, standard samo-dokumentowania `A + B + C1` + opisy `Dlaczego / Co` gotowe do eksportu `Markdown (ADR/Wiki)`) pełni rolę żywej mapy HLD, RBAC, przepływów i analizy wpływu (`blast radius`, Tarjan SCC),
* wykonywalnym źródłem prawdy kontraktu są modele **Pydantic v2 (`StrictModel`) → OpenAPI 3.1** (`MyFramework`) oraz deterministyczne workflowy **Hatchet** (`apps/api/src/real_estate_agent/workflows/` + `llm/` na wspólnej platformie `hatchet-bundle`), synchronizowane z powrotem (*Reverse-Sync*) do `CASE-LLM` na końcu każdej iteracji,
* każda iteracja dostarcza **1 pionowy wycinek E2E** (`HLD → prototyp ekranu w OpenPencil → kontrakt i implementacja → testy i Reverse-Sync → kontener OCI na DEV`) chroniony przez **3 bramki decyzyjne człowieka (`H1–H3`)** oraz **5 automatycznych bramek jakości (`F5` / `task ci`)**.

---

### 🔍 1. Stan bieżący ekosystemu `real-estate-agent` i `hatchet-bundle`

Prace porządkowe **Dnia 0** (likwidacja dryftu SSoT, wielostronicowy `CASE-LLM`, `Taskfile.yml`, `Containerfile`) oraz **Dnia 0b** (architektura orkiestracji `Hatchet` + `hatchet-bundle` + `Instructor` + `LiteLLM Router` wg `ADR-001`) zostały wdrożone i zweryfikowane lokalnie.

#### 1.1 Zweryfikowany stan bazowy (Baseline `v0.2`)

| Obszar | Stan aktualny w repozytoriach | Gwarancja kontroli projektu |
|---|---|---|
| **Kontrakt OpenAPI 3.1 i SDK TS** | [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json) (`4` ścieżki, `8` schematów startera `/health` i `/items*`) jest generowany deterministycznie z `apps/api` przez [tools/export_openapi.py](file:///c:/GitHub/_space_Antigravity/real-estate-agent/tools/export_openapi.py); `@hey-api/openapi-ts` czyta lokalny `openapi.json` i generuje SDK do `apps/web/src/client/`. | Zero dryftu między backendem, specyfikacją i frontendem (wymuszane przez `task contract:check`). |
| **Kanoniczna konwencja API v2** | Jednolite ścieżki w [requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md) (§5) i na `P1` modelu `CASE-LLM`: `/auth/*`, `/geo/*`, `/workspaces/{wsId}/*`, `/push/*`, `/admin/*`. | Brak sprzecznych ścieżek między dokumentami; `worker` współdzieli repozytoria PostgreSQL i Redis bezpośrednio z `api`. |
| **Model `CASE-LLM v0.2.0`** | [real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json) obejmuje `7` stron (`P0–P6`, aktywna otwierająca `P0: Przewodnik po modelu`), `152` węzły z opisami **`Dlaczego / Co`**, tabele `Po co jest każdy element (Dlaczego / Co)` w `pages[].description` oraz `0` błędów diagnostycznych (`0` cykli SCC, `0` nieopisanych węzłów, `0` brakujących `doc_ref`). | Pełna czytelność w GUI (`http://127.0.0.1:4173/`) i samowystarczalny eksport `Markdown (ADR/Wiki)` z automatycznym sufiksem `_NN-nazwa-strony.md`. |
| **Backend `apps/api` + `workflows/` + `llm/`** | FastAPI + Pydantic v2 + szkielet 4 workflowów Hatchet (`global-ingest-scheduler`, `city-ingest`, `portal-health-probe`, `delivery-dispatch`) oraz bramy `Instructor + LiteLLM Router` (`MOD-01 -> MOD-02`). Bramki `ruff check .` (`0`) oraz `pytest -v` (`17/17` w tym `Schemathesis` i kontrakty workflowów) przechodzą zielono. | Deterministyczna walidacja kontraktów HTTP, SSE, workflowów i failoveru LLM od Dnia 0b. |
| **Frontend `apps/web` i `OpenPencil`** | SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` (`svelte-check` `0`, `vite build` PASS); makieta [real-estate-ui.op](file:///c:/GitHub/_space_Antigravity/real-estate-agent/OpenPencil/exports/real-estate-ui.op) (Szablon A + AdminShell, `brokenNav: 0`). | Spójny Mobile-First PWA gotowy do przyrostowej implementacji ekranów `R0.1–R4.6` i `A1.1–A1.3`. |
| **Wspólna platforma `hatchet-bundle`** | [C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle](file:///c:/GitHub/_space_Antigravity/unity-platform/hatchet-bundle/README.md): `hatchet-postgres` (PostgreSQL 16 w strefie `UTC`, izolowane tabele `SKIP LOCKED`), `hatchet-lite` (UI `:8888`, gRPC `:7077` w sieci `hatchet-net`), opcjonalny profil `--profile tailscale`, skrypty `scripts/start-hatchet.ps1` i `scripts/backup-hatchet.ps1`. | Działająca lokalnie warstwa orkiestracji gotowa na skalowanie `1000+` tenantów, fizycznie odseparowana od bazy domenowej `real_estate_agent`. |
| **Lokalny stack DEV `infra/compose.dev.yml`** | Kontenery `rea-postgres` (`postgres:16-alpine`), `rea-redis` (`redis:7-alpine`), `rea-api`, skalowalny `worker` (`Containerfile.api`), `rea-web` (`Containerfile.web`), `rea-caddy` (bezbuforowe SSE `^/api/.+/events$`, brak proxy dla `:8888`/`:7077`) podłączone do zewnętrznej sieci `hatchet-net`. | Jedno polecenie `task dev:up` uruchamia cały powtarzalny stack DEV z prawdziwą siecią `hatchet-net`. |

#### 1.2 Kanoniczna terminologia ekosystemu (`v0.2`)

| Komponent / Termin | Standard kanoniczny | Rola w architekturze |
|---|---|---|
| **`CASE-LLM` (`v0.2.0`)** | Serwer MCP `case-llm_case-llm` (`dist/case-llm-mcp.mjs`) + SPA `http://127.0.0.1:4173/` | Zarządzanie plikami `*.case.json` z walidacją Zod, blokowaniem `SHA-256 expectedRevision`, snapshotami `Ctrl+Alt+S` i eksportem `Markdown (ADR/Wiki)` z numerem i nazwą strony. |
| **`hatchet-bundle`** | Wspólna platforma w `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` | Hostuje `Hatchet Engine` (`hatchet-lite`: UI `:8888` + gRPC `:7077`) i dedykowany `hatchet-postgres` (`UTC`) w sieci `hatchet-net`. |
| **`worker:re-python-pool`** | Pula workerów Python (`1..N` replik z `infra/Containerfile.api`) | Wykonuje workflowy `apps/api/src/real_estate_agent/workflows/` (globalny `RateLimit <=15 RPM`, `CANCEL_NEWEST`, `GROUP_ROUND_ROBIN`, `@durable_task` + `aio_sleep_for`). |
| **`service:llm-gateway`** | Moduł `apps/api/src/real_estate_agent/llm/` (`Instructor` + `LiteLLM Router`) | Wymusza wyjście `Pydantic v2 StrictModel` bez narzędzi OS/browser oraz automatyczny failover `MOD-01 -> MOD-02` dla `listing_verifier` (`1x/oferta`) i `filter_assistant` (`0 RPM` Read-Only). |
| **`domain_api_facade`** | Backend FastAPI w `apps/api/` (`MyFramework`) | Egzekwuje `invite-only` (`/auth/*`), `WorkspaceGuard`, PostgreSQL RLS `workspace_id`, SSE Redis Streams oraz wyzwalanie zadań gRPC w Hatchet. |
| **Izolacja baz danych** | Dwie niezależne instancje PostgreSQL 16 (`rea-postgres` + `hatchet-postgres`) | Oddziela domenowe tabele RLS + `pg_trgm` (`real_estate_agent`) od intensywnego kolejkowania `SKIP LOCKED` silnika Hatchet. |

---

### ⚖️ 2. Porównanie opcji podejścia DevOps (Pros & Cons)

| Kryterium | Opcja A: Document-Driven | Opcja B: Pełne Round-Trip MDE + Ciężkie CI/CD | Opcja C: Hybrydowy MDAE + Vertical Slice (Wdrożona) |
|---|---|---|---|
| **Zasada działania** | Ręczny FRD + ręczny `openapi.json` + statyczne diagramy przed kodowaniem. | Jeden meta-model generujący 100% kodu i ciężki stos orkiestracji (np. Kubernetes / ArgoCD). | **Warstwowy SSoT:** HLD i przepływy w wielostronicowym `CASE-LLM`, kontrakt w `Pydantic v2 → OpenAPI 3.1`, orkiestracja w kodzie Python (`Hatchet` + `Instructor`), UX w `OpenPencil` per slice, **Reverse-Sync** do `CASE-LLM`. |
| **Zalety (Pros)** | Niski narzut początkowy; swoboda edycji prozy. | Teoretycznie pełna generacja z jednego modelu. | **Zero dryftu specyfikacyjnego** dzięki jednokierunkowej kompilacji i Reverse-Sync; pełna obserwowalność HLD z opisami `Dlaczego / Co`; szybkie przyrosty E2E (`1–3` dni/slice); silna kontrola człowieka w 3 bramkach; lekki runtime (Podman Compose / Quadlet + `hatchet-bundle`). |
| **Wady (Cons)** | Udowodniony dryft między dokumentacją a kodem; wysokie ryzyko błędnych założeń LLM. | Wysoki koszt utrzymania generatorów; łamliwy round-trip przy złożonej logice (`Inverted Filter Matcher`, `<=15 RPM`, `VAPID`). | Wymaga konsekwentnej dyscypliny nieedytowania artefaktów generowanych (`openapi.json`, `src/client/`, `*.case.json`, `*.op`). |
| **Kontrola nad LLM** | Niska (niejednoznaczna proza). | Wysoka kosztem sztywności zmian. | **Bardzo wysoka** — wąski kontekst 1 slice'a (`llm_context`) + deterministyczne bramki (`Schemathesis`, `pytest`, `svelte-check`, `run_diagnostics`). |

---

### 🏛️ 3. Wzorzec architektoniczny: Warstwowy SSoT i Wielostronicowy `CASE-LLM`

Każdy fakt w systemie ma **dokładnie jednego właściciela (SSoT)**, a pozostałe artefakty są jego deterministyczną projekcją.

#### 3.1 Macierz własności SSoT

| Warstwa systemu | Jedyny SSoT | Narzędzie / Artefakt | Projekcje pochodne (nigdy nie edytować ręcznie) |
|---|---|---|---|
| **HLD: Zakres, Aktorzy, RBAC, Przepływy, Zależności** | `docs/real-estate-agent/arch/real-estate-agent.case.json` (`P0`, `P1`, `P2`, `P5`, `P6+`) | `CASE-LLM` MCP (`apply_patch`, `analyze_blast_radius`, `run_diagnostics`) | `export_view(format="llm_context")`, `Markdown (ADR/Wiki)` (`_NN-nazwa-strony.md`), `mermaid`, `bpmn_xml` |
| **Encje danych, Atrybuty, Metody API (Kontrakt)** | `apps/api/src/real_estate_agent/schemas/*.py` (`StrictModel`) + routery FastAPI (`CRUDRouter`) | Python / FastAPI / Alembic | `openapi.json` (`tools/export_openapi.py`), `apps/web/src/client/` (`@hey-api/openapi-ts`), testy `Schemathesis`, strony `P3` i `P4` w `*.case.json` (**Reverse-Sync**) |
| **Makieta UX i 5 stanów UI** | `OpenPencil/exports/real-estate-ui.op` | `openpencil-live` MCP (`lint_document`, `get_screenshot`) | Widoki `apps/web/src/routes/*` (SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5`) |
| **Workflowy Hatchet i Brama LLM** | `apps/api/src/real_estate_agent/workflows/*.py` + `llm/*.py` | `hatchet-sdk`, `Instructor`, `LiteLLM Router`, `pytest` | Zarejestrowane workflowy i limit `portal-global-rpm` (`15/min`) w `hatchet-bundle` (`:8888`) |
| **Topologia DEV / OCI** | `hatchet-bundle/compose.yaml`, `infra/compose.dev.yml`, `infra/Containerfile.*`, `infra/quadlet/`, `infra/pyinfra/` | Podman Compose / Quadlet / `pyinfra` | Obrazy OCI (`linux/amd64` / `linux/arm64`) spięte siecią `hatchet-net` + prywatny kanał Tailscale |

#### 3.2 Kanoniczna struktura 7-stronicowa pliku `real-estate-agent.case.json`

| Kod | ID strony | Nazwa i profil | Dlaczego istnieje (po co) | Co zawiera |
|---|---|---|---|---|
| **`P0`** | `page-0` | `P0: Przewodnik po modelu` (`component`, **aktywna strona otwierająca**) | Pozwala recenzentowi nietechnicznemu i technicznemu w 60 s zrozumieć układ modelu | Karta wejściowa `note-guide-p0` + `6` kart TOC (`p0-card-p1..p6`) z `crossReferences` do `P1–P6` |
| **`P1`** | `page-1` | `P1: Use Cases & Modules (FRD)` (`component`) | Zapewnia pełną rozliczalność wymagań (RTM) i audyt uprawnień RBAC/ABAC | `5` ról ludzkich (`ROL-01..05`), `4` systemy (`SYS-01..04`), `9` UC, `12` modułów (`FN-01..12`), krawędzie RBAC (`access`, `abac_guard`) oraz atrybuty `slice_id`, `slice_progress`, `test_ids`, `nfr_flags` |
| **`P2`** | `page-2` | `P2: Scope & Runtime C4` (`c4`) | Wyznacza granice kontenerów, sieci `hatchet-net` i izolację baz bez mieszania aktorów z analizą SPOF | Kontenery `real-estate-agent` (`Caddy`, `Web`, `API`, `Worker Pool`, `PostgreSQL 16`, `Redis 7`), `hatchet-bundle` (`Hatchet Engine`, `hatchet-postgres`) i `3` usługi zewnętrzne |
| **`P3`** | `page-4` | `P3: Domain Pydantic` (`class_diagram`) | Chroni przed wyciekiem pól wrażliwych (`password_hash`, `token_hash`) i formalizuje schemat danych przed kodowaniem | Encje bazodanowe `<<entity>>` (`SL-01`), bezpieczne DTO `<<dto>>` (`StrictModel`) i starter `Item*` — odświeżane deterministycznie w F5 (`import_artifact(format="pydantic", mode="merge_page", targetPageId="page-4")`) |
| **`P4`** | `page-5` | `P4: API OpenAPI` (`openapi`) | Eliminuje rozjazd między dokumentacją a wdrożonym serwerem API | Bezręczna projekcja aktualnego `openapi.json` odświeżana automatycznie w F5 (`import_artifact(format="openapi", mode="merge_page", targetPageId="page-5")`) |
| **`P5`** | `page-3` | `P5: Hatchet Orchestration Topology` (`component`) | Dokumentuje architekturę skalowania `1000+` tenantów w limicie `<=15 RPM` oraz failover LLM `MOD-01 -> MOD-02` | `17` węzłów: `Hatchet Engine`, `worker:re-python-pool`, `4` workflowy, `listing_verifier`, `filter_assistant`, `Instructor + LiteLLM Router`, dostawcy i sekrety `.env` (`chmod 600`) |
| **`P6`** | `page-6` | `P6: flow-sl01-auth` (`activity`) | Pozwala na Bramce H1 zweryfikować ścieżki `invite-only`, blokady `FOR UPDATE`, `BR-09` i revokację sesji | `4`-pasowy diagram aktywności UML 2.5 (`/auth/*`, `401/403/410/422`, `token_version++`, `403_ADMIN_ONLY`); w kolejnych slice'ach dochodzą `P7: flow-sl03-hatchet-ingest` i `P8: flow-sl05-scan-delivery` |

#### 3.3 Standard samo-dokumentowania (`A + B + C1` + `Markdown (ADR/Wiki)` + `Dlaczego / Co`)

Każda strona (`P0..Pn`) w `*.case.json` musi spełniać cztery warunki weryfikowane przed Bramką H1 i po Reverse-Sync F5:
1. **A (`pages[].description` → `## Purpose & Context`):** ustrukturyzowany opis Markdown (`>` nagłówek meta, `### Cel i zakres strony`, obowiązkowa tabela **`### Po co jest każdy element (Dlaczego / Co)`**, `### Jak czytać diagram i sekcję Diagram (Mermaid)`, `### Powiązane dokumenty SSoT`). **Krytyczna reguła integralności Mermaid:** wewnątrz `pages[].description` nigdy nie umieszczamy potrójnych backticków (w komentarzu `%% @description` przedwcześnie zamknęłyby blok `## Diagram (Mermaid)`).
2. **Opisy węzłów (`attributes.description` → `## Objects Inventory`):** każdy obiekt na diagramie ma opis w formacie **`Dlaczego: <po co istnieje / jaki problem lub niezmiennik rozwiązuje>. Co: <co konkretnie robi, przechowuje lub udostępnia>.`** zapisywany wyłącznie przez `attributesPatch: { "description": "..." }`.
3. **B (`note-guide-p<n>`) + C1 (`P0` TOC):** dokładnie jedna karta przewodnika `type: "note"` (`role: "page-guide"`) na każdej stronie oraz odpowiadająca jej karta `p0-card-p<n>` z `add_cross_reference` na stronie otwierającej `P0` (`activePageId: "page-0"`).
4. **Higiena GUI i eksportu `CASE-LLM v0.2.0`:** praca przez serwer lokalny `http://127.0.0.1:4173/`, menu **`Plik ▾`**, przyciski szybkiej synchronizacji **`Zapisz`** (`Ctrl+S`) / **`Odczytaj`** (`Ctrl+O`), snapshoty **`Ctrl+Alt+S`** (`*.snapshot.json`, wykluczone w `.gitignore`), filtrowanie `FilterPanel` (`~ zawiera`, `+ Sąsiedzi 1-hop/2-hop`), `Analiza → Heatmap` oraz eksport **`Zapisz plik na dysk`** generujący nazwy plików z 1-bazowym numerem i nazwą strony (np. `real-estate-agent_02-p2-scope-runtime-c4.md`).

---

### 🔄 4. Proces DevOps E2E — Pętla Iteracyjna Vertical Slice (`F1–F6`, 3 Bramki Człowieka)

**Reguła rozmiaru iteracji (Slice Budget):** 1 iteracja = **1 `UC` lub spójna podgrupa wymagań**, maks. `1–3` ekrany, `3–6` endpointów, `1–2` migracje Alembic (`1–3` dni robocze).

```mermaid
flowchart LR
    F1["F1: Analiza i HLD w CASE-LLM"] --> G1{"Bramka H1: Akceptacja HLD i Blast Radius"}
    G1 -->|"poprawki"| F1
    G1 -->|"APPROVE"| F2["F2: Prototyp ekranu w OpenPencil"]
    F2 --> G2{"Bramka H2: Akceptacja UX i lint 0"}
    G2 -->|"poprawki"| F2
    G2 -->|"APPROVE"| F3["F3: Kontrakt Pydantic OpenAPI i Hatchet StrictInput"]
    F3 --> F4["F4: Implementacja DB API Web Worker LLM"]
    F4 --> F5["F5: 5 Bramek CI i Reverse-Sync do CASE-LLM"]
    F5 -->|"blad bramki"| F4
    F5 -->|"PASS"| G3{"Bramka H3: Plan migracji Alembic i wdrozenia"}
    G3 -->|"APPROVE"| F6["F6: Obrazy OCI i wdrozenie DEV plus smoke"]
    F6 -->|"FAIL"| Rollback["Rollback tagu Quadlet i backup PG"]
    F6 -->|"PASS"| Done["Slice DONE na DEV"]
```

#### Faza 1 — Analiza i HLD iteracji w `CASE-LLM` (**Bramka Człowieka H1**)
1. **Audyt przed edycją (`Pre-Edit External Change Audit`):** agent wywołuje `get_context` (walidacja Zod + `SHA-256 revision`) oraz `run_diagnostics` na dotykanych stronach (wykrycie ewentualnych ręcznych zmian z GUI przed mutacją) i `analyze_blast_radius(nodeId, direction="both", maxDepth=0)` dla każdego zmienianego modułu/kontenera.
2. **Projekt przyrostu:** w jednym atomowym `apply_patch` (`expectedRevision`, `autoLayout: true`) agent dopisuje `releases` (append-only CSV), ustawia `last_change: "<slice>:draft"` i `implementation_status: "in_progress"`, szkicuje encje/DTO na `P3`, tworzy lub aktualizuje stronę przepływu `P<N>: flow-<slice>` ze standardem `A + B + C1` i opisami **`Dlaczego / Co`**, dopisuje kartę TOC na `P0` i przywraca `activePageId: "page-0"`.
3. **Diagnostyka:** `run_diagnostics` na wszystkich stronach musi zwrócić `dependencyCycles: []`, `emptyGroupCount: 0`, `undescribedNodeCount: 0`, `unlabeledFlowEdgeCount: 0`.
4. **Bramka H1:** człowiek przegląda zmiany w GUI `CASE-LLM` (`http://127.0.0.1:4173/`) lub wyeksportowany `Markdown (ADR/Wiki)` i wydaje jawne `APPROVE` / `MODIFY` / `ROLLBACK`.

#### Faza 2 — Prototypowanie UX wycinka w `OpenPencil` (**Bramka Człowieka H2**)
*Pomijana dla slice'ów czysto backendowych/orkiestracyjnych.*
1. Przez `openpencil-live` MCP (`open_document /workspace/exports/real-estate-ui.op`) agent aktualizuje wyłącznie ekrany bieżącego wycinka z tokenami motywu, celami dotykowymi `>=48×48 pt` i wszystkimi 5 stanami UX (`Loading`, `Populated`, `Empty`, `Error`, `Destructive`).
2. Uruchamia `lint_document` (`0` błędów, `brokenNav: 0`) oraz `get_screenshot` (Light + Dark).
3. **Bramka H2:** człowiek akceptuje zrzuty ekranów i przejścia nawigacji `events.onTap`.

#### Faza 3 — Kontrakt Wykonywalny (`MyFramework` + `Hatchet Workflows`)
1. Agent pobiera bezgeometryczny kontekst `export_view(format="llm_context")` z `CASE-LLM`.
2. **Backend (`MyFramework`):** definicja schematów Pydantic v2 (`StrictModel`, `AuditFields`, `StrEnum`, `Decimal`) w `apps/api/src/real_estate_agent/schemas/`, montaż `CRUDRouter` / routerów domenowych z `workspace_id` i `ErrorResponse`, uruchomienie `task contract:export` (`openapi.json`) oraz `task contract:sync` (`apps/web/src/client/`).
3. Opcjonalny szybki przegląd UX w trybie `APP_ENV=prototype DB_BACKEND=tinydb` z `ScenarioMiddleware` (`UxScenarioBar`: `normal`, `slow`, `empty`, `422`, `409`, `401`, `500`).
4. **Hatchet i LLM (gdy dotyczy wycinka):** definicja silnie typowanych payloadów `StrictInput` (`CityScanInput`, `DeliveryInput`) i modeli wyjścia `Instructor` (`VerifiedListingResult`, `FilterProposalStrictModel`) w `apps/api/src/real_estate_agent/workflows/` i `llm/`.

#### Faza 4 — Implementacja Produkcyjna (DB, API, Web, Worker Pool, LLM Gateway)
1. **Baza danych:** modele SQLAlchemy 2.0 + migracja **Alembic** (PostgreSQL 16, `pg_trgm`, polityki RLS `SET LOCAL app.current_workspace_id`), podpięcie `AsyncSQLAlchemyRepository` i `RedisStreamsEventBroker`.
2. **Frontend (`apps/web`):** widoki SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` oparte wyłącznie na `src/client/` i `ResourceStream` (SSE `Last-Event-ID`), 5 stanów UX, bypass `/api/*` + SSE w `service-worker.ts`.
3. **Orkiestracja i LLM (`apps/api`):** deterministyczne zadania Hatchet (`RateLimit <=15 RPM`, `ConcurrencyExpression(CANCEL_NEWEST / GROUP_ROUND_ROBIN)`, `@durable_task` + `ctx.aio_sleep_for`, idempotentne upserty) oraz `LiteLLM Router` (`MOD-01 -> MOD-02` failover) współdzielące repozytoria z `api` po sieci `hatchet-net`.

#### Faza 5 — 5 Automatycznych Bramek Jakości + Reverse-Sync do `CASE-LLM`
Przed mergem / wdrożeniem na DEV musi przejść cały zestaw `task ci` oraz Reverse-Sync:
1. **Brak dryftu kontraktu (`task contract:check`):** ponowny eksport `openapi.json` i generacja `apps/web/src/client/` muszą dać pusty `git diff`.
2. **Lint i testy backendu, workflowów i LLM (`task test:api`):** `uv run ruff check .` + `uv run pytest -v` (w tym testy izolacji/bezpieczeństwa `N5–N9`, kontrakty workflowów Hatchet i mockowane testy failoveru `LiteLLM`).
3. **Fuzzing OpenAPI 3.1:** `uv run pytest tests/test_contract.py` (**Schemathesis** z hookiem `_max_events="1"` na strumieniach SSE).
4. **Check i build PWA (`task test:web`):** `npm run check` (`svelte-check`) + `npm run build` (potwierdza usunięcie `UxScenarioBar` przez `import.meta.env.DEV`).
5. **Reverse-Sync do `CASE-LLM`:** deterministyczne odświeżenie `P3: domain-pydantic` (`import_artifact(format="pydantic", mode="merge_page", targetPageId="page-4")`) i `P4: api-openapi` (`import_artifact(format="openapi", mode="merge_page", targetPageId="page-5")`), zachowanie/odtworzenie `pages[].description` z tabelą `Dlaczego / Co` (zero potrójnych backticków), opisów węzłów `Dlaczego: ... Co: ...`, kart `note-guide-p<n>`, `releases` (append-only CSV) i `last_change` (`"<slice>:new"` / `"<slice>:modified"`), ustawienie `implementation_status: "dev_ready"`, weryfikacja `export_view(format="markdown")` oraz pełne `run_diagnostics` (`0` cykli, `0` nieopisanych węzłów).

#### Faza 6 — Pakowanie OCI i Wdrożenie na DEV (**Bramka Człowieka H3**)

> **Polityka migracji (expand/contract):** najpierw zmiany additive (nowe kolumny/tabele), potem backfill, na końcu usunięcie starych pól w osobnym wydaniu; zakaz destrukcyjnych zmian w jednym kroku.
1. **Bramka H3:** człowiek przegląda diff migracji Alembic i plan wdrożenia; wyraża jawną zgodę przed zmianą środowiska.
2. **Lokalny DEV (Windows 11 + Podman Machine WSL2):**
   * uruchomienie wspólnej platformy w `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle`: `.\scripts\start-hatchet.ps1` (tworzy `hatchet-net`, `hatchet-postgres` w `UTC` i `hatchet-lite` na `http://localhost:8888/` + gRPC `:7077`; opcjonalnie `-WithTailscale`),
   * uruchomienie stacku aplikacji: `task dev:up` (`podman compose -f infra/compose.dev.yml up -d --build`, wspólny obraz `Containerfile.api` dla `api` i `worker` 1..N, `Containerfile.web` dla `web` — zero `pip install` w runtime),
   * wykonanie `alembic upgrade head` i smoke-testów (`/health`, SSE bez buforowania, rejestracja `re-python-pool` w Hatchet UI `:8888`, brak ekspozycji `:8888`/`:7077` przez Caddy).
3. **Zdalny DEV / Staging (OCI VPS ARM64 — Rootless Podman Quadlet + `pyinfra`):**
   * **Pre-deploy backup obu baz PostgreSQL:** `rea-postgres` (`pg_dump | zstd + age`) oraz `hatchet-postgres` (`backup-hatchet.ps1` / odpowiednik `pg_dump` na hoście),
   * budowa i publikacja obrazów `linux/arm64` tagowanych `vX.Y.Z-<gitsha>`, wdrożenie deklaratywne Quadlet (`hatchet-bundle` + `real-estate-agent` w `hatchet-net.network`, prywatny Tailscale Serve dla `:8888`),
   * weryfikacja post-deploy: rejestracja puli workerów, `portal-global-rpm = 15/min`, failover `LiteLLM`, smoke HTTPS/SSE → po PASS włączenie harmonogramów `on_crons` i ustawienie `implementation_status: "done"` w `*.case.json`,
   * **Rollback:** cofnięcie tagu obrazu w Quadlet i przywrócenie backupu PostgreSQL przy błędzie migracji.

**Sekwencja expand -> deploy -> contract (obowiazkowa dla zmian niekompatybilnych):**

1. **Expand** (wydanie N): tylko additive - nowe tabele, kolumny NULL-owalne, indeksy CONCURRENTLY, nowe wartosci enum; kod czyta oba warianty schematu.
2. **Deploy + backfill** (wydanie N+1): wdrozenie obrazu, backfill, weryfikacja na kopii. Bramka H3 wymaga: `task vps:backup` < 24 h, `alembic current` = oczekiwana rewizja, smoke `/health` + SSE + worker w `:8888`.
3. **Contract** (wydanie N+2): usuniecie starych kolumn/tabel dopiero po braku odczytow w metrykach; osobny PR z etykieta `contract`.

**Sciezka wyjscia z migracji:**

* Domyslnie **forward-fix only** (nowa migracja naprawcza), bo `downgrade` w Alembic nie odtwarza danych.
* Gdy rollback schematu jest konieczny: `task vps:backup`, potem `uv run --project apps/api python tools/schema_rollback.py --yes` (bez `--yes` to dry-run; narzedzie weryfikuje, ze rewizja faktycznie sie zmienila).
* Kolejnosc przy incydencie: obraz wstecz (`vps:rollback ROLLBACK_TAG=<sha>`) -> schemat wstecz -> restore z backupu, jesli dane sa niespojne.


---

### ⚙️ 5. Architektura Automatyzacji i Topologia DEV ↔ OCI

#### 5.1 Minimalny zestaw narzędzi (`Dlaczego` / `Co`)

| Narzędzie | Dlaczego wystarczy (brak nadmiarowych platform) | Co realizuje |
|---|---|---|
| **`CASE-LLM v0.2.0`** (`case-llm_case-llm` MCP) | Zastępuje rozproszone diagramy i ręczne wiki jednym plikiem SSoT z walidacją Zod i blokadą `SHA-256` | HLD, RTM/RBAC, encje, przepływy, Tarjan SCC/SPOF, `blast radius`, `llm_context`, eksport `Markdown (ADR/Wiki)` z numerem i nazwą strony |
| **`OpenPencil`** (`openpencil-live` MCP) | Eliminuje ciężkie narzędzia projektowe i pozwala agentowi automatycznie sprawdzać `brokenNav: 0` | Makiety Szablonu A i `AdminShell`, tokeny Light/Dark, `lint_document`, `get_screenshot` |
| **`MyFramework`** (`FastAPI`, `SvelteKit`, `Tabler`, `Schemathesis`, `openapi-ts`) | Zapewnia jednokierunkową kompilację kontraktu z Pydantic do klienta TS i testów fuzzingowych | Backend `domain_api_facade`, PWA Mobile-First, SSE `ResourceStream`, `TinyDB -> PostgreSQL 16` |
| **`Hatchet`** (`hatchet-bundle` + `hatchet-sdk`) + **`Instructor` + `LiteLLM Router`** | Zapewnia trwałą, wielodostępową orkiestrację (`<=15 RPM`, `CANCEL_NEWEST`, `GROUP_ROUND_ROBIN`, `@durable_task`) i strukturalny LLM bez narzędzi systemowych | Wykonywanie 4 workflowów w skalowalnej puli Python (`re-python-pool`) oraz bezpieczna weryfikacja ofert i Asystent Read-Only z failoverem `MOD-01 -> MOD-02` |
| **Podman Compose + Quadlet + `pyinfra` + Tailscale** | Daje rootless OCI lokalnie (Windows WSL2) i na OCI ARM64 bez narzutu Kubernetes | Powtarzalne kontenery w `hatchet-net` i prywatny dostęp do Hatchet UI `:8888` wyłącznie po Tailnecie |
| **`Taskfile.yml` + GitHub Actions** | Ujednolica komendy między komputerem developera, agentem i CI | Uruchamianie bramek `contract:check`, `test:api`, `test:web`, `worker:dev`, `dev:up` |

#### 5.2 Kontrakt komend automatyzacji ([Taskfile.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/Taskfile.yml) + `hatchet-bundle`)

| Komenda | Co wykonuje deterministycznie | Kiedy uruchamiana |
|---|---|---|
| `task contract:export` | Eksportuje posortowany `openapi.json` z `apps/api` (`tools/export_openapi.py`). | Po każdej zmianie `schemas/` lub routerów. |
| `task contract:sync` | Generuje typowane SDK TypeScript (`@hey-api/openapi-ts`) z lokalnego `openapi.json` do `apps/web/src/client/`. | Bezpośrednio po `contract:export`. |
| `task contract:check` | Wykonuje `contract:export` + `contract:sync` i sprawdza `git diff --exit-code openapi.json apps/web/src/client`. | Bramka CI i F5 (wykrywa dryft kontraktu). |
| `task test:api` | `uv run ruff check .` + `uv run pytest -v` (w tym `Schemathesis`, kontrakty workflowów i `N5–N9`). | Lokalnie i w CI. |
| `task test:web` | `npm run check` (`svelte-check`) + `npm run build` w `apps/web`. | Lokalnie i w CI. |
| `task ci` | Uruchamia kolejno `contract:check` → `test:api` → `test:web`. | Przed każdym PR i wdrożeniem na DEV. |
| `task worker:dev` | Uruchamia lokalnie pulę `re-python-pool` (`python -m real_estate_agent.workflows.worker_main`) podpiętą do `hatchet-bundle`. | Podczas szybkiego programowania workflowów poza kontenerem. |
| `task dev:up` / `dev:down` / `dev:logs` | Zarządza pełnym stackiem DEV (`infra/compose.dev.yml`) podłączonym do sieci `hatchet-net` (skalowanie: `--scale worker=2`). | Na końcu każdego wycinka (DEV lokalny). |
| `.\scripts\start-hatchet.ps1` (`hatchet-bundle`) | Stawia `hatchet-postgres` (`UTC`) i `hatchet-lite` (`:8888` / `:7077` w `hatchet-net`); z flagą `-WithTailscale` uruchamia profil `tailscale`. | Przed uruchomieniem `task dev:up` lub `task worker:dev`. |
| `.\scripts\backup-hatchet.ps1` (`hatchet-bundle`) | Wykonuje logiczny zrzut `hatchet-postgres` przed aktualizacją platformy lub migracją. | Przed aktualizacją `hatchet-bundle` / F6. |

#### 5.3 Topologia sieciowa środowiska DEV (Lokalny Podman ↔ Zdalny OCI ARM64)

```mermaid
flowchart TB
    subgraph LocalDev["Lokalny DEV Windows 11 Podman Machine WSL2"]
        CaddyDev["rea-caddy :8080 SSE flush_interval -1"]
        WebDev["rea-web :3000 SvelteKit 2 Tabler 1.7.5"]
        ApiDev["rea-api :8000 FastAPI domain_api_facade"]
        WorkerDev["rea-worker 1..N re-python-pool Containerfile.api"]
        PgDev["rea-postgres PostgreSQL 16 pg_trgm RLS"]
        RedisDev["rea-redis Redis 7 Streams SSE"]
        subgraph HatchetStack["hatchet-bundle compose.yaml"]
            HatchetDev["hatchet-lite UI :8888 gRPC :7077"]
            HatchetPgDev["hatchet-postgres PostgreSQL 16 UTC SKIP LOCKED"]
            TsSidecar["hatchet-tailscale opcjonalny profil tailscale"]
        end
    end

    CaddyDev --> WebDev
    CaddyDev --> ApiDev
    WebDev --> ApiDev
    ApiDev --> PgDev
    ApiDev --> RedisDev
    WorkerDev --> PgDev
    WorkerDev --> RedisDev
    ApiDev -->|"hatchet-net gRPC :7077"| HatchetDev
    WorkerDev <-->|"hatchet-net gRPC :7077"| HatchetDev
    HatchetDev --> HatchetPgDev
    TsSidecar -.->|"Tailnet HTTPS -> :8888"| HatchetDev

    subgraph OciDev["Zdalny DEV Staging OCI VPS ARM64 Rootless Quadlet"]
        OciCaddy["caddy.container :443 Auto-TLS"]
        OciApp["web api worker 1..N rea-postgres redis"]
        OciHatchet["hatchet-bundle hatchet-lite hatchet-postgres hatchet-tailscale"]
    end

    OciCaddy --> OciApp
    OciApp <-->|"hatchet-net.network"| OciHatchet
```

#### 5.4 Zasady współpracy z LLM utrzymujące kontrolę nad projektem

1. **Minimalny, deterministyczny kontekst:** na starcie iteracji agent otrzymuje `export_view(format="llm_context")` z `CASE-LLM`, wycinek `OpenPencil` dla bieżącego slice'a oraz reguły z [AGENTS.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/AGENTS.md) i lokalnych skilli — nigdy plików archiwalnych z `docs/archive/`.
2. **Zakaz ręcznej edycji artefaktów generowanych:** `openapi.json`, `apps/web/src/client/`, `docs/arch/*.case.json` (wyłącznie MCP `case-llm` z `expectedRevision`), `OpenPencil/exports/*.op` (wyłącznie MCP/generator).
3. **`Pre-Edit External Change Audit`:** przed pierwszą mutacją `.case.json` oraz przy każdej wykrytej zmianie rewizji zewnętrznej agent wykonuje `get_context` + `run_diagnostics` i nigdy nie nadpisuje po cichu ręcznych zmian użytkownika.
4. **Bramki w kodzie, nie w deklaracjach:** poprawność potwierdzają wyłącznie `task ci` (`contract:check`, `ruff`, `pytest`, `Schemathesis`, `svelte-check`, `vite build`) oraz `run_diagnostics`.
5. **Reguła analizy wpływu:** każda zmiana łamiąca w `openapi.json`, migracjach Alembic lub kontraktach workflowów Hatchet (`CityScanInput`, `DeliveryInput`) wymaga uprzedniego `analyze_blast_radius` i jawnej akceptacji człowieka.

---

### 🗺️ 6. Status wykonania fundamentu oraz kolejność pierwszych wycinków (`SL-01..SL-03`)

#### 6.1 Fundament wdrożony (Dzień 0 + Dzień 0b — ✅ DONE)
* Wygenerowany deterministycznie `openapi.json` (`tools/export_openapi.py`) i SDK TS w `apps/web/src/client/`; archiwum v1 przeniesione do `docs/archive/openapi_v1_legacy.json`.
* Wielostronicowy model [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json) (`7` stron `P0–P6`, `152` węzły z opisami `Dlaczego / Co`, `0` błędów diagnostycznych).
* Uruchomiona lokalnie wspólna platforma `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` (`hatchet-postgres` `UTC` + `hatchet-lite` `:8888`/`:7077`), zaktualizowany `infra/compose.dev.yml` (`hatchet-net`, skalowalny `worker`), `Taskfile.yml`, `.github/workflows/ci.yml` oraz szkielety `apps/api/src/real_estate_agent/workflows/` i `llm/`.

#### 6.2 Pierwsze pionowe iteracje (plan; bieżący status wyłącznie w `delivery/slices.yaml` / `docs/STATUS.md`)

> **SSoT postępu:** bieżący stan wycinków, bramek `H1–H3` i budżetu znajduje się w `delivery/slices.yaml` (`docs/STATUS.md`).

| Slice | Zakres (`UC` / `FN`) | Encje Pydantic i Migracja DB | Ekrany `OpenPencil` | Warstwa `Hatchet` / `LLM` | Efekt działający na DEV |
|---|---|---|---|---|---|
| **`SL-01a`** | `UC-01` / `FN-01` (Auth `invite-only`: preview, accept, login, me, `WorkspaceGuard`, RLS, `BR-09`) | `User` (`token_version`), `Workspace`, `WorkspaceMember`, `Invitation`, `EmailRecipient` (`BR-09`), `PasswordResetToken` + polityki RLS | `R0.1` (`SCR-01`) + shell 4 zakładek | Brak (czysty `MyFramework` + SMTP `SYS-02`) | Aktywacja `72h`, logowanie `HttpOnly PyJWT`, izolacja `workspace_id`, przechodzące `N5`. |
| **`SL-01b`** | `UC-01` / `FN-01` (Logout, 2-etapowy reset hasła `30m` `tv++`, `AdminShell`) | j.w. (`PasswordResetToken` + `token_version++`) | `R0.1` (`/reset-password`) + `AdminShell` | Brak (czysty `MyFramework` + SMTP `SYS-02`) | Reset `30m` z unieważnieniem sesji, `403_ADMIN_ONLY`, pełne `N7`. |
| **`SL-02`** | `UC-02` / `FN-02` (TERYT `pg_trgm` + `SearchProfile` CRUD + `0 RPM` preview) | `GeoCity`, `GeoDistrict`, `GeoStreet`, `SearchProfile`, `TenantQuota` | `R3.1`, `R3.2`, `R3.3` (`SCR-04`, `SCR-10`) | Brak (baza lokalna `0 RPM`) | Kreator wyszukiwań na całą Polskę (`/geo/suggest`), limity `max_active_cities`, pełny Reverse-Sync `P3`/`P4` w `CASE-LLM`. |
| **`SL-03`** | `UC-04` / `FN-04` + `UC-05` / `FN-05` (City-Level Ingest `<=15 RPM` + Matcher + Inbox `0 RPM` + SSE) | `CanonicalListing`, `ListingSource`, `WorkspaceListingState`, `ScanRun`, `CityScanInput`, `VerifiedListingResult` | `R1.1`, `R1.4`, `R1.5`, `R3.4`, `R3.5` | `global-ingest-scheduler`, `city-ingest` (`RateLimit <=15 RPM`, `CANCEL_NEWEST`), `portal-health-probe`, `listing_verifier` (`Instructor + LiteLLM` `MOD-01 -> MOD-02`) | Pierwszy pełny obieg E2E: `API` → `Hatchet` (`hatchet-net`) → `re-python-pool` → PostgreSQL Inverted Filter Matcher → Redis Streams SSE → Mobile PWA na DEV. |

*Kolejne wycinki (`SL-04..SL-07` — Triage/Porównywarka, `delivery-dispatch` VAPID/SMTP + Live SSE Stepper, Read-Only `filter_assistant` + Raporty/Reset, Panel `/admin`) są szczegółowo rozpisane w [requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md) (§9).*

---

### 💡 7. Wnioski kluczowe

1. **Kontrola nad projektem z udziałem LLM opiera się na wykonywalnych kontraktach i jednym źródle prawdy na fakt.** Rozdzielenie HLD (`CASE-LLM`), kontraktu (`Pydantic → OpenAPI → openapi-ts`), UX (`OpenPencil`) i orkiestracji (`Hatchet` + `Instructor/LiteLLM`) usuwa dryft specyfikacyjny strukturalnie.
2. **Dokumentacja `Markdown (ADR/Wiki)` z jawnym `Dlaczego / Co` na poziomie stron i węzłów czyni model użytecznym zarówno dla ludzi, jak i dla agentów.** Każdy element na diagramie wyjaśnia po co istnieje, co upraszcza decyzje na Bramce H1 i zapobiega przypadkowemu naruszaniu niezmienników (`N5–N9`, `BR-01..BR-12`).
3. **Wspólna platforma `hatchet-bundle` + `Taskfile.yml` + Rootless Podman (Compose / Quadlet) dają powtarzalny proces DevOps gotowy do replikacji w kolejnych aplikacjach.** Ten sam stos działa lekko na Windows 11 WSL2 oraz skaluje się na OCI ARM64 bez dokładania ciężkich platform.

---

### 🧭 8. Decyzje architektoniczne ekosystemu (`ADR-Unity-001..003`)

| ID | Decyzja | Uzasadnienie | Konsekwencja wdrożeniowa |
|---|---|---|---|
| `ADR-Unity-001` | Izolacja Hatchet: **tenant per aplikacja per środowisko** + **prefiks kluczy** (nie „albo") | tenant daje zakres tokenu, budżet i rewokację per aplikacja; prefiks daje czytelność i brak kolizji nazw | `HATCHET_APP_PREFIX`, `HATCHET_WORKER_POOL`, `HATCHET_RPM_LIMIT_KEY` czytane z `.env`; brak stałych `portal-global-rpm`/`re-python-pool`; eventy prefiksowane `<prefix>:<domain>:<action>` |
| `ADR-Unity-002` | **Monorepo `unity-platform`** (`CASE_LLM`, `hatchet-bundle`, `OpenPencil`, `MyFramework`, `docs/unity`, `platform.lock`) + **osobne repozytoria aplikacji** generowanych przez Copier | komponenty platformy wydawane razem; aplikacje mają niezależne sekrety, wdrożenia i kontrolę dostępu | jeden tag platformy; `platform.lock`; bez submodułów Git; `dist/case-llm-mcp.mjs` jako artefakt wydania |
| `ADR-Unity-003` | Procesem obowiązującym jest **Vertical Slice F1–F6** (`H1–H3`); `MyFramework_developer_guide_v3.md` (Sprint 0–5) jest **cookbookiem implementacyjnym** | F1–F6 jest spięty z `CASE-LLM`, `OpenPencil`, `Hatchet` i skillami; Sprint 0–5 powstał przed integracją ekosystemu | bramki decyzyjne `H1–H3`, automatyczne `Q1–Qn`; jeden rejestr w `docs/unity`; bramki bezpieczeństwa i expand/contract przeniesione do `Q*`/F6 |

> **Uwaga wdrożeniowa (`ADR-Unity-001`):** `DB_BACKEND=postgres` w stacku DEV jest odroczone do `SL-01` F4 — `main.py` rzuca `RuntimeError` bez podpiętego `AsyncSQLAlchemyRepository`. Do tego czasu DEV działa na `tinydb`, a sekrety trafiają do kontenerów przez `env_file` (`apps/api/.env`).

### 📚 Źródła

* [AGENTS.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/AGENTS.md)
* [Taskfile.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/Taskfile.yml)
* [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json)
* [requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md)
* [requrements_template_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/requrements_template_for_unity_app.md)
* [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json)
* [docs/real-estate-agent/real-estate-agent_user_guide.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/real-estate-agent_user_guide.md)
* [.agents/skills/case-llm-mdae-sync/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/case-llm-mdae-sync/SKILL.md)
* [.agents/skills/mdae-vertical-slice-devops/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/mdae-vertical-slice-devops/SKILL.md)
* [.agents/skills/myframework-hatchet-bridge/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/myframework-hatchet-bridge/SKILL.md)
* [.agents/skills/real-estate-ssot-guard/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/real-estate-ssot-guard/SKILL.md)
* [.agents/skills/myfastapi/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/myfastapi/SKILL.md)
* [.agents/skills/openpencil-svelte-tabler/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/openpencil-svelte-tabler/SKILL.md)
* [infra/compose.dev.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/compose.dev.yml)
* [infra/Caddyfile](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/Caddyfile)
* [.github/workflows/ci.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.github/workflows/ci.yml)
* [hatchet-bundle/compose.yaml](file:///c:/GitHub/_space_Antigravity/unity-platform/hatchet-bundle/compose.yaml)
* [hatchet-bundle/README.md](file:///c:/GitHub/_space_Antigravity/unity-platform/hatchet-bundle/README.md)
* [CASE_LLM/case_llm_mcp_guide.md](file:///c:/GitHub/_space_Antigravity/unity-platform/CASE_LLM/case_llm_mcp_guide.md)
