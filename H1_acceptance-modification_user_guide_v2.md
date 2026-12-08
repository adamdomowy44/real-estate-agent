# H1 — Acceptance & Modification User Guide (`v2.0`)

> **Wersja:** `v2.0` (rozszerzona o przewodnik dla osoby nietechnicznej — *Co, Dlaczego, Jak* oraz mapę kolejności rozwoju DevOps)
> **Poprzednia wersja:** [docs/archive/H1_acceptance-modification_user_guide_v1.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/archive/H1_acceptance-modification_user_guide_v1.md) (`v1.0`, archiwum)
> **Zakres:** **Bramka H1** dla `SL-01` (Faza 1: HLD + Blast Radius w `CASE-LLM`)
> **Ostatnia aktualizacja:** `2026-12-08`

---

## 0. Przewodnik dla osoby nietechnicznej — Co, Dlaczego i Jak

Jeśli nie pracujesz na co dzień z narzędziami programistycznymi (`CASE-LLM`, `MCP`, `Git`, `PostgreSQL`, `FastAPI`), **nie musisz znać żadnych komend ani otwierać kodu**, aby podjąć decyzję na Bramce H1. Poniższa sekcja tłumaczy krok po kroku, na czym polega Twoja rola.

### 0.1 CO zostało zrobione (i gdzie jesteśmy w projekcie)?

Zamiast budować od razu całą aplikację w ciemno, rozwijamy ją w **7 małych, kompletnych etapach (tzw. Vertical Slices: `SL-01`..`SL-07`)**. Każdy etap kończy się działającym fragmentem aplikacji na serwerze testowym (`DEV`).

Jesteśmy w **pierwszym etapie (`SL-01`: Konta użytkowników, zaproszenia i logowanie)**, na samym jego początku (**Faza 1 — projekt na diagramach**). Na tym etapie:
* **Nie napisano jeszcze ani jednej linijki kodu produkcyjnego.**
* Zaprojektowano wyłącznie **plan architektoniczny (blueprint)** w pliku [docs/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/real-estate-agent.case.json):
  * Jakie dane o koncie i przestrzeni roboczej przechowujemy (strona `P3`: `User`, `Workspace`, `WorkspaceMember`, `Invitation`, `PasswordResetToken`).
  * Jak krok po kroku działa wejście z zaproszenia, ustawienie hasła, logowanie, reset hasła i wylogowanie (strona `P6`).
  * Na jakie pozostałe elementy systemu wpłynie ta zmiana (*Blast Radius* — mapa powiązań).
* Automatyczny audyt (`run_diagnostics`) sprawdził spójność wszystkich 6 stron diagramu.

**Co przedstawia każda z 6 stron modelu (w prostym języku):**

| Strona w `CASE-LLM` | Co na niej widać | Do czego służy Tobie |
|---|---|---|
| `P1: Scope & Runtime C4` | Mapa głównych „klocków” systemu (aplikacja webowa, serwer API, baza danych, agent Hermes, portale) | Pokazuje całościowy obraz infrastruktury i które klocki są aktualnie w budowie (`SL-01`). |
| `P2: Use Cases & Modules` | Kto korzysta z aplikacji (Kupujący, Admin) i jakie ma funkcje (`UC-01..09`, `FN-01..12`) | Pozwala sprawdzić, czy plan odpowiada wymaganiom biznesowym z FRD. |
| `P3: Domain Pydantic` | „Kartoteki” danych (jakie pola ma Użytkownik, Przestrzeń robocza, Zaproszenie) | **Kluczowe w H1:** sprawdzasz, czy niczego ważnego nie brakuje (np. role, czas wygasania linku, RODO). |
| `P4: API OpenAPI` | Aktualna lista adresów technicznych serwera (na razie czysty szablon startowy) | Zaktualizuje się automatycznie dopiero po napisaniu kodu (Faza 3 i Faza 5). |
| `P5: Hermes Topology` | Mapa zadań automatycznego agenta pobierającego ogłoszenia | Pokazuje, jak agent będzie komunikować się z aplikacją w kolejnych etapach (`SL-03`). |
| `P6: flow-sl01-auth` | Schemat blokowy krok po kroku: zaproszenie → hasło → logowanie → wylogowanie | **Kluczowe w H1:** sprawdzasz, czy ścieżka użytkownika ma sens biznesowy (w tym obsługa wygasłego linku `410`). |

### 0.2 DLACZEGO zatrzymujemy się na Bramce H1 przed pisaniem kodu?

