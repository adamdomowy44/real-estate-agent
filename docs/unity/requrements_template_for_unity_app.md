# Szablon Dokumentu Wejściowego Wymagań dla Aplikacji Unity (`requrements_template_for_unity_app.md`)

> **Wersja szablonu:** `v1.0` (`Unity Blueprint v4` · `CASE-LLM v0.2.0` · `MyFramework` · `hatchet-bundle` · `OpenPencil`)  
> **Cel dokumentu:** Jeden, kompletny, ustrukturyzowany dokument wejściowy (*Single Requirements Intake*), na podstawie którego agent lub architekt może deterministycznie wygenerować:
> 1. pełny **7-stronicowy model inicjalny `docs/arch/<project_slug>.case.json` (`P0–P6`)** zgodny ze standardem `A + B + C1`, opisami **`Dlaczego / Co`** i bramką `task docs:check` (`0` cykli SCC, `0` nieopisanych węzłów, `0` brakujących `doc_ref`),
> 2. odpowiedzi generatora **`MyFramework` (`copier.yml` v4)** oraz konfigurację Multi-App w **`hatchet-bundle`** (`register-app-tenant.ps1`),
> 3. wstępny zakres ekranów **`OpenPencil`** (`OpenPencil/exports/<project_slug>.op`, 5 stanów UX, `brokenNav: 0`),
> 4. backlog pionowych wycinków **`SL-01..SL-NN`** wraz z macierzą testów bezpieczeństwa (`N5–N9`) i kryteriami Bramki H1.

---

### 🧭 Mapa przełożenia sekcji dokumentu na strony `CASE-LLM` i artefakty Unity

```mermaid
flowchart LR
    S0["Sekcja 0: Metadane Unity i Copier"] --> Copier["MyFramework copier copy + hatchet-bundle Tenant"]
    S1["Sekcja 1: Wizja MVP vs F2 i Spis Stron"] --> P0["P0: Przewodnik po modelu page-0"]
    S2["Sekcja 2: Aktorzy UC Moduly RBAC BR"] --> P1["P1: Use Cases and Modules page-1"]
    S3["Sekcja 3: Kontenery C4 Sieci i Integracje"] --> P2["P2: Scope and Runtime C4 page-2"]
    S4["Sekcja 4: Encje DB DTO Enumy i Relacje"] --> P3["P3: Domain Pydantic page-4"]
    S5["Sekcja 5: Kontrakt OpenAPI v2 i SSE"] --> P4["P4: API OpenAPI page-5"]
    S6["Sekcja 6: Hatchet Workflowy LLM i Sekrety"] --> P5["P5: Hatchet Orchestration Topology page-3"]
    S7["Sekcja 7: Przeplyw Aktywnosci SL-01 i P7+"] --> P6["P6: flow-sl01-auth page-6"]
    S8["Sekcja 8: Ekrany i 5 Stanow UX"] --> Op["OpenPencil .op + apps/web"]
    S9["Sekcja 9: Wycinki SL-01..NN Testy N5-N9 OCI"] --> Ops["delivery_tasks.md + task ci + Quadlet"]
```

### 📌 Zasady wypełniania szablonu (Reguły jakości wejścia)

1. **Obowiązek `Dlaczego` + `Co` dla każdego elementu:** każdy wiersz tabeli (rola, system, UC, moduł, kontener, encja, DTO, endpoint, workflow, krok przepływu) musi jawnie określać **Dlaczego istnieje** (jaki problem, ryzyko lub niezmiennik rozwiązuje) oraz **Co robi / przechowuje**. Agent użyje tych kolumn bezpośrednio do budowy opisów `Dlaczego: ... Co: ...` w `attributes.description` oraz tabel `### Po co jest każdy element (Dlaczego / Co)` w `pages[].description`.
2. **Brak cichych założeń (`[NO DATA]`):** jeśli jakaś decyzja nie jest jeszcze podjęta (np. dostawca SMTP, dokładne limity planu, model LLM `MOD-01`/`MOD-02`), wpisz jawnie `[NO DATA]` i dodaj pozycję do Sekcji 9.4 — nie wymyślaj wartości.
3. **Zero sekretów w dokumencie:** w Sekcji 6.5 podawaj **wyłącznie nazwy zmiennych środowiskowych** (np. `HATCHET_CLIENT_TOKEN`, `LLM_MAIN_API_KEY`), nigdy rzeczywistych kluczy ani haseł.
4. **Spójność identyfikatorów:** używaj deterministycznych kodów (`ROL-01`, `SYS-01`, `UC-01`, `FN-01`, `BR-01`, `SCR-01`, `SL-01`, `N5`), które łączą tabele między sekcjami i trafiają jako atrybuty do `FilterPanel` w `CASE-LLM`.
5. **Zakaz potrójnych backticków w polach opisu stron:** treści przenoszone do `pages[].description` w `CASE-LLM` muszą używać wyłącznie nagłówków, tabel, list i pojedynczych backticków (gwarancja nienaruszonego bloku `## Diagram (Mermaid)`).

---

## 0. Metadane Projektu, Parametry `MyFramework` (`copier.yml`) i Konfiguracja `hatchet-bundle`

> **Zasila:** `copier copy MyFramework <project_slug>`, `hatchet-bundle/scripts/register-app-tenant.ps1`, metadane projektu w `CASE-LLM` (`projectName`, `schemaVersion: "1.0"`).

```yaml
unity_app:
  # --- Tożsamość aplikacji (MyFramework copier.yml) ---
  project_name: "<Nazwa czytelna, np. FleetPulse>"
  project_slug: "<kebab-case, np. fleet-pulse>"
  python_package: "<snake_case, np. fleet_pulse>"
  app_prefix: "<2-8 znaków alfanumerycznych dla Multi-App Hatchet, np. flp>"
  project_description: "<1-2 zdania opisu aplikacji dla OpenAPI, README i PWA>"
  version_baseline: "0.1.0"
  default_locale: "pl" # pl | en

  # --- Porty lokalne DEV i narzędzia ---
  api_port: 8000
  web_port: 5173
  caddy_dev_port: 8080
  node_package_manager: "npm" # npm | pnpm

  # --- Motyw Tabler 1.7.5 ---
  tabler_theme_primary: "blue" # blue | azure | indigo | purple | green | teal | orange
  tabler_theme_base: "slate"   # slate | gray | zinc | neutral | stone

  # --- Moduły Unity Blueprint v4 ---
  include_docker: true
  include_github_ci: true
  include_agent_skills: true
  include_taskfile: true
  include_case_llm_mdae: true
  include_hatchet_orchestration: true
  include_openpencil_ux: true
  include_oci_quadlet: true

  # --- Izolacja Multi-App w hatchet-bundle ---
  hatchet:
    tenant_dev: "<project_slug>-dev"
    tenant_prod: "<project_slug>-prod"
    worker_pool_name: "<app_prefix>-python-pool"
    global_rate_limit_key: "<app_prefix>:external-global-rpm"
    global_rpm_limit: 15
    event_namespace_prefix: "<app_prefix>:"

  # --- Model wielodostępności i dostępu ---
  tenancy_model: "multi-tenant-rls" # single-tenant | multi-tenant-rls
  onboarding_mode: "invite-only"    # invite-only | self-signup | sso
  primary_client_form: "mobile-pwa" # mobile-pwa | desktop-web | hybrid-pwa
```

---

## 1. Kontekst Biznesowy, Granice MVP vs Faza 2 i Spis Stron (`→ P0: Przewodnik po modelu`)

> **Zasila:** `page-0` (`P0: Przewodnik po modelu`, `activePageId: "page-0"`, `note-guide-p0`, karty `p0-card-p1..p6` + `crossReferences`, `pages[0].description`).

### 1.1 Wizja, problem biznesowy i metryki sukcesu (KPI)

* **Problem do rozwiązania (`Dlaczego` aplikacja powstaje):** `<Opisz konkretny ból użytkownika/organizacji, który dziś wymaga ręcznej pracy lub rozproszonych narzędzi.>`
* **Rozwiązanie (`Co` aplikacja dostarcza):** `<Opisz zwięźle wartość końcową dostarczaną w MVP.>`
* **Kryteria sukcesu MVP (mierzalne KPI):**
  * `KPI-01`: `<np. Czas od publikacji zdarzenia zewnętrznego do alertu Push < 5 min przy limicie <=15 RPM>`
  * `KPI-02`: `<np. 0 wycieków między przestrzeniami roboczymi w testach N5/N6>`
  * `KPI-03`: `<np. 100% ekranów MVP przechodzi lint_document (brokenNav=0) i obsługuje 5 stanów UX>`

### 1.2 Granice zakresu: MVP (Faza 1) vs Faza 2 (API-Ready) vs Poza Zakresem

| Obszar | MVP — Faza 1 (wdrażane teraz) | Faza 2 — API-Ready (uwzględnione w modelu/RLS, bez UI w MVP) | Jawnie poza zakresem (Non-Goals) |
|---|---|---|---|
| **Role i dostęp** | `<np. ROL-01 PlatformAdmin (/admin), ROL-02 Owner (Personal Workspace), invite-only>` | `<np. ROL-03 Member, ROL-04 Multi-Workspace, ROL-05 Viewer>` | `<np. Publiczna samorejestracja /register, OAuth social login>` |
| **Główne funkcje** | `<np. Moduły FN-01..FN-09>` | `<np. Współpraca zespołowa, mapa, rozszerzenia FN-10..FN-12>` | `<np. Natywna aplikacja Swift/Kotlin (zamiast PWA)>` |
| **Kanały dostawy** | `<np. Web Push VAPID + SMTP HTML + Live SSE>` | `<np. Opcjonalny Telegram / Webhooki>` | `<np. SMS>` |

