# Specyfikacja Wejściowa Wymagań Unity: `real-estate-agent` + `real-estate-ui` (`requrements_real-estate-agent_for_unity_app.md`)

> **Wersja:** `v2.5` (`2026-12-10`) · **Szablon źródłowy:** [requrements_template_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/requrements_template_for_unity_app.md) · **Architektura docelowa:** `Unity Blueprint v4` (`MyFramework` + `CASE-LLM v0.2.0` + `hatchet-bundle` + `OpenPencil`)  
> **Cel dokumentu:** Kompletna, skonsolidowana specyfikacja wejściowa aplikacji **`real-estate-agent`** wraz z makietą UX **`real-estate-ui`** (Szablon A Mobile PWA `Owner` + `AdminShell` `/admin`), wystarczająca do deterministycznego odtworzenia wszystkich 7 stron inicjalnego modelu [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json) (`P0–P6`), konfiguracji `MyFramework` (`copier.yml`), tenanta `hatchet-bundle`, makiety `OpenPencil/exports/real-estate-ui.op` oraz backlogu `SL-01..SL-07`.

---

### 🧭 Mapa przełożenia sekcji na strony `CASE-LLM` i artefakty `real-estate-agent`

```mermaid
flowchart LR
    S0["Sekcja 0: Metadane Unity i Copier"] --> Copier["MyFramework + hatchet-bundle Tenant rea"]
    S1["Sekcja 1: Wizja MVP vs F2 i Spis Stron"] --> P0["P0: Przewodnik po modelu page-0"]
    S2["Sekcja 2: 5 Rol 4 Systemy 9 UC 12 FN RBAC 12 BR"] --> P1["P1: Use Cases and Modules page-1"]
    S3["Sekcja 3: 11 Kontenerow C4 Sieci i Integracje"] --> P2["P2: Scope and Runtime C4 page-2"]
    S4["Sekcja 4: Encje DB DTO Enumy i Relacje"] --> P3["P3: Domain Pydantic page-4"]
    S5["Sekcja 5: Kontrakt API v2 SSE i Bledy HTTP"] --> P4["P4: API OpenAPI page-5"]
    S6["Sekcja 6: Hatchet 4 Workflowy LLM i Sekrety"] --> P5["P5: Hatchet Orchestration Topology page-3"]
    S7["Sekcja 7: Przeplyw Aktywnosci SL-01 i P7-P8"] --> P6["P6: flow-sl01-auth page-6"]
    S8["Sekcja 8: real-estate-ui R0.1-R4.6 A1.1-A1.3 S1-S5"] --> Op["OpenPencil real-estate-ui.op + apps/web"]
    S9["Sekcja 9: SL-01..SL-07 Testy N5-N9 OCI"] --> Ops["delivery_tasks.md + task ci + Quadlet"]
```

---

## 0. Metadane Projektu, Parametry `MyFramework` (`copier.yml`) i Konfiguracja `hatchet-bundle`

```yaml
unity_app:
  # --- Tożsamość aplikacji (MyFramework copier.yml v4) ---
  project_name: "Real Estate Agent"
  project_slug: "real-estate-agent"
  python_package: "real_estate_agent"
  app_prefix: "rea"
  project_description: "Multi-tenant real estate monitoring PWA (7 Polish portals <=15 RPM, TERYT pg_trgm, Hatchet orchestration, Instructor + LiteLLM Router)"
  version_baseline: "0.1.0"
  default_locale: "pl"

  # --- Porty lokalne DEV i narzędzia ---
  api_port: 8000
  web_port: 5173
  caddy_dev_port: 8080
  node_package_manager: "npm"

  # --- Motyw Tabler 1.7.5 + OpenPencil Szablon A ---
  tabler_theme_primary: "blue"   # Light: #0F62FE / Dark: #4589FF
  tabler_theme_base: "slate"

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
    tenant_dev: "real-estate-agent-dev"
    tenant_prod: "real-estate-agent-prod"
    worker_pool_name: "re-python-pool"
    global_rate_limit_key: "portal-global-rpm" # prefiks multi-app docelowo: rea:portal-global-rpm
    global_rpm_limit: 15
    event_namespace_prefix: "scan:"

  # --- Model wielodostępności i dostępu ---
  tenancy_model: "multi-tenant-rls"
  onboarding_mode: "invite-only"
  primary_client_form: "mobile-pwa"
```

---

## 1. Kontekst Biznesowy, Granice MVP vs Faza 2 i Spis Stron (`→ P0: Przewodnik po modelu`)

### 1.1 Wizja, problem biznesowy i metryki sukcesu (KPI)

* **Problem (`Dlaczego` aplikacja powstaje):** Ręczne śledzenie 7 polskich portali nieruchomości (Otodom, OLX, Gratka, Adresowo, Domplace, KupBezposrednio, Bezposrednio) generuje dziesiątki duplikatów między portalami, brak spójnej historii cen i wymaga wielokrotnego przeglądania tych samych ogłoszeń bez wsparcia mobilnego triage.
* **Rozwiązanie (`Co` aplikacja dostarcza):** Wielodostępowa aplikacja **Mobile-First PWA (`375–430 px`) + Admin App (`1440×900`)** oparta o współdzielony katalog ofert (`City-Level Ingestion <=15 RPM` na `Hatchet`), deduplikację między portalami (`{key}` + `sources[]`), normalizację ulic Polski (TERYT ULIC + `pg_trgm`), jednorazową weryfikację ofert LLM (`1x/oferta` z failoverem `MOD-01 -> MOD-02`) oraz codzienny triage jedną ręką w ~60 sekund przy **`0 RPM`**.
* **Kryteria sukcesu MVP (KPI):**
  * `KPI-01`: Triage nowych ofert, filtry, detal, Porównywarka 2-kolumnowa i ponowna wysyłka raportów działają w **`0 RPM`** przy `SLO <= 200 ms` (`BR-08`).
  * `KPI-02`: Globalny budżet pozyskiwania nie przekracza **`<=15 RPM`** (pułap `~20 RPM`), a równoczesne żądania tego samego miasta łączą się w 1 pobranie (`ConcurrencyExpression(CANCEL_NEWEST)`, `N8`).
  * `KPI-03`: **`0`** wycieków danych między przestrzeniami roboczymi (`PostgreSQL RLS` + `WorkspaceGuard`, testy `N5`/`N6`) i **`0`** ekspozycji panelu/gRPC Hatchet (`:8888`/`:7077`) przez Caddy (`N7`).
  * `KPI-04`: 100% ekranów `real-estate-ui` (`R0.1–R4.6`, `A1.1–A1.3`, `S1–S5`) przechodzi `lint_document` (`brokenNav: 0`) oraz spełnia WCAG 2.2 AA (`>=48×48 px`, kontrast `>=4.5:1` w Light i Dark).

### 1.2 Granice zakresu: MVP (Faza 1) vs Faza 2 (API-Ready) vs Poza Zakresem

| Obszar | MVP — Faza 1 (wdrażane teraz) | Faza 2 — API-Ready (scoping `workspace_id` + RLS od Dnia 0, bez UI w MVP) | Poza zakresem (Non-Goals) |
|---|---|---|---|
| **Role i dostęp** | `ROL-01` (`PlatformAdmin` `/admin`), `ROL-02` (`Owner` — Personal Workspace), dostęp wyłącznie `invite-only` (`/invite/{token}`, `72h`) | `ROL-03` (`Member` — Shared), `ROL-04` (`Doradca` — Multi-Workspace), `ROL-05` (`Viewer` — Shared), *Workspace Switcher* | Publiczna samorejestracja `/register`, logowanie społecznościowe OAuth |
| **Funkcjonalności** | `UC-01..UC-08`, `FN-01..FN-09`: IAM/PWA/Push, TERYT Polska, 3-krokowy kreator + `0 RPM` preview, Asystent Read-Only (`0 RPM`), świadomy skan + Live SSE Stepper, katalog `Nowe/Wszystkie` + `Offcanvas`, detal + `sources[]` + historia cen + triage + Shortlista + Porównywarka 2-kol., raporty HTML + *double opt-in* + `Instant/Digest`, izolowany reset historii, panel `/admin` | `UC-09`, `FN-10..FN-12`: pełnoekranowa Mapa Polski (`tabler-map.js` + OpenFreeMap + 3-stanowy Bottom Sheet), Tablica Decyzyjna (*Agreement Meter*, głosowanie `Tak/Dyskusja/Pas`, `@mention`, *Activity Feed*), Porównywarka 3. oferty + kalkulator raty, kanał `Telegram` | Płatne API portali, natywne aplikacje Swift/Kotlin (opcjonalny Capacitor/TWA w przyszłości bez przepisywania UI) |
| **Kanały dostawy** | Web Push VAPID (`pywebpush`, iOS `standalone` Soft-Prompt, cisza nocna `22:00–07:00`, `Instant/Digest`), SMTP HTML/transakcyjne, Live SSE (`Last-Event-ID`) | Opcjonalny kanał `Telegram` (`FN-12`) | SMS |

### 1.3 Mapa dokumentów SSoT (`doc_ref`)

| Ścieżka pliku w repozytorium | Rola w hierarchii SSoT | Strony `CASE-LLM` |
|---|---|---|
| `openapi.json` | 1. Jedyne źródło prawdy dla aktualnie wdrożonych tras API (generowane przez `tools/export_openapi.py`) | `P0`, `P4` |
| `requrements_real-estate-agent_for_unity_app.md` | 2. Skonsolidowany dokument wymagań, architektury v2, `Hatchet`, `real-estate-ui` (`R0.1–R4.6`, `A1.1–A1.3`, `S1–S5`) i wycinków `SL-01..SL-07` | `P0–P6` |
| `docs/real-estate-agent/arch/real-estate-agent.case.json` | 3. Wielostronicowy model komponentów (`P0–P6`, zarządzany wyłącznie przez MCP `case-llm`) | `P0–P6` |
| `OpenPencil/exports/real-estate-ui.op` | 4. Kanoniczna makieta UX (`real-estate-ui`: Szablon A + Admin App) | `P1` (`ui-phase-0`) |
| `docs/unity/case_llm_devops_v02.md` | Proces DevOps / MDAE Unity (`v0.2`) | `P0`, `P1` |
| `docs/real-estate-agent/real-estate-agent_user_guide.md` | Podręcznik E2E procesu MDAE Vertical Slice | `P0`, `P6` |

### 1.4 Spis stron modelu `real-estate-agent.case.json` (`P0–P6` + planowane `P7–P8`)

| Kod | ID strony | Nazwa strony | Profil | Kierunek | `Dlaczego` (karta `p0-card-p<n>`) | `Co` (karta `p0-card-p<n>`) | Kluczowa H1 `SL-01`? |
|---|---|---|---|---|---|---|---|
| **`P0`** | `page-0` | `P0: Przewodnik po modelu` | `component` | `LR` | Samodzielny punkt wejścia i spis treści dla recenzentów | `note-guide-p0` + 6 kart TOC `p0-card-p1..p6` z `crossReferences` | Nawigacja |
| **`P1`** | `page-1` | `P1: Use Cases & Modules (FRD)` | `component` | `LR` | Rozliczalność wymagań (RTM) i audyt RBAC przed kodowaniem | `ROL-01..05`, `SYS-01..04`, `UC-01..09`, `FN-01..12`, krawędzie RBAC, `ui-phase-0` | **Tak** |
| **`P2`** | `page-2` | `P2: Scope & Runtime C4` | `c4` | `LR` | Granice kontenerów, sieci `hatchet-net` i izolacja 2 baz PostgreSQL | `real-estate-agent` (6 kontenerów), `hatchet-bundle` (2 kontenery), 3 integracje zewnętrzne | Kontekst |
| **`P3`** | `page-4` | `P3: Domain Pydantic` | `class_diagram` | `TD` | Spójność schematu DB i ochrona przed wyciekiem pól wrażliwych (`password_hash`, `token_hash`) | Encje `<<entity>>` (`SL-01`), bezpieczne DTO `<<dto>>` (`StrictModel`), enumeracje, starter `Item*` | **Tak** |
| **`P4`** | `page-5` | `P4: API OpenAPI` | `openapi` | `LR` | Eliminacja rozjazdu dokumentacji z faktycznie wdrożonym serwerem API | Projekcja bieżącego `openapi.json` (starter `/health` + `/items*` → Reverse-Sync F5) | Auto F5 |
| **`P5`** | `page-3` | `P5: Hatchet Orchestration Topology` | `component` | `LR` | Skalowanie `1000+` tenantów w limicie `<=15 RPM`, bezstratna dostawa i failover LLM | `17` węzłów: `Hatchet Engine`, `re-python-pool`, 4 workflowy, `Instructor + LiteLLM`, sekrety `.env` | Kontekst |
| **`P6`** | `page-6` | `P6: flow-sl01-auth` | `activity` | `TD` | Weryfikacja bezpieczeństwa `invite-only`, blokad `FOR UPDATE`, `BR-09` i revokacji sesji | `41` węzłów, `50` krawędzi: 4 pasy `/auth/*`, błędy `401/403/410/422`, `token_version++` | **Tak** |
| *`P7–P8`* | *(plan)* | `P7: flow-sl03-hatchet-ingest`, `P8: flow-sl05-scan-delivery` | `activity` | `TD` | Szczegółowe DAG dla orkiestracji skanowania i trwałej dostawy powiadomień | Dodawane przyrostowo w F1 dla `SL-03` i `SL-05` | — |