1. **Tania poprawka na planie, droga w gotowej aplikacji:** zmiana reguły (np. czasu ważności zaproszenia, podziału ról albo dodania pola w bazie danych) na diagramie zajmuje 2 minuty. Po napisaniu bazy danych, serwera i ekranów mobilnych ta sama zmiana wymaga przerabiania kilku warstw naraz.
2. **Etap `SL-01` jest fundamentem całego produktu:** analiza wpływu (*Blast Radius*) wykazała, że system kont i izolacji danych między użytkownikami (`workspace_id`) dotyka każdego kolejnego etapu (`SL-02`..`SL-07`). Błąd na starcie przeniósłby się na cały projekt.
3. **Kontrola człowieka nad automatyzacją:** w tym procesie to człowiek zatwierdza **plan (H1)**, **wygląd ekranów (H2)** oraz **moment wdrożenia na serwer (H3)**. Narzędzia automatyczne pilnują wyłącznie zgodności technicznej, a nie decyzji biznesowych.
4. **Dlaczego nie edytuje się pliku `.case.json` ręcznie (np. w Notatniku)?** Plik diagramu ma zabezpieczenia integralności (walidacja schematu + cyfrowa suma kontrolna `SHA-256`). Ręczna zmiana potrafi uszkodzić układ lub strukturę pliku. Wszelkie poprawki wykonuje za Ciebie agent kodujący przez narzędzie `CASE-LLM`.

### 0.3 JAK przeprowadzić weryfikację i podjąć decyzję (krok po kroku)

Nie potrzebujesz uruchamiać żadnych komend w terminalu. Wystarczą **4 proste kroki**:

#### Krok 1 — Zobacz projekt (wybierz wygodniejszy sposób)
* **Opcja A (najprostsza — bez uruchamiania dodatkowych okien):** przeczytaj tabelę danych w **Sekcji 4.1** oraz schemat przepływu w **Sekcji 4.2** poniżej w tym dokumencie. Zawierają one dokładnie to samo, co znajduje się na diagramach.
* **Opcja B (podgląd wizualny w przeglądarce):** jeśli na komputerze działa lokalny podgląd `CASE-LLM`, otwórz w przeglądarce adres `http://127.0.0.1:4173/` i przełącz kolejno strony `P1`, `P3` oraz `P6`. Możesz tylko oglądać — nie musisz tam nic klikać ani zapisywać.

#### Krok 2 — Odpowiedz sobie na 5 pytań biznesowych
1. **Model zamknięty (`invite-only`):** czy potwierdzasz, że nikt nie może sam założyć konta z ulicy — jedyną drogą jest jednorazowy link zaproszeniowy ważny **72 godziny**?
2. **Wygasły lub zużyty link:** czy akceptujesz, że otwarcie nieaktualnego zaproszenia kończy się komunikatem błędu (`410 Gone`) z prośbą o nowy link od administratora?
3. **Reset hasła:** czy akceptujesz samodzielny reset hasła przez e-mail z linkiem ważnym **30 minut** (bez ujawniania obcym, czy dany e-mail istnieje w bazie)?
4. **Podział ról:** czy zgadzasz się, aby administrator platformy (`ROL-01`) był oznaczony flagą systemową (`is_platform_admin`), a role wewnątrz przestrzeni roboczej to wyłącznie `OWNER` (w MVP), oraz przygotowane na Fazę 2 `MEMBER` i `VIEWER`?
5. **Izolacja danych i RODO:** czy zgadzasz się, że każdy użytkownik dostaje własną izolowaną przestrzeń (`Workspace`), a po dezaktywacji konta dane są anonimizowane po **30 dniach**?

#### Krok 3 — Wydaj decyzję agentowi (gotowe szablony wiadomości)

Po prostu napisz w czacie jedno z poniższych poleceń własnymi słowami:

* **Gdy wszystko się zgadza (`APPROVE`):**
  > `Akceptuję Bramkę H1 dla SL-01 (rewizja 4c334b65). Wpisz decyzję APPROVE do przewodnika H1 i przejdź do Fazy 2 (weryfikacja makiety ekranu logowania/zaproszenia R0.1 w OpenPencil -> Bramka H2).`
* **Gdy chcesz coś zmienić (`MODIFY`):**
  > `Decyzja MODIFY dla Bramki H1 (SL-01): zmień ważność zaproszenia z 72h na 48h i dodaj pole phone_number w encji User. Zaktualizuj model przez CASE-LLM, uruchom ponownie diagnostykę i pokaż wynik przed kolejną akceptacją.`