### 1.3 Mapa dokumentów SSoT (`doc_ref` weryfikowane przez `task docs:check`)

| Ścieżka pliku w repozytorium | Rola w hierarchii SSoT | Strony `CASE-LLM` linkujące ten plik |
|---|---|---|
| `AGENTS.md` | Reguły współpracy agenta i hierarchia SSoT | `P0` |
| `openapi.json` | Wykonywalny kontrakt wdrożonych endpointów (generowany) | `P0`, `P4` |
| `docs/arch/architektura_<project_slug>.md` | Wiążąca architektura docelowa v2, C4, RLS, ścieżki API | `P0`, `P2`, `P4`, `P5` |
| `docs/frd_<project_slug>.md` | Wymagania funkcjonalne (FRD), persony, reguły `BR-*` | `P0`, `P1`, `P6` |
| `docs/delivery_tasks.md` | Backlog wycinków `SL-01..SL-NN` i bramek `H1–H3` | `P0`, `P1`, `P3`, `P6` |
| `docs/arch/<project_slug>.case.json` | Model grafowy HLD / RTM / przepływów (`CASE-LLM`) | Wszystkie (`P0–P6`) |
| `OpenPencil/exports/<project_slug>.op` | Kanoniczna makieta UX (`OpenPencil`) | `P1` (`ui-phase-0`) |

### 1.4 Docelowy spis stron inicjalnego modelu `CASE-LLM` (`P0–P6` + planowane `P7+`)

| Kod | ID strony | Nazwa strony | Profil `CASE-LLM` | Kierunek | Dlaczego istnieje (na kartę `p0-card-p<n>`) | Co zawiera (na kartę `p0-card-p<n>`) | Kluczowa dla Bramki H1 `SL-01`? |
|---|---|---|---|---|---|---|---|
| **`P0`** | `page-0` | `P0: Przewodnik po modelu` | `component` | `LR` | Samodzielny punkt wejścia i spis treści dla recenzentów | `note-guide-p0` + karty TOC `p0-card-p1..p6` z `crossReferences` | Tak (nawigacja) |
| **`P1`** | `page-1` | `P1: Use Cases & Modules (FRD)` | `component` | `LR` | Rozliczalność wymagań (RTM) i audyt uprawnień RBAC/ABAC | `ROL-*`, `SYS-*`, `UC-*`, `FN-*`, krawędzie RBAC, podział MVP/F2 | **Tak (KLUCZOWE H1)** |
| **`P2`** | `page-2` | `P2: Scope & Runtime C4` | `c4` | `LR` | Granice kontenerów, izolacja sieci `hatchet-net` i baz PG | Kontenery aplikacji, `hatchet-bundle` i usługi zewnętrzne | Informacyjnie |
| **`P3`** | `page-4` | `P3: Domain Pydantic` | `class_diagram` | `TD` | Spójność schematu DB i ochrona przed wyciekiem pól wrażliwych | Encje `<<entity>>`, bezpieczne DTO `<<dto>>`, enumeracje, relacje | **Tak (KLUCZOWE H1)** |
| **`P4`** | `page-5` | `P4: API OpenAPI` | `openapi` | `LR` | Deterministyczna projekcja faktycznie wdrożonego `openapi.json` | Tagi, endpointy, schematy i kody błędów (Reverse-Sync F5) | Nie (auto F5) |
| **`P5`** | `page-3` | `P5: Hatchet Orchestration Topology` | `component` | `LR` | Bezpieczne skalowanie w tle, limity RPM i failover LLM `MOD-01->02` | `Hatchet Engine`, worker pool, workflowy, brama LLM, sekrety `.env` | Informacyjnie |
| **`P6`** | `page-6` | `P6: flow-sl01-<nazwa>` | `activity` | `TD` | Weryfikacja ścieżek bezpieczeństwa, transakcji i błędów `SL-01` | 4 pasy UML 2.5 Activity, blokady `FOR UPDATE`, błędy `401/403/410/422` | **Tak (KLUCZOWE H1)** |
| *`P7+`* | *(plan)* | *`P7: flow-sl03-...`*, *`P8: flow-sl05-...`* | `activity` / `state` | `TD` | Szczegółowe DAG dla kolejnych wycinków orkiestracyjnych | Dodawane przyrostowo w F1 kolejnych wycinków | — |

---

## 2. Aktorzy, Przypadki Użycia, Moduły, RBAC/ABAC i Reguły Biznesowe (`→ P1: Use Cases & Modules`)

> **Zasila:** `page-1` (`group-31` Aktorzy, `group-32` Przypadki Użycia, `group-33` Moduły, `ui-phase-0`, `note-guide-p1`, krawędzie `association` z RBAC i `realization`).

### 2.1 Aktorzy ludzcy (`group-31`, `type: "actor"`, `actor_type: "human"`)

| ID / Kod | Etykieta | Faza | `workspace_scope` | Zakazy / bariery prywatności | `Dlaczego` (po co istnieje rola) | `Co` (zakres działań i uprawnień) | `releases` |
|---|---|---|---|---|---|---|---|
| `ROL-01` | `Operator PlatformAdmin` | `MVP` | `platform` | Zakaz wglądu w prywatne notatki użytkowników (`BR-11`) | Zapewnia nadzór nad `invite-only`, budżetem RPM, kondycją integracji i RODO bez naruszania prywatności | Zarządza `/admin`: zaproszenia Ownerów, limity, zdrowie źródeł, backupy ZIP, log audytu | `day-0, SL-01` |
| `ROL-02` | `Użytkownik Owner Personal` | `MVP` | `personal` | Brak dostępu do `/admin` (`403_ADMIN_ONLY`) | Główny odbiorca wartości MVP w izolowanej przestrzeni roboczej | Obsługuje 4-zakładkowe PWA: konfiguracja, przegląd `0 RPM`, akcje, raporty, Push/SMTP, reset | `day-0, SL-01` |
| `ROL-03` | `<Rola Fazy 2, np. Member Shared>` | `Phase 2` | `shared` | Brak edycji ustawień/limitów Workspace | Przygotowuje model RBAC Fazy 2 na pracę zespołową bez ryzyka naruszenia budżetu Ownera | Przegląd `0 RPM`, głosowanie, komentarze `@mention`, własne powiadomienia Push | `day-0` |

### 2.2 Aktorzy systemowi (`group-31`, `type: "actor"`, `actor_type: "system"`)

| ID / Kod | Etykieta | Warstwa właścicielska | `Dlaczego` (po co istnieje podsystem) | `Co` (co wykonuje automatycznie) | `releases` |
|---|---|---|---|---|---|
| `SYS-01` | `Hatchet Worker Pool (<app_prefix>-python-pool)` | `hatchet-bundle` + `apps/api/workflows` | Odciąża proces HTTP, pilnuje globalnego limitu `<=15 RPM` i scala duplikaty żądań wielu tenantów | Wykonuje workflowy cron/event, pobiera źródła, normalizuje dane, uruchamia LLM `1x/rekord`, zapisuje PG i publikuje Redis SSE | `day-0, SL-03` |
| `SYS-02` | `Serwer Powiadomień Web Push VAPID / SMTP` | `apps/api` + kanały zewnętrzne | Dostarcza alerty i wiadomości bezpieczeństwa (zaproszenia, reset hasła) poza otwartą kartą przeglądarki | Wysyła Web Push (APNs/FCM, cisza nocna, `410 Gone -> revoked_at`) oraz e-maile HTML/transakcyjne przez SMTP | `day-0, SL-01` |
| `SYS-03` | `Asystent Read-Only (Instructor + LiteLLM)` | `apps/api/llm` | Pozwala budować złożone filtry językiem naturalnym w `0 RPM` bez ryzyka mutacji stanu | Zamienia zapytanie tekstowe lub Prompt Chip w zwalidowany `StrictModel` filtrów i liczy dopasowania w PostgreSQL | `day-0, SL-06` |
| `SYS-04` | `<Opcjonalny słownik / usługa domenowa, np. Słownik Geo/TERYT>` | `apps/api` + `PostgreSQL pg_trgm` | Ujednolica słowniki i pilnuje limitów aktywnych encji w planie | Udostępnia indeks prefiksowy `GET /geo/suggest` i waliduje limity planu | `day-0, SL-02` |

### 2.3 Przypadki użycia (`group-32`, `type: "ellipse"`)