---

## 2. Aktorzy, Przypadki Użycia, Moduły, RBAC/ABAC i Reguły Biznesowe (`→ P1: Use Cases & Modules`)

### 2.1 Aktorzy ludzcy (`group-31`, `actor_type: "human"`)

| ID / Kod | Etykieta | Faza | `workspace_scope` | Bariery / zakazy | `Dlaczego` | `Co` | `releases` |
|---|---|---|---|---|---|---|---|
| `row-1` / `ROL-01` | `ROL-01 Operator PlatformAdmin` | `MVP` | `platform` | Brak wglądu w prywatne notatki i komentarze (`BR-11`) | Zapewnia centralny nadzór nad `invite-only`, budżetem `<=15 RPM` i kondycją portali przy zachowaniu prywatności | Zarządza `/admin`: zaproszenia Ownerów, zdrowie 7 portali, limity, diagnostyka `preview`/`pre_sweep`/`cron_expr`, backup/restore ZIP, log audytu | `day-0, SL-01` |
| `row-2` / `ROL-02` | `ROL-02 Kupujący Owner Personal` | `MVP` | `personal` | Brak dostępu do `/admin` (`403_ADMIN_ONLY`) i trybów `preview`/`pre_sweep` | Główny odbiorca wartości MVP — sprawny codzienny triage ofert z 7 portali | Obsługuje osobisty Workspace w 4-zakładkowym PWA: profile TERYT, harmonogramy, skany z żetonów, katalog `0 RPM`, triage, Porównywarka 2-kol., Asystent Read-Only, raporty, Push/SMTP, reset | `day-0, SL-01` |
| `row-3` / `ROL-03` | `ROL-03 Współkupujący Member Shared` | `Phase 2` | `shared` | Brak edycji profili/harmonogramów, skanów, ustawień Workspace; nie może jednostronnie odrzucić faworyta partnera | Przygotowuje model RBAC Fazy 2 na wspólny zakup mieszkania bez naruszania budżetu Ownera | Przegląda katalog `0 RPM`, triage i głosowanie, komentarze `@mention`, Porównywarka, własny Push, Asystent ograniczony do filtrów `0 RPM` | `day-0` |
| `row-4` / `ROL-04` | `ROL-04 Doradca Owner Multi-Workspace` | `Phase 2` | `multi` | Brak dostępu do `/admin` (`403_ADMIN_ONLY`) | Umożliwia w Fazie 2 obsługę wielu klientów przez jednego doradcę przy pełnej izolacji RLS | Pełne prawa Ownera w wielu izolowanych Workspace (*Workspace Switcher*), zapraszanie `Viewer`, wysyłka zestawień HTML | `day-0` |
| `row-5` / `ROL-05` | `ROL-05 Klient doradcy Viewer Shared` | `Phase 2` | `shared` | Brak edycji kryteriów, skanowania, Asystenta i ustawień Workspace | Daje klientowi doradcy bezpieczny odczyt i głosowanie bez dostępu do konfiguracji kosztów | Odczyt przypisanych ofert, historii cen, Porównywarki, raportów, głosy i komentarze, własny Push | `day-0` |

### 2.2 Aktorzy systemowi (`group-31`, `actor_type: "system"`)

| ID / Kod | Etykieta | Warstwa | `Dlaczego` | `Co` | `releases` |
|---|---|---|---|---|---|
| `row-6` / `SYS-01` | `SYS-01 Hatchet Worker Pool (7 Portali <=15 RPM) + Weryfikator LLM + Redis` | `hatchet-bundle` + `apps/api/workflows` | Przejmuje ciężkie pozyskiwanie i weryfikację w tle, pilnując globalnego `<=15 RPM` i deduplikacji między tenantami | Pula `re-python-pool` (`1..N` ARM64): skan 7 portali per miasto (`CANCEL_NEWEST`), normalizacja TERYT, weryfikacja LLM `1x/oferta` (`MOD-01 -> MOD-02`), Inverted Filter Matcher, Redis 7 SSE | `day-0, SL-03, SL-05` |
| `row-7` / `SYS-02` | `SYS-02 Serwer Powiadomień Web Push VAPID / SMTP` | `apps/api` + kanały zewn. | Zapewnia niezawodne dostarczanie alertów oraz wiadomości bezpieczeństwa poza otwartą aplikacją | Web Push VAPID (deep-link, cisza nocna, `Instant/Digest`, `410 Gone`), raporty HTML (`render_report.py`), linki zaproszeń/double opt-in/resetu, test SMTP | `day-0, SL-01` |
| `row-8` / `SYS-03` | `SYS-03 Asystent Kryteriow Read-Only (Instructor + LiteLLM)` | `apps/api/llm` | Przyspiesza budowanie złożonych filtrów językiem naturalnym w `0 RPM` bez mutacji stanu ani skanowania (`BR-05`) | `module:filter_assistant` przez `service:llm-gateway` (`Instructor StrictModel` + `LiteLLM Router`): zamienia Prompt Chipy / tekst w propozycję filtrów i liczy dopasowania w PostgreSQL | `day-0, SL-06` |
| `row-9` / `SYS-04` | `SYS-04 Usługa Słowników TERYT ULIC` | `apps/api` + `PostgreSQL pg_trgm` | Zapewnia spójne nazewnictwo miast/dzielnic/ulic w całej Polsce i pilnuje limitu aktywnych miast w planie | Indeks prefiksowy `Miasto -> Dzielnica -> Ulica` (`GET /geo/suggest`, `GET /geo/cities/{id}/districts`) oparty na `pg_trgm` | `day-0` |

### 2.3 Przypadki użycia (`group-32`, `UC-01..UC-09`)

| ID / Kod | Etykieta | Faza | `slice_id` | `functions` | `business_rules` | `endpoints` (kanoniczne v2) | `test_ids` | `nfr_flags` | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|---|---|
| `row-10` / `UC-01` | `UC-01 Aktywacja konta i Web Push` | `MVP` | `SL-01, SL-05` | `F-01..F-03` | `BR-01, BR-02, BR-09, BR-11` | `/auth/invite/{token}; /auth/accept-invite; /auth/login; /auth/logout; /auth/me; /auth/password-reset/request; /auth/password-reset/confirm; /push/subscriptions; /push/preferences; /push/test` | `N5, N7, N9` | `auth_invite_only, pii_gdpr` | Zabezpiecza wejście przed samorejestracją (`N7`), chroni sesję i łączy konto z chronionym odbiorcą (`BR-09`) oraz Push | Onboarding `72h`, sesja `PyJWT` (`token_version`), 2-etapowy reset `30m`, rozdział `/admin` vs PWA, instalacja PWA, VAPID Soft-Prompt, wniosek RODO |
| `row-11` / `UC-02` | `UC-02 Profil wyszukiwania i harmonogram` | `MVP` | `SL-02` | `F-04..F-06` | `BR-03, BR-04` | `/geo/suggest; /geo/cities/{id}/districts; /workspaces/{wsId}/searches; /workspaces/{wsId}/searches/preview-count` | `N5, N8` | `rls_isolation, zero_rpm_preview` | Pozwala precyzyjnie zdefiniować kryteria i sprawdzić wyniki w `0 RPM` przed zużyciem budżetu portali | 3-krokowy kreator TERYT, podgląd `0 RPM`, harmonogram dni/godzin, pauza, soft-delete `archived_at` |
| `row-12` / `UC-03` | `UC-03 Asystent Read-Only` | `MVP` | `SL-06` | `F-07` | `BR-05` | `/workspaces/{wsId}/assistant/parse-filters` | `N5` | `readonly_0_rpm, strict_model` | Obniża próg obsługi złożonych filtrów przy pełnej kontroli użytkownika (1-tap `Zastosuj`, `0 RPM`) | Propozycje zmian filtrów lub kryteriów przez `Instructor StrictModel + LiteLLM Router` |
| `row-13` / `UC-04` | `UC-04 Skan 7 portali i SSE` | `MVP` | `SL-03, SL-05` | `F-08..F-09` | `BR-06, BR-07` | `/workspaces/{wsId}/searches/{id}/refresh; /workspaces/{wsId}/events` | `N8` | `rpm_15_cap, sse_live` | Daje świadomą kontrolę kosztu ręcznego skanowania (żetony, okno R8) i podgląd etapów na żywo | Modal kosztu (`mode=full_scan`), 4-etapowy Live SSE Stepper, praca w tle + Push deep-link |
| `row-14` / `UC-05` | `UC-05 Triage i porównanie ofert` | `MVP` | `SL-03, SL-04` | `F-10..F-11, F-13..F-15` | `BR-08, BR-12` | `/workspaces/{wsId}/listings; /workspaces/{wsId}/listings/{id}; /workspaces/{wsId}/listings/{id}/triage; /workspaces/{wsId}/listings/compare` | `N5` | `zero_rpm, dedup_sources` | Pozwala w ~60 s odsiewać oferty i porównywać faworytów bez odpytywania portali (`0 RPM`) | Skrzynka `Nowe/Wszystkie`, detal + `sources[]` + historia cen, ocena `1–5` + notatka + `mute_future`, Shortlista, Porównywarka 2-kol. |
| `row-15` / `UC-06` | `UC-06 Raporty odbiorcy i alerty` | `MVP` | `SL-06` | `F-16..F-17` | `BR-09` | `/workspaces/{wsId}/reports; /workspaces/{wsId}/email-recipients; /push/subscriptions; /push/preferences` | `N5, N9` | `double_opt_in, pii_gdpr` | Umożliwia przegląd/ponowną wysyłkę raportów (`0 RPM`) z ochroną ostatniego odbiorcy (`BR-09`) | Archiwum natywne/HTML (`iframe`), resend (`force_unmark`), odbiorcy *double opt-in* + kłódka, test SMTP, `Instant vs Digest` |
| `row-16` / `UC-07` | `UC-07 Reset historii Workspace` | `MVP` | `SL-06` | `F-18` | `BR-10` | `/workspaces/{wsId}/history/reset` | `N6` | `rls_isolation, zip_snapshot` | Pozwala wyzerować historię po zmianie kryteriów z pełną izolacją między tenantami (`N6`) i kopią ZIP | Czyszczenie widzianych/odrzuconych w `workspace_id` (`7 dni` / całość), wymóg `confirm=true`, snapshot ZIP |
| `row-17` / `UC-08` | `UC-08 Administracja platformy /admin` | `MVP` | `SL-07` | `F-21..F-22` | `BR-11` | `/admin/invitations; /admin/portals/health; /admin/rpm-budget; /admin/quotas; /admin/audit` | `N5, N7` | `admin_only, audit_append_only` | Centralny nadzór operacyjny nad dostępem, budżetem `<=15 RPM`, portalami i RODO bez wglądu w notatki | Zaproszenia Ownerów, reset/RODO, kwoty, zdrowie 7 portali, alerty `ack`, `preview`/`pre_sweep`/`cron_expr`, ZIP `restore`, audit log |
| `row-18` / `UC-09` | `UC-09 Wspólna selekcja Shared Workspace` | `Phase 2` | `F2-02` | `F-19..F-20` | — | `/workspaces; /workspaces/{wsId}/invitations; /workspaces/{wsId}/members; /workspaces/{wsId}/listings/{id}/votes; /workspaces/{wsId}/listings/{id}/comments; /workspaces/{wsId}/events` | `N5` | `phase_2, shared_workspace` | Wspólne decyzje zakupowe z rozstrzyganiem sporów i wzmiankami `@mention` | Głosowanie `Tak/Omów/Odrzuć`, klasyfikacja `Do oceny/Spór/Faworyci/Odrzucone`, wymóg uzasadnienia przy odrzuceniu faworyta partnera, Push `@mention` |