* **Gdy chcesz całkowicie wycofać zmiany z etapu `SL-01` (`ROLLBACK`):**
  > `Wycofaj zmiany H1 dla SL-01 w real-estate-agent.case.json przez MCP case-llm (usuń stronę P6 i nowe encje na P3) i potwierdź czystą diagnostykę.`

#### Krok 4 — Zapisanie rekordu akceptacji
Po Twojej decyzji `APPROVE` agent (albo Ty) uzupełni tabelę **Rekord akceptacji** w Sekcji 6, odhaczy punkt `F1` w [docs/delivery_tasks.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/delivery_tasks.md) i przejdzie do kolejnej fazy (`F2: OpenPencil`).

### 0.4 Mini-słownik pojęć z tego dokumentu (bez żargonu)

| Pojęcie w dokumencie | Co oznacza po ludzku |
|---|---|
| **Vertical Slice (`SL-01`..`SL-07`)** | Jeden kompletny „kawałek tortu” aplikacji — od projektu i ekranu, przez serwer i bazę danych, aż po działającą funkcję na serwerze testowym. |
| **SSoT (*Single Source of Truth*)** | Jedno obowiązujące źródło prawdy dla danej informacji — żeby nie było dwóch sprzecznych wersji tego samego wymagania. |
| **`CASE-LLM` / plik `.case.json`** | Narzędzie do tworzenia i automatycznego sprawdzania diagramów architektury (odpowiednik technicznego projektu budowlanego). |
| **MCP (`apply_patch`, `run_diagnostics`)** | Bezpieczny „interfejs roboczy”, przez który agent odczytuje i modyfikuje diagramy bez ryzyka popsucia pliku. |
| **Rewizja `SHA-256` (`4c334b65…`)** | Unikalny „odcisk palca” konkretnej wersji pliku — gwarantuje, że zatwierdzasz dokładnie tę wersję, którą oglądałeś. |
| **Blast Radius** | „Promień rażenia” zmiany — automatyczna lista wszystkich elementów systemu, na które wpłynie dana modyfikacja. |
| **SPOF** | Punkt o dużym zagęszczeniu powiązań (np. główny serwer API) — w tym raporcie to informacja statystyczna, nie błąd. |
| **`RLS` (`workspace_id`)** | Zabezpieczenie bezpośrednio w bazie danych, które uniemożliwia jednemu użytkownikowi podejrzenie ofert lub notatek innego użytkownika. |
| **`PyJWT` + `HttpOnly` + `Argon2`** | Standardowe, bezpieczne mechanizmy przechowywania haseł (zaszyfrowanych nieodwracalnie) i utrzymania zalogowanej sesji w przeglądarce. |
| **`410 Gone`** | Standardowy kod odpowiedzi serwera oznaczający: „ten link kiedyś działał, ale wygasł lub został już zużyty”. |

### 0.5 Gdzie Bramka H1 leży w kolejności rozwoju aplikacji (MDAE DevOps)

Rozwój aplikacji przebiega w **dwóch wymiarach**:
1. **Makro (kolejność przyrostów biznesowych):** `Dzień 0 (DONE)` → `SL-01` → `SL-02` → `SL-03` → `SL-04` → `SL-05` → `SL-06` → `SL-07` → `Faza 2`.
2. **Mikro (ta sama 6-fazowa pętla powtarzana dla każdego `SL-0X`):**

```mermaid
flowchart LR
    F1["F1: Projekt HLD w CASE-LLM (TU JESTESMY)"] --> H1{"Bramka H1: Akceptacja planu"}
    H1 -->|"poprawki"| F1
    H1 -->|"APPROVE"| F2["F2: Makieta ekranow w OpenPencil"]
    F2 --> H2{"Bramka H2: Akceptacja UX"}
    H2 -->|"poprawki"| F2
    H2 -->|"APPROVE"| F3["F3: Kontrakt API (Pydantic -> OpenAPI -> TS SDK)"]
    F3 --> F4["F4: Kod (Baza PostgreSQL, API, Web PWA, Hermes)"]
    F4 --> F5["F5: Automatyczne testy CI + aktualizacja CASE-LLM"]
    F5 -->|"blad testu"| F4
    F5 -->|"PASS"| H3{"Bramka H3: Zgoda na wdrozenie"}
    H3 -->|"CONFIRM"| F6["F6: Uruchomienie na serwerze DEV / OCI"]
```

