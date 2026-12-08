# Architektura docelowa — `real-estate-agent v2` (Multi-User Mobile PWA: `MyFramework` + Hermes Agent)

Wersja: `v2.3` · Status: **Architektura docelowa (zsynchronizowana z `SL-01` H1 i `real-estate-agent.case.json`)** · Data: `2026-12-08`

Oznaczenia statusu faktów (zgodnie ze standardem `DOC-03` w [implementation-rules.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/implementation-rules.md)):
* `[VERIFIED: source]` — fakt potwierdzony w plikach repozytoriów `MyFramework` lub `hermes-bundle`.
* `[DECISION]` — decyzja produktowa potwierdzona przez właściciela (`2026-11-30`).
* `[ASSUMPTION]` — jawne założenie architektoniczne wymagające weryfikacji.
* `[NO DATA]` — brak decyzji lub specyfikacji w dostarczonych materiałach.

---

### 1. Cel, potwierdzone wymagania i podział odpowiedzialności

Celem jest zaprojektowanie docelowej architektury systemu **`real-estate-agent v2`** obsługującego **wielu końcowych użytkowników w modelu Mobile-First PWA** (lub opcjonalnie opakowanego w Capacitor/TWA na bazie tego samego frontu `MyFramework`), z backendem domenowym realizowanym przez nową wersję profilu `real-estate-agent` w **Hermes Agent (`v0.23.x`)**.

#### Potwierdzone sterowniki architektoniczne (`[DECISION]`)
1. **Mobile-First PWA na `MyFramework` (Szablon A + `AdminShell`):** klient mobilny (SvelteKit 2 + Tabler 1.7.5 + Service Worker + `manifest.webmanifest`) w zatwierdzonym wariancie **Szablon A** (4 zakładki Bottom Tab Bar: `Oferty` · `Shortlista` · `Wyszukiwania` · `Więcej`) oraz osobny desktop-first `AdminShell` (`/admin`, `ROL-01`) — modelowane w `OpenPencil/exports/real-estate-ui.op`.
2. **Cała Polska (miasta, dzielnice, ulice):** znormalizowany słownik geograficzny (TERYT SIMC/ULIC + indeksy `pg_trgm`) oraz dopasowanie po mieście, dzielnicy i nazwie ulicy.
3. **Model kont `invite-only`:** brak otwartej rejestracji; konta i członkostwa w przestrzeniach roboczych tworzone wyłącznie przez jednorazowe, wygasające zaproszenia (`invitations`).
4. **Natywny `WebPush` (VAPID):** pełny potok subskrypcji wielourządzeniowych (iOS Safari `standalone` + Android Chrome + Desktop) w `service-worker.ts` oraz wysyłki `pywebpush` z obsługą wygasania (`404/410 Gone`), ciszy nocnej i deep-linków.
5. **Darmowy budżet ekstraktora (`~20 RPM`, bez płatnego API na tym etapie):** wymusza **City-Level Ingestion** (pobieranie portali wyłącznie na poziomie unikalnych aktywnych miast, nigdy per ulica), **RPM Budget Governor (Token Bucket `<=15 RPM`)**, **tiering miast (`Hot/Warm/Cold`)**, **coalescing w Redis 7** oraz **kwoty aktywnych miast** (`max_active_cities`) spójne z modelem `invite-only`.

#### Podział ról: `MyFramework` vs Hermes Agent

| Warstwa / Odpowiedzialność | Właściciel | Uzasadnienie `[VERIFIED]` |
|---|---|---|
| Mobile-First PWA (SvelteKit 2 + Tabler 1.7.5 + `tabler-map.js` + Service Worker Web Push) | **`MyFramework` (`apps/web`)** | Gotowy SSR, PWA, 5 stanów UX, `@hey-api/openapi-ts`, `ResourceStream` SSE, opcja późniejszego opakowania Capacitor/TWA `[VERIFIED: MyFramework_user_guide_v3.md]`. |
| Fasada `domain_api_facade`, auth `invite-only`, RBAC, Web Push (VAPID), SSE, `Inverted Filter Matcher`, kwoty | **`MyFramework` (`apps/api`)** | Natywny FastAPI `CRUDRouter`, `PyJWT` cookie `HttpOnly` + `pwdlib[argon2]`, `route_dependencies`, `RedisStreamsEventBroker`, `Schemathesis` `[VERIFIED: MyFramework_developer_guide_v3.md]`. |
| Źródło prawdy (*Source of Truth*) + słownik miast/ulic Polski (`pg_trgm`) + RLS | **PostgreSQL 16 w stosie `MyFramework`** | Natywny w `MyFramework` (`AsyncSQLAlchemyRepository` + Alembic + Quadlet); eliminuje blokady SQLite między kontenerami i zapewnia RLS + szybkie autouzupełnianie ulic. |
| Globalne pozyskiwanie ofert (City-Level, budżet `<=15 RPM`) + weryfikacja LLM (1×/oferta) | **Hermes Agent (`profiles/real-estate-agent v2`)** | Orkiestracja `no_agent` (`orchestration_script`, `ORC-01`), skill `real-estate-monitor v5` z providerem i fallbackiem (`MOD-01/02`, `TLS-03`). |
| Parsowanie zapytań naturalnych (Asystent filtrów) + opcjonalny kanał Telegram | **Hermes Agent (`profiles/real-estate-agent v2`)** | Tryb read-only (tekst -> JSON walidowany przez Pydantic `StrictModel` w `MyFramework API`). |
| Panel operatorski instancji Hermesa (`:9119`) | **Hermes Dashboard za Tailscale Serve** | Wyłącznie prywatny dostęp operatora w tailnecie `[VERIFIED: compose.yaml, ADR-001-klient-iphone.md]`. |