### 2.4 Moduły funkcjonalne (`group-33`, `FN-01..FN-12`) i mapowanie `UC → FN`

| ID / Kod | Etykieta | MoSCoW | Faza | `rpm` | `slice_id` | Realizowane `UC-*` | `endpoints` | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|---|
| `row-19` / `FN-01` | `FN-01 IAM & PWA` | `Must` | `MVP` | `0 RPM` | `SL-01, SL-05` | `UC-01` | `/auth/*; /push/*` | Izoluje uwierzytelnianie, sesję i Push w jednym module bezpieczeństwa H1 | `invite-only` + `BR-09`, `PyJWT` (`token_version`), guard `/admin 403`, reset `30m`, PWA, VAPID Soft-Prompt, cisza nocna, motyw |
| `row-20` / `FN-02` | `FN-02 Kryteria & TERYT` | `Must` | `MVP` | `0 RPM` | `SL-02` | `UC-02` | `/geo/suggest; /geo/cities/{id}/districts; /workspaces/{wsId}/searches*` | Łączy słownik TERYT z podglądem `0 RPM` i harmonogramem | 3-krokowy kreator, Location & Street Picker (Polska), harmonogram, soft-delete `archived_at` |
| `row-21` / `FN-03` | `FN-03 Asystent` | `Must` | `MVP` | `0 RPM` | `SL-06` | `UC-03` | `/workspaces/{wsId}/assistant/parse-filters` | Enkapsuluje Read-Only LLM bez zużycia RPM i bez mutacji (`BR-05`) | Prompt Chipy i tekst → propozycje filtrów/kryteriów (`Pydantic StrictModel`) |
| `row-22` / `FN-04` | `FN-04 Skanowanie (<=15 RPM)` | `Must` | `MVP` | `<=15 RPM` | `SL-03, SL-05` | `UC-04` | `/workspaces/{wsId}/searches/{id}/refresh; /workspaces/{wsId}/events` | Oddziela kosztowne odpytywanie portali od reszty aplikacji i daje live feedback | Modal kosztu (żetony, okno R8), 4-etapowy Live SSE Stepper, praca w tle + Push |
| `row-23` / `FN-05` | `FN-05 Katalog (0 RPM)` | `Must` | `MVP` | `0 RPM` | `SL-03` | `UC-05` | `/workspaces/{wsId}/listings; /geo/suggest` | Błyskawiczne, bezkosztowe przeglądanie ofert prosto z PostgreSQL | Inbox `Nowe/Wszystkie`, pasek rytmu, baner R8, karty 4-danowe (`sources[]`), `Offcanvas` filtrów |
| `row-24` / `FN-06` | `FN-06 Triage & Decyzja` | `Must` | `MVP` | `0 RPM` | `SL-04` | `UC-05` | `/workspaces/{wsId}/listings/{id}; .../triage; .../compare` | Zamienia listę ofert w decyzję zakupową dzięki historii cen i porównaniu | Detal oferty, tabela `sources[]`, `.timeline/.sparkline`, ocena `1–5` + notatka + `mute_future`, Shortlista, Porównywarka 2-kol. |
| `row-25` / `FN-07` | `FN-07 Raporty & Dostawa` | `Must` | `MVP` | `0 RPM` | `SL-06` | `UC-06` | `/workspaces/{wsId}/reports; .../email-recipients; /push/*` | Archiwum raportów i kontrolowana dostawa z ochroną ostatniego odbiorcy (`BR-09`) | Podgląd natywny/HTML (`iframe`), resend `force_unmark`, *double opt-in* + kłódka, `Instant/Digest` |
| `row-26` / `FN-08` | `FN-08 Higiena Workspace` | `Must` | `MVP` | `0 RPM` | `SL-06` | `UC-07` | `/workspaces/{wsId}/history/reset` | Bezpieczne zerowanie historii z pełną izolacją RLS (`N6`) i kopią ZIP | Reset widzianych/odrzuconych (`confirm=true` + serwerowy snapshot ZIP) |
| `row-27` / `FN-09` | `FN-09 Administracja /admin` | `Must` | `MVP` | `0 RPM` | `SL-07` | `UC-08` | `/admin/invitations; /admin/portals/health; /admin/rpm-budget; /admin/quotas; /admin/audit` | Funkcje operatorskie za twardą barierą `403_ADMIN_ONLY` z ochroną prywatności (`BR-11`) | Zaproszenia, reset/RODO, zdrowie 7 portali (`.tracking`), budżet `<=15 RPM`, kwoty, `preview`/`pre_sweep`/`cron_expr`, ZIP `restore`, audit |
| `row-28` / `FN-10` | `FN-10 Mapa (0 RPM)` | `Should` | `Phase 2` | `0 RPM` | `F2-01` | `UC-05` *(rozszerzenie F2)* | `/workspaces/{wsId}/listings (bbox)` | Wizualna eksploracja geograficzna w `0 RPM` bez obciążania portali | Pełnoekranowa Mapa Polski (`tabler-map.js` + OpenFreeMap) + 3-stanowy Bottom Sheet |
| `row-29` / `FN-11` | `FN-11 Współpraca` | `Should` | `Phase 2` | `0 RPM` | `F2-02` | `UC-09` | `/workspaces; .../invitations; .../members; .../votes; .../comments; .../events` | Wieloosobowa współpraca w Shared Workspace i praca doradcy z wieloma klientami | *Workspace Switcher*, zaproszenia `Member/Viewer`, Tablica Decyzyjna, *Agreement Meter*, `@mention`, *Activity Feed* |
| `row-30` / `FN-12` | `FN-12 Rozszerzenia` | `Could` | `Phase 2` | `0 RPM` | `F2-03` | `UC-06` *(rozszerzenie F2)* | — | Rozbudowa analizy finansowej i kanałów powiadomień bez komplikowania MVP | 3-kolumnowa Porównywarka + kalkulator raty hipotecznej + opcjonalny kanał `Telegram` |

### 2.5 Macierz uprawnień RBAC / ABAC (Wszystkie 35 krawędzi `Actor → UC` na `P1`)

| Aktor | `UC` | `access` | `actor_role` | `abac_guard` |
|---|---|---|---|---|
| `ROL-01` | `UC-01` | `CRDE` | `secondary` | `admin_only (/admin invites, reset, GDPR)` |
| `ROL-01` | `UC-08` | `CRUDE` | `primary` | `admin_only, privacy_no_notes` |
| `ROL-02` | `UC-01` | `CRUE` | `primary` | `self_only (user_id == sub)` |
| `ROL-02` | `UC-02` | `CRUD` | `primary` | `workspace_id, max_active_cities` |
| `ROL-02` | `UC-03` | `E` | `primary` | `readonly_strict, workspace_id` |
| `ROL-02` | `UC-04` | `RE` | `primary` | `full_scan_only, daily_tokens, quiet_r8` |
| `ROL-02` | `UC-05` | `CRU` | `primary` | `workspace_id, 0_rpm` |
| `ROL-02` | `UC-06` | `CRDE` | `primary` | `workspace_id, min_1_verified_recipient` |
| `ROL-02` | `UC-07` | `E` | `primary` | `owner_only, confirm_true, zip_snapshot` |
| `ROL-02` | `UC-09` | `CRDE` | `primary` | `phase_2, shared_workspace` |
| `ROL-03` | `UC-01` | `CRUE` | `secondary` | `self_only, phase_2` |
| `ROL-03` | `UC-03` | `E` | `secondary` | `readonly_strict, 0_rpm_filters_only, phase_2` |
| `ROL-03` | `UC-05` | `CRU` | `secondary` | `workspace_id, no_override_partner_yes, phase_2` |
| `ROL-03` | `UC-06` | `R` | `secondary` | `workspace_id, phase_2` |
| `ROL-03` | `UC-09` | `CRE` | `primary` | `shared_workspace, phase_2` |
| `ROL-04` | `UC-01` | `CRUE` | `secondary` | `self_only, multi_workspace, phase_2` |
| `ROL-04` | `UC-02` | `CRUD` | `secondary` | `multi_workspace, max_active_cities, phase_2` |
| `ROL-04` | `UC-03` | `E` | `secondary` | `readonly_strict, multi_workspace, phase_2` |
| `ROL-04` | `UC-04` | `RE` | `secondary` | `full_scan_only, daily_tokens, multi_workspace, phase_2` |
| `ROL-04` | `UC-05` | `CRU` | `secondary` | `multi_workspace, 0_rpm, phase_2` |
| `ROL-04` | `UC-06` | `CRDE` | `secondary` | `multi_workspace, min_1_verified_recipient, phase_2` |
| `ROL-04` | `UC-07` | `E` | `secondary` | `owner_only, confirm_true, multi_workspace, phase_2` |
| `ROL-04` | `UC-09` | `CRDE` | `primary` | `multi_workspace, invite_viewer, phase_2` |
| `ROL-05` | `UC-01` | `CRUE` | `secondary` | `self_only, phase_2` |
| `ROL-05` | `UC-05` | `R` | `secondary` | `assigned_listings, 0_rpm, phase_2` |
| `ROL-05` | `UC-06` | `R` | `secondary` | `workspace_id, phase_2` |
| `ROL-05` | `UC-09` | `CRE` | `secondary` | `votes_comments_only, phase_2` |
| `SYS-01` | `UC-04` | `E` | `system` | `hatchet-net, HATCHET_CLIENT_TOKEN, rpm_15_cap` |
| `SYS-01` | `UC-08` | `RE` | `system` | `hatchet-net, portal_health, preview_pre_sweep` |
| `SYS-02` | `UC-01` | `E` | `system` | `vapid_smtp, invite_reset_push` |
| `SYS-02` | `UC-04` | `E` | `system` | `vapid_push, quiet_hours` |
| `SYS-02` | `UC-06` | `E` | `system` | `smtp_double_opt_in, vapid_digest` |
| `SYS-02` | `UC-09` | `E` | `system` | `vapid_mention, phase_2` |
| `SYS-03` | `UC-03` | `E` | `system` | `readonly_strict, 0_rpm` |
| `SYS-04` | `UC-02` | `R` | `system` | `teryt_pg_trgm, 0_rpm` |

### 2.6 Rejestr Reguł Biznesowych (`BR-01..BR-12`)