---

## 1. Cel i zakres (specyfikacja techniczna Bramki H1)

| Element | Wartość |
|---|---|
| Slice | `SL-01` — Auth `invite-only`, `WorkspaceGuard`, PostgreSQL 16 + RLS |
| Zakres F1 | `UC-01` (cz. 1) · `FN-01` · `SCR-01` |
| Artefakt SSoT | `docs/arch/real-estate-agent.case.json` |
| Narzędzie mutacji | MCP `case-llm` (wyłącznie `apply_patch` / `import_artifact` / `apply_auto_layout`) |
| Bramka | **H1** — akceptacja człowieka po analizie i HLD; **żaden kod nie powstaje przed zatwierdzeniem** |

**Definicja Bramki H1 (wg `mdae-vertical-slice-devops`):** po wykonaniu `analyze_blast_radius`, zmian HLD w `CASE-LLM` i `run_diagnostics` (czysto) — prezentuje się wpływ + diagramy człowiekowi i czeka na **explicit approval**.

---

## 2. Stan wejściowy i wyjściowy

| Parametr | Wejście | Wyjście |
|---|---|---|
| Rewizja SHA-256 (`docs/arch/real-estate-agent.case.json`) | `bb46e379…042b857` | `4c334b65…b8edd827` |
| Liczba stron | 5 (`P1`–`P5`) | **6** (`P1`–`P6`) |
| P3 encje | 6 (starter `Item*`) | 13 (`Item*` + 7 encji IAM) |
| P5 Hermes | 9 węzłów / 11 krawędzi | 10 węzłów / 12 krawędzi (`+cron_job:hermes-maintenance`) |
| P6 | — | `P6: flow-sl01-auth` (`activity`, 14 węzłów / 18 krawędzi, pełny DAG `/auth/*`) |

---

## 3. Kroki wykonane w narzędziach (Faza 1)

### 3.1 MCP `case-llm` — odczyt i analiza wpływu

| # | Tool | Parametry | Wynik |
|---|---|---|---|
| 1 | `get_context` | `filePath=docs/arch/real-estate-agent.case.json` | `revision=bb46e379…`, 5 stron, `P1` aktywna |
| 2 | `analyze_blast_radius` | `nodeId=row-19` (`FN-01`), `pageId=page-1`, `direction=both`, `maxDepth=0` | `direct=1`, `indirect=28` (cała sieć UC/ROL/FN) |
| 3 | `analyze_blast_radius` | `nodeId=c4-api`, `pageId=page-2`, `direction=both` | `direct=6`, `indirect=2` (Caddy, Hermes, Notify, PG, Redis, Web → LLM, Portale) |
| 4 | `analyze_blast_radius` | `nodeId=c4-pg`, `pageId=page-2`, `direction=both` | `direct=1`, `indirect=7` (API → reszta runtime) |
| 5 | `analyze_blast_radius` | `nodeId=c4-web`, `pageId=page-2`, `direction=both` | `direct=2`, `indirect=6` (API + Caddy → runtime) |

> `analyze_blast_radius` nie mutuje pliku — bezpieczne do wielokrotnego uruchamiania.

### 3.2 MCP `case-llm` — mutacje HLD (`apply_patch`, transakcyjnie)

| # | Batch | `autoLayout` | Operacje | Nowa rewizja |
|---|---|---|---|---|
| 1 | Opisy `P1` + tagi `SL-01` + encje `P3` + relacje `P3` | `false` | 33 (9× `update_node` P1, 2× `update_node` P2, 4× `update_node` P3-starter, 7× `add_node`, 11× `add_edge`) | `9fe245a4…7111f71` |
| 2 | Nowa strona `P6` + węzły + krawędzie + `switch_page` | `true` (`TD`) | 29 (1× `create_page`, 14× `add_node`, 13× `add_edge`, 1× `switch_page`) | `b5e63db3…67065a4` |
| 3 | `switch_page page-4` (układ `P3`) | `true` (`LR`) | 1 | `20b35999…15e63ee1` |
| 4 | `switch_page page-2` (przywrócenie aktywnej) | `false` | 1 | `7d13e374…0fde704e` |
| 5 | Weryfikacja: poprawka ścieżki `ui-phase-0` (`P2`), etykieta `sl01-end` + krawędź `sl01-e14` (`410 -> koniec`, `P6`) | `false` | 31 | `3429b8e4…ccfb647c` |
| 6 | `switch_page page-6` (układ `P6` po dodaniu `sl01-e14`) | `true` (`TD`) | 1 | `7bce14ea…b762d66e` |
| 7 | `switch_page page-2` (przywrócenie aktywnej) | `false` | 1 | `31bcc0e9…453fb04b6` |
| 8 | Opisy `attributes.description` na `P5` (9 węzłów), `P4` (18 węzłów) i `P6` (2 węzły) | `false` | 29 | `a6c1b11f…0cbf7628` |
| 9 | Wyrównanie SSoT 1–4: `P2` `/auth/*`, `P3` encje IAM + `WorkspaceRole` (`OWNER/MEMBER/VIEWER`), `P5` `+h-cron-maint`, `P6` pełny DAG `/auth/*` | `false` | 21 | `35721099…f5d28f2f` |
| 10–13 | Relayout ELK `page-3` (`LR`), `page-4` (`LR`), `page-6` (`TD`) + powrót na `page-2` | `true` / `false` | 4 | `4c334b65…b8edd827` |