---

### 2. Architektura docelowa (To-Be): `MyFramework` Mobile PWA + Hermes Agent

#### 2.1. Diagram kontekstowy (C4 Level 1)

```mermaid
flowchart LR
    MobileUsers["Uzytkownicy koncowi (Mobile PWA iOS / Android + Desktop)"] -->|"HTTPS + SSE + Invite Links"| CaddyProxy["Caddy Reverse Proxy (Auto-TLS + SSE flush)"]
    Operator["Operator platformy"] -->|"Tailscale Serve (Prywatny Tailnet)"| HermesDash["Hermes Dashboard :9119"]
    CaddyProxy -->|"SSR / PWA / Service Worker"| MyFwWeb["MyFramework Web (SvelteKit 2 + Tabler 1.7.5 PWA)"]
    CaddyProxy -->|"REST JSON + SSE (/api/*)"| MyFwApi["MyFramework API (FastAPI domain_api_facade)"]
    MyFwWeb -->|"SSR Fetch (Cookie HttpOnly)"| MyFwApi
    MyFwApi -->|"Web Push (VAPID / pywebpush)"| PushServices["Uslugi Push Przegladarek (APNs / FCM / Mozilla)"]
    PushServices -->|"Powiadomienia na ekran blokady"| MobileUsers
    MyFwApi <-->|"Internal Integration API (siec app-net)"| HermesAgent["Hermes Agent v0.23 (profil real-estate-agent v2)"]
    HermesAgent -->|"City-Level Collect (Token Bucket <=15 RPM)"| Portals["7 Portali Ogloszeniowych (Polska)"]
    HermesAgent -->|"Weryfikacja 1x/oferta + Asystent"| LlmProvider["Dostawca LLM + Fallback (MOD-01 / MOD-02)"]
    MyFwApi -->|"Digest / Double Opt-In / Zaproszenia"| SmtpProvider["Serwer SMTP (E-mail)"]
    HermesAgent -.->|"Opcjonalne alerty / czat"| TelegramApi["Telegram Bot API"]
```

#### 2.2. Diagram komponentów — 3 płaszczyzny, Słownik Polski i Budżet RPM (C4 Level 2)

```mermaid
flowchart TB
    subgraph ClientLayer["Warstwa Klienta (MyFramework Mobile-First PWA)"]
        SvelteUi["Widoki Mobile PWA (Szablon A + AdminShell + Location Picker)"]
        SseClient["ResourceStream (EventSource + Last-Event-ID)"]
        SwPwa["Service Worker (Static Cache, Bypass /api/* i SSE, Push + Deep-Link)"]
    end

    subgraph ApiLayer["Warstwa API (MyFramework API - FastAPI domain_api_facade)"]
        AuthGuard["Invite-Only Auth (Cookie HttpOnly PyJWT + Argon2id) + WorkspaceGuard"]
        QuotaMw["Tenant Quota (max_active_cities) & Redis Coalescing Guard"]
        CrudRouters["CRUDRouter + TenantScopedRepository (/workspaces/*)"]
        GeoLookup["Geo & Street Autocomplete Service (TERYT + pg_trgm)"]
        InternalApi["Internal Ingestion Router (/internal/ingestion/*)"]
        MatcherSvc["Inverted Filter Matcher (Miasto + Dzielnica + Ulica norm, bez LLM)"]
        NotifyWorker["Delivery Worker (Web Push VAPID + SMTP Digest + Quiet Hours)"]
        SseBroker["RedisStreamsEventBroker (EventBroker Protocol)"]
    end

    subgraph DataLayer["Warstwa Danych i Zdarzen"]
        PgDb["PostgreSQL 16 (Alembic + RLS + pg_trgm + opc. PostGIS)"]
        RedisBus["Redis 7 (Streams SSE + Coalescing Locks + RPM Metrics)"]
        ReportStore["Magazyn Raportow HTML"]
    end

    subgraph HermesLayer["Hermes Agent v0.23 (profil real-estate-agent v2)"]
        FlowRunner["orchestration_script (re_flows.py, no_agent ORC-01)"]
        RpmGov["RPM Budget Governor (Token Bucket <=15 RPM + Hot/Warm/Cold Cities)"]
        Collector["City-Level Portal Collector + Street Normalizer"]
        LlmVerifier["Hermes LLM Verifier (real-estate-monitor v5, 1x/oferta, TLS-03)"]
        FilterAssistant["Hermes Filter Assistant (read-only tekst -> JSON filtrow)"]
    end

    SvelteUi --> AuthGuard
    SseClient --> AuthGuard
    SwPwa -.->|"Subskrypcja VAPID"| AuthGuard
    AuthGuard --> QuotaMw --> CrudRouters
    AuthGuard --> GeoLookup --> PgDb
    CrudRouters --> PgDb
    CrudRouters --> SseBroker
    CrudRouters -->|"Parsowanie zapytania (read-only)"| FilterAssistant

    FlowRunner -->|"1. Pobierz priorytetowa liste aktywnych miast"| InternalApi
    FlowRunner --> RpmGov --> Collector
    Collector -->|"2. Tylko nowe/zmienione kandydaty"| LlmVerifier
    LlmVerifier -->|"3. Idempotentny upsert (ORC-04)"| InternalApi
    InternalApi --> PgDb
    InternalApi --> MatcherSvc
    MatcherSvc --> PgDb
    MatcherSvc -->|"Zdarzenia per workspace"| SseBroker
    SseBroker <--> RedisBus
    MatcherSvc --> NotifyWorker
    NotifyWorker --> ReportStore
```