| Kod | Etykieta | Faza | `slice_id` | `functions` | `business_rules` | `endpoints` (kanoniczne v2) | `test_ids` | `nfr_flags` | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|---|---|
| `UC-01` | `Aktywacja konta, sesja i Web Push` | `MVP` | `SL-01, SL-05` | `F-01..F-03` | `BR-01, BR-02, BR-09, BR-11` | `/auth/invite/{token}; /auth/accept-invite; /auth/login; /auth/logout; /auth/me; /auth/password-reset/request; /auth/password-reset/confirm; /push/subscriptions; /push/preferences` | `N5, N7, N9` | `auth_invite_only, pii_gdpr` | Zabezpiecza wejście bez publicznej rejestracji, chroni sesję i łączy konto z chronionym odbiorcą e-mail | Onboarding `72h`, cookie `HttpOnly PyJWT` (`token_version`), 2-etapowy reset `30m`, rozdział `/admin` vs PWA, VAPID Soft-Prompt |
| `UC-02` | `<Główna konfiguracja domenowa>` | `MVP` | `SL-02` | `F-04..F-06` | `BR-03, BR-04` | `/workspaces/{wsId}/...` | `N5, N8` | `rls_isolation, zero_rpm_preview` | `<Po co użytkownik konfiguruje ten zasób przed zużyciem zasobów zewnętrznych>` | `<Kreator, walidacja, podgląd 0 RPM, harmonogram, soft-delete>` |
| `UC-03` | `<Przetwarzanie tła / Skan + SSE>` | `MVP` | `SL-03, SL-05` | `F-08..F-09` | `BR-06, BR-07` | `/workspaces/{wsId}/.../refresh; /workspaces/{wsId}/events` | `N8` | `rpm_15_cap, sse_live` | `<Świadomy koszt operacji zewnętrznych i podgląd postępu na żywo>` | `<Modal kosztu, coalescing CANCEL_NEWEST, Live SSE Stepper, Push>` |
| `UC-08` | `Administracja platformy /admin` | `MVP` | `SL-07` | `F-21..F-22` | `BR-11` | `/admin/invitations; /admin/health; /admin/rpm-budget; /admin/quotas; /admin/audit` | `N5, N7` | `admin_only, audit_append_only` | Centralny nadzór operacyjny przy ochronie prywatności użytkowników | Zaproszenia Ownerów, limity, zdrowie źródeł, backup/restore ZIP, append-only audit |

### 2.4 Moduły funkcjonalne (`group-33`, `type: "rectangle"`) i mapowanie `UC → FN` (`realization`)

| Kod | Etykieta | Priorytet MoSCoW | Faza | `rpm` | `slice_id` | Realizowane `UC-*` | `endpoints` (kanoniczne v2) | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|---|
| `FN-01` | `IAM & PWA` | `Must` | `MVP` | `0 RPM` | `SL-01, SL-05` | `UC-01` | `/auth/*; /push/*` | Izoluje całą logikę tożsamości, revokacji i kanału Push w jednym module bezpieczeństwa | Onboarding `invite-only`, `PyJWT` (`token_version`), guard `/admin 403`, reset hasła, PWA, VAPID |
| `FN-02` | `<Moduł konfiguracji>` | `Must` | `MVP` | `0 RPM` | `SL-02` | `UC-02` | `/workspaces/{wsId}/...` | `<Po co istnieje moduł>` | `<Zakres modułu>` |
| `FN-03` | `<Moduł orkiestracji (<=15 RPM)>` | `Must` | `MVP` | `<=15 RPM` | `SL-03, SL-05` | `UC-03` | `/workspaces/{wsId}/.../refresh; /workspaces/{wsId}/events` | Oddziela kosztowne wywołania zewnętrzne od operacji `0 RPM` | Uruchamianie zadań Hatchet, Live SSE Stepper, zwrot żetonów przy awarii |
| `FN-09` | `Administracja /admin` | `Must` | `MVP` | `0 RPM` | `SL-07` | `UC-08` | `/admin/*` | Koncentruje funkcje operatorskie za twardą barierą `403_ADMIN_ONLY` | Zaproszenia, limity, monitoring, diagnostyka, backup/restore, audit log |

### 2.5 Macierz uprawnień RBAC / ABAC (Krawędzie `Actor → UC`, `relationType: "association"`)

> Każda krawędź trafia do `CASE-LLM` z atrybutami `access`, `actor_role`, `abac_guard` umożliwiającymi audyt w `FilterPanel` (`access ~ D`, `abac_guard ~ admin_only`).

| Źródło (`ROL-*` / `SYS-*`) | Cel (`UC-*`) | `access` (`C/R/U/D/E`) | `actor_role` | `abac_guard` | Etykieta krawędzi |
|---|---|---|---|---|---|
| `ROL-01` | `UC-01` | `C/R/U` | `secondary` | `admin_invite_only` | `Tworzy zaproszenia i loguje się do /admin` |
| `ROL-01` | `UC-08` | `C/R/U/D/E` | `primary` | `admin_only, no_private_notes_br11` | `Zarządza /admin` |
| `ROL-02` | `UC-01` | `C/R/U` | `primary` | `invite_token_72h, own_session_only` | `Aktywuje konto i zarządza sesją` |
| `ROL-02` | `UC-02` | `C/R/U/D` | `primary` | `rls_workspace_id, workspace_owner_only` | `Konfiguruje zasoby w swoim Workspace` |
| `SYS-01` | `UC-03` | `E` | `system` | `hatchet_net_token, rpm_15_cap` | `Wykonuje zadania w tle <=15 RPM` |
| `SYS-02` | `UC-01` | `E` | `system` | `vapid_env_600, smtp_tls` | `Dostarcza linki zaproszeń, resetu i Push` |

### 2.6 Katalog Reguł Biznesowych (`BR-*`) i Niezmienników NFR (`SEC-*`, `N5–N9`)

| Kod | Nazwa reguły | Typ | Opis egzekwowania w kodzie (deterministycznie, nie w prozie) | Dotknięte strony `CASE-LLM` |
|---|---|---|---|---|
| `BR-01` | Zamknięty dostęp `invite-only` | Bezpieczeństwo | Brak endpointu `/auth/register`; tokeny zaproszeń wyłącznie jako `SHA-256`, TTL `72h`, `410 Gone` po użyciu/wygaśnięciu (`N7`) | `P1`, `P3`, `P6` |
| `BR-05` | Asystent Read-Only (`0 RPM`) | Koszt / Bezpieczeństwo | Moduł LLM bez narzędzi OS/browser, zero mutacji DB bez 1-tap `Zastosuj`, zero wywołań źródeł zewnętrznych | `P1`, `P5` |
| `BR-06` | Globalny limit RPM + coalescing | Skalowalność | `Hatchet RateLimit` (`<app_prefix>:... <=15/min`) + `ConcurrencyExpression(CANCEL_NEWEST)` (`N8`) | `P1`, `P2`, `P5` |
| `BR-09` | Chroniony pierwszy odbiorca e-mail | Integralność | Tworzony atomowo w `POST /auth/accept-invite` (`is_protected=true`), blokada usunięcia ostatniego odbiorcy | `P1`, `P3`, `P6` |
| `BR-11` | Bariera prywatności operatora | Prywatność / RODO | `ROL-01` ma dostęp wyłącznie do metadanych technicznych i audytu, nigdy do prywatnych notatek/komentarzy | `P1`, `P4` |

---

## 3. Topologia Runtime C4, Sieci i Integracje Zewnętrzne (`→ P2: Scope & Runtime C4`)

> **Zasila:** `page-2` (`diagramProfile: "c4"`, `direction: "LR"`, `note-guide-p2`, węzły `c4-*`, krawędzie `sync_arrow`/`async_arrow`, `crossReferences` z `c4-hatchet` i `c4-worker` do `P5`).

### 3.1 Inwentarz kontenerów i usług zewnętrznych (`c4-*`)