Każdy `apply_patch` użył `expectedRevision` z poprzedniego kroku (optimistic locking). Błąd któregokolwiek batcha **nie modyfikuje dysku**.

### 3.3 MCP `case-llm` — diagnostyka (dowód Bramki H1)

`run_diagnostics` na wszystkich 6 stronach (`page-1`..`page-6`, rewizja `4c334b65…b8edd827`):

| Strona | `dependencyCycles` | `emptyGroupCount` | `undescribedNodeCount` | `orphanNodeCount` | `unlabeledFlowEdgeCount` |
|---|---|---|---|---|---|
| `P1` C4 (`page-2`) | `[]` | `0` | `0` | `0` | `0` |
| `P2` UC (`page-1`) | `[]` | `0` | `0` | `0` | `0` |
| `P3` domain (`page-4`) | `[]` | `0` | `0` | `0` | `0` |
| `P4` OpenAPI (`page-5`) | `[]` | `0` | `0` | `1` (`ep-2` `GET /health`)* | `0` |
| `P5` Hermes (`page-3`) | `[]` | `0` | `0` | `0` | `0` |
| `P6` flow (`page-6`) | `[]` | `0` | `0` | `0` | `0` |

*\*Uwaga `P4` (`ep-2` `GET /health`): starter OpenAPI deklaruje odpowiedź `200` jako anonimowy obiekt inline (`additionalProperties: string`) bez nazwanego schematu Pydantic, stąd `import_artifact(format="openapi")` nie tworzy krawędzi do schematu. Zniknie po dodaniu typowanego `HealthResponse` w fazie F3 (Reverse-Sync).*

**SPOF (informacyjnie, nie blokuje H1):** `P1` → `c4-api`, `c4-hermes` (oczekiwane, centralny runtime); `P3` → `AuditFields` (klasa bazowa), `WorkspaceMember`, `Invitation` (wynik fan-out w klasach domenowych). To metryki sprzężenia, nie błędy.

### 3.4 Skille (procedura)

| Skill | Rola w H1 |
|---|---|
| `case-llm` | Reguła read-modify-write (`get_context` → `expectedRevision`), enumeracje patch-ops |
| `case-llm-mdae-sync` | Kolejność: impact analysis → patch → diagnostics → export |
| `mdae-vertical-slice-devops` | Definicja F1–F6, warunki Bramki H1, zakaz ręcznej edycji `.case.json` |

### 3.5 Powłoka / git (weryfikacja, bez mutacji SSoT)

```powershell
git status --short          # repo nie ma jeszcze commitów — wszystkie pliki są untracked
Copy-Item docs/arch/real-estate-agent.case.json docs/arch/real-estate-agent.case.json.bak
# podgląd bez mutacji (przez MCP):
#   export_view(filePath=..., format="mermaid" | "llm_context")
```

> Plik `.case.json` jest generowany przez MCP — **nie edytuj go ręcznie**; do podglądu użyj `export_view`.
> **Uwaga:** repozytorium nie ma jeszcze żadnego commita (`master` bez historii), więc `git diff`/`git checkout` **nie** służą tu do rollbacku — patrz sekcja 7.

---

## 4. Zmiany modelu (HLD) — do akceptacji

### 4.1 `P3: Domain Pydantic` — nowe encje IAM (`uml_class`)