#### 2.3. Strategia pracy w darmowym limicie `~20 RPM` dla całej Polski (Kluczowy Mechanizm)

Rozszerzenie na **inne miasta Polski i ulice** przy zachowaniu **darmowego limitu ekstraktora (`~20 RPM`)** jest wykonalne bez błędów `HTTP 429` wyłącznie dzięki czterem mechanizmom współpracującym ze sobą:

1. **City-Level Ingestion (nigdy po ulicy na portalu!):**
   * Niezależnie od tego, czy 30 użytkowników szuka mieszkań w 15 różnych dzielnicach i na 40 ulicach Krakowa, Hermes pobiera listy ogłoszeń **na poziomie unikalnej pary `(city_slug, property_type)`** (czyli 1 zestaw zapytań dla `Kraków / mieszkania`).
   * Filtrowanie po dzielnicy, osiedlu i konkretnej ulicy (`street_norm`) wykonuje w **100% lokalnie `Inverted Filter Matcher`** w PostgreSQL (`<50 ms`, `0` dodatkowych żądań HTTP i `0` tokenów LLM).
2. **RPM Budget Governor (Token Bucket + Tiering miast `Hot / Warm / Cold`):**
   * `re_flows.py` wymusza sztywny limit tempa **`<= 15 RPM`** (z 25% buforem bezpieczeństwa pod limit `~20 RPM`) oraz automatyczny exponential backoff przy `HTTP 429` (z zapisem stanu w `portal_health_checks`).
   * `MyFramework API` w endpointzie `GET /internal/ingestion/active-scope` zwraca listę aktywnych `(city_slug, property_type)` posortowaną wg **priorytetu (Weighted Round-Robin)**:
     * **Hot** (miasta z `>=3` aktywnymi wyszukiwaniami lub wymuszonym odświeżeniem): cel odświeżania co `45–60 min`,
     * **Warm** (miasta z `1–2` aktywnymi wyszukiwaniami): cel odświeżania co `90–120 min`,
     * **Cold** (rzadkie miasta z kadencją wyłącznie `daily`/`weekly`): skan `2×/dobę` (rano przed porannym digestem i wieczorem).
   * Dzięki temu nawet przy `10–15` aktywnych miastach Polski system pracuje płynnie i przewidywalnie w budżecie darmowym, bez dławienia portali.
3. **Lokalna normalizacja ulic bez LLM (`street_norm` + `pg_trgm`):**
   * Kolektor i `MyFramework API` stosują wspólną, deterministyczną normalizację nazw ulic (usunięcie prefiksów `ul.`, `al.`, `os.`, `pl.`, `gen.`, `św.`, zamiana polskich znaków na ASCII, lowercase, tokenizacja) oraz mapowanie do słownika **GUS TERYT (SIMC + ULIC)**.
   * Weryfikacja LLM (`real-estate-monitor v5`) jest uruchamiana wyłącznie dla unikalnych nowych/zmienionych ofert pasujących do co najmniej jednego aktywnego wyszukiwania (po wstępnym filtrze miasta/budżetu/metrażu).
4. **Kontrola skali przez `invite-only` + `tenant_quotas` (`max_active_cities`):**
   * Model `invite-only` oraz kwota np. `max_active_cities = 3` per Workspace (przy dowolnej liczbie dzielnic i ulic w tych miastach!) chronią globalny budżet `~20 RPM` przed niekontrolowanym rozproszeniem na 80 miast jednocześnie. `PlatformAdmin` widzi w panelu aktualną utylizację budżetu RPM i liczbę aktywnych miast.