| ID węzła | Etykieta | Pakiet / Warstwa (`layer`) | Technologia (`stack`) | Ekspozycja sieciowa | `slice_id` | `Dlaczego` (po co istnieje) | `Co` (co robi / udostępnia) |
|---|---|---|---|---|---|---|---|
| `c4-caddy` | `Caddy Reverse Proxy` | `app-edge` | Caddy 2 (`Auto-TLS`) | Publiczne `80/443` (DEV `:8080`); **nigdy `:8888`/`:7077`** | `day-0, SL-01` | Zapewnia HTTPS wymagane przez PWA/Web Push, bezbuforowe SSE i odcięcie portów wewnętrznych Hatchet | Terminuje TLS, kieruje ruch do Web/API, `flush_interval -1` dla `^/api/.+/events$` |
| `c4-web` | `MyFramework Web PWA` | `app-frontend` | SvelteKit 2 + Svelte 5 + Tabler 1.7.5 | Tylko sieć `internal` (`:3000`) | `day-0, SL-01` | Dostarcza lekki, instalowalny interfejs mobilny z typowaniem z OpenAPI | Widoki PWA + `/admin`, wygenerowane SDK `@hey-api/openapi-ts`, `ResourceStream` SSE |
| `c4-api` | `MyFramework API (domain_api_facade)` | `app-backend` | FastAPI + Pydantic v2 + `CRUDRouter` | `internal` + `hatchet-net` (`:8000`) | `day-0, SL-01` | Centralizuje autoryzację, RLS i kontrakt OpenAPI, oddzielając szybki HTTP od pracy w tle | `/auth/*`, `WorkspaceGuard`, RLS `workspace_id`, gRPC push do Hatchet, synchroniczny Asystent `0 RPM` |
| `c4-worker` | `Python Worker Pool (<app_prefix>-python-pool)` | `app-worker` | Python 3.12 + `hatchet-sdk` (`Containerfile.api`, `1..N`) | `internal` + `hatchet-net` | `day-0, SL-03` | Odciąża HTTP od długich zadań i pozwala skalować wykonawców poziomo (`1..N`) | Wykonuje workflowy Hatchet, współdzieli repozytorium PostgreSQL i Redis SSE bezpośrednio z `c4-api` |
| `c4-pg` | `PostgreSQL 16 (Domain DB)` | `app-data` | `postgres:16-alpine` (`pg_trgm`, RLS, Alembic) | Tylko `internal` (`:5432`) | `day-0, SL-01` | Transakcyjne SSoT domeny z twardą izolacją tenantów, oddzielone od kolejek Hatchet | Przechowuje encje domenowe, polityki RLS `workspace_id`, indeksy `pg_trgm` |
| `c4-redis` | `Redis 7 Streams (SSE)` | `app-data` | `redis:7-alpine` (`--appendonly yes`) | Tylko `internal` (`:6379`) | `day-0, SL-05` | Dostarcza zdarzenia na żywo z odtwarzaniem po zerwaniu sieci | Strumienie `events:workspace:{wsId}` (`Last-Event-ID`) i lekkie metryki |
| `c4-hatchet` | `Hatchet Engine (hatchet-bundle)` | `shared-platform` | `hatchet-lite` Go (`UI :8888`, `gRPC :7077`) | UI `:8888` Tailscale/localhost; gRPC `:7077` `hatchet-net` | `day-0, SL-03` | Zapewnia trwałą orkiestrację cron, `RateLimit`, coalescing i `@durable_task` bez własnego brokera | Wspólny silnik orkiestracji w `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` |
| `c4-hatchet-pg` | `PostgreSQL 16 (hatchet-postgres UTC)` | `shared-platform` | `postgres:16-alpine` (`TZ=UTC`, `SKIP LOCKED`) | Tylko `hatchet-internal` | `day-0, SL-03` | Chroni wydajność bazy domenowej przed intensywnym kolejkowaniem `SKIP LOCKED` | Fizycznie izolowana baza kolejek i stanów uruchomień Hatchet |
| `c4-ext-sources` | `<Zewnętrzne źródła / API domenowe>` | `external` | HTTPS / REST / Scraping | Zewnętrzne (egress z `c4-worker`) | `day-0, SL-03` | Dostarczają danych rynkowych/domenowych przetwarzanych przez aplikację | `<Opisz zewnętrzne źródła i ich limity RPM>` |
| `c4-llm` | `LLM Provider + Fallback (MOD-01/02)` | `external` | 2 niezależni dostawcy API LLM | Zewnętrzne (egress z `c4-api` i `c4-worker`) | `day-0, SL-03` | Automatyzuje ustrukturyzowaną ekstrakcję i filtrowanie z odpornością na awarię 1 dostawcy | Główny model `MOD-01` + odrębny dostawca zapasowy `MOD-02` |
| `c4-notify` | `Web Push VAPID & SMTP` | `external` | APNs/FCM (`pywebpush`) + serwer SMTP | Zewnętrzne (egress z `c4-api` i `c4-worker`) | `day-0, SL-01` | Dostarcza alerty i linki bezpieczeństwa poza otwartą aplikacją | Web Push z deep-linkami + raporty HTML i e-maile transakcyjne |

### 3.2 Relacje runtime (Krawędzie `P2`)

| Źródło | Cel | Typ (`sync_arrow` / `async_arrow`) | Etykieta (protokół / cel) | Autoryzacja / niezmiennik |
|---|---|---|---|---|
| `c4-caddy` | `c4-web` | `sync_arrow` | `HTTPS -> SSR/PWA :3000` | Auto-TLS |
| `c4-caddy` | `c4-api` | `sync_arrow` | `HTTPS /api/* + SSE (flush -1)` | Cookie `HttpOnly PyJWT` |
| `c4-web` | `c4-api` | `sync_arrow` | `REST OpenAPI + EventSource SSE` | SDK `@hey-api/openapi-ts` |
| `c4-api` | `c4-pg` | `sync_arrow` | `AsyncSQLAlchemy (RLS SET LOCAL)` | `workspace_id` RLS |
| `c4-api` | `c4-redis` | `sync_arrow` | `XREAD SSE (Last-Event-ID)` | `internal` |
| `c4-api` | `c4-hatchet` | `async_arrow` | `gRPC :7077 event push (hatchet-net)` | `HATCHET_CLIENT_TOKEN` |
| `c4-hatchet` | `c4-hatchet-pg` | `sync_arrow` | `SQL SKIP LOCKED (UTC)` | `hatchet-internal` |
| `c4-hatchet` | `c4-worker` | `async_arrow` | `gRPC :7077 dispatch (<=15 RPM)` | `HATCHET_CLIENT_TOKEN` |
| `c4-worker` | `c4-ext-sources` | `sync_arrow` | `HTTPS fetch (RateLimit <=15 RPM)` | `CANCEL_NEWEST` |
| `c4-worker` | `c4-llm` | `sync_arrow` | `Instructor StrictModel (MOD-01 -> MOD-02)` | `LLM_*_API_KEY` |
| `c4-api` | `c4-llm` | `sync_arrow` | `Filter Assistant 0 RPM (MOD-01 -> MOD-02)` | Read-Only, zero tools |
| `c4-worker` | `c4-pg` | `sync_arrow` | `Idempotent SQL upsert + Matcher` | Wspólne repo z `c4-api` |
| `c4-worker` | `c4-redis` | `async_arrow` | `XADD events:workspace:{wsId}` | `internal` |
| `c4-worker` | `c4-notify` | `async_arrow` | `VAPID Push + SMTP Digest` | `VAPID_PRIVATE_KEY` / SMTP |
| `c4-api` | `c4-notify` | `async_arrow` | `SMTP (invite 72h, reset 30m)` | SMTP TLS |

---

## 4. Model Danych Domenowych, Encje `<<entity>>`, Bezpieczne DTO `<<dto>>` i Relacje (`→ P3: Domain Pydantic`)

> **Zasila:** `page-4` (`diagramProfile: "class_diagram"`, `direction: "TD"`, `note-guide-p3`, węzły `uml_class`, relacje z licznością). W `F5` odświeżane deterministycznie z kodu przez `import_artifact(format="pydantic")`.

### 4.1 Klasy bazowe i enumeracje (`<<base>>`, `<<enum>>`)

| Nazwa klasy | Stereotyp | Pola / Wartości | `Dlaczego` | `Co` |
|---|---|---|---|---|
| `StrictModel` | `<<base>>` | `extra="forbid"`, `str_strip_whitespace=True` | Chroni API przed literówkami JSON i wstrzykiwaniem nadmiarowych pól | Bazowy model Pydantic v2 wszystkich kontraktów DTO |
| `AuditFields` | `<<base>>` | `id: UUID`, `created_at: datetime`, `updated_at: datetime` | Ujednolica klucze główne i ślad czasowy we wszystkich encjach bez powielania kodu | Mixin metadanych uzupełniany automatycznie przez repozytorium/`CRUDRouter` |
| `WorkspaceRole` | `<<enum>>` | `OWNER`, `MEMBER`, `VIEWER` | Eliminuje literówki ról lokalnych i oddziela je od globalnej flagi `is_platform_admin` | Enumeracja ról członkostwa w przestrzeni roboczej |
| `InvitationStatus` | `<<enum>>` | `pending`, `accepted`, `revoked`, `expired` | Wymusza spójną maszynę stanów jednorazowych zaproszeń (`410 Gone`) | Enumeracja cyklu życia zaproszenia |
| `<DomainStatus>` | `<<enum>>` | `<wartości domenowe>` | `<Po co enumeracja istnieje>` | `<Zbiór dozwolonych stanów encji domenowej>` |

### 4.2 Encje bazodanowe (`<<entity>>` — PostgreSQL 16 + Alembic)

> **Ważne:** W kolumnie **Pola wrażliwe (zakaz w DTO)** wpisz jawnie każde pole, które nigdy nie może trafić do publicznego JSON.