| Encja | Kluczowe atrybuty | Opis |
|---|---|---|
| `User` | `id`, `email`, `password_hash`, `display_name`, `locale`, `is_platform_admin`, `is_active`, `email_verified_at?`, `created_at`, `updated_at` | Konto invite-only, e-mail unikalny, hasło argon2, rola platformowa `ROL-01` |
| `Workspace` | `id`, `slug`, `name`, `kind`, `accent_color?`, `plan`, `max_active_cities`, `anonymize_after?`, `created_at`, `updated_at` | Izolowany tenant (`personal`/`shared` F2), RLS po `workspace_id`, RODO 30d |
| `WorkspaceMember` | `id`, `workspace_id`, `user_id`, `role`, `notification_prefs?`, `joined_at`, `created_at`, `updated_at` | Członkostwo + rola w Workspace + preferencje powiadomień |
| `Invitation` | `id`, `workspace_id`, `email`, `role`, `token_hash`, `status`, `expires_at`, `accepted_at?`, `invited_by`, `created_at`, `updated_at` | Zaproszenie TTL 72h, SHA-256 hash tokenu, `410` |
| `PasswordResetToken` | `id`, `user_id`, `token_hash`, `expires_at`, `used_at?`, `created_at` | Reset hasła TTL 30 min (jednorazowy) |
| `WorkspaceRole` (enum) | `OWNER/MEMBER/VIEWER` | Role członkowskie Workspace (Faza 1: `owner`; rola platformowa `ROL-01` to `User.is_platform_admin`) |
| `InvitationStatus` (enum) | `PENDING/ACCEPTED/REVOKED/EXPIRED` | Cykl życia zaproszenia |

**Relacje `P3`:** `WorkspaceMember → User` (`association`, `1..*`→`1`), `WorkspaceMember → Workspace` (`composition`, `1..*`→`1`), `WorkspaceMember → WorkspaceRole`, `Invitation → Workspace` (`association`), `Invitation → WorkspaceRole`, `Invitation → InvitationStatus`, `PasswordResetToken → User`; `User/Workspace/Invitation/WorkspaceMember --|> AuditFields` (`generalization`).

> Encje `Item*` (starter) pozostawiono bez zmian strukturalnych — dodano tylko opisy, aby `P3` miało `undescribedNodeCount=0`.

### 4.2 `P6: flow-sl01-auth` (`activity`, 14 węzłów / 18 krawędzi)

```mermaid
flowchart TD
    Start["Start: wejscie /auth/*"] -->|"zadanie"| Validate["GET /auth/invite/{token}: walidacja (hash, 72h)"]
    Start -->|"logowanie"| Login["POST /auth/login: weryfikacja hasla"]
    Start -->|"reset hasla"| Reset["POST /auth/password-reset/* (TTL 30 min)"]
    Validate -->|"sprawdz"| Decision{"Token wazny?"}
    Decision -->|"nie / wygasly"| Gone["410 Gone"]
    Gone -->|"odmowa 410"| End["Koniec przeplywu"]
    Decision -->|"tak"| Form["POST /auth/accept-invite: haslo (pwdlib/argon2)"]
    Form -->|"submit"| Create["Tx: User + Workspace + WorkspaceMember(owner)"]
    Create -->|"utworzono"| Accept["Invitation.status=accepted"]
    Accept -->|"aktywacja"| Jwt["Sesja PyJWT (HttpOnly, SameSite=Lax)"]
    Reset -->|"nowe haslo"| Login
    Login -->|"sukces"| Jwt
    Jwt -->|"cookie"| Shell["Redirect: shell PWA 4 zakladki"]
    Shell -->|"gotowe"| End
    Jwt -->|"claims"| Me["GET /auth/me: profil + workspace_id"]
    Me -->|"profil 200"| End
    Jwt -->|"wylogowanie"| Logout["POST /auth/logout: uniewaznienie cookie"]
    Logout -->|"sesja zakonczona"| End
```

### 4.3 Tagi postępu (`P1` / `P2`)

| Węzeł | Strona | `slice_id` | `implementation_status` |
|---|---|---|---|
| `FN-01 IAM & PWA` (`row-19`) | P2 | `SL-01` | `in_progress` |
| `UC-01` (`row-10`) | P2 | `SL-01` | `in_progress` |
| `c4-api`, `c4-pg`, `c4-web` | P1 | `SL-01` | `in_progress` |

---

## 5. Blast Radius — podsumowanie wpływu (do oceny człowieka)

