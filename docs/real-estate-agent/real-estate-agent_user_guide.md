# Przewodnik użytkownika i procesu wytwórczego — `real-estate-agent`

Praktyczny podręcznik obsługi wszystkich narzędzi w iteracyjnym procesie **MDAE Vertical Slice** (`CASE-LLM` → `OpenPencil` → `MyFramework` → `Hatchet` / `hatchet-bundle` → `Podman Compose` → `OCI`).

---

## 1. Mapa procesu i narzędzi E2E

Każdą funkcjonalność (1 `UC` lub mała grupa wymagań = 1 *Vertical Slice*) przeprowadzasz przez **6 faz** z **3 bramkami decyzji człowieka (`H1–H3`)** i **6 automatycznymi bramkami jakości**.

```mermaid
flowchart LR
    P1["1. CASE-LLM: HLD i Blast Radius"] --> H1{"Bramka H1"}
    H1 --> P2["2. OpenPencil: Makieta slice"]
    P2 --> H2{"Bramka H2"}
    H2 --> P3["3. MyFramework: Pydantic -> OpenAPI -> TS SDK"]
    P3 --> P4["4. Implementacja: API DB Web Hatchet Worker"]
    P4 --> P5["5. Taskfile CI + Reverse-Sync CASE-LLM"]
    P5 --> H3{"Bramka H3"}
    H3 --> P6["6. Podman DEV i OCI ARM64"]
```

### Szybki indeks narzędzi i adresów lokalnych