| Nazwa encji | Tabela DB | RLS `workspace_id`? | `slice_id` | Kluczowe pola i ograniczenia (`PK/UK/FK/index`) | Pola wrażliwe (zakaz w DTO) | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|
| `User` | `users` | Nie (globalna) | `SL-01` | `id PK`, `email UK`, `password_hash`, `display_name`, `is_platform_admin`, `is_active`, `token_version: int = 1`, `email_verified_at` | `password_hash`, `token_version` | Umożliwia logowanie `invite-only`, rozdział `/admin` i natychmiastową revokację wszystkich sesji (`token_version++`) | Przechowuje tożsamość użytkownika, hash Argon2id i stan aktywności RODO |
| `Workspace` | `workspaces` | Tak (`id`) | `SL-01` | `id PK`, `slug UK`, `name`, `kind (personal/shared)`, `anonymize_after` | — | Wyznacza twardą granicę izolacji multi-tenant (RLS) oraz retencji RODO | Reprezentuje odizolowaną przestrzeń roboczą użytkownika lub zespołu |
| `WorkspaceMember` | `workspace_members` | Tak | `SL-01` | `id PK`, `workspace_id FK`, `user_id FK`, `role: WorkspaceRole`, `notification_prefs: JSON` | — | Oddziela członkostwo i rolę w konkretnej przestrzeni od konta globalnego | Łączy `User` z `Workspace` wraz z rolą i preferencjami powiadomień |
| `Invitation` | `invitations` | Opcjonalne (`null` w MVP) | `SL-01` | `id PK`, `email`, `workspace_id: UUID \| None FK`, `role`, `status`, `token_hash UK (SHA-256)`, `expires_at (72h)`, `accepted_at` | `token_hash` | Wymusza zamknięty onboarding `invite-only` (`N7`) w MVP (nowy Workspace) i Fazie 2 (dołączenie) | Jednorazowe zaproszenie z blokadą `FOR UPDATE` i `410 Gone` |
| `EmailRecipient` | `email_recipients` | Tak | `SL-01, SL-06` | `id PK`, `workspace_id FK`, `email`, `UK(workspace_id, email)`, `is_protected: bool`, `verified_at`, `opt_in_token_hash` | `opt_in_token_hash` | Spełnia regułę `BR-09` od momentu aktywacji konta (zawsze min. 1 chroniony odbiorca) | Zaufany odbiorca raportów e-mail w przestrzeni roboczej |
| `PasswordResetToken` | `password_reset_tokens` | Nie | `SL-01` | `id PK`, `user_id FK`, `token_hash UK (SHA-256)`, `expires_at (30m)`, `used_at` | `token_hash` | Umożliwia bezpieczny, jednorazowy reset hasła bez jawnych tokenów w DB | Token resetu hasła unieważniający stare sesje przez `token_version++` |
| `<DomainEntity1>` | `<table_name>` | `<Tak/Nie>` | `<SL-02/03>` | `<pola, indeksy pg_trgm, UK, FK>` | `<pola wrażliwe lub —>` | `<Po co encja istnieje>` | `<Co przechowuje>` |

### 4.3 Publiczne kontrakty HTTP API (`<<dto>>`, dziedziczące z `StrictModel`)

| Nazwa DTO | Kierunek | Endpoint | Pola publiczne | Walidacje (`422`) | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|
| `InvitePreviewResponse` | Response | `GET /auth/invite/{token}` | `email`, `role`, `expires_at`, `workspace_name \| None` | — | Pozwala wyświetlić kontekst zaproszenia w `SCR-01` bez ujawniania `token_hash` | Bezpieczny podgląd aktywnego zaproszenia |
| `AcceptInviteRequest` | Request | `POST /auth/accept-invite` | `token`, `password`, `display_name` | Min. długość/siła hasła (`422`) | Odrzuca słabe hasła przed otwarciem transakcji i blokady `FOR UPDATE` | Dane aktywacji zaproszenia `invite-only` |
| `LoginRequest` | Request | `POST /auth/login` | `email`, `password` | Format e-mail, niepuste hasło | Ujednolica wejście logowania wspierając jednolity `401` bez enumeracji | Poświadczenia logowania weryfikowane Argon2id |
| `PasswordResetRequest` | Request | `POST /auth/password-reset/request` | `email` | Format e-mail | Inicjuje reset przy stałym `200 OK` (brak enumeracji kont) | Żądanie wysłania linku resetu `30m` |
| `PasswordResetConfirmRequest` | Request | `POST /auth/password-reset/confirm` | `token`, `new_password` | Polityka siły nowego hasła (`422`) | Waliduje nowe hasło przed atomowym commit + `token_version++` | Potwierdzenie zmiany hasła jednorazowym tokenem |
| `AuthMeResponse` | Response | `GET /auth/me` | `user_id`, `email`, `display_name`, `is_platform_admin`, `active_workspace` | — | Dostarcza kontekst sesji dla PWA/`AdminShell` bez wycieku hashy i `token_version` | Profil zalogowanego użytkownika i aktywnej przestrzeni |
| `<DomainCreate/Patch/Response>` | `<Req/Res>` | `<ścieżka>` | `<pola>` | `<reguły>` | `<Dlaczego>` | `<Co>` |

### 4.4 Relacje UML i kluczowe decyzje modelowe (`D-SL01-1..N`)

| Źródło | Cel | Typ relacji | Liczność (`src → dst`) | Opis / reguła spójności |
|---|---|---|---|---|
| `WorkspaceMember` | `User` | `association` | `"0..*" --> "1"` | Członkostwo wymaga istniejącego użytkownika |
| `WorkspaceMember` | `Workspace` | `composition` | `"1..*" --> "1"` | Usunięcie/anonimizacja przestrzeni obejmuje członkostwa |
| `Invitation` | `Workspace` | `association` | `"0..*" --> "0..1"` | **`D-SL01-1`:** `null` dla nowego Ownera w MVP, wypełnione w Fazie 2 |
| `EmailRecipient` | `Workspace` | `composition` | `"1..*" --> "1"` | **`D-SL01-3` (`BR-09`):** min. 1 chroniony odbiorca tworzony atomowo przy akceptacji |
| `PasswordResetToken` | `User` | `composition` | `"0..*" --> "1"` | Token powiązany z użytkownikiem (`token_version++` przy użyciu) |
| `AcceptInviteRequest` | `StrictModel` | `generalization` | `"*" --\|> "1"` | **`D-SL01-4`:** wszystkie DTO dziedziczą po `StrictModel` (`extra="forbid"`) |

---

## 5. Kontrakt API OpenAPI 3.1 i Strumienie SSE (`→ P4: API OpenAPI`)

> **Zasila:** `page-5` (`diagramProfile: "openapi"`, `direction: "LR"`, opis docelowych grup tras v2 w `pages[5].description`). Uwaga: węzły na `P4` odzwierciedlają wyłącznie aktualnie wdrożony `openapi.json` (na Dniu 0 starter `/health` + `/items*`) i są odświeżane automatycznie w `F5` przez `import_artifact(format="openapi")`.

### 5.1 Macierz docelowych endpointów API v2 (`/api/*`)

| Tag OpenAPI | Metoda i ścieżka | `operationId` | `slice_id` | Guard / RBAC | Request DTO | Sukces (kod + DTO) | Kody błędów | `RPM` / Uwagi | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|---|---|
| `System` | `GET /health` | `system_health` | `day-0` | Publiczne (wewn.) | — | `200 HealthResponse` | — | `0 RPM` | Healthcheck dla Podman/Quadlet/Caddy | Zwraca status gotowości procesu API |
| `Auth` | `GET /auth/invite/{token}` | `auth_preview_invite` | `SL-01` | Publiczne (token) | — | `200 InvitePreviewResponse` | `410` | `0 RPM` | Weryfikuje link `72h` przed formularzem hasła | Sprawdza `SHA-256(token)` i zwraca bezpieczny podgląd |
| `Auth` | `POST /auth/accept-invite` | `auth_accept_invite` | `SL-01` | Publiczne (token) | `AcceptInviteRequest` | `200 AuthMeResponse` + cookie | `410, 422` | `FOR UPDATE` | Atomowa aktywacja bez wyścigów + `BR-09` | Tworzy `User`, `Workspace`, `Member`, `EmailRecipient`, cookie `PyJWT` |
| `Auth` | `POST /auth/login` | `auth_login` | `SL-01` | Publiczne | `LoginRequest` | `200 AuthMeResponse` + cookie | `401, 422` | Brak enumeracji | Bezpieczne uwierzytelnianie Argon2id | Weryfikuje hasło i `is_active`, wystawia cookie `HttpOnly` |
| `Auth` | `POST /auth/logout` | `auth_logout` | `SL-01` | `WorkspaceGuard` | — | `204 No Content` | `401` | Opcj. `tv++` | Bezpieczne zamknięcie sesji (1 lub wszystkie urządzenia) | Czyści cookie `HttpOnly` (opcjonalnie podbija `token_version`) |
| `Auth` | `GET /auth/me` | `auth_me` | `SL-01` | `WorkspaceGuard` | — | `200 AuthMeResponse` | `401` | Ustawia RLS | Dostarcza kontekst sesji dla SSR/PWA | Weryfikuje `tv == token_version`, ustawia `SET LOCAL`, zwraca profil |
| `Auth` | `POST /auth/password-reset/request` | `auth_reset_request` | `SL-01` | Rate-limit | `PasswordResetRequest` | `200 OK` (zawsze) | `422, 429` | Brak enumeracji | Bezpieczne odzyskiwanie konta | Zapisuje token `30m` (`SHA-256`) i wysyła link SMTP |
| `Auth` | `POST /auth/password-reset/confirm` | `auth_reset_confirm` | `SL-01` | Publiczne (token) | `PasswordResetConfirmRequest` | `200 OK` | `410, 422` | `FOR UPDATE`, `tv++` | Zmienia hasło i natychmiast odcina stare sesje | Aktualizuje Argon2id, podbija `token_version++`, oznacza `used_at` |
| `Events` | `GET /workspaces/{wsId}/events` | `workspace_stream_events` | `SL-05` | `WorkspaceGuard` + RLS | — | `200 text/event-stream` | `401, 403` | `Last-Event-ID` | Aktualizacje na żywo bez pollingu i utraty zdarzeń | Strumień Redis Streams SSE (Caddy `flush_interval -1`) |
| `Admin` | `POST /admin/invitations` | `admin_create_invitation` | `SL-07` | `is_platform_admin` | `CreateInvitationRequest` | `201 InvitationResponse` | `401, 403, 422` | `403_ADMIN_ONLY` | Kontrolowany onboarding nowych Ownerów | Generuje jednorazowy token `72h` i wysyła zaproszenie SMTP |
| `<DomainTag>` | `<METHOD /workspaces/{wsId}/...>` | `<operation_id>` | `<SL-NN>` | `WorkspaceGuard` + RLS | `<ReqDTO>` | `<200/201 ResDTO>` | `<401/403/404/409/422>` | `<0 RPM / ETag>` | `<Dlaczego>` | `<Co>` |