| Węzeł źródłowy | Direct | Indirect | Kluczowy wpływ |
|---|---|---|---|
| `FN-01` (`row-19`) | 1 (`UC-01`) | 28 | Wszystkie `ROL-*`, `UC-*`, `FN-*`, `SYS-*` — IAM dotyka całej macierzy uprawnień |
| `c4-api` | 6 | 2 | Caddy, Hermes, Notify, PostgreSQL, Redis, Web; pośrednio LLM + Portale |
| `c4-pg` | 1 | 7 | API → cały runtime; zmiana RLS wpływa na każde zapytanie tenantowe |
| `c4-web` | 2 | 6 | API + Caddy; pośrednio runtime |

**Wniosek:** `SL-01` jest **fundamentem przekrojowym** — zmiana auth/RLS dotyka każdego kolejnego slice'a (`SL-02..SL-07`). Zakres F1 ograniczono do HLD (encje + przepływ + tagi), bez kodu.

---

## 6. Bramka H1 — checklist akceptacji

Zatwierdź, gdy wszystkie poniższe są spełnione:

- [ ] Blast Radius (`FN-01`, `c4-api`, `c4-pg`, `c4-web`) przejrzany i zaakceptowany.
- [ ] Encje `P3` (`User`, `Workspace`, `WorkspaceMember`, `Invitation`, `PasswordResetToken`, `WorkspaceRole`, `InvitationStatus`) zgodne z `UC-01`/`FN-01`.
- [ ] Przepływ `P6: flow-sl01-auth` odwzorowuje invite → akceptacja → PyJWT → shell + login/reset/logout/me, w tym `410` dla wygasłego/użytego tokenu.
- [ ] `run_diagnostics` = `0` dla `dependencyCycles`, `emptyGroupCount`, `undescribedNodeCount`, `unlabeledFlowEdgeCount` na wszystkich 6 stronach (`P1`–`P6`); znany wyjątek `P4` `ep-2` (`GET /health` inline schema) odnotowany do F3.
- [ ] Rewizja wyjściowa zapisana: `4c334b65…b8edd827`.
- [ ] Decyzja: **APPROVE** (przejście do F2 `OpenPencil` / Bramka H2) lub **MODIFY** (sekcja 7).

**Rekord akceptacji:**

| Data | Akceptujący | Decyzja | Uwagi |
|---|---|---|---|
| `____-__-__` | `______________` | `APPROVE / MODIFY` | `______________` |

---

## 7. Procedura modyfikacji (gdy decyzja = MODIFY)

1. **Odczytaj aktualny stan** (nigdy nie zakładaj rewizji):
   ```
   get_context(filePath="docs/arch/real-estate-agent.case.json")
   → zapisz revision (aktualnie 4c334b65…b8edd827)
   ```
2. **Zastosuj poprawki jednym `apply_patch`** z `expectedRevision`:
   - zmiana atrybutu/opisu → `update_node` (`attributesPatch`),
   - korekta encji → `update_node` (`classAttributes`), usunięcie → `delete_node`,
   - nowa relacja → `add_edge`, korekta → `update_edge` / `delete_edge`,
   - nowy krok przepływu → `add_node` + `add_edge` (`pageId="page-6"`).
3. **Przelayoutuj zmienioną stronę:** `apply_patch` z `switch_page` + `autoLayout:true`, następnie przywróć `page-2`.
4. **Powtórz `run_diagnostics`** na zmienionych stronach — wymagane `0` w czterech licznikach.
5. **Zapisz nową rewizję** w sekcji 8 (ledger) i poproś o ponowną akceptację H1.

**Rollback (repo bez historii git — brak baseline):**

Ponieważ `master` nie ma jeszcze commitów, `git checkout` nie przywróci pliku. Rollback wykonaj **odwrotnym `apply_patch`** (z bieżącym `expectedRevision`):

1. `delete_page` `page-6` (usuwa `P6` wraz z węzłami/krawędziami).
2. `delete_edge` `p3-edge-7 … p3-edge-17` na `page-4`.
3. `delete_node` `User`, `Workspace`, `WorkspaceMember`, `Invitation`, `PasswordResetToken`, `WorkspaceRole`, `InvitationStatus` na `page-4`.
4. `update_node` z `removeAttributeKeys=["slice_id","implementation_status"]` dla `row-19`, `row-10`, `c4-api`, `c4-pg`, `c4-web` (opcjonalnie `description` na `P1`/`P3`).
5. `switch_page page-2` i ponowny `run_diagnostics`.