| ID | Reguła normatywna | Parametr domyślny | Kto zmienia | Powiązane `UC` / `SCR` |
|---|---|---|---|---|
| **`BR-01`** | `Notification.requestPermission()` wyłącznie po jawnym kliknięciu w trybie `display: standalone` po 1. wyszukiwaniu | `soft_prompt_after_searches = 1` | Kod | `UC-01` / `SCR-13` |
| **`BR-02`** | Osobista cisza nocna Push wstrzymuje wyłącznie powiadomienia użytkownika, nigdy harmonogram `SYS-01` | `quiet_hours_default = 22:00–07:00` | `ROL-02` | `UC-01, UC-06` / `SCR-05` |
| **`BR-03`** | Limit planu zlicza unikalne miasta aktywnych (niezarchiwizowanych) profili; dzielnice/ulice TERYT kosztują `0 RPM` | `default_max_active_cities = 3` | `ROL-01` (`/admin`) | `UC-02` / `SCR-04, SCR-10` |
| **`BR-04`** | Zaawansowane pole `cron_expr` jest zastrzeżone wyłącznie dla `ROL-01` | `allow_custom_cron_for_owner = false` | Kod / `ROL-01` | `UC-02, UC-08` / `SCR-10, SCR-15` |
| **`BR-05`** | Asystent `SYS-03` działa wyłącznie Read-Only (`StrictModel`); zmiana wymaga 1-tap `Zastosuj`, brak skanowania | `assistant_readonly = true` | Kod | `UC-03` / `SCR-07` |
| **`BR-06`** | Równoległe skany tego samego miasta łączą się (`CANCEL_NEWEST`) w budżecie `<=15 RPM` (pułap `20`); `0/7` portali zwraca żeton | `portal_global_rpm = 15`, `default_daily_scans = 3` | `ROL-01` (`/admin`) | `UC-04` / `SCR-12, SCR-14` |
| **`BR-07`** | `mode` skanu podlega RBAC: `ROL-02` wyłącznie `full_scan`; `preview`/`pre_sweep` wyłącznie `ROL-01` | `owner_allowed_modes = ["full_scan"]` | Kod | `UC-04, UC-08` / `SCR-12, SCR-15` |
| **`BR-08`** | Katalog, filtry, detal, triage, Porównywarka i raporty działają lokalnie w `0 RPM` | `local_query_slo_ms <= 200` | Kod | `UC-05, UC-06` / `SCR-02..09` |
| **`BR-09`** | Każdy Workspace ma min. 1 zweryfikowanego, chronionego odbiorcę e-mail (tworzonego atomowo w `SL-01`) | `min_verified_recipients = 1` | Kod | `UC-01, UC-06` / `SCR-05` |
| **`BR-10`** | Reset historii wymaga `confirm=true`, tworzy serwerowy snapshot ZIP i nie narusza katalogu globalnego; `restore` tylko `ROL-01` | `reset_scopes = ["older_than_7d", "all"]` | Kod | `UC-07, UC-08` / `SCR-05, SCR-15` |
| **`BR-11`** | Twarda prywatność: `ROL-01` nie ma wglądu w notatki/komentarze; RODO anonimizuje dezaktywowany Workspace po 30 dniach | `invite_ttl = 72h`, `pwd_reset_ttl = 30m`, `gdpr_anonymize_days = 30` | Kod / `ROL-01` | `UC-01, UC-08` / `SCR-15` |
| **`BR-12`** | Deduplikacja 7 portali przez `{key}` + `sources[]`; karta pokazuje najniższą aktywną cenę (`+N portale`); `Wycofana` gdy `0` źródeł | `budget_min_pln = 100_000`, `touch_target_min = 48px` | Kod | `UC-02, UC-05` / `SCR-02, SCR-08` |

---

## 3. Topologia Runtime C4, Sieci i Integracje Zewnętrzne (`→ P2: Scope & Runtime C4`)

### 3.1 Kontenery i usługi zewnętrzne (`11` węzłów grafowych + `note-guide-p2`)

| ID | Etykieta | Pakiet / Warstwa | Technologia (`stack`) | Ekspozycja sieciowa | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|
| `c4-caddy` | `Caddy Reverse Proxy` | `real-estate-agent` (`edge`) | Caddy 2 (`Auto-TLS`) | Publiczne `80/443` (DEV `:8080`); **nigdy `:8888`/`:7077`** | Zapewnia HTTPS (wymagane przez PWA/Push), bezbuforowe SSE i odcięcie portów Hatchet | Reverse proxy z `flush_interval -1` dla `^/api/.+/events$` |
| `c4-web` | `MyFramework Web PWA` | `real-estate-agent` (`frontend`) | SvelteKit 2 + Svelte 5 + Tabler 1.7.5 | Tylko `internal` (`:3000`) | Lekki, instalowalny interfejs mobilny z typowaniem OpenAPI | 4-zakładkowe PWA (Szablon A) + `/admin`, SDK `@hey-api/openapi-ts`, `ResourceStream` SSE |
| `c4-api` | `MyFramework API (domain_api_facade)` | `real-estate-agent` (`backend`) | FastAPI + Pydantic v2 + `CRUDRouter` | `internal` + `hatchet-net` (`:8000`) | Centralizuje autoryzację, RLS i OpenAPI, oddzielając szybkie żądania od pracy w tle | `/auth/*`, `WorkspaceGuard`, RLS `workspace_id`, gRPC push do Hatchet, Asystent Read-Only `0 RPM` |
| `c4-worker` | `Python Worker Pool (re-python-pool, 1..N ARM64)` | `real-estate-agent` (`worker`) | Python 3.12 + `hatchet-sdk` (`Containerfile.api`) | `internal` + `hatchet-net` | Odciąża HTTP od skanowania/LLM/dostawy i skaluje wykonawców poziomo (`1..N`) | Wykonuje 4 workflowy Hatchet, współdzieli `AsyncSQLAlchemyRepository` i `RedisStreamsEventBroker` z `c4-api` |
| `c4-pg` | `PostgreSQL 16` | `real-estate-agent` (`data`) | `postgres:16-alpine` (`pg_trgm`, RLS, Alembic) | Tylko `internal` (`:5432`) | Transakcyjne SSoT domeny z izolacją tenantów i indeksem ulic, odseparowane od kolejek Hatchet | Baza `real_estate_agent` z politykami RLS i indeksami GIN `pg_trgm` |
| `c4-redis` | `Redis 7 Streams (SSE)` | `real-estate-agent` (`data`) | `redis:7-alpine` (`--appendonly yes`) | Tylko `internal` (`:6379`) | Natychmiastowe aktualizacje na żywo bez utraty zdarzeń po zerwaniu zasięgu | Strumienie `events:workspace:{wsId}` (`Last-Event-ID`) i lekkie metryki |
| `c4-hatchet` | `Hatchet Engine (hatchet-bundle: UI :8888 Tailscale, gRPC :7077)` | `hatchet-bundle` (`platform`) | `hatchet-lite` Go (`linux/arm64`) | UI `:8888` Tailscale/localhost; gRPC `:7077` `hatchet-net` | Trwałe crony, globalny limit `<=15 RPM`, coalescing i `@durable_task` bez własnego brokera | Silnik orkiestracji w `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` |
| `c4-hatchet-pg` | `PostgreSQL 16 (hatchet-bundle: hatchet SKIP LOCKED)` | `hatchet-bundle` (`platform-data`) | `postgres:16-alpine` (`TZ=UTC`) | Tylko `hatchet-internal` | Zapobiega wpływowi zapytań kolejkowych `SKIP LOCKED` na bazę domenową RLS | Dedykowana instancja PostgreSQL 16 (`UTC`) wyłącznie dla stanów Hatchet |
| `c4-portals` | `7 Portali Ogloszeniowych` | `external` | HTTPS (Otodom, OLX, Gratka, Adresowo, Domplace, KupBezposrednio, Bezposrednio) | Egress z `c4-worker` | Źródło surowych ofert nieruchomości w całej Polsce | Pobierane zbiorczo na poziomie miasta w budżecie `<=15 RPM` |
| `c4-llm` | `LLM Provider + Fallback` | `external` | 2 niezależni dostawcy API LLM (`MOD-01`, `MOD-02`) | Egress z `c4-worker` i `c4-api` | Ustrukturyzowana ekstrakcja cech (`1x/oferta`) i Asystent z odpornością na awarię 1 dostawcy | Automatyczny failover `MOD-01 -> MOD-02` przy `429`/`5xx`/timeout |
| `c4-notify` | `Web Push VAPID & SMTP` | `external` | APNs/FCM (`pywebpush`) + SMTP | Egress z `c4-worker` i `c4-api` | Dostarcza alerty ofertowe i e-maile bezpieczeństwa poza otwartą aplikacją | Web Push z deep-linkami oraz raporty HTML, zaproszenia `72h` i reset `30m` |

### 3.2 Relacje runtime (15 krawędzi na `P2`)

* **Synchroniczne (`sync_arrow`):** `c4-caddy -> c4-web` (`SSR / PWA / static`), `c4-caddy -> c4-api` (`REST JSON + SSE /api/*`), `c4-web -> c4-api` (`Typed SDK + SSE ResourceStream`), `c4-api -> c4-pg` (`AsyncSQLAlchemy + RLS + pg_trgm`), `c4-hatchet -> c4-hatchet-pg` (`SKIP LOCKED UTC`), `c4-worker -> c4-portals` (`City-Level <=15 RPM`), `c4-worker -> c4-llm` (`1x/offer Instructor + LiteLLM`), `c4-api -> c4-llm` (`Filter Assistant 0 RPM`), `c4-worker -> c4-pg` (`upsert CanonicalListing + Inverted Filter Matcher`).
* **Asynchroniczne (`async_arrow`):** `c4-api -> c4-redis` (`RedisStreamsEventBroker Last-Event-ID`), `c4-api -> c4-notify` (`SMTP invites/reset`), `c4-api -> c4-hatchet` (`hatchet-net gRPC :7077 push`), `c4-hatchet -> c4-worker` (`gRPC fair dispatch`), `c4-worker -> c4-redis` (`XADD SSE events`), `c4-worker -> c4-notify` (`delivery-dispatch VAPID + SMTP`).
* **Cross-references:** `c4-hatchet` → `P5/ht-engine`, `c4-worker` → `P5/ht-worker`.

---

## 4. Model Danych Domenowych, Encje `<<entity>>`, Bezpieczne DTO `<<dto>>` i Relacje (`→ P3: Domain Pydantic`)

### 4.1 Klasy bazowe i enumeracje

| Klasa | Stereotyp | Pola / Wartości | `Dlaczego` | `Co` |
|---|---|---|---|---|
| `StrictModel` | `<<base>>` | `extra="forbid"`, `str_strip_whitespace=True` | Chroni wszystkie kontrakty API przed literówkami JSON i wstrzykiwaniem nadmiarowych pól | Bazowy model Pydantic v2 wszystkich DTO |
| `AuditFields` | `<<base>>` | `id: UUID`, `created_at: datetime`, `updated_at: datetime` | Spójne klucze UUID i ślad czasowy we wszystkich tabelach bez powielania kodu | Mixin metadanych uzupełniany przez repozytorium/`CRUDRouter` |
| `WorkspaceRole` | `<<enum>>` | `OWNER`, `MEMBER`, `VIEWER` | Oddziela uprawnienia lokalne w przestrzeni od globalnej roli `PlatformAdmin` (`ROL-01`) | Enumeracja ról członkostwa w Workspace |
| `InvitationStatus` | `<<enum>>` | `pending`, `accepted`, `revoked`, `expired` | Jednoznaczna maszyna stanów zaproszeń dla obsługi `410 Gone` | Enumeracja cyklu życia zaproszenia |
| `ItemStatus` | `<<enum>>` | `draft`, `published`, `archived` | Deterministyczny zbiór stanów dla startera referencyjnego Dnia 0 | Enumeracja startera `MyFramework` (`Item*`) |

### 4.2 Encje bazodanowe (`<<entity>>` — `SL-01` na `P3` + encje domenowe `SL-02..SL-07`)