### 5.2 Kontrakt strumieni SSE i koperty błędów

* **Matcher Caddyfile:** `@sse path_regexp ^/api/.+/events$` z `flush_interval -1` (zero kompresji).
* **Klucz Redis Streams:** `events:workspace:{wsId}` z obsługą nagłówka `Last-Event-ID` oraz zdarzeń `heartbeat`.
* **Zdarzenia domenowe SSE:** `<np. item_matched, price_changed, job_stage, heartbeat>`.
* **Standardowe schematy błędów:** `ErrorResponse (detail: str)`, `HTTPValidationError (detail: list[ValidationError])`, `ValidationError (loc, msg, type)` — parsowane jednolicie po stronie UI przez `parseFastApiError()`.

---

## 6. Orkiestracja `Hatchet`, Pula Workerów, Brama LLM i Sekrety (`→ P5: Hatchet Orchestration Topology`)

> **Zasila:** `page-3` (`diagramProfile: "component"`, `direction: "LR"`, `note-guide-p5`, węzły `ht-*`, `crossReferences` do `P2`).

### 6.1 Parametry połączenia z `hatchet-bundle` (Multi-App)

* **Platforma:** `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` (sieć zewnętrzna `hatchet-net`, gRPC `hatchet:7077`, prywatne UI `:8888` wyłącznie przez loopback / `hatchet-tailscale`).
* **Pula workerów:** `worker:<app_prefix>-python-pool` (`1..N` replik z `infra/Containerfile.api`).
* **Globalny limit zapytań zewnętrznych:** `<app_prefix>:external-global-rpm <= 15/min`.

### 6.2 Katalog workflowów `Hatchet` (`ht-wf-*`)

| ID węzła (`uid`) | Nazwa workflowu | Wyzwalacz (`on_crons` / `on_events`) | `RateLimit` / `ConcurrencyExpression` | `@durable_task` / `aio_sleep_for` | `StrictInput` | Polityka błędów / zwrotu limitu | `slice_id` | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|---|
| `ht-wf-scheduler` | `global-ingest-scheduler` | `on_crons=["*/15 * * * *"]` | Strażnik okna ciszy (`0 RPM`) | Nie | `SchedulerTickInput` | Log + kolejna próba w następnym cyklu | `SL-03` | Automatyzuje cykliczne odświeżanie priorytetów przy poszanowaniu ciszy | Czyta należne zadania z PG i robi fan-out `aio_run_no_wait` |
| `ht-wf-ingest` | `domain-ingest` | `on_events=["<app_prefix>:ingest:requested"]` | `RateLimit <=15/min`, `CANCEL_NEWEST` per klucz zakresu | Nie | `<IngestInput>` | Zwrot żetonu przy awarii `0/N` źródeł (`BR-06`) | `SL-03, SL-05` | Chroni przed blokadą źródeł i łączy równoczesne żądania w 1 pobranie | Pobiera źródła, normalizuje, weryfikuje LLM `1x`, robi upsert PG i publikuje Redis SSE |
| `ht-wf-health` | `sources-health-probe` | `on_crons=["0 * * * *"]` | Równoległe sondy źródeł | Nie | — | Zapisuje status błędu do tabeli zdrowia | `SL-03, SL-07` | Wykrywa awarie zewnętrzne zanim użytkownicy stracą żetony | Sonduje źródła i zapisuje wyniki dla `/admin` |
| `ht-wf-delivery` | `delivery-dispatch` | `on_events=["<app_prefix>:delivery:requested"]` | `GROUP_ROUND_ROBIN` per `workspace_id` | **Tak** (`ctx.aio_sleep_for` w ciszy nocnej = `0` slotów) | `DeliveryInput` | `410 Gone -> push_subscriptions.revoked_at=now()` (`N9`) | `SL-05, SL-06` | Zapewnia sprawiedliwą dostawę dla `1000+` tenantów bez blokowania workerów | Wysyła Web Push VAPID i digesty SMTP |

### 6.3 Moduły LLM (`ht-prompt-*`) i Brama `Instructor + LiteLLM Router` (`ht-llm-gw`)

| ID węzła | Moduł Python (`artifact`) | Tryb wywołania | Narzędzia OS/browser | Model wyjściowy (`StrictModel`) | Budżet kosztu | `slice_id` | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|
| `ht-prompt-verify` | `apps/api/.../llm/verifier.py` | Async z `ht-wf-ingest` | **BRAK (`NONE`)** | `VerifiedRecordResult` | `1x` na nowy/zmieniony rekord | `SL-03` | Ujednolica nieustrukturyzowane opisy przy deterministycznym JSON (testowane w `pytest`) | Ekstrahuje ustrukturyzowane cechy i flagi jakości |
| `ht-prompt-assist` | `apps/api/.../llm/filter_assistant.py` | Sync z `POST .../assistant/parse-filters` | **BRAK (`NONE`)** | `FilterProposalStrictModel` | **`0 RPM`** (tylko lokalny PG) | `SL-06` | Umożliwia naturalne filtrowanie bez mutacji stanu ani wywołań źródeł (`BR-05`) | Zamienia tekst / Prompt Chip w zwalidowane propozycje filtrów |

* **Reguła failoveru (`MOD-01 -> MOD-02`):** `model:main` (`provider:main`) oraz `model:fb1` (`provider:fb1`) MUSZĄ korzystać z **dwóch odrębnych zewnętrznych dostawców API**; przełączenie następuje automatycznie w `LiteLLM Router` przy `429` / `5xx` / timeout.

### 6.4 Inwentarz sekretów (`.env`, `chmod 600` — wyłącznie nazwy zmiennych!)

| ID węzła | Zmienne środowiskowe | Kto odczytuje | `Dlaczego` | `Co` |
|---|---|---|---|---|
| `ht-secret-hatchet` | `HATCHET_CLIENT_TOKEN` | `api`, `worker` | Uwierzytelnia ruch gRPC w sieci `hatchet-net` bez zapisywania tokenu w Git/obrazie | Token JWT tenanta wygenerowany w `hatchet-bundle` UI `:8888` |
| `ht-secret-llm` | `LLM_MAIN_MODEL`, `LLM_MAIN_API_KEY`, `LLM_FB1_MODEL`, `LLM_FB1_API_KEY` | `service:llm-gateway` | Chroni płatne klucze API i pozwala rotować modele bez przebudowy obrazu | Konfiguracja dostawców `MOD-01` i `MOD-02` dla `LiteLLM Router` |
| `ht-secret-app` | `JWT_SECRET_KEY`, `DATABASE_URL`, `VAPID_PRIVATE_KEY`, `SMTP_PASSWORD` | `api`, `worker` | Izoluje klucze kryptograficzne sesji, bazy, Push i poczty | Poświadczenia runtime aplikacji w `.env` (`chmod 600`) |

---

## 7. Przepływ Aktywności UML 2.5 dla Pierwszego Wycinka `SL-01` (`→ P6: flow-sl01-*`) i Planowane `P7+`

> **Zasila:** `page-6` (`diagramProfile: "activity"`, `direction: "TD"`, `note-guide-p6`, grupy pasów, `initial_state`, bramki `ellipse` z obowiązkowymi strażnikami `[guard]`, akcje `rectangle`, wspólny `final_state`, **`0` cykli Tarjana SCC**).

### 7.1 Punkt wejścia i globalny niezmiennik przepływu `P6`

* **Węzeł początkowy (`initial_state`):** `sl01-start` — `Start: wejście /auth/*`.
* **Bramka wejściowa (`ellipse`):** `sl01-entry-choice` — `Wybór operacji /auth/* (brak /register — N7)`.
* **Węzeł końcowy (`final_state`):** `sl01-end` — `Koniec przepływu` (wszystkie ścieżki sukcesu i błędów muszą zbiegać tutaj, bez pętli powrotnych).

### 7.2 Definicja pasów przepływu (`SL-01`)