| Narzędzie | Adres / Ścieżka | Rola w procesie (SSoT) |
|---|---|---|
| **Antigravity / OpenCode** | `.agents/skills/` + [AGENTS.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/AGENTS.md) | Agenty kodujące współdzielące 7 skilli projektu + globalne `mdae-vertical-slice-devops` i `case-llm`. |
| **CASE-LLM** | UI `http://127.0.0.1:4173/` · MCP `case-llm` | Wielostronicowy model HLD/przepływów [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json) (`P0–P6`: strona startowa `P0` + `P1–P6`). |
| **OpenPencil** | UI `http://localhost:3100/` · MCP `openpencil-live` | Kanoniczna makieta UX [OpenPencil/exports/real-estate-ui.op](file:///c:/GitHub/_space_Antigravity/real-estate-agent/OpenPencil/exports/real-estate-ui.op) (Szablon A + `/admin`). |
| **MyFramework API** | `apps/api/` · `http://127.0.0.1:8000` (`/docs`) | FastAPI + Pydantic v2 `StrictModel` + `CRUDRouter` + Alembic + Schemathesis 4.x. Źródło prawdy dla [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json). |
| **MyFramework Web** | `apps/web/` · `http://127.0.0.1:5173` | SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` PWA + generowany SDK `apps/web/src/client/`. |
| **Hatchet (`hatchet-bundle`)** | `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` · `:8888` (`:7077` gRPC) | Wspólna platforma orkiestracji (`hatchet-lite` + `hatchet-postgres` + `hatchet-tailscale` + sieć `hatchet-net`). |
| **Taskfile & CI** | [Taskfile.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/Taskfile.yml) · [.github/workflows/ci.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.github/workflows/ci.yml) | Jednolite bramki kontraktu, lintu, testów (`pytest` API + workflowy), builda i startu DEV. |
| **Podman Compose / OCI** | [infra/compose.dev.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/compose.dev.yml) · `http://127.0.0.1:8080` | Lokalny DEV (`postgres`, `redis`, `api`, `worker`, `web`, `caddy` na `hatchet-net`) + zdalny OCI ARM64 (`Quadlet` + `pyinfra` + `Tailscale`). |

### Macierz Warstwowego SSoT (jeden właściciel każdego faktu)

| Warstwa systemu | Jedyny SSoT | Narzędzie / Artefakt | Projekcje pochodne (nigdy nie edytuj ręcznie) |
|---|---|---|---|
| **HLD: Zakres, Aktorzy, UC, Moduły, Przepływy** | `docs/real-estate-agent/arch/real-estate-agent.case.json` (`P1`, `P2`, `P5`, `P6+`) | MCP `case-llm` (`apply_patch`, `analyze_blast_radius`, `run_diagnostics`) | `export_view(format="llm_context")`, `mermaid`, `markdown`, `bpmn_xml` |
| **Model Danych, Encje, Metody API (Kontrakt)** | `apps/api/src/real_estate_agent/schemas/*.py` (Pydantic v2 `StrictModel`) + routery FastAPI | Python / FastAPI / Alembic | `openapi.json` (`tools/export_openapi.py`), `apps/web/src/client/` (`openapi-ts`), `Schemathesis`, strony `P3` i `P4` (**Reverse-Sync**) |
| **Makieta UX i 5 stanów UI (`S1–S5`)** | `OpenPencil/exports/real-estate-ui.op` | MCP `openpencil-live` (`insert_node`, `lint_document`, `get_screenshot`) | Widoki `apps/web/src/routes/*` (Svelte 5 + Tabler 1.7.5) |
| **Orkiestracja Workflowów i Brama LLM** | `apps/api/src/real_estate_agent/workflows/*.py` + `llm/*.py` | `hatchet-sdk`, `instructor`, `litellm`, `pytest` | Rejestracja workflowów i `RateLimit` w `hatchet-bundle` (`:8888`) przez pulę `re-python-pool` |
| **Topologia DEV / OCI** | `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle/compose.yaml`, `infra/compose.dev.yml`, `infra/Containerfile.*`, `infra/quadlet/`, `infra/pyinfra/` | Podman Compose / Quadlet / `pyinfra` | Obrazy OCI (`linux/amd64` / `linux/arm64`) na sieci `hatchet-net` + Tailscale |

---

## 2. Konfiguracja środowiska roboczego (jednorazowo)

### Wymagane narzędzia na hoście (Windows 11)
* Python `3.11+` i `uv` (`apps/api/.venv` — już utworzone przez `uv pip install -e ".[prototype,dev]"`).
* Node.js `22+` i `npm` (`apps/web/node_modules` — już zainstalowane).
* Podman + Podman Machine (WSL2) dla lokalnych kontenerów (`C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` + `infra/compose.dev.yml`).
* Opcjonalnie `task` (go-task) dla krótkich komend `task ci` / `task dev:up` (poniżej podano także bezpośrednie odpowiedniki PowerShell).

### Konfiguracja Antigravity i OpenCode
Oba środowiska korzystają z identycznego zestawu skilli i serwerów MCP:
* **Skille projektowe (`.agents/skills/`):** `mdae-vertical-slice-devops`, `case-llm-mdae-sync`, `real-estate-ssot-guard`, `myfastapi`, `myframework-hatchet-bridge`, `openpencil-svelte-tabler`, `tabler`.
* **Skille globalne:** `mdae-vertical-slice-devops` i `case-llm` (w `~/.gemini/config/skills/` dla Antigravity oraz `~/.config/opencode/skills/` dla OpenCode).
* **Serwery MCP w OpenCode ([opencode.json](file:///C:/Users/MaciejMartusewicz/.config/opencode/opencode.json)):** `case-llm` (local) i `openpencil-live` (`http://localhost:3100/mcp`).

---

## 3. Przewodnik po każdym narzędziu w procesie

### 3.1 `CASE-LLM` — Analiza, HLD, Blast Radius, Bramka H1 i Reverse-Sync

**Plik modelu:** [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json) · **Serwer MCP:** `case-llm` (`case-llm_case-llm`) · **Podgląd GUI:** `http://127.0.0.1:4173/`.

#### Podział odpowiedzialności: Manualnie vs Modelem (MCP) vs GUI

| Strefa | Kto wykonuje | Narzędzie | Zasada |
|---|---|---|---|
| **Odczyt, analiza grafu, mutacje, diagnostyka, eksport, Reverse-Sync** | **Wyłącznie model (agent)** | MCP `case-llm` (`get_context`, `analyze_blast_radius`, `apply_patch`, `apply_auto_layout`, `run_diagnostics`, `export_view`, `import_artifact`) | Gwarantuje walidację Zod, atomowy zapis, optymistyczne blokowanie SHA-256 (`expectedRevision`) i układ ELK.js. |
| **Przegląd wizualny i zrozumienie diagramu** | **Człowiek** | SPA `http://127.0.0.1:4173/` (`Plik ▾`, `Zapisz`, `Odczytaj`, `FilterPanel`, `Analiza → Heatmap`) lub raporty `.md` | Model otwiera się na `P0: Przewodnik po modelu` (6 kart spisu `P1–P6` z nawigacją `crossReferences`); w GUI przeglądasz strony, filtrujesz i zapisujesz kopie `*.snapshot.json` (`Ctrl+Alt+S`). |
| **Ocena ryzyka i decyzje bramek (`H1`, `APPROVE`/`MODIFY`/`ROLLBACK`)** | **Wyłącznie człowiek (manualnie)** | Komunikat w czacie + rekord akceptacji w przewodniku bramki | Żaden kod nie powstaje przed jawnym `APPROVE` na Bramce H1. |
| **Ręczna edycja `.case.json` w edytorze tekstu** | **ZABRONIONE** | — | Grozi uszkodzeniem schematu Zod i pominięciem `expectedRevision`. |

#### Układ 7 stron modelu i standard samo-dokumentowania (`A + B + C1`)
0. `P0: Przewodnik po modelu` (`page-0`, profil `component`, **strona otwierająca `activePageId`**) — samodzielny punkt wejścia dla osoby nietechnicznej: nagłówek `note-guide-p0` + 6 kart spisu treści `p0-card-p1..p6` (`type: "note"`, `role: "page-toc-card"`) z bezpośrednimi `crossReferences` do `P1–P6`.
1. `P1: Use Cases & Modules (FRD)` (`page-1`, profil `component`) — macierz śledzenia wymagań (RTM): aktorzy `ROL-01..05`, `SYS-01..04`, krawędzie RBAC (`access`, `actor_role`, `abac_guard`), przypadki użycia `UC-01..09`, moduły `FN-01..12` z atrybutami `slice_id`, `slice_progress`, `test_ids`, `nfr_flags`, `releases`, `last_change` oraz referencjami między-stronicowymi (`crossReferences`) dla aktywnego slice'a.
2. `P2: Scope & Runtime C4` (`page-2`, profil `c4`) — kontenery runtime (`Caddy`, `Web`, `API`, `Python Worker Pool`, `PostgreSQL 16`, `Redis 7`, `Hatchet Engine` + `hatchet-postgres` w `hatchet-bundle`, portale, LLM, Push/SMTP).
3. `P3: Domain Pydantic` (`page-4`, profil `class_diagram`) — encje, atrybuty i relacje z `apps/api/src/real_estate_agent/schemas/` oraz szkic encji IAM dla `SL-01`.
4. `P4: API OpenAPI` (`page-5`, profil `openapi`) — endpointy, metody i schematy z [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json).
5. `P5: Hatchet Orchestration Topology` (`page-3`, profil `component`) — topologia runtime orkiestracji Hatchet (`Hatchet Engine`, `worker:re-python-pool`, 4 workflowy, `service:llm-gateway` `Instructor + LiteLLM Router`, dostawcy `MOD-01/02`, sekrety).
6. `P6: flow-sl01-auth` (`page-6`, profil `activity`) — przepływ aktywacji `invite-only`, sesji `PyJWT`, logowania, resetu hasła i wylogowania dla `SL-01` (kolejne strony `P7+` w profilu `activity` dodawane przyrostowo w `SL-03`/`SL-05`).

**Standard samo-dokumentowania (`A + B + C1` + eksport `Markdown (ADR/Wiki)` — obowiązkowy na `P0..Pn`):**
* **A (`pages[].description` w formacie `Markdown (ADR/Wiki)` + opisy węzłów `Dlaczego / Co`):** ustrukturyzowany opis Markdown strony ustawiany przez `set_project_meta` / `create_page` (`>` nagłówek meta, `### Cel i zakres strony`, tabela `### Po co jest każdy element (Dlaczego / Co)`, `### Jak czytać diagram i sekcję Diagram (Mermaid)`, `### Powiązane dokumenty SSoT`). Dodatkowo każdy węzeł w `attributes.description` ma jawny format **`Dlaczego: <po co istnieje / jaki problem lub niezmiennik rozwiązuje>. Co: <co robi / przechowuje / udostępnia>.`**. Przy eksporcie `Plik ▾ → Eksport → Markdown (ADR/Wiki)` (lub MCP `export_view(format="markdown")`) opis strony trafia do `## Purpose & Context`, a opisy węzłów do `## Objects Inventory` i `## Notes & Annotations`, po czym `CASE-LLM` automatycznie dołącza `## Relations & Flows` oraz `## Diagram (Mermaid)`. **Zasada integralności Mermaid:** wewnątrz `pages[].description` nie umieszczaj potrójnych backticków (w komentarzu `%% @description` przedwcześnie zamknęłyby blok `## Diagram (Mermaid)`).
* **B (`note-guide-p<n>`, `type: "note"`, `role: "page-guide"`):** jedna karta przewodnika na kanwie (`page_code`, `description`, `how_to_read`, `doc_ref` do plików `.md`), widoczna w UI `http://127.0.0.1:4173/` bez wpływu na `orphanNodeCount` ani SPOF,
* **C1 (`P0: Przewodnik po modelu`, `page-0`):** strona otwierająca ze spisem wszystkich stron `P1..Pn` jako kart `note` (`p0-card-p<n>`) z `crossReferences` oraz tabelą spisu treści w `pages[].description`; każda nowa strona slice'a (`P7+`) dostaje swoją kartę i wiersz w tabeli na `P0`. Nie tworzymy osobnych stron Markdown w `.case.json` (`CASE-LLM` obsługuje wyłącznie 12 profili grafowych).

**Analiza zakresu, RBAC i filtrowanie wielowartościowe (`P1` i `CASE-LLM` SPA):**
* **Operator `~ zawiera` (listy i zakresy):** rozbija pola wielowartościowe po `,`/`;` oraz rozwija zakresy typu `F-01..F-03` i podpowiada atomowe wartości w liście rozwijanej. Przykłady:
  * Zakres slice'a: `slice_id ~ SL-01` (albo `releases ~ SL-01` / `slice_progress ~ SL-01:h1_pending`).
  * Kontrola dostępu RBAC (na krawędziach `Aktor → UC`): `access ~ D` (wszystkie role z prawem usuwania; silnik automatycznie wyświetla oba końce dopasowanej krawędzi), `actor_role = primary`, `abac_guard ~ admin_only`.
  * Śledzenie testów i NFR: `test_ids ~ N7`, `nfr_flags ~ pii_gdpr`, `functions ~ F-02`, `business_rules ~ BR-02`.
* **Rozszerzanie sąsiadów (`+ Sąsiedzi`: `1-hop` / `2-hop`):** filtr `code = ROL-02` + `1-hop` pokazuje wszystkie `UC` tego aktora; przełączenie na **`2-hop`** przechodzi pełną ścieżkę **`Aktor → UC → Moduł (FN)`** (bez ręcznego klikania).
* **Heatmap (`Analiza → Heatmap`):** widokowe kolorowanie węzłów wg `implementation_status`, `phase` lub `rpm` (kliknięcie wartości w legendzie od razu nakłada filtr).
* **Przegląd wizualny, zapis i kopie w GUI `CASE-LLM` (`http://127.0.0.1:4173/`):**
  * Górny pasek ma jedno menu **`Plik ▾`** (`Nowy`, `Wczytaj`, `Ostatnio otwierane`, `Zapisz`, `Zapisz jako…`, `Zapisz kopię z datą (.snapshot.json)`, `Odczytaj`, `Mermaid / CSV`, `Eksport`) oraz **2 przyciski szybkiej synchronizacji dyskowej**: **`Zapisz`** (`Ctrl+S`, z ochroną przed cichym nadpisaniem zmian MCP) i **`Odczytaj`** (po `F5` jednym kliknięciem wznawia zapisany w `IndexedDB` uchwyt ostatniego pliku na dysku; żółta kropka oznacza wykrytą zmianę z MCP).
  * Doraźne kopie `*.snapshot.json` (skrót `Ctrl+Alt+S`, domyślnie otwierane w katalogu pliku źródłowego przez `startIn`) są wykluczone w [`.gitignore`](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.gitignore), dzięki czemu nie zaśmiecają historii Git.
* **Referencje między-stronicowe (`add_cross_reference`):** dodawane przyrostowo w F1 wyłącznie dla aktywnego slice'a (np. `SL-01`: `UC-01`/`FN-01` na `P1` → kontenery `P2`, encje `P3`, przepływ `P6`).

#### 7 kroków operacyjnych w każdej iteracji (F1 · F3 · F5)

##### 3.1.1 Krok 1 (F1.1) — Odczyt modelu i token wersji (`get_context`)
* **Cel:** pobranie aktualnego stanu stron `P1–Pn` i 64-znakowego tokenu `revision` (SHA-256) wymaganego do każdej późniejszej mutacji.
* **Tryb:** modelem przez MCP (`get_context`) + zalecany backup `.bak` przed startem slice'a (zwłaszcza bez historii commitów `git`).
* **Komendy / MCP:**
  ```powershell
  Copy-Item docs/real-estate-agent/arch/real-estate-agent.case.json docs/real-estate-agent/arch/real-estate-agent.case.json.bak
  ```
  ```json
  { "filePath": "c:\\GitHub\\_space_Antigravity\\real-estate-agent\\docs\\arch\\real-estate-agent.case.json" }
  ```
* **GUI:** na `http://127.0.0.1:4173/` sprawdź nazwę projektu `real-estate-agent` i listę stron (`P0: Przewodnik po modelu` jako strona otwierająca, `P1` jako RTM `Use Cases & Modules`, `P2` jako C4).
* **Prompt dla nowego człowieka:** *„Zrób kopię `docs/real-estate-agent/arch/real-estate-agent.case.json.bak`, wywołaj `get_context` i podaj aktualną rewizję SHA-256 oraz listę stron.”*
* **Weryfikacja (`PASS`):** `ok: true`, `schemaVersion: "1.0"`, `projectName: "real-estate-agent"`, przechwycony `revision`.

##### 3.1.2 Krok 2 (F1.1) — Analiza wpływu przed zmianą (`analyze_blast_radius`)
* **Cel:** obliczenie bezpośredniego (`direct`) i pośredniego (`indirect`) wpływu planowanej zmiany na pozostałe moduły, role i kontenery przed dotknięciem diagramu lub kodu.
* **Tryb:** obliczenie wyłącznie modelem przez MCP (**read-only**); **ocena ryzyka i rozmiaru slice'a przez człowieka** (*Slice Budget*: maks. 1–3 ekrany, 3–6 endpointów, 1–2 migracje Alembic).
* **Wywołanie MCP** *(dla każdego dotkniętego węzła `FN-*` na `page-1` i `c4-*` na `page-2`)*:
  ```json
  {
    "filePath": "c:\\GitHub\\_space_Antigravity\\real-estate-agent\\docs\\arch\\real-estate-agent.case.json",
    "nodeId": "row-20",
    "pageId": "page-1",
    "direction": "both",
    "maxDepth": 0
  }
  ```
* **GUI:** wzrokowe prześledzenie połączeń na `P1` i `P2` + karty `note-guide-p1`/`p2`.
* **Prompt:** *„Uruchom `analyze_blast_radius` (`direction="both"`, `maxDepth=0`) dla wszystkich węzłów dotykanych przez `SL-0X` na `P1` i `P2` i wypisz tabelę `direct`/`indirect` z wnioskiem o ryzyku.”*
* **Weryfikacja (`PASS`):** wszystkie dotykane moduły i kontenery (w tym `c4-hatchet` i `c4-worker` przy zmianach workflowów lub bramy LLM) mają policzony wpływ wpisany do dokumentu Bramki H1.

##### 3.1.3 Krok 3 (F1.2) — Projektowanie przyrostu HLD (`apply_patch` + `apply_auto_layout`)
* **Cel (4 zmiany w F1):** (1) tagi `slice_id` + `implementation_status="in_progress"` na `P1`/`P2`, (2) szkic encji `uml_class`, atrybutów i relacji na `P3`, (3) nowa strona przepływu `P<N>: flow-<slice>` (`activity` lub `state`, czysty DAG), (4) standard `A + B` (`pages[].description` + karta `note-guide-p<n>`).
* **Tryb:** **wyłącznie modelem przez MCP `apply_patch` z `expectedRevision`** (nigdy ręcznie w JSON). **Pułapka techniczna:** opisy węzłów zapisuj w `update_node` wyłącznie przez `attributesPatch: { "description": "..." }` (nie top-level `description`).
* **Wzorzec wywołania MCP:**
  ```json
  {
    "filePath": "c:\\GitHub\\_space_Antigravity\\real-estate-agent\\docs\\arch\\real-estate-agent.case.json",
    "expectedRevision": "<SHA-256 z get_context>",
    "autoLayout": false,
    "operations": [
      { "op": "update_node", "pageId": "page-1", "nodeId": "row-20", "attributesPatch": { "slice_id": "SL-02", "implementation_status": "in_progress" } },
      { "op": "create_page", "id": "page-7", "name": "P7: flow-sl02-searches", "diagramProfile": "activity", "direction": "TD", "description": "Przeplyw SL-02..." },
      { "op": "add_node", "pageId": "page-7", "id": "note-guide-p7", "type": "note", "label": "Przewodnik P7...", "attributes": { "role": "page-guide", "page_code": "P7", "description": "...", "how_to_read": "...", "doc_ref": "docs/delivery_tasks.md" } }
    ]
  }
  ```
  Po dodaniu węzłów przelayoutuj zmienione strony (`switch_page` + `autoLayout: true`), dodaj kartę `p0-card-p<n>` + `add_cross_reference` na `P0` (`page-0`) i na końcu przywróć aktywną stronę otwierającą `page-0` (`P0`).
* **GUI:** po auto-reload SPA na `http://127.0.0.1:4173/` sprawdź czytelność układu ELK na `P3` i `P<N>`, położenie karty `note-guide-p<n>` oraz nową kartę na `P0`.
* **Prompt:** *„Zaprojektuj HLD Fazy 1 dla `SL-0X` przez `apply_patch` (tagi `slice_id`/`slice_progress`/`releases`/`last_change`, `add_cross_reference` z `P1`, encje na `P3`, nowa strona przepływu `P<N>` ze standardem `A + B + C1` + karta na `P0`), przelayoutuj zmienione strony i przywróć aktywną `P0`.”*
* **Weryfikacja (`PASS`):** `ok: true`, nowa rewizja wpisana w Revision Ledger + test read-only kompletności `A + B`:
  ```powershell
  python -c "import json; d=json.load(open('docs/real-estate-agent/arch/real-estate-agent.case.json', encoding='utf-8')); [print(p['id'], p['name'], 'has_desc:', bool(p.get('description')), 'guide_note:', any(n['id'].startswith('note-guide-') for n in p['nodes'])) for p in d['pages']]"
  ```

##### 3.1.4 Krok 4 (F1.3) — Bramka diagnostyczna (`run_diagnostics`)
* **Cel:** deterministyczny audyt grafu na **wszystkich stronach (`page-0`..`page-N`)** — wykrywa cykle Tarjana SCC, brakujące opisy, sieroty, puste grupy i krawędzie bez etykiet.
* **Tryb:** uruchomienie i naprawa wyłącznie przez MCP; człowiek weryfikuje tabelę wyników przed H1.
* **Wywołanie MCP** *(równolegle dla każdej strony `page-0`..`page-N`)*:
  ```json
  { "filePath": "c:\\GitHub\\_space_Antigravity\\real-estate-agent\\docs\\arch\\real-estate-agent.case.json", "pageId": "page-1" }
  ```
* **Weryfikacja (`PASS`):** `dependencyCycles: []`, `emptyGroupCount: 0`, `undescribedNodeCount: 0`, `unlabeledFlowEdgeCount: 0`, `orphanNodeCount: 0` (poza ewentualnym udokumentowanym wyjątkiem startera `ep-2` `GET /health` na `P4`). Wskaźnik `spofNodes` ma charakter informacyjny (nie blokuje H1).

##### 3.1.5 Krok 5 (F1.4) — Przegląd wizualny i Bramka Człowieka H1
* **Cel:** świadomy punkt stopu przed `OpenPencil` (F2) i kodowaniem (F3/F4) — weryfikacja sensu biznesowego na planie.
* **Tryb:** **decyzja w 100% manualna (człowiek)**; agent dokumentuje wynik i realizuje poprawki.
* **GUI / dokument:** otwórz `http://127.0.0.1:4173/`, przejrzyj zmienione strony i karty `note-guide-p*` oraz skonfrontuj z wymaganiami wycinka w [requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md) (§9).
* **Decyzje:** `APPROVE` (wpis do rekordu akceptacji → start F2), `MODIFY` (poprawki w F1 + ponowny `run_diagnostics`), lub `ROLLBACK` (odwrotny `apply_patch` / przywrócenie `.bak`).

##### 3.1.6 Krok 6 (F3.1) — Eksport kontekstu dla kodu i workflowów Hatchet (`export_view`)
* **Cel:** dostarczenie bezgeometrycznego JSON semantycznego (`LlmContextProjection`) jako czystego wejścia dla implementacji Pydantic/FastAPI, modułów `workflows/` + `llm/` (lub raportu `markdown`/`mermaid` do review).
* **Tryb:** modelem przez MCP (`export_view` — operacja **read-only**, nie zmienia pliku).
* **Wywołanie MCP:**
  ```json
  { "filePath": "c:\\GitHub\\_space_Antigravity\\real-estate-agent\\docs\\arch\\real-estate-agent.case.json", "format": "llm_context" }
  ```
* **Weryfikacja (`PASS`):** `ok: true`, zgodny `revision` z zatwierdzoną Bramką H1, brak pól `position`/`size`.

##### 3.1.7 Krok 7 (F5.6) — Reverse-Sync po implementacji (`import_artifact` + `apply_patch`)
* **Cel:** odświeżenie stron `P3` (z `apps/api/src/real_estate_agent/schemas/*.py`) i `P4` (z wyeksportowanego `openapi.json`) na podstawie **żywego, przetestowanego kodu**, aby model `CASE-LLM` pokrywał się z działającym systemem.
* **Tryb:** wyłącznie modelem przez skrypty `Taskfile` + MCP `case-llm`; człowiek weryfikuje efekt przed Bramką H3.
* **Kolejność obowiązkowa:**
  1. Potwierdź zielone bramki CI: `npm run export:api`, `npm run sync:api`, `task ci`.
  2. Pobierz `revision` (`get_context`) i wywołaj `import_artifact` dla `format="pydantic"` oraz `format="openapi"` **zawsze z `"mode": "merge_page"`** — **NIGDY `"mode": "replace"`** (skasowałoby pozostałe strony!).
  3. Zastąp stare strony `P3`/`P4` (`delete_page` + `rename_page`), uzupełnij ewentualne brakujące opisy węzłów (`attributesPatch: { "description": "..." }`), odtwórz standard **`A + B + C1`** (`pages[].description`, `note-guide-p3`/`p4`, `crossReferences` z `P0` oraz `releases`/`last_change`) i ustaw `implementation_status` na `"dev_ready"` (po F5) oraz `"done"` (po F6 na DEV).
  4. Przywróć aktywną stronę otwierającą `page-0` (`P0`) i potwierdź `0` błędów w `run_diagnostics` na wszystkich stronach.
* **GUI:** porównaj odświeżone `P3`/`P4` w `http://127.0.0.1:4173/` z działającym Swagger UI `http://127.0.0.1:8000/docs`.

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

### 3.5 `hatchet-bundle` (`Hatchet Engine`), `Python Worker Pool` i `LiteLLM + Instructor`

**Katalog wspólnej platformy:** `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle`.
**Kod workflowów i bramy LLM (SSoT):** `apps/api/src/real_estate_agent/workflows/` oraz `apps/api/src/real_estate_agent/llm/`.

**Uruchomienie lokalnej platformy Hatchet (tworzy zewnętrzną sieć `hatchet-net`):**
```powershell
cd C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle
podman machine start
.\scripts\start-hatchet.ps1
podman ps
curl.exe -s -o NUL -w "%{http_code}`n" http://127.0.0.1:8888/
```
* Dashboard lokalny: `http://127.0.0.1:8888/` (w prywatnym Tailnecie: `https://hatchet.<tailnet>.ts.net/` przez sidecar `hatchet-tailscale`).
* Silnik korzysta z odseparowanej instancji `hatchet-postgres` (tabele kolejkowe `SKIP LOCKED` izolowane od bazy domenowej `real_estate_agent`).
* Po pierwszym starcie wygeneruj token klienta `HATCHET_CLIENT_TOKEN` w Dashboardzie (`Settings → API Tokens`) i wpisz go w lokalnym pliku `.env` (nigdy nie commituj `.env`).

**Lokalne uruchomienie i weryfikacja `Python Worker Pool` (`re-python-pool`):**
```powershell
# Uruchomienie workera z rejestracją limitu portal-global-rpm (15/min) i workflowów
task worker:dev
# lub bez task:
uv run --directory apps/api python -m real_estate_agent.workflows.worker_main

# Testy kontraktowe Pydantic StrictModel, workflowów i mocków LiteLLM failover (MOD-01 -> MOD-02)
cd apps/api
.\.venv\Scripts\pytest.exe -v
```

**Backup bazy `hatchet-postgres` (przed aktualizacją lub migracją na OCI):**
```powershell
cd C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle
.\scripts\backup-hatchet.ps1          # online (pg_dump + .sha256)
.\scripts\backup-hatchet.ps1 -Final   # offline (zatrzymuje kontenery, pełny eksport)
```

---

### 3.6 `Taskfile.yml` i GitHub Actions — Automatyzacja Bramek CI

Wszystkie lokalne bramki zdefiniowano w [Taskfile.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/Taskfile.yml) i zsynchronizowano z [.github/workflows/ci.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.github/workflows/ci.yml):

| Cel | Z `task` | Bez `task` (PowerShell) |
|---|---|---|
| Eksport `openapi.json` | `task contract:export` | `npm run export:api` |
| Regeneracja SDK TS | `task contract:sync` | `npm run sync:api` |
| Bramka braku dryftu kontraktu | `task contract:check` | `npm run export:api; npm run sync:api; git diff --exit-code openapi.json apps/web/src/client` |
| Lint + testy API/workflowów + Schemathesis | `task test:api` | `cd apps/api; .\.venv\Scripts\ruff.exe check .; .\.venv\Scripts\pytest.exe -v` |
| Type-check + build PWA | `task test:web` | `cd apps/web; npm run check; npm run build` |
| Lokalny worker Hatchet (DEV) | `task worker:dev` | `uv run --directory apps/api python -m real_estate_agent.workflows.worker_main` |
| Pełne bramki CI | `task ci` | Kolejno: `contract:check` → `test:api` → `test:web` |
| Start / Stop lokalnego DEV | `task dev:up` / `task dev:down` | `podman compose -f infra/compose.dev.yml up -d --build` |

---

### 3.7 `Podman Compose` (DEV lokalny) i `OCI ARM64` (Quadlet + `pyinfra`)

#### Lokalny stos DEV (Windows 11 + Podman Machine WSL2)
Pliki: [infra/compose.dev.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/compose.dev.yml), [infra/Containerfile.api](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/Containerfile.api) *(wspólny obraz dla `api` i `worker`)*, [infra/Containerfile.web](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/Containerfile.web), [infra/Caddyfile](file:///c:/GitHub/_space_Antigravity/real-estate-agent/infra/Caddyfile).

1. **Upewnij się, że sieć `hatchet-net` istnieje** (uruchom `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle\compose.yaml` albo utwórz sieć raz: `podman network create hatchet-net`).
2. **Zbuduj obrazy OCI i uruchom stos DEV:**
   ```powershell
   podman compose -f infra/compose.dev.yml up -d --build
   podman ps
   ```
3. **Szybkie smoke-testy po starcie:**
   ```powershell
   # Publiczne proxy Caddy (:8080) -> API /health (200)
   curl.exe -s http://127.0.0.1:8080/api/health

   # Strumień SSE bez buforowania przez Caddy (1 zdarzenie heartbeat)
   curl.exe -N "http://127.0.0.1:8080/api/items/events?_max_events=1"

   # Weryfikacja Dashboardu Hatchet (tylko loopback/Tailscale, nigdy przez Caddy)
   curl.exe -s -o NUL -w "%{http_code}`n" http://127.0.0.1:8888/
   ```

#### Wdrożenie na zdalny DEV / Staging (OCI VPS ARM64)
Zgodnie z [requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md) (§3 i §6):
1. **Pre-deploy backup:** kopia obu instancji PostgreSQL (`rea-postgres` i `hatchet-postgres`: `pg_dump | zstd + age`).
2. **Obrazy `linux/arm64`:** lokalny Windows Podman buduje domyślnie `linux/amd64`; pod OCI Ampere A1 buduj z `--platform linux/arm64` (lub w CI ARM64) i taguj `vX.Y.Z-<gitsha>`.
3. **Warstwa platformowa (`hatchet-bundle`):** wdrożenie Rootless Podman Quadlet (`hatchet-postgres`, `hatchet`, `hatchet-tailscale` wystawiający `:8888` wyłącznie przez Tailscale Serve, sieć `hatchet-net.network`).
4. **Warstwa aplikacyjna (`real-estate-agent`):** wdrożenie Rootless Podman Quadlet (`caddy`, `web`, `api`, `worker` `1..N`, `postgres`, `redis` podpiętych do `hatchet-net.network`) przez `pyinfra` + migracja `alembic upgrade head`.
5. **Weryfikacja post-deploy:** sprawdzenie rejestracji puli `re-python-pool`, limitu `portal-global-rpm = 15/min` w Hatchet UI oraz smoke-test HTTPS/SSE przez Caddy → po `PASS` zaktualizuj `implementation_status="done"` w `CASE-LLM`.

---

## 4. Checklista jednej iteracji (Vertical Slice)

* [ ] **F1 (`CASE-LLM`):** `get_context` → `analyze_blast_radius` → `apply_patch` (`slice_id`, encje, przepływ `activity`) → `run_diagnostics` (`0` cykli/sierot) → **Bramka H1**.
* [ ] **F2 (`OpenPencil`):** tylko ekrany slice'a → 5 stanów UX + cele `>=48×48 pt` → `lint_document` (`0` błędów) + `get_screenshot` → **Bramka H2**.
* [ ] **F3 (Kontrakt):** Pydantic v2 (`StrictModel`) + `CRUDRouter` + modele wejść/wyjść workflowów Hatchet → `npm run export:api` → `npm run sync:api`.
* [ ] **F4 (Kod):** migracja Alembic + PostgreSQL 16 (RLS/`pg_trgm`) + widoki Svelte 5 / Tabler (`src/client/`) + workflowy `workflows/` i brama `llm/` (`Instructor + LiteLLM Router`).
* [ ] **F5 (Bramki + Reverse-Sync):** `task ci` (`contract:check`, `ruff`, `pytest` API + workflowy + `Schemathesis`, `svelte-check`, `vite build`) + `import_artifact(pydantic + openapi)` do `CASE-LLM` + `run_diagnostics`.
* [ ] **F6 (DEV / OCI):** **Bramka H3** (diff Alembic + backupy PG) → `hatchet-bundle` + `podman compose -f infra/compose.dev.yml up -d --build` / OCI Quadlet → status `done` w `CASE-LLM`.

---

## 5. Rozwiązywanie typowych problemów (Troubleshooting)

| Objaw | Przyczyna | Rozwiązanie |
|---|---|---|
| `network hatchet-net not found` przy `compose.dev.yml` | Sieć zewnętrzna `hatchet-net` nie została jeszcze utworzona przez `hatchet-bundle`. | Uruchom `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle\compose.yaml` albo wykonaj `podman network create hatchet-net`. |
| Worker nie łączy się z `Hatchet Engine` (`UNAUTHENTICATED` / TLS) | Brak lub błędny `HATCHET_CLIENT_TOKEN` albo brak `HATCHET_CLIENT_TLS_STRATEGY=none` w lokalnym DEV. | Wygeneruj token w Hatchet UI (`:8888 → Settings → API Tokens`), wpisz do `.env` i sprawdź `HATCHET_CLIENT_HOST_PORT=hatchet:7077`. |
| Konflikt `expectedRevision` w `CASE-LLM` | Plik `.case.json` zmienił się od ostatniego odczytu. | Wywołaj ponownie `get_context`, pobierz nowy `revision` i ponów `apply_patch`. |
| `update_node` nie zapisało opisu (`undescribedNodeCount` bez zmian) | Przekazano top-level `description` zamiast w `attributesPatch`. | Użyj `attributesPatch: { "description": "..." }` i powtórz `run_diagnostics`. |
| Po `import_artifact` wzrosło `undescribedNodeCount` lub zniknęły karty `note-guide-*` | Kodeki OpenAPI/Pydantic generują surową stronę bez opisów tagów/przewodników. | Używaj wyłącznie `mode="merge_page"` (nigdy `replace`), uzupełnij opisy przez `attributesPatch` i odtwórz standard `A + B`. |
| `orphanNodeCount: 1` na `P4` (`ep-2` `GET /health`) | Starter `/health` zwraca inline dict bez nazwanego modelu Pydantic. | Zdefiniuj `HealthResponse(StrictModel)` w F3, wyeksportuj `openapi.json` i zrób Reverse-Sync `P4`. |
| `podman cp` zwraca błąd `container "C" does not exist` | Klient Podman na Windows odrzuca ścieżki `C:\...`. | Przesyłaj pliki przez strumień stdin/tar (`Get-Content -Raw plik \| podman exec -i kontener sh -c "cat > /tmp/plik"`). |
| `git diff` wykrywa zmiany w `openapi.json` lub `src/client/` w CI | Zaktualizowano schemat Pydantic bez uruchomienia eksportu/synchronizacji. | Uruchom `npm run export:api` i `npm run sync:api`, a następnie zacommituj wygenerowane pliki. |
| `EPERM: operation not permitted, mkdir` w `vite build` na Windows | Przejściowa blokada systemu plików podczas zapisu `.svelte-kit/output`. | Ponów `npm run build` (lub usuń `.svelte-kit/output` przed buildem). |
| Błąd `429` lub timeout od głównego dostawcy LLM | Przeciążenie `provider:main` (`MOD-01`). | Zweryfikuj konfigurację `LiteLLM Router` (`fallbacks` do `provider:fb1` `MOD-02`) oraz klucze `LLM_MAIN_API_KEY` / `LLM_FB1_API_KEY` w `.env`. |

---

## Źródła

* [docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md) — skonsolidowana specyfikacja wymagań MVP, architektury v2, `Hatchet`, `real-estate-ui` i planu wycinków `SL-01..SL-07`.
* [AGENTS.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/AGENTS.md) — zasady SSoT i szybka referencja komend.
* [Taskfile.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/Taskfile.yml) i [.github/workflows/ci.yml](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.github/workflows/ci.yml) — definicje bramek automatyzacji.
* [.agents/skills/mdae-vertical-slice-devops/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/mdae-vertical-slice-devops/SKILL.md), [.agents/skills/case-llm-mdae-sync/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/case-llm-mdae-sync/SKILL.md) i [.agents/skills/myframework-hatchet-bridge/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/myframework-hatchet-bridge/SKILL.md) — skille operacyjne pętli F1–F6, `CASE-LLM` i mostka Hatchet.
* [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json) — wielostronicowy model `CASE-LLM` (`P0–P6`).
* [docs/unity/case_llm_devops_v02.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/case_llm_devops_v02.md) — aktualny standard procesu DevOps / MDAE (`v0.2`) dla ekosystemu Unity.
* Platforma `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` (`compose.yaml`, `tailscale/serve.json`, `scripts/start-hatchet.ps1`, `scripts/backup-hatchet.ps1`) — operacje silnika Hatchet i sieci `hatchet-net`.