---

### 3. Model danych Multi-Tenant (Polska + Invite-Only + Web Push)

#### 3.1. Diagram encji i relacji (ER)

```mermaid
erDiagram
    USERS ||--o{ WORKSPACE_MEMBERS : "belongs_to"
    USERS ||--o{ PUSH_SUBSCRIPTIONS : "registers"
    USERS ||--o{ PASSWORD_RESET_TOKENS : "requests_reset"
    WORKSPACES ||--o{ WORKSPACE_MEMBERS : "has"
    WORKSPACES ||--o{ INVITATIONS : "issues"
    WORKSPACES ||--o{ SAVED_SEARCHES : "owns"
    WORKSPACES ||--o{ EMAIL_RECIPIENTS : "configures"
    WORKSPACES ||--o{ WORKSPACE_LISTING_STATES : "tracks"
    WORKSPACES ||--o{ USER_REPORTS : "receives"
    WORKSPACES ||--o{ DELIVERY_JOBS : "schedules"
    WORKSPACES ||--|| TENANT_QUOTAS : "limited_by"

    GEO_CITIES ||--o{ GEO_DISTRICTS : "contains"
    GEO_CITIES ||--o{ GEO_STREETS : "contains"
    GEO_CITIES ||--o{ CANONICAL_LISTINGS : "located_in"

    CANONICAL_LISTINGS ||--o{ LISTING_SOURCES : "listed_on"
    CANONICAL_LISTINGS ||--o{ LISTING_PRICE_HISTORY : "tracks_price"
    CANONICAL_LISTINGS ||--o{ WORKSPACE_LISTING_STATES : "matched_in"

    SAVED_SEARCHES ||--o{ USER_REPORTS : "produces"
    WORKSPACE_LISTING_STATES ||--o{ LISTING_VOTES : "rated_by"
    WORKSPACE_LISTING_STATES ||--o{ LISTING_COMMENTS : "discussed_in"

    GEO_CITIES {
        uuid id PK
        string teryt_simc UK
        string slug UK
        string name
        string voivodeship
        float centroid_lat
        float centroid_lon
        string ingestion_tier
        datetime last_scanned_at
    }

    GEO_DISTRICTS {
        uuid id PK
        uuid city_id FK
        string slug
        string name
        float centroid_lat
        float centroid_lon
    }

    GEO_STREETS {
        uuid id PK
        uuid city_id FK
        string teryt_ulic
        string display_name
        string street_norm
    }

    USERS {
        uuid id PK
        string email UK
        string password_hash
        string display_name
        string locale
        boolean is_platform_admin
        boolean is_active
        datetime email_verified_at
        datetime created_at
        datetime updated_at
    }

    PASSWORD_RESET_TOKENS {
        uuid id PK
        uuid user_id FK
        string token_hash UK
        datetime expires_at
        datetime used_at
        datetime created_at
    }

    INVITATIONS {
        uuid id PK
        string email
        uuid workspace_id FK
        string role
        string status
        string token_hash UK
        uuid invited_by FK
        datetime expires_at
        datetime accepted_at
        datetime created_at
        datetime updated_at
    }

    PUSH_SUBSCRIPTIONS {
        uuid id PK
        uuid user_id FK
        string endpoint UK
        string p256dh
        string auth_secret
        string device_label
        boolean is_standalone_pwa
        datetime last_used_at
        datetime revoked_at
    }

    WORKSPACES {
        uuid id PK
        string slug UK
        string name
        string kind
        string accent_color
        datetime anonymize_after
        datetime created_at
        datetime updated_at
    }

    WORKSPACE_MEMBERS {
        uuid id PK
        uuid workspace_id FK
        uuid user_id FK
        string role
        json notification_prefs
        datetime joined_at
        datetime created_at
        datetime updated_at
    }

    CANONICAL_LISTINGS {
        uuid id PK
        string canonical_key UK
        string property_type
        uuid city_id FK
        string district_norm
        string street_display
        string street_norm
        decimal area_m2
        int rooms
        decimal current_price_pln
        decimal price_per_m2
        string floor_info
        string elevator_status
        string market
        string verification_status
        json quality_flags
        float lat
        float lon
        datetime first_seen_at
        datetime last_seen_at
    }

    SAVED_SEARCHES {
        uuid id PK
        uuid workspace_id FK
        string name
        string property_type
        json location_targets
        json criteria
        json schedule
        string alert_cadence
        boolean enabled
        int version_etag
        datetime updated_at
    }

    WORKSPACE_LISTING_STATES {
        uuid id PK
        uuid workspace_id FK
        uuid listing_id FK
        uuid first_search_id FK
        string triage_status
        int rating
        string note
        boolean mute_future
        datetime seen_at
        datetime updated_at
    }

    DELIVERY_JOBS {
        uuid id PK
        uuid workspace_id FK
        uuid target_user_id FK
        string channel
        string priority
        string deep_link_path
        json payload
        string status
        int attempts
        datetime scheduled_for
    }

    TENANT_QUOTAS {
        uuid workspace_id PK
        string plan_name
        int max_searches
        int max_active_cities
        int max_manual_scans_day
        int max_recipients
        int manual_scans_used_today
    }
```