| Pas (`group`) | `Dlaczego` istnieje ten pas | Kroki sekwencyjne i bramki decyzyjne (`[guard]`) | Blokady / Transakcje PG | Ścieżki błędów (kody HTTP) | Stan sukcesu |
|---|---|---|---|---|---|
| **Pas 1: Aktywacja `invite-only` (`72h`)** | Chroni przed wyścigiem podwójnego użycia linku, słabymi hasłami i niekompletnym stanem bez `EmailRecipient` (`BR-09`) | 1. `GET /auth/invite/{token}` → `[ważny pending 72h?]` → 2. `POST /auth/accept-invite` (`StrictModel`) → `[hasło OK?]` → 3. `PG Tx FOR UPDATE` → `[nadal pending?]` → 4. Commit atomowy → 5. Wydanie `PyJWT` | `SELECT Invitation FOR UPDATE` + 1 atomowa Tx: `User(tv=1) + Workspace(jeśli null) + Member + EmailRecipient(BR-09) + Invitation(accepted)` | `410 Gone` (wygasły/użyty), `422 ValidationError` (słabe hasło + fokus pola), `410 Gone` (wyścig rollback) | Przekierowanie `ROL-02 -> /offers` (lub `ROL-01 -> /admin`) |
| **Pas 2: Logowanie i rozdział ról** | Eliminuje enumerację kont (`401`), chroni cookie przed XSS i kieruje role do właściwego shella | 1. `POST /auth/login` (`Argon2` + `is_active=true`) → `[OK?]` → 2. Wydanie cookie `HttpOnly; Secure; SameSite=Lax` → 3. `[is_platform_admin?]` | Odczyt `User` + `WorkspaceMember` | `401 Unauthorized` (jednolity — brak enumeracji) | `ROL-01 -> /admin` (`AdminShell`) vs `ROL-02 -> /offers` (PWA) |
| **Pas 3: 2-etapowy reset hasła (`30 min`)** | Bezpieczne odzyskiwanie konta bez enumeracji oraz natychmiastowa revokacja starych sesji na wszystkich urządzeniach | Etap 1: `POST /auth/password-reset/request` (rate-limit + `Token 30m` + SMTP) → zawsze `200 OK`; Etap 2: `POST /auth/password-reset/confirm` → `[token 30m unused & hasło OK?]` → Commit | `SELECT PasswordResetToken FOR UPDATE` + Commit: nowy Argon2 + **`User.token_version++`** + `used_at=now()` | `410 Gone` (token nieważny/użyty), `422 ValidationError` (słabe hasło) | `200 OK` + przekierowanie na `/login` |
| **Pas 4: Aktywna sesja, RLS i Guard `/admin`** | Wymusza izolację multi-tenant (`N5`), respektuje revokację `token_version` i blokuje eskalację uprawnień do `/admin` (`N7`) | 1. `WorkspaceGuard` (`PyJWT`, `exp`, `is_active`, `claims.tv == user.token_version`) → `[sesja ważna?]` → 2. Router (`GET /auth/me` / `POST /auth/logout` / `/admin`) → 3. `[is_platform_admin?]` | `SET LOCAL app.current_workspace_id = claims.ws_id` | `401 -> /login?next={url}`, `403_ADMIN_ONLY` dla `ROL-02` na `/admin` | `200 AuthMeResponse`, `204 Logout`, `200 AdminShell` |

### 7.3 Planowane strony przepływów dla kolejnych wycinków (`P7+`)

| Kod | Nazwa planowanej strony | Profil | Wycinek | Kluczowe niezmienniki DAG do zamodelowania w F1 |
|---|---|---|---|---|
| `P7` | `P7: flow-sl03-hatchet-ingest` | `activity` | `SL-03` | Okno ciszy `0 RPM`, `RateLimit <=15 RPM`, `CANCEL_NEWEST`, zwrot żetonu przy `0/N` źródeł, LLM `1x`, upsert PG + SSE |
| `P8` | `P8: flow-sl05-delivery` | `activity` | `SL-05` | `@durable_task`, `GROUP_ROUND_ROBIN`, `ctx.aio_sleep_for` w ciszy nocnej, `410 Gone -> revoked_at` (`N9`) |

---

## 8. Specyfikacja UX, Ekrany i 5 Stanów UI (`→ OpenPencil .op & Bramka H2`)

> **Zasila:** `OpenPencil/exports/<project_slug>.op` (przez MCP `openpencil-live`), węzeł `ui-phase-0` na `P1` oraz widoki SvelteKit 2 + Tabler 1.7.5 w `apps/web/`.

### 8.1 Fundament UI i niezmienniki dostępności (PWA)

* **Szablon bazowy:** `<np. Szablon A — 4 zakładki Bottom Tab Bar (Mobile-First) + oddzielny AdminShell (/admin)>`.
* **Dostępność i dotyk:** cele dotykowe `>=48×48 px` (`pt` w OpenPencil), motywy Light + Dark (`data-bs-theme`), fokus klawiatury przy błędzie `422` (`parseFastApiError()`).
* **Service Worker (`apps/web/src/service-worker.ts`):** bezwzględny bypass cache dla `/api/*` oraz strumieni SSE (`text/event-stream`).

### 8.2 Inwentarz ekranów i obowiązkowa macierz 5 stanów UX

| Kod ekranu | Trasa SvelteKit | `slice_id` | Powiązane `UC` / `FN` | Główne akcje i przejścia (`events.onTap`) | Stan 1: `Loading` | Stan 2: `Populated` | Stan 3: `Empty` | Stan 4: `Error (422/409/403/410)` | Stan 5: `Destructive` |
|---|---|---|---|---|---|---|---|---|---|
| `SCR-01` (`R0.1`) | `/invite/[token]`, `/login`, `/reset-password` | `SL-01` | `UC-01` / `FN-01` | Akceptacja zaproszenia → `/offers`, Logowanie → `/offers` lub `/admin`, Reset hasła | Szkielet formularza + spinner przycisku | Formularz z podglądem zaproszenia i walidacją | — | `410` banner „Poproś ROL-01 o nowy link”; `422` fokus błędnego pola; `401` jednolity komunikat | Wylogowanie ze wszystkich urządzeń (`tv++`) |
| `SCR-02` (`R1.1`) | `/offers` *(lub główny widok)* | `SL-03` | `UC-03` / `FN-03` | Karta rekordu → szczegóły, filtr Offcanvas, start odświeżenia | Karty szkieletowe (Tabler placeholder) | Lista kart z kluczowymi metrykami i paskiem statusu SSE | Pusta skrzynka + CTA „Utwórz pierwszy profil” | `401 -> /login?next=`, błąd sieci + przycisk „Ponów” | Wyciszenie / odrzucenie rekordu |
| `SCR-A1` (`A1.1`) | `/admin` | `SL-07` | `UC-08` / `FN-09` | Tworzenie zaproszeń, zdrowie źródeł, budżet RPM, backup/restore | Tabela szkieletowa | Panel operatora (`.tracking` zdrowia, licznik RPM, log audytu) | Brak zaproszeń + CTA „Zaproś Ownera” | `403_ADMIN_ONLY` dla `ROL-02` | Dezaktywacja RODO / odtworzenie backupu ZIP (modal potwierdzenia) |

---

## 9. Plan Wycinków Vertical Slice (`SL-01..SL-NN`), Testy Bezpieczeństwa (`N5–N9`), Sizing OCI i Luki `[NO DATA]`

> **Zasila:** `docs/delivery_tasks.md`, atrybuty `slice_id` / `slice_progress` / `test_ids` na `P1`, testy `pytest` w `apps/api/tests/` oraz konfigurację Quadlet (`infra/quadlet/`).

### 9.1 Podział na pionowe wycinki (Slice Budget: `1 UC`, `1–3` ekrany, `3–6` endpointów, `1–2` migracje Alembic)

| Wycinek | Zakres (`UC` / `FN`) | Encje DB i Migracja | Ekrany UX | Warstwa `Hatchet` / `LLM` | Kryterium DONE (działający efekt na DEV) |
|---|---|---|---|---|---|
| **`SL-01`** | `UC-01` / `FN-01` (IAM `invite-only`, `WorkspaceGuard`, RLS, `BR-09`) | `User`, `Workspace`, `WorkspaceMember`, `Invitation`, `EmailRecipient`, `PasswordResetToken` + RLS | `SCR-01` + shell PWA + `AdminShell` | Brak (czysty `MyFramework` + SMTP) | Działające logowanie `PyJWT`, aktywacja `72h`, reset `30m` (`tv++`), zielone `N5`/`N7` |
| **`SL-02`** | `UC-02` / `FN-02` (Konfiguracja domenowa + słowniki `0 RPM`) | `<Encje konfiguracji + limity>` | `SCR-02..04` | Brak (`0 RPM` PostgreSQL) | Kreator konfiguracji, podgląd `0 RPM`, pełny Reverse-Sync `P3`/`P4` |
| **`SL-03`** | `UC-03` / `FN-03` (Orkiestracja Hatchet `<=15 RPM` + LLM `1x` + Inbox + SSE) | `<Encje domenowe + StrictInput>` | `<Ekrany listy + SSE>` | `scheduler`, `ingest`, `health`, `verifier` (`MOD-01->02`) | Pierwszy obieg E2E: `API -> Hatchet -> Worker -> PG -> Redis SSE -> PWA` |
| **`SL-04+`** | `<Kolejne wycinki wg domeny aż do /admin>` | `<...>` | `<...>` | `<delivery-dispatch, filter_assistant>` | `<...>` |

### 9.2 Macierz deterministycznych testów bezpieczeństwa i NFR (`test_ids` w `CASE-LLM`)

