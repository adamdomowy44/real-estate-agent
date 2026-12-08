# Specyfikacja docelowa zakresu funkcjonalnego: Persony, Use Cases i architektura Mobile PWA (`real-estate-agent`)

Wersja: `v2.0 (Zatwierdzona)` · Data: `2026-12-02` · Status: **Zamrożone decyzje produktowo-architektoniczne (`[DECISION] D1–D10`) — gotowe do makietowania i implementacji na `MyFramework`**

## TL;DR

Docelowe **MVP (Faza 1)** aplikacji mobilnej `real-estate-agent` (Mobile-First PWA na `MyFramework`: SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` + FastAPI/OpenAPI 3.1) obsługuje **2 role operacyjne** — `Owner` (Kupujący indywidualny) oraz `PlatformAdmin` (osobna sekcja `/admin`) — z architekturą bazy i API od początku gotową na **Multi-Workspace (`workspace_id`)** dla Fazy 2 (`Member`, `Doradca`, `Viewer`). Aplikacja kliencka przyjmuje układ **4 zakładek Alert/Inbox-First** (`Oferty` · `Shortlista` · `Wyszukiwania` · `Więcej`) bez mapy WebGL w MVP, za to od dnia 1 dostarcza zasięg **całej Polski (TERYT ULIC)**, **Porównywarkę 2-kolumnową (`0 RPM`)**, **Asystenta filtrów/kryteriów (Read-Only / `Pydantic StrictModel`)** oraz pełne powiadomienia **Web Push (VAPID) + E-mail SMTP**. Wszystkie rozbieżności między `UX_layout_real-estate-agent_v1.md` a Tabelą 3 zostały rozstrzygnięte w 10 wiążących decyzjach (`D1–D10`).

---

## 1. Rejestr zatwierdzonych decyzji (`[DECISION] D1–D10`)

| ID      | Obszar                               | Zatwierdzona decyzja (`[DECISION]`)                                                                                                                                                                                                                | Wpływ na zakres MVP vs Faza 2                                                                                                                                 |
| ------- | ------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **D1**  | **Persony i RBAC**                   | **MVP:** `Owner` (Kupujący indywidualny — Personal Workspace) + `PlatformAdmin` (Operator). **Faza 2:** `Member`, `Doradca` (Multi-Workspace), `Viewer`.                                                                                           | Eliminuje w MVP ekrany głosowania, `@mention` i *Workspace Switcher*; wymaga zachowania izolacji danych od dnia 1.                                            |
| **D2**  | **Zasięg geograficzny**              | **Cała Polska od MVP:** pełnoekranowy mobilny **Location & Street Picker** (`Miasto -> Dzielnica -> Ulica`, TERYT ULIC) + limit aktywnych miast.                                                                                                   | Zastępuje statyczny `Tom Select` 18 dzielnic Warszawy z Tabeli 3; `GET /dictionaries` rozszerzony o prefiksowy indeks TERYT.                                  |
| **D3**  | **Układ nawigacji i odkrywanie**     | **4 zakładki Alert/Inbox-First** (`Oferty` · `Shortlista` · `Wyszukiwania` · `Więcej`) **bez mapy w MVP**.                                                                                                                                         | Maksymalna szybkość triage 1 ręką (`>=48×48 px`), brak narzutu WebGL w MVP. Mapa (`tabler-map.js` + 3-stanowy Bottom Sheet) przeniesiona do Fazy 2.           |
| **D4**  | **Ekran główny (`Oferty`)**          | Domyślnie widok **`Nowe` (Inbox-Zero)** + chip `Wszystkie w bazie` + kompaktowy pasek rytmu agenta (ostatni skan, baner okna R8, skrót wydania HTML).                                                                                              | Zastępuje osobną zakładkę `Pulpit` z Tabeli 3 bez utraty widoczności świeżości skanu i blokady R8.                                                            |
| **D5**  | **Tryby skanowania i harmonogram**   | **`Owner`:** prosty harmonogram (dni Pn–Nd + godzina) + 1 przycisk `Skanuj teraz` (pula żetonów/dzień, potwierdzenie kosztu, R8, 4-etapowy SSE w tle + Push). **`PlatformAdmin`:** `preview` (`preview/latest`), `Testowy pre-sweep`, `cron_expr`. | Chroni limit `~20 RPM` i koszty LLM przed nieświadomym wywoływaniem trybów diagnostycznych przez kupującego.                                                  |
| **D6**  | **Kanały powiadomień i raporty**     | **Web Push** (VAPID, iOS `standalone` Soft-Prompt, `Instant vs Digest`, osobista cisza nocna) **+ pełny E-mail SMTP** (raporty natywne/HTML, `force_unmark`, *double opt-in*, kłódka ostatniego adresu, test SMTP) w MVP.                          | `Telegram` odłożony do Fazy 2 / opcjonalny; pełne wsparcie iOS WebKit i ochrona przed *notification fatigue*.                                                 |
| **D7**  | **Narzędzia decyzyjne MVP**          | **Porównywarka 2-kolumnowa (`0 RPM`)** (w `Shortlista`, bez kalkulatora raty) **+ Asystent filtrów/kryteriów (Hermes Agent)** już w MVP.                                                                                                           | Dostarcza oba główne wyróżniki wspierające decyzję kupującego bez obciążania limitu `~20 RPM`.                                                                |
| **D8**  | **Granica bezpieczeństwa Asystenta** | Wyłącznie tryb **Read-Only / Propozycji (`Pydantic StrictModel`)** dla filtrów lokalnych (`0 RPM`) oraz kryteriów/harmonogramu profilu.                                                                                                            | Zawsze wymaga jawnego 1-tap `Zastosuj`; Asystent nigdy autonomicznie nie zleca skanu portali ani nie zużywa żetonów.                                          |
| **D9**  | **Separacja funkcji Admin**          | Twardy podział RBAC w tej samej aplikacji `MyFramework`: `Owner` widzi 4 zakładki PWA + izolowany reset swojego Workspace; `PlatformAdmin` pracuje w dedykowanej sekcji **`/admin`** (desktop-first + responsywnej).                               | Rozwiązuje konflikt Widoku 9 z Tabeli 3: `portals/health`, `alerts/ack`, `~20 RPM`, `backups/restore`, `audit` i zaproszenia `Owner` odseparowane w `/admin`. |
| **D10** | **Scoping API i polityka `Member`**  | Model danych i kontrakt OpenAPI 3.1 od MVP ze scopingiem **`workspace_id`**. Docelowa polityka `Member` (Faza 2): triage, głosowanie, komentarze i filtry `0 RPM` bez edycji harmonogramów i bez zużywania żetonów skanu.                          | Zero łamiących migracji przy wejściu w Fazę 2; całkowicie zamknięty brak RBAC dla roli `Member`.                                                              |

---

## 2. Macierz Persony × Use Cases (Docelowy model RBAC)

Dostęp do systemu odbywa się wyłącznie przez jednorazowe zaproszenia (`/invite/{token}` — `invite-only`).

| Use Case                                                                                     | Faza                          | Kupujący (`Owner` Personal)                | Operator (`PlatformAdmin`)                  | Współkupujący (`Member` — F2)    | Doradca (`Owner` Multi-WS — F2)        | Klient doradcy (`Viewer` — F2) |
| -------------------------------------------------------------------------------------------- | ----------------------------- | ------------------------------------------ | ------------------------------------------- | -------------------------------- | -------------------------------------- | ------------------------------ |
| **UC-01:** Onboarding `invite-only`, PWA, Web Push, motyw                                    | **MVP**                       | Pełny (własne konto/urządzenia)            | Wystawia zaproszenia `Owner` (`/admin`)     | Pełny (link od `Owner`)          | Pełny (link od `Admin`)                | Pełny (link od Doradcy)        |
| **UC-02:** Pasek rytmu agenta, baner R8, podsumowanie i *Activity Feed*                      | **MVP** (`Feed`: F2)          | Pasek rytmu + baner R8 + wydanie           | Brak (nie widzi Workspace)                  | Pasek rytmu + *Activity Feed*    | Pełny + *Workspace Switcher*           | Tylko odczyt                   |
| **UC-03:** Wyszukiwania, Location & Street Picker (TERYT), harmonogram, Asystent             | **MVP**                       | Pełny (dni/godzina + Asystent Read-Only)   | Kwoty, limity miast, `cron_expr` (`/admin`) | Brak edycji harmonogramu (`D10`) | Pełny per Workspace klienta            | Brak                           |
| **UC-04:** Katalog ofert (`Nowe` / `Wszystkie`), filtry `0 RPM`, Mapa Polski                 | **MVP** (`Mapa`: F2)          | Katalog + `Offcanvas` `0 RPM` (Mapa: F2)   | Brak                                        | Pełny (`0 RPM`)                  | Pełny per klient                       | Pełny (przypisane)             |
| **UC-05:** Detal, triage (`1–5`, `mute_future`), historia cen, Porównywarka 2-kol.           | **MVP** (3. oferta/kalk.: F2) | Pełny + Porównywarka 2-kol.                | Brak (nie widzi notatek)                    | Pełny (wspólna shortlista)       | Pełny (selekcja w terenie)             | Odczyt + porównywarka + głos   |
| **UC-06:** Współpraca: *Switcher*, Tablica Decyzyjna, *Agreement Meter*, `@mention`          | **Faza 2**                    | Zarządza rolami i zaprasza `Member`        | Brak (nie widzi komentarzy)                 | Głosuje, komentuje `@mention`    | Zarządza wieloma WS, zaprasza `Viewer` | Głosuje i komentuje            |
| **UC-07:** Centrum skanowania (`Live Run` SSE, żetony, praca w tle + Push)                   | **MVP**                       | 1 przycisk `Skanuj teraz` (w puli żetonów) | Pełny (`preview`, `pre-sweep`, kolejka)     | Brak uruchamiania skanu (`D10`)  | W puli żetonów per klient              | Brak                           |
| **UC-08:** Raporty natywne/HTML, ponowna wysyłka `0 RPM`, odbiorcy SMTP, `Instant/Digest`    | **MVP** (`Telegram`: F2)      | Pełny (raporty, SMTP, Push)                | Brak dostępu do treści raportów             | Odczyt raportów + własny Push    | Pełny (wysyłka do klientów)            | Odczyt raportów + własny Push  |
| **UC-09:** Higiena danych — izolowany reset historii Workspace (`confirm=true`)              | **MVP**                       | Pełny (wyłącznie własny WS)                | Brak (operuje na backupach ZIP)             | Brak                             | Pełny (izolowany per WS)               | Brak                           |
| **UC-10:** Administracja (`/admin`): zaproszenia, 7 portali, `~20 RPM`, ZIP `restore`, audyt | **MVP (Ops)**                 | Brak                                       | Pełny (wyłączna sekcja `/admin`)            | Brak                             | Brak                                   | Brak                           |

---

## 3. Architektura docelowa MVP (4 zakładki Mobile PWA + `/admin`)

System twardo rozdziela bezkosztową warstwę `0 RPM` (katalog, filtry, triage, porównywarka, podgląd raportów, propozycje Asystenta) od warstwy kosztowej `~20 RPM` (skraping 7 portali + weryfikacja LLM) oraz izoluje operacje administracyjne pod trasą `/admin`.

```mermaid
flowchart TD
    subgraph ClientPwa["Mobile-First PWA: Owner (4 Zakladki + Safe Area)"]
        TabOffers["1. Oferty (Domyslnie: Nowe Inbox-Zero)"]
        TabShortlist["2. Shortlista (Ulubione / Kontakt-Wizyty / Odrzucone)"]
        TabSearches["3. Wyszukiwania (Profile TERYT + Harmonogram)"]
        TabMore["4. Wiecej (Raporty HTML, Push, E-mail, Reset)"]

        TabOffers --> RhythmStrip["Pasek Rytmu Agenta (Ostatni Skan / Baner R8 / Wydanie HTML)"]
        TabOffers --> FilterCanvas["Offcanvas Filtrow 0 RPM + Chip Wszystkie w Bazie"]
        TabOffers --> AssistantSheet["Szuflada Asystenta Hermes Agent (Read-Only StrictModel)"]
        TabOffers --> DetailModal["Detal Oferty (Datagrid + Os Cen + Triage 1-5 + mute_future)"]

        TabShortlist --> Compare2Col["Porownywarka 2-Kolumnowa (0 RPM)"]
        TabSearches --> SearchWizard["Kreator 3-Krokowy + Location Street Picker TERYT + Licznik 0 RPM"]
        TabSearches --> LiveScan["Skanuj Teraz (Koszt + Pula Zetonow + 4-Etapowy SSE + W Tle Push)"]
        TabMore --> DeliveryPush["Web Push VAPID (Soft-Prompt iOS + Cisza Nocna + Instant/Digest)"]
        TabMore --> ReportsReset["Raporty HTML + Odbiorcy Double Opt-In + Izolowany Reset WS"]
    end

    subgraph AdminSection["Sekcja /admin (Twardy RBAC: PlatformAdmin)"]
        AdminInvites["Zaproszenia invite-only (Owner)"]
        AdminHealth["Kondycja 7 Portali (.tracking) + Alerty (ack) + Budzet 20 RPM"]
        AdminDiag["Tryby Diagnostyczne (preview / Testowy pre-sweep / cron_expr)"]
        AdminBackups["Kopie ZIP (backups / restore) + Dziennik Audytu"]
    end

    subgraph BackendLayer["MyFramework Backend (FastAPI + OpenAPI 3.1 + workspace_id)"]
        SharedCatalog["Wspoldzielony Katalog Ofert (City-Level Ingestion + Redis Coalescing)"]
        ScraperJobs["Asynchroniczny Skraper 7 Portali + Weryfikacja LLM"]
        NotifyHub["Web Push (VAPID) + SMTP (Double Opt-In)"]
    end

    ClientPwa -->|"0 RPM REST <200ms"| SharedCatalog
    LiveScan -->|"Limit Zetonow + R8 + SSE"| ScraperJobs
    AdminSection -->|"Nadzór + Kwoty + Restore"| ScraperJobs
    ScraperJobs --> SharedCatalog
    ScraperJobs --> NotifyHub
```

---

## 4. Szczegółowy katalog Use Cases i funkcjonalności

### UC-01: Onboarding `invite-only`, autoryzacja SSR, instalacja PWA i Web Push `[MVP]`

* **Persony:** `Owner` (konsument zaproszenia), `PlatformAdmin` (wystawca w `/admin`); w Fazie 2 także `Member`, `Doradca`, `Viewer`.
* **Funkcjonalności:**
  * Jednorazowy link `/invite/{token}` (np. ważność 72h) -> ustawienie hasła (`pwdlib[argon2]`), sesja `PyJWT` w cookie `HttpOnly; Secure; SameSite=Lax`, SSR `+layout.server.ts` (natychmiastowy start bez migotania i automatyczna autoryzacja `EventSource` SSE).
  * Dwufazowy Onboarding PWA: wykrywanie `!matchMedia('(display-mode: standalone)')` -> dyskretny baner instalacyjny (instrukcja iOS Safari *Udostępnij -> Dodaj do ekranu początkowego*; Android `beforeinstallprompt`).
  * **Soft-Permission Pre-Prompt Web Push (VAPID):** wyświetlany w trybie `standalone` po zapisaniu 1. wyszukiwania; wywołanie `Notification.requestPermission()` wyłącznie na kliknięcie `Włącz powiadomienia` (przycisk `Może później` chroni przed stanem `denied`); obsługa stanu `denied` przez instrukcję w `Więcej`.
  * Zarządzanie urządzeniami (iPhone/Android/Desktop), akcja `Wyślij testowy Push`, konfiguracja **osobistej ciszy nocnej Push** (np. `22:00–07:00`) oraz przełącznik motywu (`light` / `dark` / `auto`).
* **Komponenty Tabler / PWA:** `static/manifest.webmanifest`, `src/service-worker.ts` (handlery `push` + `notificationclick` z deep-linkiem, bypass `/api/*` i `text/event-stream`), `.card`, `.modal-sm`, `.form-switch`.

### UC-02: Pasek rytmu agenta, baner okna ciszy R8 i podsumowanie operacyjne `[MVP]` (`Activity Feed` i `Switcher`: `[Faza 2]`)

* **Persony:** `Owner` (MVP); w Fazie 2 także `Member`, `Doradca`, `Viewer`.
* **Funkcjonalności (MVP — wbudowane w górną strefę zakładki `Oferty` zgodnie z `D4`):**
  * Kompaktowy **Pasek rytmu agenta:** czas ostatniego i następnego skanu, status połączenia SSE (`.status-dot-animated`), pozostała dzienna pula żetonów skanu (np. `2/3 skany`).
  * Warunkowy **banner okna ciszy R8** (`.alert`) z odliczaniem do końca systemowej blokady skanowania.
  * Karta najnowszego wydania (`Poranne wydanie`, liczba nowych dopasowań i spadków cen) ze skrótem 1-tap `HTML ↗` do podglądu raportu.
* **Rozszerzenia Fazy 2:** osobna zakładka `Puls` z siatką KPI 2×2 (w tym `Spór zespołu`), chronologiczny *Activity Feed* (`.timeline`) oraz *Workspace Context Bar* z kolorowym przełącznikiem przestrzeni (*Workspace Switcher*).
* **Komponenty Tabler:** `.alert`, `.badge`, `.card`, `.status-dot-animated`, `.trending`, `.timeline` (F2).

### UC-03: Wyszukiwania, Location & Street Picker (TERYT), harmonogram i Asystent `[MVP]`

* **Persony:** `Owner` (MVP); w Fazie 2 `Doradca` (per Workspace klienta), bez edycji dla `Member` (`D10`) i `Viewer`.
* **Funkcjonalności (MVP):**
  * Lista kart profili wyszukiwania (`Mieszkania`, `Domy`, własne) z badge statusu (`Aktywne` / `Wstrzymane`), świeżością skanu miasta, datą kolejnego wykonania (`next_run_at`), licznikiem wykorzystanych miast (np. `2/3 miast w planie`) oraz wskaźnikiem blokady R8.
  * **3-krokowy kreator mobilny** (`.modal-fullscreen-sm-down` + `.steps`):
    * *Krok 1 (Gdzie i co):* nazwa profilu, typ (`.form-selectgroup`: `Mieszkania` / `Domy`), rynek (`pierwotny` / `wtórny`), **Mobilny Location & Street Picker (Cała Polska, `D2`)** — pełnoekranowe wyszukiwanie z autofokusem i kategoriami z ikonami (`🏙️ Miasto`, `📍 Dzielnica/Osiedle`, `🛣️ Ulica` z TERYT ULIC), ostatnie wybory, usuwalne chipy `.tag-list`, walidacja limitu miast (`HTTP 403 Quota`; dodatkowe ulice w wybranym mieście = `0 RPM`).
    * *Krok 2 (Budżet i parametry):* budżet max PLN (obsługa skrótów `1.9m` / szybkie skoki `±50k`/`±100k`, walidacja `422` przez `parseFastApiError()`), min. m², min. pokoje (stepper / `.nav-segmented`), świeżość dni.
    * *Krok 3 (Harmonogram i podgląd `0 RPM`):* **licznik pasujących ofert na żywo w zebranej bazie** przed zapisem, harmonogram podstawowy (`Włączony` `.form-switch`, godzina `input type="time"`, chipy dni `Pn–Nd`, opóźnienie raportu e-mail w minutach, powód wstrzymania) oraz wybór kadencji powiadomień.
  * **Asystent filtrów i kryteriów (Hermes Agent, `D7`–`D8`):** dolna szuflada `.offcanvas-bottom` / `.chat` z gotowymi *Prompt Chips* (np. *„Obniż budżet o 10%”*, *„Dodaj sąsiednie ulice”*, *„Przenieś harmonogram na Pn–Pt 07:00”*) i dyktowaniem głosowym; zwraca zwalidowaną kartę propozycji (`Pydantic StrictModel`) z liczbą pasujących ofert (`0 RPM`) i wymaga jawnego 1-tap `Zastosuj` (nigdy sam nie uruchamia skanu).
* **Wyłącznie w `/admin` (`D5`):** tryb zaawansowany `cron_expr`.
* **Komponenty Tabler:** `.modal-fullscreen-sm-down`, `.steps`, `.form-selectgroup`, `.tag-list`, `.number-input`, `.nav-segmented`, `.form-switch`, `.offcanvas-bottom`, `.chat`, `.text-shimmer`.

### UC-04: Katalog ofert (`Nowe` / `Wszystkie`), filtry lokalne `0 RPM` i Mapa Polski `[MVP]` (`Mapa`: `[Faza 2]`)

* **Persony:** `Owner` (MVP); w Fazie 2 także `Member`, `Doradca`, `Viewer`.
* **Funkcjonalności (MVP — zakładka `Oferty`):**
  * Domyślny widok **`Nowe` (Inbox-Zero, `D4`)** z dedykowanym stanem pustym `.empty` (*„Wszystkie oferty ocenione!”* + CTA do `Shortlisty` / przełącznik na `Wszystkie w bazie`).
  * Poziomy pasek przewijanych chipów (`.tag-list`): `Nowe (N)`, `Wszystkie w bazie`, `Spadki cen`, aktywne lokalizacje; pasek sortowania.
  * **Karta oferty („Reguła 4 danych”, zero scrolla poziomego):** (1) cena + badge `zł/m²` + `.trending` spadku + badge portalu w kolorach `render_report.py`; (2) metraż + pokoje + piętro/winda; (3) `Miasto · Dzielnica · Ulica` + świeżość/wydanie; (4) chipy flag (`winda: brak info`, `data nieznana`) + pasek 1-tap triage (`>=48×48 px`: `Odrzuć`, `Szczegóły`, `Ulubiona`).
  * **Formatka filtrów lokalnych (`Offcanvas`, `0 RPM`, `<200 ms`):** typ (`mieszkania`/`domy`), wielokrotny wybór lokalizacji (TERYT), zakres ceny, min. m², min. pokoje, portale źródłowe, rynek, przełącznik „Ukryj odrzucone”, wyszukiwanie tekstowe.
* **Rozszerzenie Fazy 2 (`D3`):** pełnoekranowa **Mapa Polski** (`tabler-map.js` + MapLibre GL JS v6 + OpenFreeMap, leniwe ładowanie, bąbelki dzielnicowe -> piny cenowe `.map-marker-pin`) + **3-stanowy niemodalny Bottom Sheet** (`Peek ~18–24%` / `Połowa ~48–50%` / `Pełny ~88–92%`) działający wyłącznie na zebranej bazie (`0 RPM`; na desktopie `>=992px` Split-View 50/50).
* **Komponenty Tabler:** `.card`, `.badge`, `.trending`, `.tag-list`, `.offcanvas`, `.empty`, `.placeholder-glow`, `tabler-map.js` (F2).

### UC-05: Detal oferty, triage, historia cen i Porównywarka 2-kolumnowa `[MVP]`

* **Persony:** `Owner` (MVP); w Fazie 2 także `Member`, `Doradca`, `Viewer` (odczyt + porównywarka + głos/komentarz).
* **Funkcjonalności (MVP):**
  * Pełnoekranowy detal (`.modal-fullscreen-sm-down` na mobile / `.offcanvas-end` na desktopie): galeria (`.carousel`), parametry (`.datagrid`), CTA `Otwórz ogłoszenie ↗` + `Kopiuj link` (`.clipboard`).
  * **Historia zmian ceny:** chronologiczna oś korekt ceny z kolejnych skanów (`.timeline`) + mini wykres trendu (`.sparkline`).
  * **Formatka Triage (przyklejona strefa kciuka / Bottom Sheet):** segment statusu (`.nav-segmented`: `Nowa` / `Ulubiona` / `Kontakt` / `Wizyta` / `Odrzucona`), ocena gwiazdkowa `1–5` (`data-star-rating`), `textarea` notatki (`.autosize`), przełącznik „Pomiń w kolejnych raportach” (`mute_future`).
  * **Zakładka `Shortlista`:** podzakładki `.nav-tabs` (`Ulubione` · `Kontakt i Wizyty` · `Odrzucone`) z podglądem notatek.
  * **Porównywarka 2-kolumnowa (`0 RPM`, `D7`):** uruchamiana z `Shortlisty`, z przypiętym górnym nagłówkiem ceny i zielonym wyróżnieniem korzystniejszej wartości (`zł/m²`, metraż, piętro/winda, korekta ceny, portal).
* **Rozszerzenie Fazy 2:** przełącznik 3. oferty oraz kalkulator raty / oferty negocjacyjnej.
* **Komponenty Tabler:** `.modal-fullscreen-sm-down`, `.carousel`, `.datagrid`, `.timeline`, `.sparkline`, `.nav-segmented`, `.switch-icon`, `data-star-rating`, `.autosize`, `.clipboard`, `.nav-tabs`.

### UC-06: Współpraca w przestrzeni współdzielonej (*Co-buying* & Doradca–Klient) `[Faza 2]`

* **Persony:** `Owner` (Shared Workspace / Doradca), `Member`, `Viewer`.
* **Funkcjonalności (Faza 2 — gotowe dzięki scopingowi `workspace_id` z `D10`):**
  * *Workspace Switcher* z kolorowym akcentem przestrzeni i automatycznym czyszczeniem filtrów lokalnych.
  * Zapraszanie członków (`invite-only` z rolą `Member` lub `Viewer` — wyłącznie `Owner`).
  * Mobilna Tablica Decyzyjna: 4 zakładki `.nav-tabs` (`Do oceny` · `Spór` · `Faworyci` · `Odrzucone`) na mobile -> 4 kolumny Kanban (`Sortable`) na desktopie `>=992px`.
  * *Agreement Meter*, awatary głosów (`.avatar-list`: `Tak` / `Dyskusja` / `Pas`, cele `>=48 px`), wątkowane komentarze `.mention` (natychmiastowy Web Push), miękka ochrona przed odrzuceniem faworyta partnera (wymagany krótki komentarz).

### UC-07: Centrum skanowania na żywo (`Live Run` SSE / Ochrona RPM) `[MVP]`

* **Persony:** `Owner` (uproszczony tryb kliencki w puli żetonów, `D5`), `PlatformAdmin` (tryby diagnostyczne w `/admin`); w Fazie 2 `Doradca` (w puli per klient), brak uruchamiania dla `Member` (`D10`) i `Viewer`.
* **Funkcjonalności (MVP — `Owner`):**
  * 1 przycisk `Skanuj teraz` otwierający **modal potwierdzenia kosztu:** świeżość danych miasta, szacowany czas (`~2–4 min`), zużycie `1 żetonu` z dziennej puli, informacja o współdzieleniu skanu per miasto (*Redis coalescing*) oraz blokada przy aktywnym **oknie ciszy R8** lub wyczerpanym limicie dziennym (z powrotem do bazy `0 RPM`).
  * **Live Stepper 4-etapowy po SSE** (`ResourceStream` + `Last-Event-ID`): `Kolejka -> Pre-sweep -> Weryfikacja LLM -> Raport e-mail` (`.steps` + `.status-dot-animated`), uproszczony wskaźnik postępu 7 portali bez technicznych logów błędów.
  * **Praca w tle + Web Push:** przycisk „Działaj w tle i powiadom Web Push” umożliwiający zamknięcie aplikacji na czas skanu i powrót przez deep-link po zakończeniu.
* **Funkcjonalności (MVP — wyłącznie `/admin`, `D5`):** wybór trybu `Szybki podgląd` (`preview`), `Testowy pre-sweep`, `Pełny skan` (`full_scan`), podgląd niezweryfikowanych kandydatów (`GET /searches/{id}/preview/latest`) oraz szczegółowa tabela statusów 7 portali.
* **Komponenty Tabler:** `.modal`, `.steps`, `.status-dot-animated`, `.badge`, `.alert`.

### UC-08: Raporty HTML, odbiorcy e-mail i reguły powiadomień `[MVP]` (`Telegram`: `[Faza 2]`)

* **Persony:** `Owner` (MVP); w Fazie 2 `Doradca` (pełny), `Member` / `Viewer` (odczyt raportów i własny Push).
* **Funkcjonalności (MVP — zakładka `Więcej` + skrót ostatniego wydania w `Oferty`):**
  * **Archiwum raportów:** lista z badge statusu wysyłki (`Wysłany` / `Niewysłany`), wyróżniona karta `Najlepsza okazja cenowa`, przełącznik widoku `Karty natywne` / `Podgląd HTML (iframe)`.
  * **Ponowna wysyłka (`0 RPM`):** modal wyboru odbiorców (wszyscy z listy lub wybrany adres) + checkbox `force_unmark` (wymuszenie ponownej wysyłki bez uruchamiania skanu).
  * **Odbiorcy e-mail (*Double Opt-In*):** dodawanie adresu (`input type="email"`) z przypisaniem do profili wyszukiwania (checkboxy), status weryfikacji *double opt-in*, **kłódka na ostatnim chronionym adresie** (blokada usunięcia jedynego odbiorcy), akcja `Wyślij e-mail testowy` i dziennik ostatnich wysyłek SMTP.
  * **Macierz powiadomień `Instant vs Digest` (`D6`):** natychmiastowy Web Push wyłącznie dla zdarzeń krytycznych (spadek ceny faworyta, wybrane ulice z kadencją `Instant`, gotowe wydanie po skanie, w F2 wzmianka `@`) oraz zbiorczy `Digest` dla pozostałych aktualizacji; respektowanie osobistej ciszy nocnej.
* **Rozszerzenie Fazy 2:** opcjonalny kanał `Telegram`, wysyłka raportu HTML bezpośrednio ze zgody w `Decyzjach`, reguły `Instant/Digest` per Workspace.
* **Komponenty Tabler:** `.card`, `.badge`, `iframe`, `.modal`, `.form-check`, `.list-group`.

### UC-09: Higiena danych — izolowany reset historii Workspace `[MVP]`

* **Persony:** `Owner` (MVP); w Fazie 2 `Doradca` (per Workspace); brak dostępu dla `Member` i `Viewer`.
* **Funkcjonalności (MVP — sekcja w zakładce `Więcej`, `D9`):**
  * Formularz destruktive (`.modal.modal-sm` + `.modal-status.bg-danger`): wybór zakresu (`Starsze niż 7 dni` / `Cała historia`), jawny komunikat o izolacji (wyłącznie ten Workspace — brak wpływu na katalog globalny i inne przestrzenie), wymagany checkbox `confirm=true` oraz informacja o automatycznym snapshotcie ZIP po stronie serwera.
  * Potwierdzenie wykonania przez `.toast` i odświeżenie liczników `Nowe` / `Odrzucone`.

### UC-10: Administracja platformy (`/admin`): zaproszenia, 7 portali, `~20 RPM`, kopie ZIP i audyt `[MVP — Ops]`

* **Persony:** wyłącznie `PlatformAdmin` (`D9`).
* **Funkcjonalności (MVP — wydzielona, responsywna sekcja `/admin`):**
  * Zarządzanie dostępem `invite-only`: generowanie, przegląd i unieważnianie jednorazowych zaproszeń dla kont `Owner`.
  * Kondycja 7 portali (`.tracking` — Otodom, OLX, Gratka, Adresowo, Domplace, KupBezposrednio, Bezposrednio) + lista alertów operacyjnych z akcją `Potwierdź` (`ack`) i szybkim CTA („Ponów skan”).
  * Monitoring globalnego budżetu `~20 RPM`, licznika aktywnych miast w katalogu współdzielonym i kwot użytkowników (limity miast i dziennych żetonów skanu).
  * Tryby diagnostyczne skanowania (`preview`, `Testowy pre-sweep`, `cron_expr`, podgląd `preview/latest`).
  * Zarządzanie kopiami zapasowymi ZIP (lista `backups` i odtwarzanie `restore` chronione modalem `.modal-status.bg-danger`) oraz przegląd dziennika audytu (`GET /audit`).

---

## 5. Docelowy kontrakt OpenAPI 3.1 (MVP vs Faza 2)

Wszystkie endpointy domenowe klienta od MVP przyjmują kontekst `{workspace_id}` (ścieżka `/workspaces/{workspace_id}/...` lub nagłówek/kontekst sesyjny zwalidowany po RBAC zgodnie z `D10`).

| Moduł                          | Endpointy z Tabeli 3 (włączone do MVP)                                                                                                                                                                                                                                    | Nowe endpointy wymagane w MVP                                                                                                                             | Zakres Fazy 2                                                                  |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| **Auth i Invite-Only**         | —                                                                                                                                                                                                                                                                         | `POST /admin/invites`, `GET/POST /invites/{token}`, sesja SSR `PyJWT` (`HttpOnly`)                                                                        | `POST /workspaces/{ws_id}/invites` (`Member`/`Viewer`)                         |
| **Pulpit / Rytm**              | `GET /dashboard/summary` (rozszerzony o `r8_window`, `quota`, `last_scan_at`)                                                                                                                                                                                             | —                                                                                                                                                         | `GET /workspaces/{ws_id}/activity` (*Activity Feed*), `GET /workspaces`        |
| **Słowniki i TERYT**           | `GET /dictionaries`                                                                                                                                                                                                                                                       | `GET /dictionaries/locations?q=...` (prefiks TERYT: `city`/`district`/`street`)                                                                           | Agregacje/klastry mapowe (bounding-box)                                        |
| **Katalog i Triage**           | `GET /listings`, `GET /listings/{key}`, `PATCH /listings/{key}/triage`                                                                                                                                                                                                    | —                                                                                                                                                         | `POST /listings/{key}/votes`, `GET/POST /listings/{key}/comments` (`@mention`) |
| **Wyszukiwania i Asystent**    | `GET/POST /searches`, `PATCH /searches/{id}/criteria`, `PATCH /searches/{id}/schedule`                                                                                                                                                                                    | `POST /searches/preview-count` (`0 RPM`), `POST /assistant/propose` (`Read-Only StrictModel`)                                                             | —                                                                              |
| **Skanowanie SSE**             | `POST /searches/{id}/runs`, `GET /runs/{id}`, `GET /runs/{id}/events` (SSE)                                                                                                                                                                                               | Kontrola żetonów i blokady R8 w `POST .../runs`                                                                                                           | —                                                                              |
| **Raporty i Powiadomienia**    | `GET /reports`, `GET /reports/{id}`, `GET /reports/{id}/html`, `POST /reports/{id}/resend`, `GET/POST /email/recipients`, `DELETE /email/recipients/{addr}`, `GET /email/deliveries`, `POST /email/test`                                                                  | `GET/POST/DELETE /push/subscriptions` (VAPID), `PATCH /push/preferences` (`Instant/Digest` + cisza nocna), `POST /push/test`, weryfikacja *double opt-in* | Integracja `Telegram`, eksport raportu z `Faworytów`                           |
| **Higiena i Admin (`/admin`)** | **Klient:** `POST /history/maintenance/reset` (scoped do `ws_id`). **Wyłącznie `/admin`:** `GET /searches/{id}/preview/latest`, `GET /alerts`, `POST /alerts/{id}/ack`, `GET /portals/health`, `GET /history/backups`, `POST /history/backups/{id}/restore`, `GET /audit` | `GET /admin/rpm-budget`, `PATCH /admin/users/{id}/quotas`                                                                                                 | —                                                                              |

---

## 6. Słownik kanoniczny (ujednolicenie terminologii)

* **Profil wyszukiwania** (`Wyszukiwania` w nawigacji): zapisane kryteria + harmonogram skanowania (nie mylić z alertami operacyjnymi `/alerts` w `/admin`).
* **Okno ciszy R8** vs **Cisza nocna Push**: *Okno ciszy R8* = systemowa blokada uruchamiania skanów 7 portali; *Cisza nocna Push* = osobista preferencja użytkownika wyciszająca powiadomienia Web Push w wybranych godzinach.
* **Wyciszenie oferty (`mute_future`)**: flaga w rekordzie triage wykluczająca ogłoszenie z przyszłych raportów i widoku `Nowe` w danym Workspace.
* **Status triage** (`Nowa / Ulubiona / Kontakt / Wizyta / Odrzucona`) vs **Głos zespołu** (`Tak / Dyskusja / Pas` — Faza 2): status triage opisuje etap pracy nad ofertą, a głos służy wyznaczaniu konsensusu w wieloosobowym Workspace.
* **Izolowany reset historii Workspace** vs **Kopie zapasowe ZIP (`restore`)**: reset w `Więcej` czyści wyłącznie historię widzianych/odrzuconych jednego Workspace (z automatycznym snapshotem serwerowym); pełne zarządzanie i odtwarzanie kopii ZIP należy wyłącznie do `PlatformAdmin` w `/admin`.

---

## 7. Kontrola jakości (Quality Check)

### Pokrycie wymagań funkcjonalnych i niefunkcjonalnych

| Wymaganie                                                                                                                                                                                                               | Status          | Pokrycie w specyfikacji `v2.0`                                                                                               |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Uporządkowanie funkcjonalności per Use Case i per Persona                                                                                                                                                               | ✅ Zamknięte     | Sekcja 2 (Macierz RBAC 5 person × 10 UC) i Sekcja 4 (UC-01–UC-10).                                                           |
| Rozstrzygnięcie wszystkich konfliktów między `UX_layout` a Tabelą 3                                                                                                                                                     | ✅ Zamknięte     | Sekcja 1 (`[DECISION] D1–D10`) — brak pozostałych punktów `[NO DATA]` i otwartych pytań.                                     |
| Ergonomia Mobile-First (`375–430 px`, Thumb Zone, `>=48×48 px`, `safe-area-inset-bottom`, WCAG 2.2 AA, `light/dark/auto`)                                                                                               | ✅ Pokryte       | UC-01, UC-04, UC-05, układ 4-zakładkowy (`D3`–`D4`).                                                                         |
| 5 stanów UX (`Loading`, `Populated`, `Empty`, `422/409` przez `parseFastApiError()`, `Destructive`)                                                                                                                     | ✅ Pokryte       | UC-03 (`422`/`403 Quota`), UC-04 (`.placeholder-glow`, `.empty`), UC-09 i UC-10 (`.modal-status.bg-danger`, `confirm=true`). |
| Ochrona wydajności i budżetu (`0 RPM` lokalnie `<200 ms`, `~20 RPM` skrapingu, SSE `Last-Event-ID`, `Redis coalescing`)                                                                                                 | ✅ Pokryte       | Sekcja 3, UC-03, UC-04, UC-07, UC-10.                                                                                        |
| Bezpieczeństwo i prywatność (`invite-only`, RBAC, `HttpOnly` `PyJWT`, izolacja `workspace_id`, `Pydantic StrictModel` Read-Only, *double opt-in*)                                                                       | ✅ Pokryte       | `D8`–`D10`, UC-01, UC-03, UC-08, UC-09, UC-10.                                                                               |
| Spójność terminologiczna (`MyFramework`, `SvelteKit 2`, `Svelte 5`, `@tabler/core@1.7.5`, `FastAPI`, `Pydantic v2`, `OpenAPI 3.1`, `ResourceStream`, `VAPID`, `TERYT ULIC`, `SMTP`, `render_report.py`, `Hermes Agent`) | ✅ Zweryfikowane | Sekcja 5 i Sekcja 6 (wszystkie nazwy spójne ze źródłami i standardami `MyFramework`).                                        |

---

## 8. Źródła

* UX_layout_real-estate-agent_v1.md
* Załączona Tabela 3 („Mapa widoków i formatek mobilnej aplikacji Tabler”)
* real-estate-pwa-mockups2.html
* real-estate-pwa-mockups.html
* rynek_app_real_estate.md
* Decyzje właściciela produktu z sesji `/grill-me` (`2026-12-02`, `D1–D10`).