#### 3.2. Dwuetapowa ścieżka persystencji `MyFramework` (`TinyDB -> PostgreSQL 16 + RLS + pg_trgm`)
* **Faza UX (Sprinty 0–2):** `TinyDBRepository` + `InMemoryEventBroker` + `ScenarioMiddleware` + seed przykładowych miast Polski (Warszawa, Kraków, Gdańsk, Wrocław) i ulic — pozwala na natychmiastową ocenę prototypu mobilnego **Szablonu A** na smartfonie bez konfigurowania bazy SQL.
* **Produkcja (Sprint 3+):** bez zmian w routerach ani widokach SvelteKit podmiana na **`AsyncSQLAlchemyRepository` (PostgreSQL 16 + Alembic + RLS + rozszerzenie `pg_trgm` pod indeksy GIN na `geo_streets.street_norm`)** oraz **`RedisStreamsEventBroker` (Redis 7)**; w Etapie 2 opcjonalny **PostGIS** dla poligonów mapy.

---

### 4. Przepływy krytyczne (Sequence Diagrams)

#### 4.1. City-Level Ingest w budżecie `<=15 RPM` -> Dopasowanie po Ulicy -> SSE + Web Push (VAPID)

```mermaid
sequenceDiagram
    participant Cron as "Hermes Cron (no_agent)"
    participant Flow as "re_flows.py + RPM Governor"
    participant Verifier as "Hermes LLM Verifier"
    participant Api as "MyFramework API (/internal/ingestion)"
    participant Pg as "PostgreSQL 16 (pg_trgm)"
    participant Worker as "Delivery Worker (Web Push + SMTP)"
    participant Redis as "Redis 7 Streams (SSE)"
    participant Pwa as "Mobile PWA (Service Worker)"

    Cron->>Flow: Uruchom cykl global-ingest-flow
    Flow->>Api: GET /internal/ingestion/active-scope (Service Token)
    Api->>Pg: Zbierz aktywne (city_slug, property_type) wg priorytetu Hot/Warm/Cold
    Api-->>Flow: Priorytetowa kolejka miast + znane canonical_key i ceny
    Flow->>Flow: Pobierz portale City-Level (Token Bucket <=15 RPM) + normalizuj street_norm
    alt Sa nowi/zmienieni kandydaci pasujacy do >=1 wyszukiwania
        Flow->>Verifier: Zweryfikuj szczegoly (1x na unikalna oferte, TLS-03)
        Verifier-->>Flow: Zweryfikowane pola (pietro, winda, ulica, flagi)
    end
    Flow->>Api: POST /internal/ingestion/listings/batch (idempotentny upsert ORC-04)
    Api->>Pg: Upsert canonical_listings + listing_price_history
    Api->>Pg: Inverted Filter Matcher (miasto + dzielnica + street_norm + cena/metraz)
    Api->>Redis: XADD events:workspace:{wsId} (nowa oferta / spadek ceny)
    Redis-->>Pwa: Live SSE (jesli aplikacja otwarta)
    Api->>Worker: Kolejkuj delivery_jobs (channel=web_push, deep_link=/listings/{id})
    Worker->>Pwa: Web Push VAPID (z poszanowaniem ciszy nocnej i Digest vs Instant)
    alt Subskrypcja wygasla (404 / 410 Gone)
        Worker->>Pg: Oznacz push_subscriptions.revoked_at = now()
    end
```

#### 4.2. Onboarding `invite-only`, instalacja PWA i rejestracja Web Push (iOS/Android)

```mermaid
sequenceDiagram
    participant Admin as "PlatformAdmin lub Owner"
    participant Api as "MyFramework API"
    participant Pg as "PostgreSQL 16"
    participant User as "Nowy Uzytkownik (Smartfon)"
    participant Sw as "Service Worker (PWA Standalone)"

    Admin->>Api: POST /admin/invitations lub /workspaces/{wsId}/invitations
    Api->>Pg: Zapisz token_hash + expires_at (72h)
    Api-->>User: E-mail z jednorazowym linkiem /invite/{token}

    User->>Api: POST /auth/accept-invite (token + haslo Argon2id)
    Api->>Pg: Utworz konto + przypisz Workspace + oznacz zaproszenie jako zuzyte
    Api-->>User: 200 OK + Cookie HttpOnly JWT (SameSite=Lax)

    User->>User: Dodanie PWA do ekranu glownego (iOS Share Sheet / Android)
    User->>Sw: Klikniecie przycisku w Soft-Prompt ("Wlacz powiadomienia")
    Sw->>Sw: Notification.requestPermission() -> pushManager.subscribe(VAPID_PUBLIC_KEY)
    Sw->>Api: POST /push/subscriptions (endpoint, p256dh, auth, is_standalone_pwa)
    Api->>Pg: Upsert push_subscriptions
    Api-->>Sw: 201 Created (gotowe do odbioru Web Push i deep-linkow)
```