| Encja | Tabela DB | RLS `workspace_id`? | `slice_id` | Kluczowe pola i ograniczenia | Pola wrażliwe (zakaz w DTO) | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|
| `User` | `users` | Nie (globalna) | `SL-01` | `id PK`, `email UK`, `password_hash`, `display_name`, `locale`, `is_platform_admin`, `is_active`, `token_version: int = 1`, `email_verified_at` | `password_hash`, `token_version` | Logowanie `invite-only`, rozdział `/admin` i natychmiastowa revokacja sesji (`D-SL01-2`) | Konto użytkownika z hashem `pwdlib[argon2]` i wersją tokenu |
| `Workspace` | `workspaces` | Tak (`id`) | `SL-01` | `id PK`, `slug UK`, `name`, `kind (personal/shared)`, `accent_color`, `anonymize_after (30d)` | — | Twarda granica izolacji multi-tenant (RLS) i retencji RODO | Przestrzeń robocza użytkownika lub zespołu |
| `WorkspaceMember` | `workspace_members` | Tak | `SL-01` | `id PK`, `workspace_id FK`, `user_id FK`, `role: WorkspaceRole`, `notification_prefs: JSON`, `joined_at` | — | Wiąże użytkownika z przestrzenią i przypisuje mu lokalną rolę | Członkostwo i preferencje powiadomień `Instant/Digest` |
| `Invitation` | `invitations` | Opcjonalne (`null` w MVP) | `SL-01` | `id PK`, `email`, `workspace_id: UUID \| None FK`, `role`, `status`, `token_hash UK (SHA-256)`, `invited_by FK`, `expires_at (72h)`, `accepted_at` | `token_hash` | Zamknięty onboarding `invite-only` (`D-SL01-1`): `null` w MVP (nowy Personal Workspace), wypełnione w F2 | Jednorazowe zaproszenie `72h` z blokadą `FOR UPDATE` |
| `EmailRecipient` | `email_recipients` | Tak | `SL-01, SL-06` | `id PK`, `workspace_id FK`, `email`, `UK(workspace_id, email)`, `is_protected: bool`, `verified_at`, `opt_in_token_hash` | `opt_in_token_hash` | Spełnia `BR-09` od momentu aktywacji konta (`D-SL01-3`, kłódka ostatniego odbiorcy) | Chroniony i dodatkowi odbiorcy raportów e-mail (*double opt-in*) |
| `PasswordResetToken` | `password_reset_tokens` | Nie | `SL-01` | `id PK`, `user_id FK`, `token_hash UK (SHA-256)`, `expires_at (30m)`, `used_at` | `token_hash` | Bezpieczny 2-etapowy reset hasła bez jawnych tokenów w bazie | Jednorazowy token resetu `30m` inkrementujący `token_version++` |
| `GeoCity`, `GeoDistrict`, `GeoStreet` | `geo_cities`, `geo_districts`, `geo_streets` | Nie (słownik) | `SL-02` | `teryt_simc UK`, `slug UK`, `teryt_ulic`, `street_norm` (indeks GIN `pg_trgm`), `ingestion_tier (Hot/Warm/Cold)` | — | Normalizacja adresów z 7 portali i podpowiedzi `<50 ms` w całej Polsce | Słownik geograficzny GUS TERYT SIMC/ULIC |
| `SearchProfile`, `TenantQuota` | `saved_searches`, `tenant_quotas` | Tak | `SL-02` | `location_targets[]`, `budget_max`, `min_area_m2`, `rooms`, `days[]`, `run_time`, `cron_expr (Admin)`, `archived_at`, `max_active_cities`, `max_manual_scans_day` | — | Definiuje kryteria wyszukiwania, harmonogram i limity planu (`BR-03`, `BR-04`) | Profile wyszukiwania i kwoty przestrzeni roboczej |
| `CanonicalListing`, `ListingSource`, `ListingPriceHistory` | `canonical_listings`, `listing_sources`, `listing_price_history` | Nie (katalog współdzielony) | `SL-03` | `canonical_key UK`, `property_type`, `city_id FK`, `district_norm`, `street_norm`, `current_price_pln`, `area_m2`, `rooms`, `floor_info`, `elevator_status`, `quality_flags`, `sources[]` | — | Współdzielony katalog `City-Level` eliminujący wielokrotne skrapowanie tego samego miasta i duplikaty (`BR-12`) | Zdeduplikowana oferta, lista źródeł per portal i oś historii cen |
| `WorkspaceListingState` | `workspace_listing_states` | Tak | `SL-03, SL-04` | `UK(workspace_id, canonical_listing_id)`, `triage_status`, `rating (1..5)`, `note`, `mute_future` | Prywatna `note` (zakaz dla `ROL-01`, `BR-11`) | Izoluje oceny, notatki i odrzucenia każdego tenanta od katalogu globalnego (`N5`, `N6`) | Stan triage oferty w konkretnym Workspace |
| `ScanRun`, `PushSubscription`, `DeliveryJob` | `scan_runs`, `push_subscriptions`, `delivery_jobs` | Tak | `SL-05` | `mode`, `stage (1..4)`, `portal_statuses[7]`, `token_charged`; `endpoint UK`, `p256dh`, `auth_secret`, `is_standalone_pwa`, `revoked_at` | `p256dh`, `auth_secret` | Śledzenie skanów SSE, bezpieczna dostawa Web Push RFC 8291 i sprzątanie `410 Gone` (`N9`) | Historia skanów, subskrypcje urządzeń VAPID i zadania dostawy |
| `ReportSnapshot`, `AuditLog`, `PortalHealthCheck` | `user_reports`, `audit_logs`, `portal_health_checks` | `user_reports`: Tak; `audit/health`: Admin | `SL-06, SL-07` | `html_snapshot`, `best_deal_key`, `delivery_status`; append-only `actor_id`, `action`, `payload`; `portal_slug`, `status`, `latency_ms` | — | Ponowna wysyłka raportów w `0 RPM` oraz rozliczalny nadzór `/admin` | Archiwum raportów HTML, niezmienny log audytu i metryki 7 portali |

### 4.3 Publiczne DTO `<<dto>>` (`SL-01` na `P3` + starter `Item*` + DTO workflowów `SL-03/05/06`)

* **`SL-01` IAM DTO (wszystkie dziedziczą z `StrictModel`, zero pól hashy):** `InvitePreviewResponse`, `AcceptInviteRequest`, `LoginRequest`, `PasswordResetRequest`, `PasswordResetConfirmRequest`, `AuthMeResponse`.
* **Starter `MyFramework` (`day-0`):** `ItemCreate`, `ItemPatch`, `ItemResponse`, `ItemEvent`.
* **Kontrakty workflowów Hatchet i LLM (`SL-03/05/06`):** `CityScanInput`, `DeliveryInput`, `VerifiedListingResult`, `FilterProposalStrictModel`.

### 4.4 Kluczowe decyzje modelowe (`D-SL01-1..D-SL01-4`) i relacje na `P3`

* **`D-SL01-1`:** `Invitation 0..* --> 0..1 Workspace` (`workspace_id=None` dla nowego Ownera w MVP; wypełnione w Fazie 2).
* **`D-SL01-2`:** `User.token_version: int` (natychmiastowa revokacja cookie `PyJWT` przy `password-reset/confirm`, `logout-all` i dezaktywacji RODO).
* **`D-SL01-3`:** `EmailRecipient 1..* --> 1 Workspace` (kompozycja, pierwszy chroniony odbiorca `BR-09` tworzony atomowo w `SL-01`).
* **`D-SL01-4`:** ścisłe rozdzielenie `<<entity>>` (dziedziczą z `AuditFields`) vs `<<dto>>` (dziedziczą z `StrictModel`, zero `password_hash`/`token_hash`).

---

## 5. Kontrakt API OpenAPI 3.1 i Strumienie SSE (`→ P4: API OpenAPI`)

> Stan bieżący w `openapi.json`: starter `MyFramework` (`GET /health`, CRUD `/items*`, SSE `/items/events`). Po każdym wycinku `SL-01..SL-07` uruchamiany jest `task contract:export` → `task contract:sync` → Reverse-Sync `P4` (`import_artifact(format="openapi")`).

### 5.1 Kanoniczna macierz grup tras v2 (`architektura_real-estate-agent.md` §6)

| Grupa / Tag | Kluczowe operacje | `slice_id` | Guard / Mechanizm | Kody błędów | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|
| **`System`** | `GET /health` | `day-0` | Publiczne wewn. | — | Healthcheck Podman/Quadlet/Caddy | Status gotowości API (`HealthResponse` od `SL-01` F3) |
| **`Auth`** (`/auth`) | `GET /invite/{token}`, `POST /accept-invite`, `POST /login`, `POST /logout`, `GET /me`, `POST /password-reset/request`, `POST /password-reset/confirm` | `SL-01` | Cookie `HttpOnly PyJWT` (`tv`) + Argon2id + `FOR UPDATE` (brak `/register`) | `401, 410, 422, 429` | Zamknięty onboarding `72h`, bezpieczna sesja SSR/SSE i revokacja | Pełny cykl tożsamości `invite-only` z atomowym `BR-09` |
| **`Geo`** (`/geo`) | `GET /suggest?q=...&city_id=...`, `GET /cities/{id}/districts` | `SL-02` | `WorkspaceGuard` + `pg_trgm` | `401, 422` | Spójne adresy w całej Polsce w `<50 ms` (`0 RPM`) | Autouzupełnianie `Miasto / Dzielnica / Ulica` TERYT |
| **`Push`** (`/push`) | `GET /vapid-public-key`, `POST/GET/DELETE /subscriptions`, `PATCH /preferences`, `POST /subscriptions/{id}/test` | `SL-05` | `WorkspaceGuard` + `pywebpush` | `401, 404, 422` | Konfiguracja powiadomień urządzeń i ciszy nocnej | Rejestracja VAPID, reguły `Instant/Digest`, testowy Push |
| **`Workspaces`** (`/workspaces`) | `GET/POST /workspaces`, `GET/POST/DELETE /workspaces/{wsId}/invitations`, `GET/PATCH/DELETE /workspaces/{wsId}/members` | `SL-01` / F2 | `WorkspaceGuard` + RLS | `401, 403, 409, 422` | Izolacja multi-tenant od Dnia 0 i gotowość na Fazę 2 | Zarządzanie przestrzeniami, członkami i zaproszeniami |
| **`Searches`** (`/workspaces/{wsId}/searches`) | CRUD (`location_targets[]`), `POST /preview-count` (`<100 ms`), `POST /{id}/refresh` (`200` cache / `202` SSE), soft-delete `archived_at` | `SL-02, SL-05` | `CRUDRouter` + `ETag` + `QuotaGuard` | `401, 403_CITY_QUOTA, 403_SCAN_QUOTA, 409_R8_WINDOW, 422` | Zarządzanie profilami i świadomy start skanu z limitem miast/żetonów | Profile wyszukiwania, podgląd `0 RPM` i wyzwalanie `city-ingest` |
| **`Listings`** (`/workspaces/{wsId}/listings`) | `GET /` (filtry + `bbox` + `X-Total-Count`), `GET /{id}`, `PATCH /{id}/triage`, `GET /compare` *(F2: `/votes`, `/comments`)* | `SL-03, SL-04` | `TenantScopedRepository` + RLS | `401, 403, 404, 422` | Codzienny triage i Porównywarka w `0 RPM` | Katalog ofert, `sources[]`, historia cen, ocena `1–5`, Shortlista |
| **`Assistant`** (`/workspaces/{wsId}/assistant`) | `POST /parse-filters` | `SL-06` | Synchroniczny `filter_assistant` (`Instructor + LiteLLM`) | `401, 403_CITY_QUOTA, 422` | Propozycje filtrów językiem naturalnym w `0 RPM` bez mutacji (`BR-05`) | Zweryfikowany JSON filtrów + licznik dopasowań w PG |
| **`Reports & Hygiene`** (`/workspaces/{wsId}/...`) | `/reports` (natywne/HTML + `/resend` `force_unmark`), `/email-recipients` (UUID + *double opt-in*), `POST /history/reset` (`confirm=true`) | `SL-06` | `CRUDRouter` + RLS + ZIP snapshot | `401, 403, 409_LAST_RECIPIENT, 422` | Archiwum raportów `0 RPM`, ochrona `BR-09` i izolowany reset `N6` | Raporty, odbiorcy SMTP i bezpieczny reset historii Workspace |
| **`Events SSE`** (`/workspaces/{wsId}/events`) | `GET /workspaces/{wsId}/events` (`Last-Event-ID`) | `SL-05` | `RedisStreamsEventBroker` + Caddy `flush_interval -1` | `401, 403` | Live Stepper skanowania i natychmiastowe dopasowania | Zdarzenia: `listing_matched`, `price_drop`, `scan_stage`, `heartbeat` |
| **`Admin`** (`/admin`) | `POST /invitations`, `GET /portals/health`, `GET /rpm-budget`, `GET/PATCH /quotas`, `GET/POST /alerts/{id}/ack`, `POST /backups/{id}/restore`, `GET /audit` | `SL-07` | `require_role(PLATFORM_ADMIN)` | `401, 403_ADMIN_ONLY, 422` | Nadzór operacyjny platformy bez dostępu do prywatnych notatek (`BR-11`) | Panel `/admin` (`SCR-14`, `SCR-15`) |

### 5.2 Katalog kodów błędów domenowych i reakcji UI (Tabler 1.7.5)