**Zalecenie na przyszłość:** przed pierwszym `apply_patch` w slice wykonaj kopię `docs/arch/real-estate-agent.case.json.bak` (jak w 3.5) — wtedy rollback to podmiana pliku.

> Zakaz: ręczna edycja JSON, edycja poza MCP, pomijanie `expectedRevision`.

---

## 8. Revision Ledger

| Krok | Operacja | Rewizja SHA-256 |
|---|---|---|
| Start | `get_context` | `bb46e379309cfc381dfb2429b39892c83ba45d98fca6c8d42a84a8afd042b857` |
| Batch 1 | P1 opisy/tagi + P3 encje/relacje | `9fe245a4fbb53ece62d4d5c537248f86a8bff1362da5f49dd79577a6a7111f71` |
| Batch 2 | P6 create + nodes/edges + switch | `b5e63db326a3f8021f2bb7195de961990b6c28854ec4e7319cd1d68ac67065a4` |
| Batch 3 | switch page-4 + layout LR | `20b35999a6141cea2cbcbe02e178ac9711950f45dff1b5efdd9c04e515e63ee1` |
| Batch 4 | switch page-2 (aktywna) | `7d13e374aadecff60154b9f464939520cb09a4249ef9bf44cd51a47e0fde704e` |
| Batch 5 | Weryfikacja: `ui-phase-0` ścieżka `.op` + `P6` `sl01-end`/`sl01-e14` | `3429b8e4c6ebd8e685232ebba4cb7aba1bf6f317c38632dec230ecbdccfb647c` |
| Batch 6 | switch page-6 + layout TD | `7bce14ea1c0f0d3d1331615847cf41517816c46071399129976a30b8b762d66e` |
| Batch 7 | switch page-2 (aktywna) | `31bcc0e9fcfcd736bbe4f3802f441cea7cc873b5ff8f4ac94d582a9453fb04b6` |
| Batch 8 | Opisy `attributes.description` dla `P5` (9), `P4` (18), `P6` (2) | `a6c1b11fa9fd41a915aaf1680f8c3f8a379a130ad9e75f525301edae0cbf7628` |
| Batch 9 | Wyrównanie SSoT 1–4 (`P2`, `P3` IAM, `P5` `+h-cron-maint`, `P6` `/auth/*` DAG) | `35721099ce99f3a68b40c1d6e13cda0bf86fbf39af9ea9c060a11dccf5d28f2f` |
| Batch 10 | switch page-3 + layout LR | `7f4ff83f7a1feba925db817985f57ee4b913d66e18f3833096012b06fd51d95c` |
| Batch 11 | switch page-4 + layout LR | `7803349bbb87b92c42b6e1a0bd00335a724519e33fd51418d4351678d76a22b3` |
| Batch 12 | switch page-6 + layout TD | `8c248e99e45473ccaf307f18b9be15a660f6850d5d309f1fc4036c5e266d52f8` |
| Batch 13 | switch page-2 (aktywna) | `4c334b6592ca90cbd980025f0c84c17968b67c0a2de834d71467b675b8edd827` |

---

## 9. Powiązane artefakty i źródła

- [docs/arch/real-estate-agent.case.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/real-estate-agent.case.json) — model SSoT (`P1`–`P6`), mutowany wyłącznie MCP `case-llm`.
- [docs/delivery_tasks.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/delivery_tasks.md) — backlog; `SL-01` F1 (status: **H1 do akceptacji**).
- [docs/frd_real-estate-agent_v2.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/frd_real-estate-agent_v2.md) — `UC-01`, `FN-01`, `BR-01/02`.
- [docs/arch/architektura_real-estate-agent.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/arch/architektura_real-estate-agent.md) — PostgreSQL 16 + RLS `workspace_id`, PyJWT.
- [docs/real-estate-agent_user_guide.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/real-estate-agent_user_guide.md) — podręcznik narzędzi E2E.
- [docs/case_llm_devops_v01.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/docs/case_llm_devops_v01.md) — architektura procesu MDAE Vertical Slice DevOps.
- [.agents/skills/case-llm-mdae-sync/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/case-llm-mdae-sync/SKILL.md), [.agents/skills/mdae-vertical-slice-devops/SKILL.md](file:///c:/GitHub/_space_Antigravity/real-estate-agent/.agents/skills/mdae-vertical-slice-devops/SKILL.md) — procedury MDAE.
- [openapi.json](file:///c:/GitHub/_space_Antigravity/real-estate-agent/openapi.json) — nadrzędny kontrakt API (F3), niezmieniony w F1.