---

### 5. Bezpieczeństwo, `invite-only`, RBAC i higiena Web Push

1. **Zamknięty dostęp `invite-only` + Sesja `MyFramework`:**
   * Brak publicznego endpointu samorejestracji; jedyna ścieżka założenia konta to jednorazowy, kryptograficznie losowy token zaproszeniowy (przechowywany wyłącznie jako `SHA-256` hash w `invitations.token_hash`, TTL `72 h`, jednokrotne użycie w transakcji).
   * Logowanie realizowane przez `pwdlib[argon2]` + `PyJWT` w cookie **`HttpOnly; Secure; SameSite=Lax`** `[VERIFIED: MyFramework_developer_guide_v3.md]` — odporne na XSS, obsługuje SvelteKit SSR oraz `EventSource` SSE.
2. **Izolacja Multi-Tenant (*Defense-in-Depth*):**
   * Każda operacja na zasobach Workspace przechodzi przez `WorkspaceGuard` (`workspace_members.role`), `TenantScopedRepository` oraz polityki **PostgreSQL Row-Level Security (RLS)** (`SET LOCAL app.current_workspace_id`).
   * Wewnętrzny prefiks `/internal/ingestion/*` jest twardo zablokowany w Caddy i dostępny wyłącznie w sieci `app-net` z tokenem `HERMES_INGEST_TOKEN`.
3. **Bezpieczeństwo i higiena Web Push (VAPID):**
   * Klucze VAPID (`VAPID_PRIVATE_KEY`, `VAPID_PUBLIC_KEY`) przechowywane w `.env` z uprawnieniami `600` (`SEC-02`); klucz prywatny nigdy nie opuszcza backendu `apps/api`.
   * Ładunek powiadomienia Push (payload szyfrowany E2E przez Web Push RFC 8291) zawiera zwięzłe dane (np. `Spadek ceny -4%: Kraków, ul. Kalwaryjska`) bez wrażliwych notatek prywatnych (na wypadek podglądu na zablokowanym ekranie).
   * Automatyczne czyszczenie martwych subskrypcji przy odpowiedzi `404/410 Gone` z APNs/FCM; wylogowanie urządzenia usuwa odpowiadający wpis z `push_subscriptions`.
4. **RODO/PII, Double Opt-In i Coalescing:**
   * Odbiorcy e-mail per Workspace wymagają **double opt-in** i identyfikacji po `UUID` (zero adresów e-mail w URL).
   * **Coalescing w Redis 7:** równoczesne żądania odświeżenia tego samego miasta przez wielu użytkowników są łączone w 1 zadanie kolejki Hermesa; przekroczenie limitu `max_manual_scans_day` lub `max_active_cities` zwraca `429` / `403` z czytelnym komunikatem `ErrorResponse`.

---

### 6. Kontrakt OpenAPI 3.1 (`MyFramework` Contract-First)

Jedynym źródłem prawdy o kontrakcie są modele **Pydantic v2 (`StrictModel` + `AuditFields`)** w `apps/api/src/real_estate_agent/schemas/` -> deterministyczny eksport `openapi.json` (`task contract:export`), automatyczna generacja SDK TypeScript przez `@hey-api/openapi-ts` (`task contract:sync` → `apps/web/src/client/`) i testowanie fuzzingowe przez **Schemathesis** (`tests/test_contract.py`) `[VERIFIED: MyFramework/myfastapi-skill/SKILL.md]`.