* `401 Unauthorized` → przekierowanie `/login?next={url}` + `.toast`.
* `403_ADMIN_ONLY` → blokada wejścia na `/admin` dla ról innych niż `ROL-01`.
* `403_MODE_FORBIDDEN` → odrzucenie `preview`/`pre_sweep` dla `ROL-02`/`ROL-04`.
* `403_CITY_QUOTA` → inline błąd z licznikiem aktywnych miast (`3/3`).
* `403_SCAN_QUOTA` → modal `.modal-status.bg-warning` z `next_run_at` i powrotem do `0 RPM`.
* `409_R8_WINDOW` → blokada startu skanu + `.alert` z odliczaniem końca okna ciszy R8.
* `409_LAST_RECIPIENT` → kłódka ostatniego odbiorcy + instrukcja dodania nowego przed usunięciem (`BR-09`).
* `410_INVITE_EXPIRED` → stan `.empty` na `SCR-01` z prośbą o nowy link od `ROL-01`.
* `422_VALIDATION` → `parseFastApiError()` podświetla `.is-invalid`, pokazuje `.invalid-feedback` i przenosi fokus.
* `503_PORTAL_DEGRADED` → status `Partial` w `SCR-12` (`ROL-02`) oraz czerwony blok `.tracking` + alert w `SCR-14` (`ROL-01`).

---

## 6. Orkiestracja `Hatchet`, Pula Workerów, Brama LLM i Sekrety (`→ P5: Hatchet Orchestration Topology`)

### 6.1 Połączenie z `hatchet-bundle`

* **Platforma:** `C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle` (`hatchet-lite` UI `:8888` przez `hatchet-tailscale`/localhost + gRPC `:7077` w `hatchet-net`, dedykowany `hatchet-postgres` w `UTC`).
* **Pula workerów:** `worker:re-python-pool` (`1..N` replik ARM64 ze wspólnego obrazu `infra/Containerfile.api`), rejestrująca globalny limit `portal-global-rpm = 15/min`.

### 6.2 Cztery workflowy `Hatchet` (`ht-wf-*`)

| ID | Nazwa workflowu | Wyzwalacz | `RateLimit` / `ConcurrencyExpression` | `@durable_task` / `aio_sleep_for` | `StrictInput` | Błędy / niezmiennik | `slice_id` | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|---|
| `ht-wf-scheduler` | `global-ingest-scheduler` | `on_crons=["*/15 * * * *"]` | Strażnik okna ciszy R8 (`0 RPM`) | Nie | — | Log + następny cykl | `SL-03` | Automatyczne odświeżanie miast `Hot/Warm/Cold` przy poszanowaniu ciszy R8 | Odczytuje należne pary `(city_slug, property_type)` z PG i wyzwala `city-ingest` przez `aio_run_no_wait` |
| `ht-wf-city-ingest` | `city-ingest` | `on_events=["scan:city:requested"]` | `RateLimit(portal-global-rpm <=15/min)`, `CANCEL_NEWEST` per `city_slug:property_type` | Nie | `CityScanInput` | Zwrot żetonu przy `0/7` portali (`BR-06`), tryby `preview`/`pre_sweep` `0 LLM` (`BR-07`) | `SL-03, SL-05` | Chroni portale przed blokadą i łączy równoczesne skany wielu tenantów w 1 pobranie | Pobiera 7 portali, normalizuje `street_norm` TERYT, woła `listing_verifier` `1x`, robi upsert + Inverted Filter Matcher + Redis SSE |
| `ht-wf-health` | `portal-health-probe` | `on_crons` | 7 równoległych sond | Nie | — | Zapisuje status błędu i alert | `SL-03, SL-07` | Wykrywa blokady portali zanim użytkownicy stracą żetony | Sonduje 7 portali i zapisuje wyniki w `portal_health_checks` dla `/admin` |
| `ht-wf-delivery` | `delivery-dispatch` | `on_events` (z `city-ingest`) | `GROUP_ROUND_ROBIN` per `workspace_id` | **Tak** (`ctx.aio_sleep_for` w ciszy nocnej = `0` slotów) | `DeliveryInput` | `410 Gone -> push_subscriptions.revoked_at=now()` (`N9`) | `SL-05, SL-06` | Sprawiedliwa dostawa dla `1000+` tenantów bez blokowania workerów w nocy | Wysyła Web Push VAPID (deep-link) oraz digesty SMTP |

### 6.3 Moduły LLM (`ht-prompt-*`) i Brama `service:llm-gateway` (`Instructor + LiteLLM Router`)

| ID | Moduł (`artifact`) | Tryb | Narzędzia OS/browser | `StrictModel` | Koszt | `slice_id` | `Dlaczego` | `Co` |
|---|---|---|---|---|---|---|---|---|
| `ht-prompt-verify` | `apps/api/src/real_estate_agent/llm/listing_verifier.py` | Async z `city-ingest` (`full_scan`) | **BRAK** | `VerifiedListingResult` | `1x/oferta` (nowa/zmieniona) | `SL-03` | Ujednolica piętro, windę, ulicę i flagi jakości z 7 portali (testowane w `pytest`) | Ekstrahuje ustrukturyzowane pola ogłoszenia |
| `ht-prompt-assist` | `apps/api/src/real_estate_agent/llm/filter_assistant.py` | Sync z `POST /workspaces/{wsId}/assistant/parse-filters` | **BRAK** | `FilterProposalStrictModel` | **`0 RPM`** | `SL-06` | Naturalne filtrowanie bez mutacji stanu ani skanowania (`BR-05`) | Zwraca zwalidowaną propozycję filtrów do 1-tap `Zastosuj` |

* **Failover (`MOD-01 -> MOD-02`):** `ht-model-main` (`provider:main`) → automatyczny failover na niezależnego `ht-model-fb` (`provider:fb1`) przy `429` / `5xx` / timeout.

### 6.4 Sekrety (`.env` `chmod 600` — wyłącznie nazwy zmiennych)

* `ht-secret-hatchet`: `HATCHET_CLIENT_TOKEN` (używany przez `rea-api`, `rea-worker` i weryfikowany przez `ht-engine` w `hatchet-net`).
* `ht-secret-llm`: `LLM_MAIN_MODEL`, `LLM_MAIN_API_KEY`, `LLM_FB1_MODEL`, `LLM_FB1_API_KEY`.
* Sekrety aplikacji w `.env` (`chmod 600`): `JWT_SECRET_KEY`, `DATABASE_URL`, `VAPID_PRIVATE_KEY`, `VAPID_PUBLIC_KEY`, `SMTP_*`.

---

## 7. Przepływ Aktywności UML 2.5 dla `SL-01` (`→ P6: flow-sl01-auth`) oraz Planowane `P7–P8`

### 7.1 Struktura DAG `P6` (`41` węzłów, `50` krawędzi, `0` cykli SCC)

* **Start (`initial_state`):** `sl01-start` (`Start: wejście /auth/*`) → **Bramka wejściowa (`ellipse`):** `sl01-entry-choice` (`Wybór operacji /auth/* (brak /register - N7)`).
* **Pas 1 (`sl01-grp-invite` — Aktywacja `invite-only`, TTL `72h`, `FOR UPDATE`, `BR-09`):**
  `GET /auth/invite/{token}` (`SHA-256`, `pending`, `72h`) → `[Token ważny?]` → Nie: `410 Gone` → `sl01-end`; Tak: `POST /auth/accept-invite` (`StrictModel`) → `[Hasło poprawne?]` → Nie: `422 ValidationError` (`parseFastApiError + fokus T1.2`) → `sl01-end`; Tak: `PG Tx: SELECT Invitation FOR UPDATE` → `[Token nadal pending?]` → Nie: `410 Gone (Rollback wyścig/wygasł)` → `sl01-end`; Tak: `PG Tx Commit: Argon2 + User(tv=1) + Workspace(jeśli null) + Member + EmailRecipient(BR-09) + Invitation(accepted)` → `API: PyJWT cookie HttpOnly; Secure; SameSite=Lax` → `[User.is_platform_admin?]` → `ROL-01: /admin` lub `ROL-02: /offers` → `sl01-end`.
* **Pas 2 (`sl01-grp-login` — Logowanie i sesja `PyJWT`):**
  `POST /auth/login` (`Argon2` + `User.is_active`) → `[Hasło OK i is_active=true?]` → Nie: jednolity `401 Unauthorized (bez enumeracji)` → `sl01-end`; Tak: `API: PyJWT cookie (sub, ws_id, is_admin, tv)` → `[User.is_platform_admin?]` → `ROL-01: /admin` vs `ROL-02: /offers` → `sl01-end`.
* **Pas 3 (`sl01-grp-reset` — 2-etapowy reset hasła, TTL `30 min`, `SMTP SYS-02`):**
  Etap 1: `POST /auth/password-reset/request` (`rate-limit` + `Token 30m` + `SMTP SYS-02`) → zawsze `200 OK (brak enumeracji)` → `sl01-end`.  
  Etap 2: `POST /auth/password-reset/confirm` (`StrictModel` + `PG Tx FOR UPDATE`) → `[Token 30m unused i hasło OK?]` → Nie (token): `410 Gone`; Nie (hasło): `422 ValidationError`; Tak: `PG Tx Commit: Argon2 + token_version++ + used_at=now() -> 200 /login` → `sl01-end`.
* **Pas 4 (`sl01-grp-session` — Aktywna sesja, RLS i Guard `/admin`):**
  `WorkspaceGuard` (podpis, `exp`, `is_active`, `claims.tv == User.token_version`) → `[Sesja ważna?]` → Nie: `401 -> /login?next={url}` → `sl01-end`; Tak: `Typ żądania sesyjnego` → (a) `GET /auth/me + SET LOCAL app.current_workspace_id -> 200`, (b) `POST /auth/logout` (czyść cookie, opcjonalnie `tv++` → `204`), (c) `/admin` → `[is_platform_admin=true?]` → Nie: `403_ADMIN_ONLY (N5/N7)` / Tak: `200 AdminShell` → `sl01-end`.

### 7.2 Planowane strony przepływów (`P7–P8`)

* **`P7: flow-sl03-hatchet-ingest` (`activity`, `SL-03`):** harmonogram `R8 (0 RPM)` → fan-out `Hot/Warm/Cold` → `city-ingest` (`RateLimit <=15 RPM`, `CANCEL_NEWEST`) → `0/7` zwrot żetonu (`BR-06`) / `preview` `0 LLM` (`BR-07`) → `listing_verifier` (`MOD-01 -> MOD-02`) → `Inverted Filter Matcher` → `Redis SSE`.
* **`P8: flow-sl05-scan-delivery` (`activity`, `SL-05`):** ręczny skan (`full_scan`) → `Live Stepper SSE` (`Last-Event-ID`) → `delivery-dispatch` (`@durable_task`, `GROUP_ROUND_ROBIN`, `ctx.aio_sleep_for` w ciszy nocnej, `410 Gone -> revoked_at` `N9`).

---

## 8. Specyfikacja UX `real-estate-ui` (`→ OpenPencil/exports/real-estate-ui.op` & `apps/web/`)

### 8.1 Założenia architektoniczne `real-estate-ui` (2 aplikacje w jednym pliku `.op`)

* **Kanoniczna makieta:** [OpenPencil/exports/real-estate-ui.op](file:///c:/GitHub/_space_Antigravity/real-estate-agent/OpenPencil/exports/real-estate-ui.op) (Faza 0 DONE: `779` węzłów, `brokenNav: 0`, MCP `openpencil-live` na `http://localhost:3100/`).
* **1) Mobile-First PWA (`Owner`, Szablon A — `szablon-a-bottom-tab`):**
  * **4 zakładki `TabBar` (`390 × 83`: `49` pasek + `34` `HomeIndicator`):** `Oferty` · `Shortlista` · `Wyszukiwania` · `Więcej`.
  * **Ramka i siatka:** `390 × 844 pt`, siatka `8 pt`, marginesy `16 pt`, cele dotykowe `>=48×48 pt`, `viewport-fit=cover`, `env(safe-area-inset-bottom)`.
  * **Drill-down:** maks. 3 poziomy na zakładkę (`Lista → Szczegóły → Edycja`); `hide_tabbar_on_edit: true` na `Triage` (`R1.5`) i `Kreator` (`R3.2`).
  * **Warstwy i interakcje:** `TabBar/<Ekran>/<Komponent>`, `events.onTap`: `replace` (zakładki), `push` (drill-down), `pop` (powrót), `toast` (potwierdzenia).