| ID testu | Nazwa testu | Co musi zweryfikować `pytest` (automatycznie w `task ci`) | Powiązane `UC` / `SL` |
|---|---|---|---|
| **`N5`** | Cross-Tenant Read & SSE | Próba odczytu zasobów lub strumienia SSE cudzego `Workspace` zwraca `403`/`404` (egzekwowane przez `WorkspaceGuard` i PostgreSQL RLS) | `UC-01..08` (`SL-01+`) |
| **`N6`** | Cross-Tenant Reset / Delete | Operacja destrukcyjna w `Workspace A` nie zmienia ani jednego wiersza w `Workspace B` ani danych kanonicznych | `SL-06` |
| **`N7`** | Invite-Only, Revocation & Private Ops | Brak `/auth/register`; wygasły/użyty/wyścigowy token → `410`; `ROL-02` na `/admin` → `403_ADMIN_ONLY`; po `password-reset/confirm` lub `is_active=false` stara sesja → `401`; `:8888`/`:7077` niedostępne przez Caddy | `UC-01`, `UC-08` (`SL-01`, `SL-07`) |
| **`N8`** | RPM Budget & Coalescing | Przekroczenie limitu planu → `403`/`429`; 5 równoczesnych żądań tego samego zakresu wyzwala 1 pobranie (`CANCEL_NEWEST`); `RateLimit` nie przekracza ustalonego RPM | `UC-02`, `UC-03` (`SL-02`, `SL-03`) |
| **`N9`** | Push Lifecycle & Quiet Hours | Odpowiedź `410 Gone` z APNs/FCM ustawia `push_subscriptions.revoked_at=now()`; cisza nocna odkłada wysyłkę przez `ctx.aio_sleep_for` (`0` slotów workera) | `UC-01`, `UC-06` (`SL-05`) |

### 9.3 Budżet zasobów (Lokalny DEV WSL2 i docelowy OCI ARM64 Quadlet)

* **Cel sprzętowy OCI:** `<np. OCI Ampere ARM64 2 OCPU / 12 GB RAM lub 4 OCPU / 24 GB RAM>`.
* **Limity Quadlet (wyłącznie Linux/OCI — nie wpisywać `deploy.resources.limits` w lokalnym Podman WSL2!):**
  * `hatchet-postgres` (`1G`), `hatchet-lite` (`1536M`), `hatchet-tailscale` (`256M`),
  * `postgres` domenowy (`1G`), `redis` (`256M`), `api` (`1G`), `worker@1..N` (`768M`/replika, `WORKER_REPLICAS=1..2`), `web` (`512M`), `caddy` (`256M`).
* **Strategia backupu (Pre-Deploy F6):** obowiązkowy zrzut **obu** instancji PostgreSQL (`backup_all.py`: `postgres` + `hatchet-postgres`, `pg_dump | zstd + age`, retencja 14 kopii).

### 9.4 Otwarte decyzje do domknięcia przed F1 (`[NO DATA]`)

| ID | Brakująca informacja (`[NO DATA]`) | Wpływ na slice / architekturę | Status |
|---|---|---|---|
| `OPEN-01` | Dostawca produkcyjnego SMTP (SPF/DKIM/DMARC) | `SL-01` (zaproszenia, reset hasła), `SL-06` (raporty) | `[NO DATA]` |
| `OPEN-02` | Konkretne modele LLM `MOD-01` (główny) i `MOD-02` (odrębny dostawca) | `SL-03`, `SL-06` | `[NO DATA]` |
| `OPEN-03` | Docelowe limity planu bazowego (np. liczba aktywnych przestrzeni i żetonów/dobę) | `SL-02`, `SL-03`, `SL-07` | `[NO DATA]` |

---

## 10. Deterministyczna Procedura Generacji Modelu `CASE-LLM` z tego Dokumentu (Dla Agenta)

> Po wypełnieniu Sekcji `0–9` przekaż ten plik agentowi z poleceniem: *„Wygeneruj inicjalny model `docs/arch/<project_slug>.case.json` (`P0–P6`) z tego dokumentu i zweryfikuj `run_diagnostics` oraz `task docs:check`.”*

### 10.1 Kolejność wywołań MCP `case-llm` (zero ręcznej edycji JSON!)

1. **Utworzenie / odczyt pliku:** wywołaj `create_document` (lub `get_context` dla istniejącego startera z `MyFramework`) i zachowaj `revision` SHA-256.
2. **Budowa stron `P1–P6` w osobnych atomowych partiach `apply_patch` (~15–25 operacji/partia, każda z `expectedRevision`):**
   * **`page-1` (`P1`, `component`, `LR`):** kontenery `group-31..33`, aktorzy `ROL-*`/`SYS-*`, `UC-*`, `FN-*`, `ui-phase-0`, krawędzie RBAC (`access`, `actor_role`, `abac_guard`), krawędzie `realization` (`UC -> FN`), `note-guide-p1` + `pages[].description` z tabelą `Dlaczego / Co`.
   * **`page-2` (`P2`, `c4`, `LR`):** kontenery `c4-*` z Sekcji 3.1, krawędzie `sync_arrow`/`async_arrow` z Sekcji 3.2, `note-guide-p2` + `pages[].description`.
   * **`page-3` (`P5`, `component`, `LR`):** węzły `ht-*` z Sekcji 6 (Hatchet, worker pool, workflowy, moduły LLM, brama `Instructor+LiteLLM`, modele/dostawcy `MOD-01/02`, sekrety `.env`), krawędzie, `crossReferences` do `P2`, `note-guide-p5` + `pages[].description`.
   * **`page-4` (`P3`, `class_diagram`, `TD`):** klasy bazowe, enumeracje, encje `<<entity>>`, bezpieczne DTO `<<dto>>` z Sekcji 4, relacje z jawną licznością, `note-guide-p3` + `pages[].description`.
   * **`page-5` (`P4`, `openapi`, `LR`):** import aktualnego startera `openapi.json` przez `import_artifact(format="openapi", mode="new_page")` + `note-guide-p4` + `pages[].description` opisujące docelową macierz z Sekcji 5.
   * **`page-6` (`P6`, `activity`, `TD`):** `initial_state`, `entry_choice`, 4 grupy pasów, akcje, bramki decyzyjne z etykietami `[guard]`, wszystkie ścieżki błędów `401/403/410/422`, wspólny `final_state`, `note-guide-p6` + `pages[].description`.
   * **`page-0` (`P0`, `component`, `LR`):** `note-guide-p0` + 6 kart TOC `p0-card-p1..p6` z `add_cross_reference` do `note-guide-p1..p6` + `pages[].description` ze spisem stron.
   * **Obowiązkowe zakończenie:** `switch_page(pageId="page-0")` (aby model zawsze otwierał się na `P0`).
3. **Weryfikacja końcowa (wszystkie muszą zwrócić `PASS`):**
   * `run_diagnostics` na wszystkich stronach `page-0..page-6` (`0` cykli SCC, `0` nieopisanych węzłów, `0` pustych grup, `0` nieopisanych krawędzi przepływu),
   * `export_view(format="markdown")` na próbce stron (zbalansowane ogrodzenie `## Diagram (Mermaid)`),
   * `python tools/check_case_docs.py docs/arch/<project_slug>.case.json --repo-root .` → **`PASS` (`100% Why/What`, `0 broken doc_refs`)**.

### 10.2 Checklista gotowości dokumentu wejściowego (przed uruchomieniem F1)

- [ ] Sekcja 0 ma wypełnione `project_slug`, `python_package`, `app_prefix` i przełączniki Unity.
- [ ] Każdy wiersz w Sekcjach `1–7` posiada jawne kolumny **`Dlaczego`** oraz **`Co`**.
- [ ] Sekcja 2.5 definiuje uprawnienia RBAC/ABAC (`access`, `actor_role`, `abac_guard`) dla każdej pary `Actor → UC`.
- [ ] Sekcja 4.2 jawnie oddziela encje bazodanowe `<<entity>>` (i pola wrażliwe) od bezpiecznych DTO `<<dto>>` (`StrictModel`).
- [ ] Sekcja 6.3 wymusza brak narzędzi OS/browser dla LLM i 2 niezależnych dostawców (`MOD-01 -> MOD-02`), a Sekcja 6.4 zawiera wyłącznie nazwy zmiennych `.env` (zero sekretów).
- [ ] Sekcja 7 zawiera kompletne pasy `SL-01` z blokadami `FOR UPDATE`, kodami błędów `401/403/410/422` i bez cykli powrotnych.
- [ ] Wszystkie niewiadome są jawnie oznaczone `[NO DATA]` w Sekcji 9.4.

---

### 📚 Źródła (Wzorzec referencyjny Unity)

* [requrements_real-estate-agent_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md)
* [docs/unity/case_llm_devops_v02.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/case_llm_devops_v02.md)
* [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json)
* [tools/check_case_docs.py](file:///c:/GitHub/_space_Antigravity/real-estate-agent/tools/check_case_docs.py)
* [MyFramework/copier.yml](file:///c:/GitHub/_space_Antigravity/unity-platform/MyFramework/copier.yml)
* [.agents/skills/case-llm-mdae-sync/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/case-llm-mdae-sync/SKILL.md)
* [.agents/skills/mdae-vertical-slice-devops/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/mdae-vertical-slice-devops/SKILL.md)
* [hatchet-bundle/README.md](file:///c:/GitHub/_space_Antigravity/unity-platform/hatchet-bundle/README.md)