| Grupa zasobów (`/api/*`) | Kluczowe operacje | Mechanizm `MyFramework` | Dostęp |
|---|---|---|---|
| **Auth (`invite-only`)** (`/auth`) | `GET /invite/{token}` (walidacja), `POST /accept-invite`, `POST /login`, `POST /logout`, `GET /me`, `POST /password-reset/request`, `POST /password-reset/confirm` | Cookie `HttpOnly` JWT + Argon2id (brak publicznego `/register`) | Zaproszony / Zalogowany |
| **Lokalizacje (Polska)** (`/geo`) | `GET /suggest?q=...&city_id=...` (kategorie: `city`, `district`, `street`), `GET /cities/{id}/districts` | PostgreSQL `pg_trgm` + cache | Zalogowany |
| **Web Push** (`/push`) | `GET /vapid-public-key`, `POST /subscriptions`, `GET /subscriptions`, `DELETE /subscriptions/{id}`, `POST /subscriptions/{id}/test` | `CRUDRouter` + `pywebpush` | Zalogowany (własne urządzenia) |
| **Workspaces & Invites** (`/workspaces`) | `GET/POST /workspaces`, `GET/POST/DELETE /workspaces/{wsId}/invitations`, `GET/PATCH/DELETE /workspaces/{wsId}/members` | `CRUDRouter` + `WorkspaceGuard` | Zalogowany (`Owner` dla zapisu) |
| **Wyszukiwania** (`/workspaces/{wsId}/searches`) | CRUD (`location_targets[]`: miasta/dzielnice/ulice) + `POST /preview-count` (`<100 ms`) + `POST /{id}/refresh` (`200` cache / `202` SSE) | `CRUDRouter` + `ETag` + `QuotaGuard` (`max_active_cities`) | `Owner` / `Member` |
| **Oferty, Triage, Współpraca** (`/workspaces/{wsId}/listings`) | `GET /` (filtry `city_id`, `district_norm`, `street_norm_like`, `current_price_pln_lte`, `area_m2_gte`, `rooms_gte`, `triage_status`, `bbox` dla mapy, `X-Total-Count`), `GET /{id}`, `PATCH /{id}/triage`, `POST /{id}/votes`, `GET/POST /{id}/comments`, `GET /compare` | `TenantScopedRepository` + dynamiczne filtry `CRUDRouter` | Członek `wsId` wg roli |
| **Asystent** (`/workspaces/{wsId}/assistant`) | `POST /parse-filters` (tekst / prompt chip -> zweryfikowany JSON filtrów + podgląd liczby ofert) | Proxy read-only do Hermes Filter Assistant | `Owner` / `Member` |
| **Raporty, E-mail, Higiena** (`/workspaces/{wsId}/...`) | `/reports` (karty/HTML + ponowna wysyłka), `/email-recipients` (`UUID` + *double opt-in*), `POST /history/reset` (`confirm=true`) | `CRUDRouter` + `delivery_jobs` + `audit_logs` | `Owner` / `Member` (`Owner` dla resetu) |
| **Strumień SSE** (`/workspaces/{wsId}/events`) | Zunifikowany strumień przestrzeni (`listing_matched`, `price_drop`, `scan_stage`, `vote_updated`, `comment_added`, `heartbeat`) + `Last-Event-ID` | `RedisStreamsEventBroker` + `SSEResponse` | Członek `wsId` |
| **Internal Ingest** (`/internal/ingestion`) | `GET /active-scope` (lista miast wg priorytetu RPM), `POST /listings/batch`, `POST /portal-health` | Wyłącznie sieć `app-net`, `HERMES_INGEST_TOKEN` (blokowane w Caddy) | Wyłącznie kontener `hermes` |
| **Admin** (`/admin`) | `POST /invitations` (nowy `Owner`), `GET /portals/health`, `GET /rpm-budget` (aktywne miasta i utylizacja RPM), `GET/PATCH /quotas`, `GET /audit` | `require_role(PLATFORM_ADMIN)` | `PlatformAdmin` |