* **2) Admin App (`/admin`, wyłącznie `ROL-01` — osobny region `Admin/*` na tej samej kanwie):**
  * **Layout:** desktop-first `1440 × 900 pt` + wariant awaryjny `390 × 844 pt`; **bez `TabBar`**, własny `AdminShell` (sidebar + topbar), nawigacja `Operacje` (`SCR-14`) · `Zarządzanie` (`SCR-15`).
* **Współdzielony Design System (Light/Dark) i Service Worker:**
  * Tokeny z `OpenPencil/templates/szablon-a-design.md`: `$primary` (`#0F62FE` Light / `#4589FF` Dark), `$surface`, `$text`, `$outline`, kontrast `>=4.5:1`, komponenty master (`StatusBar`, `HomeIndicator`, `TopAppBar`, `TabBar`, `ListRow`, `Card`, `Chip`, `EmptyState`, `Skeleton`, `Snackbar`).
  * `apps/web/src/service-worker.ts`: bezwzględny bypass cache dla `/api/*` oraz SSE (`text/event-stream`), obsługa zdarzeń `push` i `notificationclick` (deep-link).

### 8.2 Graf nawigacji `real-estate-ui` (MVP)

```mermaid
flowchart TD
    AuthInvite["R0.1 / SCR-01: Invite Login Reset"] -->|"ROL-02 Sesja SSR"| ShellPwa["PWA Shell: 4 Zakladki TabBar"]
    AuthInvite -->|"ROL-01 Sesja SSR"| AdminShell["AdminShell: /admin bez TabBar"]

    ShellPwa --> R11["R1.1 / SCR-02: Oferty Inbox-Zero"]
    ShellPwa --> R21["R2.1 / SCR-03: Shortlista 3 podzakladki"]
    ShellPwa --> R31["R3.1 / SCR-04: Wyszukiwania i Harmonogramy"]
    ShellPwa --> R41["R4.1 / SCR-05: Wiecej Raporty Push SMTP Reset"]

    R11 --> R12["R1.2 / SCR-06: Offcanvas Filtrow 0 RPM"]
    R11 --> R13["R1.3 / SCR-07: Asystent Prompt Chips"]
    R11 --> R14["R1.4 / SCR-08: Detal Oferty sources os cen"]
    R14 --> R15["R1.5 / SCR-08: Triage Edit bez TabBar"]
    R11 --> R16["R1.6 / SCR-11: Raport Karty HTML iframe"]

    R21 --> R14
    R21 --> R22["R2.2 / SCR-09: Porownywarka 2-Kolumnowa"]

    R31 --> R32["R3.2 / SCR-10: Kreator 3-Krokowy bez TabBar"]
    R32 --> R33["R3.3 / SCR-10: Location Street Picker TERYT"]
    R31 --> R34["R3.4 / SCR-12: Modal Kosztu Skanu"]
    R34 --> R35["R3.5 / SCR-12: Live Stepper SSE 4 etapy"]
    R31 --> R13

    R41 --> R42["R4.2 / SCR-05: Push Urzadzenia Cisza Instant Digest"]
    R41 --> R43["R4.3 / SCR-05: Archiwum Raportow Resend"]
    R41 --> R44["R4.4 / SCR-05: Odbiorcy SMTP double opt-in klodka"]
    R41 --> R45["R4.5 / SCR-05: Reset Historii Destructive"]
    R41 --> R46["R4.6 / SCR-13: Soft-Prompt Web Push iOS"]

    AdminShell --> A11["A1.1 / SCR-14: /admin Operacje 7 Portali Alerty RPM"]
    AdminShell --> A12["A1.2 / SCR-15: /admin Zarzadzanie Zaproszenia Kwoty Audyt"]
    A12 --> A13["A1.3 / SCR-15: Modal Restore RODO Destructive"]
```

### 8.3 Kompletna mapa ekranów (`R0.1–R4.6`, `A1.1–A1.3`) i stanów UX (`S1–S5`)

| ID UI | `SCR` | Zakładka / Shell | Typ / Trasa | `UC` / `FN` | `slice_id` | Kluczowe elementy Tabler 1.7.5 i kryteria akceptacji | 5 Stanów UX (`Loading` / `Empty` / `Error` / `Destructive`) |
|---|---|---|---|---|---|---|---|
| **`R0.1`** | `SCR-01` | Auth (bez `TabBar`) | full `/invite/[token]`, `/login`, `/reset` | `UC-01` / `FN-01` | `SL-01` | Centrowana `.card`, formularz hasła, `.btn-loading`, link resetu `30m` | `Loading`: `.btn-loading` · `Error`: `410` (wygasły token), `422` (`parseFastApiError()` + fokus), `401` bez enumeracji |
| **`R1.1`** | `SCR-02` | Oferty (Tab 1) | root `/offers` | `UC-05` / `FN-05` | `SL-03` | Pasek rytmu (`⚡ 2/3`), baner R8, karta wydania `HTML ↗`, chipy `Nowe/Wszystkie/Spadki`, karty 4-danowe (`+N portale`), akcje `>=48×48` | `S1` Loading (3 szkielety `.placeholder-glow`) · `S2` Empty (*Inbox Zero* + CTA) |
| **`R1.2`** | `SCR-06` | Oferty | overlay `.offcanvas-bottom` / `-end` | `UC-05` / `FN-05` | `SL-03` | Typ, TERYT chipy, cena, `m²`, pokoje, portale, rynek, „Ukryj odrzucone”, wyszukiwarka (`0 RPM`) | `Empty`: `0 ofert` + przycisk `Wyczyść filtry` |
| **`R1.3`** | `SCR-07` | Oferty / Wyszukiwania | overlay `.offcanvas-bottom` + `.chat` | `UC-03` / `FN-03` | `SL-06` | Prompt Chips, tekst/dyktowanie, karta `StrictModel` + licznik `0 RPM` + 1-tap `Zastosuj` | `Loading`: `.text-shimmer` · `Error`: `403_CITY_QUOTA` / `422` bez mutacji |
| **`R1.4`** | `SCR-08` | Oferty | drill `.modal-fullscreen-sm-down` | `UC-05` / `FN-06` | `SL-04` | `.carousel` zdjęć, `.datagrid`, tabela `sources[]`, `.timeline` + `.sparkline`, CTA `Otwórz ogłoszenie ↗` | `Loading`: `.placeholder-glow` · `Error`: `404` · Fallback: chipy brakujących danych |
| **`R1.5`** | `SCR-08` | Oferty | drill/edit (bez `TabBar`) | `UC-05` / `FN-06` | `SL-04` | `.nav-segmented` statusu, ocena `1–5`, notatka, `mute_future`, `toast` po zapisie | `Error`: `422` · Powrót `pop` po zapisie |
| **`R1.6`** | `SCR-11` | Oferty / Więcej | drill `.modal-fullscreen-sm-down` | `UC-06` / `FN-07` | `SL-06` | Przełącznik `Karty / HTML (iframe)`, karta `Najlepsza okazja cenowa`, CTA `Wyślij` | `Loading`: `.placeholder-glow` · `Error`: niezweryfikowany odbiorca zablokowany |
| **`R2.1`** | `SCR-03` | Shortlista (Tab 2) | root `/shortlist` | `UC-05` / `FN-06` | `SL-04` | `.nav-tabs` (`Ulubione` / `Kontakt i Wizyty` / `Odrzucone`), karty kompaktowe, badge `Wycofana`, CTA `Porównaj (2)` | `S1` Loading · `S2` Empty per zakładka · `Error`: `<2` oferty do porównania |
| **`R2.2`** | `SCR-09` | Shortlista | drill `.modal-fullscreen-sm-down` | `UC-05` / `FN-06` | `SL-04` | 2 kolumny, przypięty nagłówek ceny, zielone podświetlenie lepszej wartości, zero scrolla poziomego | `Empty`: `<2` oferty wybrane |
| **`R3.1`** | `SCR-04` | Wyszukiwania (Tab 3) | root `/searches` | `UC-02, UC-04` / `FN-02, FN-04` | `SL-02` | Karty profili, licznik `2/3 miast` i `⚡ 2/3`, `.form-switch`, `next_run_at`, blokada R8, `Skanuj teraz` | `S1` Loading · `S2` Empty + CTA `Utwórz 1. wyszukiwanie` · `Destructive`: archiwizacja `archived_at` |
| **`R3.2`** | `SCR-10` | Wyszukiwania | drill/edit (bez `TabBar`) | `UC-02` / `FN-02` | `SL-02` | `.steps` 3 kroki: (1) typ + TERYT, (2) budżet `1.9m` + parametry, (3) licznik `0 RPM` + harmonogram | `Error`: `422` (`parseFastApiError()` + fokus) |
| **`R3.3`** | `SCR-10` | Wyszukiwania | overlay full-screen | `UC-02` / `FN-02` | `SL-02` | Location & Street Picker (Polska): kategorie `🏙️`/`📍`/`🛣️`, chipy `.tag-list` | `S3` Error: `403_CITY_QUOTA` z licznikiem miast |
| **`R3.4`** | `SCR-12` | Wyszukiwania | modal `.modal-sm` | `UC-04` / `FN-04` | `SL-05` | Świeżość miasta, `~2–4 min`, koszt `1 żetonu`, informacja o coalescing | `Error`: `409_R8_WINDOW` / `403_SCAN_QUOTA` → powrót do `0 RPM` |
| **`R3.5`** | `SCR-12` | Wyszukiwania | banner `.steps` | `UC-04` / `FN-04` | `SL-05` | 4 etapy SSE (`Kolejka → Pre-sweep → Weryfikacja LLM → Raport`), `.status-dot-animated`, `Działaj w tle + Push` | `Error`: `503_PORTAL_DEGRADED` (`Partial`), auto-reconnect `Last-Event-ID` |
| **`R4.1`** | `SCR-05` | Więcej (Tab 4) | root `/more` | `UC-01, UC-06, UC-07` / `FN-01, FN-07, FN-08` | `SL-06` | Sekcje: Web Push, Archiwum raportów, Odbiorcy SMTP, Motyw, Reset historii, Wniosek RODO | `S1` Loading |
| **`R4.2`** | `SCR-05` | Więcej | drill | `UC-01` / `FN-01` | `SL-05` | Lista urządzeń, `Wyślij testowy Push`, cisza nocna `22:00–07:00`, macierz `Instant/Digest` | `Error`: stan `denied` → instrukcja odblokowania w OS |
| **`R4.3`** | `SCR-05` | Więcej | drill | `UC-06` / `FN-07` | `SL-06` | Archiwum raportów (badge `Wysłany/Niewysłany`), modal resend + `force_unmark` (`0 RPM`) | `S2` Empty: brak raportów |
| **`R4.4`** | `SCR-05` | Więcej | drill | `UC-06` / `FN-07` | `SL-06` | Odbiorcy *double opt-in*, kłódka ostatniego adresu, `Wyślij e-mail testowy`, dziennik SMTP | `S3` Error: `409_LAST_RECIPIENT` (`BR-09`) |
| **`R4.5`** | `SCR-05` | Więcej | destructive modal | `UC-07` / `FN-08` | `SL-06` | `.modal-status.bg-danger`, zakres `7 dni` / `Cała historia`, checkbox `confirm=true`, info o ZIP | `S4` Destructive (`422` bez `confirm=true`, `.toast` po resecie) |
| **`R4.6`** | `SCR-13` | Więcej / Oferty | modal / karta | `UC-01` / `FN-01` | `SL-05` | Soft-Prompt Web Push (`Włącz powiadomienia` / `Może później`), instrukcja iOS `standalone` | Stan `denied`: ukryty CTA + instrukcja OS |
| **`A1.1`** | `SCR-14` | Admin (`AdminShell`) | admin root `/admin` | `UC-08` / `FN-09` | `SL-07` | Desktop `1440×900` + `390×844`: kondycja 7 portali (`.tracking`), alerty `ack` + `Ponów skan`, budżet `<=15 RPM`, aktywne miasta | `S5`: Empty (brak alertów) / Error (`403_ADMIN_ONLY` dla innych ról) |
| **`A1.2`** | `SCR-15` | Admin (`AdminShell`) | admin root `/admin/ops` | `UC-08` / `FN-09` | `SL-07` | Zaproszenia `Owner`, awaryjny reset, RODO, kwoty, tryby `preview`/`pre_sweep`/`cron_expr`, ZIP `backups`, append-only `GET /audit` | `Loading` · `Error`: `403_ADMIN_ONLY` |
| **`A1.3`** | `SCR-15` | Admin (`AdminShell`) | destructive modal | `UC-08` / `FN-09` | `SL-07` | `.modal-status.bg-danger` + `confirm=true` dla `POST /backups/{id}/restore` i dezaktywacji RODO | `Destructive` + zapis w logu audytu |
| **`S1–S5`** | — | Globalne warianty stanów | state (`duplicate_node`) | Wszystkie | `SL-01..07` | `S1` Loading, `S2` Empty, `S3` Error (`422/409/403/410`), `S4` Destructive, `S5` Admin Empty/`403` + weryfikacja Dark Mode (`T6.5`) | Pełne pokrycie 5 stanów UX na makiecie `.op` |