*Korekta `Caddyfile` (`MyFramework`):* dla zagnieżdżonego SSE `/api/workspaces/{wsId}/events` należy zastąpić domyślny matcher `@sse path /api/*/events` w [Caddyfile](file:///c:/GitHub/_space_Antigravity/MyFramework/tools/infra/Caddyfile) wyrażeniem **`@sse path_regexp ^/api/.+/events$`** (`flush_interval -1`, bez kompresji) oraz dodać jawną regułę `respond /api/internal/* 403`.

---

### 7. Topologia wdrożenia i strategia testowania

#### Topologia (Rootless Podman Quadlet + `pyinfra` na OCI VPS ARM64)
Oparta w 100% o gotowe definicje `MyFramework` (`tools/infra/quadlet/` + `tools/infra/pyinfra/`) połączone siecią `app-net.network` z kontenerem Hermesa `[VERIFIED: MyFramework_user_guide_v3.md, hermes-bundle/compose.yaml]`:
* **`caddy.container` (`80/443`):** Auto-TLS (wymagany przez PWA Service Worker i Web Push!), blokada `/api/internal/*`, bezbuforowy SSE (`flush_interval -1`).
* **`web.container` (`:3000`):** SvelteKit 2 SSR (`adapter-node`) + Tabler 1.7.5 Mobile PWA.
* **`api.container` (`:8000`):** FastAPI `domain_api_facade` + worker `delivery_jobs` (`pywebpush` + SMTP).
* **`postgres.container` (`:5432`):** PostgreSQL 16 (`pg_trgm`, RLS, opcjonalny PostGIS) + backup `pg_dump | zstd + age` z `infra/pyinfra/backup.py`.
* **`redis.container` (`:6379`):** Redis 7 (Streams SSE + zamki coalescingu + liczniki RPM).
* **`hermes` + `hermes-tailscale`:** profil `real-estate-agent v2` (3 stałe joby `no_agent`: `global-ingest-flow`, `portal-health-probe`, `hermes-maintenance`), podpięty do `app-net` i prywatnego Tailnetu.

#### Ścieżka opcjonalnego opakowania natywnego (na bazie `MyFramework`)
Dzięki temu, że frontend jest czystą aplikacją SvelteKit 2 + Tabler 1.7.5 komunikującą się z kontraktem OpenAPI 3.1, priorytetowym kanałem dystrybucji jest **Mobile PWA** (zero prowizji sklepów, natychmiastowe aktualizacje przez `pyinfra`). W razie przyszłej potrzeby publikacji w sklepach można bez przepisywania UI dołożyć cienką warstwę **Capacitor** (iOS/Android) lub **Android TWA** kierującą na ten sam URL.

#### Strategia testowania (`task ci` + `TST-04`)
* **Testy (6 bramek `task ci` + Schemathesis + testy bezpieczeństwa `N5–N9`):**
  * `N5 (Cross-Tenant Read & SSE):` odczyt ofert/raportów/SSE cudzego Workspace → `403/404`.
  * `N6 (Cross-Tenant Reset):` reset historii Workspace A nie zmienia wierszy Workspace B ani `canonical_listings` (weryfikacja RLS).
  * `N7 (Invite-Only & Internal Boundary):` brak publicznej rejestracji, wygasły/użyty token zaproszenia → `400/410`; `/api/internal/*` przez Caddy → `403`.
  * `N8 (RPM Budget & Coalescing):` przekroczenie `max_active_cities` lub `max_manual_scans_day` → `403/429`; 5 równoczesnych odświeżeń tego samego miasta wyzwala 1 pobranie; Token Bucket nie przekracza `15 RPM`.
  * `N9 (Web Push Lifecycle):` symulacja `410 Gone` z serwera Push automatycznie oznacza subskrypcję jako `revoked_at`, a cisza nocna odkłada wysyłkę niekrytyczną do okna porannego.

---

### 8. Pozostałe luki informacyjne (`[NO DATA]`) i źródła

#### Luki do domknięcia przed fazą implementacji
* `[DECISION]` **Wybór wariantu UX:** zatwierdzono **Szablon A** (4 zakładki Bottom Tab Bar + `AdminShell` `/admin`; kanoniczna makieta w `OpenPencil/exports/real-estate-ui.op`).
* `[NO DATA]` **Dostawca produkcyjnego SMTP:** wybór providera (SPF/DKIM/DMARC + obsługa odbić) pod zaproszenia `invite-only`, *double opt-in* i raporty e-mail.
* `[NO DATA]` **Docelowa liczba początkowych zaproszonych przestrzeni (`invite-only`) i limit `max_active_cities`:** np. wstępnie 10–30 przestrzeni × max `2–3` aktywne miasta w planie bazowym pod bezpieczną pracę w limicie `<=15 RPM`.

#### Źródła
* **Repozytorium `MyFramework`:** [README.md](file:///c:/GitHub/_space_Antigravity/MyFramework/README.md), [MyFramework_user_guide_v3.md](file:///c:/GitHub/_space_Antigravity/MyFramework/MyFramework_user_guide_v3.md), [MyFramework_developer_guide_v3.md](file:///c:/GitHub/_space_Antigravity/MyFramework/MyFramework_developer_guide_v3.md), [myfastapi-skill/SKILL.md](file:///c:/GitHub/_space_Antigravity/MyFramework/myfastapi-skill/SKILL.md), [crud_router.py](file:///c:/GitHub/_space_Antigravity/MyFramework/MyFastApi/crud_router.py), [events.py](file:///c:/GitHub/_space_Antigravity/MyFramework/MyFastApi/events.py), [Caddyfile](file:///c:/GitHub/_space_Antigravity/MyFramework/tools/infra/Caddyfile), [api.container](file:///c:/GitHub/_space_Antigravity/MyFramework/tools/infra/quadlet/api.container), [web.container](file:///c:/GitHub/_space_Antigravity/MyFramework/tools/infra/quadlet/web.container).
* **Repozytorium `hermes-bundle`:** [README.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/README.md), [compose.yaml](file:///c:/GitHub/_space_Hermes/hermes-bundle/compose.yaml), [ADR-001-klient-iphone.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/app-ui/docs/ADR-001-klient-iphone.md), [implementation-rules.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/implementation-rules.md), [orchestration.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/orchestration.md), [data-and-persistence.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/data-and-persistence.md), [terminology.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/terminology.md), [adapter-hermes-v0.23.md](file:///c:/GitHub/_space_Hermes/hermes-bundle/workspace/agent-factory-wizard/references/adapter-hermes-v0.23.md).
* **Research zewnętrzny:** specyfikacja Web Push (RFC 8291 / VAPID) i obsługa iOS Safari 16.4+ PWA (`standalone`), wzorce ograniczania tempa pozyskiwania (Token Bucket, Weighted Round-Robin, Redis Coalescing), normalizacja adresowa na bazie GUS TERYT (SIMC/ULIC) i PostgreSQL `pg_trgm`, PostgreSQL Row-Level Security + Redis Streams SSE.