### 8.4 Backlog faz UX (`T0.1–T8.3`) i mitygacje `OpenPencil`

* **Fazy:** `Phase 0 Fundament` (**✅ DONE**, `779` węzłów w `real-estate-ui.op`) → `Phase 1 Auth (T1.1–T1.2)` → `Phase 2 Oferty (T2.1–T2.6)` → `Phase 3 Shortlista (T3.1–T3.2)` → `Phase 4 Wyszukiwania (T4.1–T4.5)` → `Phase 5 Więcej (T5.1–T5.6)` → `Phase 5b Admin App (T5b.1–T5b.4)` → `Phase 6 Stany UX & Dark Mode (T6.1–T6.5)` → `Phase 7 Interakcje events.onTap (T7.1–T7.4)` → `Phase 8 Audyt lint_document + zrzuty (T8.1–T8.3)`.
* **Kluczowe mitygacje OpenPencil:** `height: "fit_content"` w `ListRow` (zapas ~30% na polskie etykiety), brak `\n` w domyślnych wartościach `text_area`, `fill: []` dla `StatusBar`/`TopAppBar`/`HomeIndicator` (brak `invisible-container`), osobny region `Admin/*` bez `TabBar` i `lint_document` per region.

---

## 9. Plan Wycinków Vertical Slice (`SL-01..SL-07`), Testy Bezpieczeństwa (`N5–N9`), Sizing OCI i Luki `[NO DATA]`

### 9.1 Kolejność pionowych wycinków (plan; bieżący status wyłącznie w `delivery/slices.yaml` / `docs/STATUS.md`)

> **SSoT postępu:** jedynym źródłem bieżącego statusu wycinków, bramek `H1–H3` i budżetu jest `delivery/slices.yaml` (generowany raport: `docs/STATUS.md` przez `task status`). Poniższa tabela opisuje wyłącznie zakres i kryteria `DONE`.

| Wycinek | Zakres (`UC` / `FN`) | Ekrany `real-estate-ui` | Warstwa `Hatchet` / `LLM` | Kryterium DONE |
|---|---|---|---|---|
| **Dzień 0 + 0b** | SSoT `openapi.json`, `CASE-LLM P0–P6` (`152` węzły `Dlaczego/Co`), `hatchet-bundle` (`:8888`/`:7077`), `Taskfile` (`docs:check`), CI, szkielety `workflows/` + `llm/` | `Phase 0` (`779` węzłów `.op`) | `hatchet-bundle` uruchomiony lokalnie | `task ci` + `docs:check` PASS |
| **`SL-01a`** | Auth `invite-only`: preview, accept, login, me, `WorkspaceGuard`, PG 16 + Alembic + RLS, `EmailRecipient` `BR-09` (`UC-01`, `FN-01`) | `R0.1` (`SCR-01`) + shell PWA | Brak (czysty `MyFramework` + SMTP) | Aktywacja `72h`, logowanie `PyJWT`, izolacja RLS, zielone `N5` |
| **`SL-01b`** | Auth sesja: logout, 2-etapowy reset hasła `30m` (`tv++`), `AdminShell` (`UC-01`, `FN-01`) | `R0.1` (`/reset-password`) + `AdminShell` | Brak (czysty `MyFramework` + SMTP) | Reset `30m` (`tv++`), `403_ADMIN_ONLY`, zielone pełne `N7` |
| **`SL-02`** | Słownik Polski TERYT (`pg_trgm`) + `SearchProfile` CRUD + `0 RPM` preview (`UC-02`, `FN-02`) | `R3.1`, `R3.2`, `R3.3` | Brak (`0 RPM` PostgreSQL) | Kreator Polska, `403_CITY_QUOTA`, Reverse-Sync `P3`/`P4` |
| **`SL-03`** | Ingest City-Level `Hatchet` + `rea-python-pool` + `listing_verifier` + Matcher + Katalog `0 RPM` (`UC-04/05`, `FN-04/05`) | `R1.1`, `R1.2`, `S1–S3` | `global-ingest-scheduler`, `city-ingest`, `portal-health-probe`, `listing_verifier` (`MOD-01->02`) | Obieg E2E: `API -> Hatchet -> Worker -> PG -> Redis SSE -> PWA`, zielone `N8` |
| **`SL-04`** | Detal oferty, `sources[]`, historia cen, Triage, Shortlista, Porównywarka 2-kol. (`UC-05`, `FN-06`) | `R1.4`, `R1.5`, `R2.1`, `R2.2` | Brak (`0 RPM`) | Triage `1–5` + `mute_future`, `Wycofana`, Porównywarka `390×844` |
| **`SL-05`** | Świadomy skan Live SSE + `CANCEL_NEWEST` + `delivery-dispatch` (`durable_task`, VAPID Push) (`UC-01/04`, `FN-01/04`) | `R3.4`, `R3.5`, `R4.2`, `R4.6` | `delivery-dispatch` (`GROUP_ROUND_ROBIN`, `aio_sleep_for`) + `pywebpush` | Live Stepper SSE (`flush_interval -1`), zielone `N8` i `N9` |
| **`SL-06`** | Asystent Read-Only (`Instructor + LiteLLM`) + Raporty HTML/SMTP + Higiena Workspace (`UC-03/06/07`, `FN-03/07/08`) | `R1.3`, `R1.6`, `R4.1`, `R4.3`, `R4.4`, `R4.5`, `S4` | Synchroniczny `filter_assistant` (`0 RPM`, `StrictModel`) | Testy `N6`, `409_LAST_RECIPIENT`, `BR-05` |
| **`SL-07`** | Panel `/admin` (`ROL-01`) + Wdrożenie OCI ARM64 (`Quadlet` + `pyinfra`) (`UC-08`, `FN-09`) | `A1.1`, `A1.2`, `A1.3`, `S5` | Monitoring `portal_health_checks` + produkcyjne `hatchet-bundle` | `403_ADMIN_ONLY`, `BR-11`, backup obu baz PG, wdrożenie OCI po Bramce H3 |

### 9.2 Deterministyczne testy bezpieczeństwa i NFR (`N5–N9`)

* **`N5` (Cross-Tenant Read & SSE):** odczyt ofert/raportów/SSE cudzego Workspace → `403/404`; wejście `ROL-02` na `/admin` → `403_ADMIN_ONLY`.
* **`N6` (Cross-Tenant Reset):** reset historii Workspace A nie zmienia wierszy Workspace B ani `canonical_listings`.
* **`N7` (Invite-Only, Revocation & Private Ops):** brak `/auth/register`; wygasły/użyty/wyścigowy token → `410`; revokacja sesji po `password-reset/confirm` (`token_version++`) lub `is_active=false` → `401`; Hatchet `:8888`/`:7077` niedostępne przez Caddy.
* **`N8` (RPM Budget & Coalescing):** przekroczenie `max_active_cities` / `max_manual_scans_day` → `403/429`; 5 równoczesnych odświeżeń tego samego miasta wyzwala 1 pobranie (`CANCEL_NEWEST`); globalny `RateLimit <=15 RPM`.
* **`N9` (Web Push Lifecycle):** `410 Gone` ustawia `push_subscriptions.revoked_at=now()`; cisza nocna odkłada wysyłkę przez `ctx.aio_sleep_for` przy `0` zajętych slotach workera.

### 9.3 Sizing OCI ARM64 (`Quadlet` + `pyinfra` — szablony lokalne, zero wykonania na OCI bez H3)

* **Docelowy VPS:** OCI Ampere ARM64 `2 OCPU / 12 GB RAM` (komfortowo mieści oba pakiety z zapasem >5 GB RAM: `hatchet-postgres` `1G` + `hatchet-lite` `1.5G` + `hatchet-tailscale` `256M` + `rea-postgres` `1G` + `rea-redis` `256M` + `rea-api` `1G` + `rea-worker@1` `768M` + `rea-web` `512M` + `rea-caddy` `256M` ≈ `6.5 GB` limitów / ~`2–3 GB` realnego RSS).
* **Pre-deploy backup (`backup_all.py`):** obowiązkowy zrzut `rea-postgres` oraz `hatchet-postgres` (`pg_dump | zstd + age`, retencja 14 kopii).

### 9.4 Otwarte decyzje przed wdrożeniem produkcyjnym (`[NO DATA]`)

| ID | Brakująca decyzja (`[NO DATA]`) | Wpływ na slice | Status |
|---|---|---|---|
| `OPEN-01` | Wybór produkcyjnego dostawcy SMTP (SPF/DKIM/DMARC + obsługa odbić) | `SL-01` (zaproszenia, reset), `SL-06` (raporty) | `[NO DATA]` |
| `OPEN-02` | Konkretne modele i 2 niezależni dostawcy LLM (`MOD-01` główny + `MOD-02` fallback) | `SL-03`, `SL-06` | `DECIDED: MOD-01=openai/gpt-4o-mini; MOD-02=anthropic/claude-3-5-haiku-20241022` |
| `OPEN-03` | Docelowa liczba początkowych zaproszonych przestrzeni i bazowe kwoty (`max_active_cities` / `max_manual_scans_day`) | `SL-02`, `SL-07` | `[NO DATA]` |

---

## 10. Status Weryfikacji Inicjalnego Modelu `CASE-LLM` i Bramki CI

Dla tego dokumentu inicjalny 7-stronicowy model [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json) jest już wygenerowany i zweryfikowany:
* **Rewizja SHA-256:** `b37fc4b55cba55ede684bad3d6b050500d792ee3f02487ddb333932f642691f4` (`activePageId: "page-0"`).
* **Bramka `task docs:check` ([tools/check_case_docs.py](file:///c:/GitHub/_space_Antigravity/real-estate-agent/tools/check_case_docs.py)):** **PASS** (`7` stron `P0–P6`, `152` węzły, `100% Dlaczego / Co`, `0` potrójnych backticków, `0` cykli SCC, `0` brakujących `doc_ref`).
* **Bramki `task ci`:** `ruff check` (`0`), `pytest` + `Schemathesis` (`17/17`), `svelte-check` (`0 errors, 0 warnings`), `vite build` (`PASS`).
* **Następny krok projektowy:** formalne `APPROVE` człowieka na **Bramce H1 dla `SL-01`**, po którym startuje Faza 2 (`OpenPencil` `R0.1`) i Faza 3–4 (`SL-01` `/auth/*` + Alembic RLS).

---

### 📚 Źródła

* [requrements_template_for_unity_app.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/requrements_template_for_unity_app.md)
* [docs/real-estate-agent/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json)
* [docs/unity/case_llm_devops_v02.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/unity/case_llm_devops_v02.md)
* [docs/real-estate-agent/real-estate-agent_user_guide.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent/real-estate-agent_user_guide.md)
* [AGENTS.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/AGENTS.md)
* [tools/check_case_docs.py](file:///c:/GitHub/_space_Antigravity/real-estate-agent/tools/check_case_docs.py)
