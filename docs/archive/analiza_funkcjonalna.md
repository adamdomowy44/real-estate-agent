# Analiza funkcjonalna aplikacji mobilnej `real-estate-agent` (Mobile-First PWA na `MyFramework`)

Wersja: `v1.0` · Data: `2026-12-02` · Status: **Specyfikacja bazowa oparta na zatwierdzonych decyzjach `[DECISION] D1–D10`**

## TL;DR

Dokument precyzyjnie definiuje **5 person RBAC (`P1–P5`)** oraz **22 atomowe funkcjonalności (`F-01–F-22`)** aplikacji `real-estate-agent`, uporządkowane według **7 etapów cyklu pracy** i przypisane do **MVP (Faza 1)** lub **Fazy 2**. W **MVP** aktywne są wyłącznie dwie role — **Kupujący indywidualny (`Owner`)** w 4-zakładkowym PWA (`Oferty` · `Shortlista` · `Wyszukiwania` · `Więcej`) oraz **Operator (`PlatformAdmin`)** w odizolowanej sekcji `/admin` — przy pełnej gotowości modelu danych i API (`workspace_id`) na wejście ról zespołowych i doradczych w Fazie 2. Sekcja 4 zawiera kompletną **macierz dostępu (kto, do czego, na jakim etapie procesu i w której fazie wdrożenia)**.

---

## 1. Precyzyjny opis person (Role RBAC)

Wszystkie konta w systemie powstają wyłącznie w modelu **`invite-only`** (`/invite/{token}`) — brak publicznej rejestracji.

### P1. Kupujący indywidualny (`Owner` — Personal Workspace) · `[MVP]`
* **Profil i kontekst użycia:** osoba poszukująca mieszkania lub domu na własne potrzeby w Polsce; korzysta głównie ze smartfona (`375–430 px`) jedną ręką w krótkich sesjach (30–90 s po otrzymaniu powiadomienia Web Push lub porannego raportu HTML).
* **Sposób dołączenia:** jednorazowy link zaproszeniowy (`/invite/{token}`) wygenerowany przez `PlatformAdmin`.
* **Główne cele:** szybkie przeglądanie wyłącznie nowych, zweryfikowanych ogłoszeń z 7 portali, natychmiastowy triage (`Odrzuć / Ulubiona`), śledzenie historii obniżek cen, porównywanie faworytów oraz pełna kontrola kryteriów bez ręcznego przeszukiwania portali.
* **Zakres uprawnień w MVP:** pełne zarządzanie własnym Personal Workspace (wyszukiwania w całej Polsce w limicie aktywnych miast, harmonogram dni/godzina, uruchamianie skanów w dziennej puli żetonów, katalog i filtry `0 RPM`, triage `1–5` + notatki + `mute_future`, Porównywarka 2-kolumnowa, Asystent filtrów Read-Only, raporty HTML i ponowna wysyłka, odbiorcy e-mail *double opt-in*, Web Push VAPID, izolowany reset własnej historii).
* **Twarde ograniczenia (czego NIE widzi i NIE może robić):** nie widzi kondycji 7 portali, kolejki globalnej, budżetu `~20 RPM`, kopii ZIP `restore`, logów audytu, trybów diagnostycznych (`preview`, `Testowy pre-sweep`, `cron_expr`) ani danych innych przestrzeni. W MVP nie zaprasza innych osób (dochodzi w Fazie 2 po aktywacji Shared Workspace).

### P2. Operator (`PlatformAdmin`) · `[MVP]`
* **Profil i kontekst użycia:** administrator i opiekun techniczny platformy pracujący głównie z desktopu (z responsywnym dostępem awaryjnym z telefonu) w dedykowanej, chronionej RBAC sekcji **`/admin`**.
* **Sposób dołączenia:** konto administracyjne nadane przy wdrożeniu systemu.
* **Główne cele:** kontrola dostępu `invite-only`, utrzymanie stabilności skrapera 7 portali w limicie `~20 RPM`, szybka reakcja na blokady portali, zarządzanie limitami użytkowników i bezpieczeństwem kopii zapasowych.
* **Zakres uprawnień w MVP:** pełny dostęp do `/admin`: generowanie i unieważnianie zaproszeń dla kont `Owner`, podgląd kondycji 7 portali (`.tracking`), obsługa alertów operacyjnych (`ack` + „Ponów skan”), monitoring budżetu `~20 RPM` i aktywnych miast, edycja kwot (limit miast i dziennych skanów), uruchamianie trybów diagnostycznych (`preview` + `preview/latest`, `Testowy pre-sweep`, `cron_expr`), zarządzanie kopiami ZIP (`backups` / `restore`) oraz dziennik audytu (`GET /audit`).
* **Twarde ograniczenia (czego NIE widzi):** zgodnie z zasadą prywatności nie ma wglądu w prywatne notatki triage, oceny gwiazdkowe, komentarze zespołowe ani prywatną korespondencję raportową użytkowników.

### P3. Współkupujący (`Member` — Shared Workspace) · `[Faza 2]`
* **Profil i kontekst użycia:** partner/małżonek lub członek rodziny kupujący nieruchomość wspólnie z `Ownerem`; korzysta mobilnie z tej samej puli ofert.
* **Sposób dołączenia:** jednorazowy link zaproszeniowy wygenerowany przez `Owner` w ustawieniach Shared Workspace.
* **Główne cele:** wspólna selekcja ofert na telefonie, sygnalizowanie rozbieżności (*Agreement Meter*, zakładka `Spór`), wymiana krótkich uwag (`@mention`) oraz otrzymywanie własnych powiadomień Web Push.
* **Zakres uprawnień w Fazie 2 (zgodnie z `[DECISION] D10`):** pełny dostęp do katalogu i filtrów lokalnych (`0 RPM`), detalu, historii cen, porównywarki, wspólnego triage/głosowania (`Tak / Dyskusja / Pas`), komentarzy `@mention`, podglądu raportów HTML, *Activity Feed* oraz własnych preferencji Web Push.
* **Twarde ograniczenia (`D10`):** nie może edytować zapisanych profili wyszukiwań i harmonogramów, nie może zużywać dziennej puli żetonów skanu `Ownera`, nie może zapraszać/usuwać członków, zmieniać ról, usuwać Workspace ani resetować historii Workspace.

### P4. Doradca nieruchomości (`Owner` — Multi-Workspace) · `[Faza 2]`
* **Profil i kontekst użycia:** profesjonalny pośrednik obsługujący jednocześnie wielu klientów kupujących (osobny Workspace na każdego klienta); pracuje w terenie ze smartfona (szybka selekcja przed spotkaniem) oraz z desktopu (`>=992px`: Split-View mapy i 4-kolumnowy Kanban).
* **Sposób dołączenia:** jednorazowy link zaproszeniowy wygenerowany przez `PlatformAdmin`.
* **Główne cele:** szybkie przełączanie kontekstu klientów bez mieszania ofert (*Workspace Switcher*), selekcja i wysyłka dopracowanych raportów HTML (z *Faworytów*), monitorowanie wielu miast w ramach kwoty planu.
* **Zakres uprawnień w Fazie 2:** pełny zestaw uprawnień `Owner` zwielokrotniony o zarządzanie wieloma niezależnymi przestrzeniami (*Workspace Switcher* z automatycznym czyszczeniem filtrów), zapraszanie klientów w roli `Viewer` oraz generowanie i ponowna wysyłka zestawień ofert dla klientów (`0 RPM`).
* **Twarde ograniczenia:** nie widzi przestrzeni innych doradców ani sekcji `/admin` (konfiguracji systemowej Hermesa, globalnej kolejki, kondycji portali, kopii ZIP i audytu platformy).

### P5. Klient doradcy (`Viewer` — Shared Workspace) · `[Faza 2]`
* **Profil i kontekst użycia:** osoba kupująca nieruchomość z pomocą doradcy; oczekuje minimalistycznego, czytelnego podglądu wyselekcjonowanych ofert i prostego sposobu wyrażenia opinii bez konfiguracji technicznej.
* **Sposób dołączenia:** jednorazowy link zaproszeniowy wygenerowany przez Doradcę (`Owner`).
* **Główne cele:** przegląd rekomendowanych nieruchomości, weryfikacja historii cen i porównanie 2–3 opcji, szybki głos (`Tak / Dyskusja / Pas`) i komentarz dla doradcy.
* **Zakres uprawnień w Fazie 2:** odczyt wybranych/przypisanych ofert w Workspace, podgląd mapy (`0 RPM`), detalu, historii cen, porównywarki, raportów HTML, *Activity Feed*, oddawanie głosów i dodawanie komentarzy `@mention`, konfiguracja własnego Web Push.
* **Twarde ograniczenia:** nie może tworzyć ani edytować wyszukiwań i harmonogramów, nie może uruchamiać skanów, nie może używać Asystenta do zmiany kryteriów, nie zarządza odbiorcami e-mail, nie resetuje historii i nie zmienia ustawień Workspace.

---

## 2. Mapa etapów cyklu pracy i granic dostępu

```mermaid
flowchart LR
    S1["Etap 1: Onboarding i PWA (F-01..F-03)"] --> S2["Etap 2: Konfiguracja i Kryteria (F-04..F-07)"]
    S2 --> S3["Etap 3: Skanowanie 20 RPM (F-08..F-09)"]
    S3 --> S4["Etap 4: Odkrywanie 0 RPM (F-10..F-12)"]
    S4 --> S5["Etap 5: Decyzja i Porownanie (F-13..F-15)"]
    S5 --> S6["Etap 6: Raporty, Alerty i Higiena (F-16..F-18)"]
    S5 -.->|"Faza 2: Shared Workspace"| S6b["Etap 6b: Wspolpraca Co-Buying (F-19..F-20)"]
    S7["Etap 7: Administracja /admin (F-21..F-22)"] -->|"Zaproszenia, Kwoty, 7 Portali"| S1
    S7 -->|"Monitoring RPM i Diagnostyka"| S3
```

---

## 3. Precyzyjny katalog Funkcjonalności (`F-01` – `F-22`)

### Etap 1: Onboarding, autoryzacja i konfiguracja PWA

#### `F-01` Realizacja zaproszenia `invite-only` i sesja SSR `[MVP]`
* **Opis:** Jednorazowy link `/invite/{token}` (np. ważność 72h) otwiera formularz ustawienia hasła (`pwdlib[argon2]`). Po zatwierdzeniu tworzone jest konto i sesja `PyJWT` w cookie `HttpOnly; Secure; SameSite=Lax`, ładowana w SSR `+layout.server.ts` (brak migotania ekranu logowania oraz automatyczne uwierzytelnianie strumieni SSE `EventSource`).
* **Reguły i stany UX:** obsługa wygasłego/zużytego tokenu (`404`/`410`), walidacja siły hasła (`422` przez `parseFastApiError()`), brak publicznej rejestracji.
* **Ekran / API:** `/invite/{token}`, `/login` · `GET/POST /invites/{token}`.

#### `F-02` Dwufazowy Onboarding PWA i Soft-Permission Web Push (VAPID) `[MVP]`
* **Opis:** (1) W trybie przeglądarki (`!matchMedia('(display-mode: standalone)')`) aplikacja wyświetla dyskretny baner instalacyjny (instrukcja obrazkowa dla iOS Safari: *Udostępnij -> Dodaj do ekranu początkowego*; natywny `beforeinstallprompt` na Androidzie). (2) W trybie `standalone`, dopiero po zapisaniu 1. wyszukiwania, wyświetlana jest karta **Soft-Prompt** z jasną korzyścią i przyciskami `Włącz powiadomienia` (bezpośredni gest użytkownika wymagany przez WebKit) lub `Może później`.
* **Reguły i stany UX:** nigdy nie wywoływać systemowego dialogu zgody na zimnym starcie; w stanie `denied` wyświetlać wyłącznie instrukcję odblokowania w ustawieniach telefonu.
* **Ekran / API:** Baner w `Oferty` + sekcja w `Więcej` (`src/service-worker.ts`, `manifest.webmanifest`) · `GET/POST/DELETE /push/subscriptions`.

#### `F-03` Zarządzanie urządzeniami Push, ciszą nocną i motywem `[MVP]`
* **Opis:** Lista podpiętych urządzeń (iPhone/Android/Desktop) z możliwością usunięcia subskrypcji, przycisk `Wyślij testowy Push`, konfiguracja **osobistej ciszy nocnej Push** (np. `22:00–07:00`) oraz przełącznik motywu (`light` / `dark` / `auto`).
* **Reguły i stany UX:** cisza nocna użytkownika dotyczy wyłącznie wyciszenia Web Push i jest całkowicie niezależna od systemowego okna ciszy R8.
* **Ekran / API:** Zakładka `Więcej` · `PATCH /push/preferences`, `POST /push/test`.

---

### Etap 2: Konfiguracja wyszukiwań, lokalizacji i harmonogramów

#### `F-04` Mobilny Location & Street Picker (Cała Polska — TERYT ULIC) `[MVP]`
* **Opis:** Pełnoekranowy arkusz wyszukiwania lokalizacji (`.modal-fullscreen-sm-down`) z autofokusem i kategoryzowanymi podpowiedziami: `🏙️ Miasto`, `📍 Dzielnica / Osiedle`, `🛣️ Ulica` (TERYT ULIC). Nad wynikami widoczne są ostatnie i zapisane lokalizacje, a wybrane pozycje prezentowane są jako usuwalne chipy `.tag-list`.
* **Reguły i stany UX:** model *City-Level Ingestion* — system liczy unikalne wybrane miasta względem limitu planu (np. `2/3 miast`); dodawanie kolejnych dzielnic lub ulic w już wybranym mieście nie zużywa limitu miast ani RPM (`0 RPM`). Przekroczenie limitu miast zwraca czytelny komunikat `HTTP 403 Quota`.
* **Ekran / API:** Modal w `Wyszukiwania` i `Offcanvas` filtrów · `GET /dictionaries/locations?q=...`.

#### `F-05` 3-krokowy kreator profili wyszukiwania z podglądem `0 RPM` `[MVP]`
* **Opis:** Tworzenie i edycja profili (`Mieszkania`, `Domy`, własne) w mobilnym kreatorze `.steps`:
  * *Krok 1 (Gdzie i co):* nazwa profilu, typ (`.form-selectgroup`), rynek (`pierwotny`/`wtórny`), lokalizacje (`F-04`).
  * *Krok 2 (Budżet i parametry):* budżet max PLN (obsługa zapisu skrótowego np. `1.9m` + szybkie skoki `±50k`/`±100k`), min. `m²`, min. pokoje (stepper / `.nav-segmented`), świeżość ogłoszeń (dni).
  * *Krok 3 (Harmonogram i podgląd na żywo):* licznik pasujących ofert z zebranej bazy (`0 RPM`, `<200 ms`) przed zapisem + konfiguracja harmonogramu (`F-06`) i kadencji powiadomień.
* **Reguły i stany UX:** walidacja pól po stronie serwera i klienta (`422` przez `parseFastApiError()` z przeniesieniem fokusu); zapis profilu nie zużywa żetonu ręcznego skanu.
* **Ekran / API:** Zakładka `Wyszukiwania` (`.modal-fullscreen-sm-down`) · `GET/POST /searches`, `PATCH /searches/{id}/criteria`, `POST /searches/preview-count`.

#### `F-06` Harmonogramowanie skanów (`Schedule`) `[MVP]`
* **Opis:** Sekcja na karcie profilu wyszukiwania z przełącznikiem aktywności (`.form-switch`: `Aktywne` / `Wstrzymane`), wyborem godziny (`input type="time"`), chipami dni tygodnia (`Pn–Nd`), opóźnieniem raportu e-mail (minuty), opcjonalnym powodem wstrzymania oraz podglądem najbliższego wykonania (`next_run_at`).
* **Reguły i stany UX:** wstrzymanie harmonogramu natychmiast zatrzymuje zużycie RPM dla tego profilu; przy aktywnym oknie R8 wyświetlane jest odliczanie do odblokowania. Tryb zaawansowany `cron_expr` jest ukryty przed klientem i dostępny wyłącznie w `/admin` (`F-22`).
* **Ekran / API:** Zakładka `Wyszukiwania` · `PATCH /searches/{id}/schedule`.

#### `F-07` Asystent filtrów i kryteriów (Hermes Agent — Read-Only) `[MVP]`
* **Opis:** Mobilna dolna szuflada (`.offcanvas-bottom` / `.chat` + `.text-shimmer`) z gotowymi *Prompt Chips* (np. *„Obniż budżet o 10%”*, *„Tylko z windą”*, *„Dodaj sąsiednie ulice”*, *„Harmonogram Pn–Pt 07:00”*) oraz polem tekstowym / dyktowaniem systemowym. Zwraca czytelną kartę proponowanych zmian zwalidowaną przez `Pydantic StrictModel` oraz licznik pasujących ofert w bazie lokalnej (`0 RPM`).
* **Reguły i stany UX:** ścisły tryb **Read-Only / Propozycji (`D8`)** — każda zmiana filtrów lokalnych lub kryteriów/harmonogramu profilu wymaga jawnego 1-tap `Zastosuj`; Asystent nigdy autonomicznie nie uruchamia skanu portali ani nie zużywa żetonów.
* **Ekran / API:** Przycisk w nagłówku `Oferty` i `Wyszukiwania` · `POST /assistant/propose`.

---

### Etap 3: Asynchroniczne skanowanie 7 portali (Warstwa kosztowa `~20 RPM`)

#### `F-08` Świadome uruchomienie skanu z pulą żetonów i ochroną okna R8 `[MVP]`
* **Opis:** Pojedyncza akcja `Skanuj teraz` dla `Ownera` otwierająca modal potwierdzenia kosztu przed startem zadania. Modal prezentuje: świeżość obecnych danych dla miasta, szacowany czas trwania (`~2–4 min`), koszt `1 żetonu` z dziennej puli (np. pozostało `2/3`), informację o współdzieleniu pobrania na poziomie miasta (*Redis coalescing*) oraz informację o wysyłce raportu.
* **Reguły i stany UX:** twarda blokada uruchomienia przy aktywnym **oknie ciszy R8** (banner z odliczaniem) lub wyczerpaniu dziennej puli żetonów (`0/3`) — w obu przypadkach modal oferuje bezpośredni powrót do bezkosztowej bazy lokalnej (`0 RPM`).
* **Ekran / API:** Zakładka `Wyszukiwania` · `POST /searches/{id}/runs`.

#### `F-09` Monitorowanie skanu na żywo (Live Stepper SSE + praca w tle) `[MVP]`
* **Opis:** 4-etapowy wskaźnik postępu (`.steps` + `.status-dot-animated`) zasilany strumieniem SSE (`ResourceStream` z automatycznym wznawianiem `Last-Event-ID`): `1. Kolejka -> 2. Pre-sweep -> 3. Weryfikacja LLM -> 4. Raport e-mail`. Zawiera przycisk `Działaj w tle i powiadom Web Push`.
* **Reguły i stany UX:** po przełączeniu w tło użytkownik może zamknąć PWA; po zakończeniu skanu otrzymuje Web Push z deep-linkiem prosto do nowych dopasowań lub gotowego raportu. Klient widzi uproszczony postęp bez technicznych logów błędów portali.
* **Ekran / API:** Baner/ekran w `Wyszukiwania` i `Oferty` · `GET /runs/{id}`, `GET /runs/{id}/events` (SSE).

---

### Etap 4: Przeglądanie, filtrowanie i eksploracja bazy zebranej (`0 RPM`)

#### `F-10` Pasek rytmu agenta, baner R8 i karta najnowszego wydania `[MVP]`
* **Opis:** Kompaktowy górny pasek w zakładce `Oferty` wyświetlający status połączenia SSE, czas ostatniego i następnego skanu, pozostałą dzienną pulę żetonów (`⚡ 2/3 skany`), warunkowy banner okna ciszy R8 oraz kartę najnowszego wydania (liczba nowych dopasowań i spadków cen + skrót `HTML ↗`).
* **Reguły i stany UX:** zastępuje osobną zakładkę `Pulpit` w 4-zakładkowym MVP (`D4`), nie wypychając pierwszej karty oferty poza strefę kciuka.
* **Ekran / API:** Górna część zakładki `Oferty` · `GET /dashboard/summary`.

#### `F-11` Katalog ofert (`Nowe` Inbox-Zero / `Wszystkie`) i filtry lokalne `0 RPM` `[MVP]`
* **Opis:** Domyślny widok **`Nowe` (Inbox-Zero)** z poziomym paskiem szybkich chipów (`.tag-list`: `Nowe (N)`, `Wszystkie w bazie`, `Spadki cen`, aktywne lokalizacje), sortowaniem oraz panelem bocznym `Offcanvas` filtrów lokalnych (typ `mieszkania`/`domy`, lokalizacje TERYT, zakres ceny, min. `m²`, min. pokoje, portale, rynek, „Ukryj odrzucone”, wyszukiwanie tekstowe). Karta oferty spełnia **Regułę 4 danych** (cena + `zł/m²` + `.trending` spadku + badge portalu w kolorze `render_report.py`; metraż/pokoje/piętro/winda; `Miasto · Dzielnica · Ulica` + świeżość; flagi `winda: brak info`/`data nieznana` + pasek 1-tap triage `>=48×48 px`).
* **Reguły i stany UX:** 100% operacji działa wyłącznie na zebranej bazie (`0 RPM`, `<200 ms`); wymagany stan `.placeholder-glow` (Loading) oraz `.empty` (*Inbox Zero* z CTA do `Shortlisty` lub przełączenia na `Wszystkie w bazie`).
* **Ekran / API:** Zakładka `Oferty` · `GET /listings`, `GET /dictionaries`.

#### `F-12` Pełnoekranowa Mapa Polski + 3-stanowy Bottom Sheet (`0 RPM`) `[Faza 2]`
* **Opis:** Wektorowa mapa całej Polski (`tabler-map.js` + MapLibre GL JS v6 + OpenFreeMap, automatyczny dark mode, `fitBounds`) ładowana leniwie wyłącznie na ekranie mapy. Etap 1: zagregowane bąbelki per miasto/dzielnica (liczba ofert + mediana `zł/m²`); Etap 2 (z geokoderem ULIC/Nominatim): piny cenowe `.map-marker-pin` i klastrowanie. Niemodalny **3-stanowy Bottom Sheet** (`Peek ~18–24%` karuzela podglądu -> `Połowa ~48–50%` -> `Pełny ~88–92%`) z pływającymi przyciskami `Centruj` i `Mapa/Lista` w strefie kciuka (na desktopie `>=992px` automatyczny Split-View 50/50).
* **Reguły i stany UX:** przesuwanie mapy i filtrowanie kadru zawsze operuje na bazie zebranej (`0 RPM`).
* **Ekran / API:** Zakładka `Oferty / Mapa` (F2) · `GET /listings` (parametry bounding-box/klastry).

---

### Etap 5: Analiza detalu, triage i porównywanie

#### `F-13` Szczegóły oferty, galeria i oś historii cen `[MVP]`
* **Opis:** Pełnoekranowy widok detalu (`.modal-fullscreen-sm-down` na mobile / `.offcanvas-end` na desktopie) zawierający galerię zdjęć (`.carousel`), siatkę parametrów (`.datagrid`), przycisk CTA `Otwórz ogłoszenie ↗`, kopiowanie linku (`.clipboard`) oraz sekcję **Historia zmian ceny** (chronologiczna oś `.timeline` + mini trend `.sparkline`).
* **Reguły i stany UX:** dolna nawigacja ustępuje miejsca przyklejonemu paskowi decyzji w strefie kciuka.
* **Ekran / API:** Nakładka z `Oferty` / `Shortlista` · `GET /listings/{key}`.

#### `F-14` Szybki 1-tap Triage, notatki, ocena `1–5` i wyciszenie (`mute_future`) `[MVP]`
* **Opis:** 1-tapowe przyciski na karcie (`Odrzuć`, `Szczegóły`, `Ulubiona`, cele `>=48×48 px`) oraz pełna formatka Triage na detalu: segment statusu (`.nav-segmented`: `Nowa` / `Ulubiona` / `Kontakt` / `Wizyta` / `Odrzucona`), ocena gwiazdkowa `1–5` (`data-star-rating`), `textarea` własnej notatki (`.autosize`) oraz przełącznik „Pomiń w kolejnych raportach” (`mute_future`). Obsługuje zakładkę **`Shortlista`** z podzakładkami `.nav-tabs` (`Ulubione`, `Kontakt i Wizyty`, `Odrzucone`).
* **Reguły i stany UX:** każde zapisanie statusu natychmiast aktualizuje licznik badge nieocenionych w zakładce `Oferty` i pokazuje potwierdzający `.toast`.
* **Ekran / API:** `Oferty`, `Detal`, `Shortlista` · `PATCH /listings/{key}/triage`.

#### `F-15` Mobilna Porównywarka ofert (`0 RPM`) `[MVP: 2 kolumny]` (`[Faza 2: 3. oferta + kalkulator]`)
* **Opis:** Uruchamiana z zakładki `Shortlista` porównywarka 2-kolumnowa z przypiętym górnym wierszem (ulica/cena) oraz wierszami parametrów (`zł/m²`, metraż/pokoje, piętro/winda, korekta ceny, portal źródłowy) z zielonym wyróżnieniem korzystniejszej wartości. W Fazie 2 rozszerzona o przełącznik 3. oferty i kalkulator raty / oferty negocjacyjnej.
* **Reguły i stany UX:** wymaga minimum 2 ofert (w przeciwnym razie stan pusty z czytelnym komunikatem); zero scrolla poziomego; `0 RPM`.
* **Ekran / API:** Zakładka `Shortlista` · dane z `GET /listings` / cache `@tanstack/svelte-query`.

---

### Etap 6: Raportowanie, powiadomienia i higiena danych Workspace

#### `F-16` Archiwum raportów (natywne / HTML) i ponowna wysyłka (`0 RPM`) `[MVP]`
* **Opis:** Lista raportów z badge statusu wysyłki (`Wysłany` / `Niewysłany`), wyróżnioną kartą `Najlepsza okazja cenowa` oraz przełącznikiem widoku `Karty natywne` / `Podgląd HTML (iframe)`. Modal ponownej wysyłki pozwala wskazać odbiorców (wszyscy z listy lub wybrany adres) oraz zaznaczyć `force_unmark` (wymuszenie ponownej wysyłki bez ponownego skanowania).
* **Reguły i stany UX:** korzysta z zapisanego snapshotu raportu (`0 RPM`). W Fazie 2 dodatkowo przycisk wysyłki snapshotu bezpośrednio z wybranych `Faworytów` w `Decyzjach`.
* **Ekran / API:** Zakładka `Więcej` (oraz skrót najnowszego wydania w `Oferty`) · `GET /reports`, `GET /reports/{id}`, `GET /reports/{id}/html`, `POST /reports/{id}/resend`.

#### `F-17` Odbiorcy e-mail (*Double Opt-In*), SMTP i reguły `Instant vs Digest` `[MVP]` (`Telegram`: `[Faza 2]`)
* **Opis:** Zarządzanie listą odbiorców e-mail (dodanie `input type="email"` z checkboxami przypisanych profili wyszukiwania, status weryfikacji *double opt-in*, **kłódka chroniąca ostatni adres przed usunięciem**, akcja `Wyślij e-mail testowy`, dziennik ostatnich wysyłek SMTP). Konfiguracja reguł powiadomień dzieląca zdarzenia na **Instant** (spadek ceny faworyta, wybrane ulice z kadencją `Instant`, zakończenie skanu, w F2 `@mention`) oraz **Digest** (zbiorczy poranny/wieczorny).
* **Reguły i stany UX:** niezweryfikowane adresy (*pending double opt-in*) nie otrzymują raportów do czasu potwierdzenia; usunięcie ostatniego odbiorcy jest zablokowane na poziomie UI i API (`409 Conflict`).
* **Ekran / API:** Zakładka `Więcej` · `GET/POST /email/recipients`, `DELETE /email/recipients/{addr}`, `GET /email/deliveries`, `POST /email/test`, `PATCH /push/preferences`.

#### `F-18` Izolowany reset historii Workspace (`Destructive`) `[MVP]`
* **Opis:** Czyszczenie historii widzianych i odrzuconych ofert wyłącznie w ramach aktywnego Workspace (bez żadnego wpływu na katalog globalny i inne przestrzenie). Modal destruktive (`.modal.modal-sm` + `.modal-status.bg-danger`) z wyborem zakresu (`Starsze niż 7 dni` / `Cała historia`), obowiązkowym checkboxem `confirm=true` oraz informacją o automatycznym snapshotcie ZIP po stronie serwera.
* **Reguły i stany UX:** operacja wymaga jawnego zaznaczenia `confirm=true` (przycisk zatwierdzenia nieaktywny do czasu potwierdzenia); po wykonaniu wyświetla `.toast` i przywraca oczyszczone oferty do kolejnego dopasowania lokalnego.
* **Ekran / API:** Zakładka `Więcej` · `POST /history/maintenance/reset` (scoped do `workspace_id`).

---

### Etap 6b: Współpraca i obsługa wielu przestrzeni (`[Faza 2]`)

#### `F-19` *Workspace Switcher* i zarządzanie członkami (`invite-only`) `[Faza 2]`
* **Opis:** Cienki *Workspace Context Bar* z kolorowym akcentem przestrzeni i przełącznikiem klientów/projektów (automatycznie czyści lokalne filtry i centruje mapę). Zarządzanie członkami przestrzeni (lista ról `Owner`/`Member`/`Viewer`, generowanie linków zaproszeniowych `/invite/{token}` z przypisaną rolą, usuwanie członków).
* **Ekran / API:** Nagłówek PWA + zakładka `Zespół` · `GET /workspaces`, `POST /workspaces/{ws_id}/invites`, `GET/DELETE /workspaces/{ws_id}/members`.

#### `F-20` Tablica Decyzyjna, *Agreement Meter*, `@mention` i *Activity Feed* `[Faza 2]`
* **Opis:** 4 mobilne zakładki `.nav-tabs` z licznikami (`Do oceny` · `Spór` · `Faworyci` · `Odrzucone`; na desktopie `>=992px` 4 kolumny Kanban `Sortable`), awatary głosów (`.avatar-list`: `Tak / Dyskusja / Pas` z przyciskami `>=48 px`), wątkowane komentarze `.mention` wyzwalające natychmiastowy Web Push, **miękka ochrona faworyta** (modal z wymaganym uzasadnieniem przy próbie odrzucenia oferty polubionej przez partnera) oraz chronologiczny *Activity Feed* (`.timeline`) w zakładce `Puls`.
* **Ekran / API:** Zakładki `Puls` i `Decyzje` · `POST /listings/{key}/votes`, `GET/POST /listings/{key}/comments`, `GET /workspaces/{ws_id}/activity`.

---

### Etap 7: Administracja platformy i operacje (`/admin`)

#### `F-21` Zarządzanie zaproszeniami `Owner`, kwotami i budżetem `~20 RPM` `[MVP — /admin]`
* **Opis:** Panel generowania, podglądu statusu i unieważniania jednorazowych linków zaproszeniowych dla nowych kont `Owner` (Kupujących, w F2 także Doradców). Dashboard utylizacji globalnego budżetu ekstraktora (`~20 RPM`), lista aktywnych miast w katalogu współdzielonym oraz edycja indywidualnych kwot użytkowników (limit aktywnych miast, dzienny limit ręcznych skanów).
* **Ekran / API:** Sekcja `/admin` (wyłącznie `PlatformAdmin`) · `POST /admin/invites`, `GET /admin/rpm-budget`, `PATCH /admin/users/{id}/quotas`.

#### `F-22` Kondycja 7 portali, alerty, diagnostyka skanów, kopie ZIP i audyt `[MVP — /admin]`
* **Opis:** Siatka kondycji 7 portali (`.tracking`: Otodom, OLX, Gratka, Adresowo, Domplace, KupBezposrednio, Bezposrednio), lista alertów systemowych z akcją `Potwierdź` (`ack`) i szybkim CTA („Ponów skan”), zaawansowane tryby diagnostyczne skanera (`preview` + lista niezweryfikowanych kandydatów `preview/latest`, `Testowy pre-sweep`, raw `cron_expr`), lista i odtwarzanie kopii zapasowych ZIP (`backups` / `restore` z potwierdzeniem destruktive) oraz pełny dziennik audytu zdarzeń systemowych.
* **Ekran / API:** Sekcja `/admin` (wyłącznie `PlatformAdmin`) · `GET /portals/health`, `GET /alerts`, `POST /alerts/{id}/ack`, `GET /searches/{id}/preview/latest`, `GET /history/backups`, `POST /history/backups/{id}/restore`, `GET /audit`.

---

## 4. Macierz dostępu: Kto do czego ma dostęp w MVP i na którym etapie

**Legenda uprawnień:**
* **`Pełny`** — tworzenie, odczyt, edycja, wykonanie/usunięcie w ramach własnego zakresu (`Workspace` lub globalnie dla `PlatformAdmin`).
* **`Własny`** — konfiguracja wyłącznie własnego konta/urządzeń/preferencji (bez wpływu na innych użytkowników).
* **`Odczyt`** — wyłącznie podgląd danych bez możliwości modyfikacji.
* **`Odczyt + Głos`** — podgląd danych + oddawanie głosów i dodawanie komentarzy `@mention`.
* **`Brak`** — trasa, komponent UI i endpoint API są zablokowane (HTTP `403 Forbidden`) i ukryte w interfejsie.
* **`(F2)`** — rola lub funkcja aktywowana w **Fazie 2** (w MVP zablokowana/nieaktywna; model danych gotowy przez `workspace_id`).

| ID | Funkcjonalność | Etap procesu (podróż) | Etap wdrożenia | Trasa / Zakładka | P1: Kupujący (`Owner`) | P2: Operator (`PlatformAdmin`) | P3: Współkupujący (`Member`) | P4: Doradca (`Owner` Multi-WS) | P5: Klient doradcy (`Viewer`) |
|---|---|---|---|---|---|---|---|---|---|
| **F-01** | Realizacja zaproszenia `invite-only` i sesja SSR | 1. Onboarding | **MVP** | `/invite/{token}` | Własny | Własny | Własny `(F2)` | Własny `(F2)` | Własny `(F2)` |
| **F-02** | Instalacja PWA i Soft-Prompt Web Push (VAPID) | 1. Onboarding | **MVP** | `Oferty` / `Więcej` | Własny | Brak | Własny `(F2)` | Własny `(F2)` | Własny `(F2)` |
| **F-03** | Urządzenia Push, cisza nocna i motyw `light/dark/auto` | 1. Onboarding | **MVP** | `Więcej` | Własny | Własny (motyw) | Własny `(F2)` | Własny `(F2)` | Własny `(F2)` |
| **F-04** | Location & Street Picker (Polska — TERYT ULIC) | 2. Konfiguracja | **MVP** | `Wyszukiwania` / Filtry | Pełny (w limicie miast) | Podgląd aktywnych miast | Tylko filtr `0 RPM` `(F2)` | Pełny per WS `(F2)` | Tylko filtr `0 RPM` `(F2)` |
| **F-05** | 3-krokowy kreator profili + podgląd `0 RPM` | 2. Konfiguracja | **MVP** | `Wyszukiwania` | Pełny | Odczyt / wsparcie `/admin` | Brak `(F2: D10)` | Pełny per WS `(F2)` | Brak |
| **F-06** | Harmonogram skanów (`Schedule`: dni/godzina) | 2. Konfiguracja | **MVP** | `Wyszukiwania` | Pełny (bez `cron_expr`) | Pełny (w tym `cron_expr`) | Brak `(F2: D10)` | Pełny per WS `(F2)` | Brak |
| **F-07** | Asystent filtrów i kryteriów (Hermes Agent Read-Only) | 2. Konfiguracja | **MVP** | `Oferty` / `Wyszukiwania` | Pełny (propozycje + 1-tap) | Brak | Tylko filtry `0 RPM` `(F2)` | Pełny per WS `(F2)` | Brak |
| **F-08** | Świadomy start skanu (pula żetonów, koszt, R8) | 3. Skanowanie | **MVP** | `Wyszukiwania` | Wykonanie (w limicie żetonów) | Pełny (w tym wymuszenie) | Brak `(F2: D10)` | Wykonanie per WS `(F2)` | Brak |
| **F-09** | Live Stepper SSE (4 etapy + praca w tle + Push) | 3. Skanowanie | **MVP** | `Wyszukiwania` / `Oferty` | Odczyt postępu + tło | Pełny (szczegóły 7 portali) | Odczyt postępu `(F2)` | Odczyt postępu + tło `(F2)` | Brak |
| **F-10** | Pasek rytmu agenta, baner R8 i karta wydania | 4. Odkrywanie | **MVP** | `Oferty` (góra) | Odczyt | Brak | Odczyt `(F2)` | Odczyt per WS `(F2)` | Odczyt (bez żetonów) `(F2)` |
| **F-11** | Katalog ofert (`Nowe` / `Wszystkie`) i filtry `0 RPM` | 4. Odkrywanie | **MVP** | `Oferty` | Pełny (`0 RPM`) | Brak | Pełny (`0 RPM`) `(F2)` | Pełny per WS `(F2)` | Odczyt przypisanych `(F2)` |
| **F-12** | Mapa Polski (`tabler-map.js`) + 3-stanowy Bottom Sheet | 4. Odkrywanie | **Faza 2** | `Oferty / Mapa` | Pełny `(F2)` | Brak | Pełny `(F2)` | Pełny per WS `(F2)` | Odczyt `(F2)` |
| **F-13** | Detal oferty, galeria, link źródłowy, oś historii cen | 5. Decyzja | **MVP** | Modal / Offcanvas | Odczyt | Brak | Odczyt `(F2)` | Odczyt `(F2)` | Odczyt `(F2)` |
| **F-14** | 1-tap Triage, ocena `1–5`, notatki, `mute_future`, Shortlista | 5. Decyzja | **MVP** | `Oferty` / `Shortlista` | Pełny | Brak (prywatne) | Pełny (wspólna) `(F2)` | Pełny per WS `(F2)` | Odczyt + Głos `(F2)` |
| **F-15** | Mobilna Porównywarka ofert (`0 RPM`) | 5. Decyzja | **MVP** (2 kol.) / **F2** (3+kalk.) | `Shortlista` | Pełny | Brak | Pełny `(F2)` | Pełny per WS `(F2)` | Odczyt `(F2)` |
| **F-16** | Archiwum raportów (natywne/HTML) i ponowna wysyłka | 6. Raporty/Alerty | **MVP** | `Więcej` / skrót `Oferty` | Pełny (odczyt + `resend`) | Brak (prywatne) | Odczyt `(F2)` | Pełny (wysyłka klientom) `(F2)` | Odczyt `(F2)` |
| **F-17** | Odbiorcy e-mail (*double opt-in*, kłódka, SMTP) + `Instant/Digest` | 6. Raporty/Alerty | **MVP** (`Telegram`: **F2**) | `Więcej` | Pełny (SMTP + Push) | Brak | Własny Push `(F2)` | Pełny per WS `(F2)` | Własny Push `(F2)` |
| **F-18** | Izolowany reset historii Workspace (`confirm=true`) | 6. Higiena | **MVP** | `Więcej` | Pełny (tylko własny WS) | Brak (ma ZIP `/admin`) | Brak | Pełny per WS `(F2)` | Brak |
| **F-19** | *Workspace Switcher* i zapraszanie członków (`Member`/`Viewer`) | 6b. Współpraca | **Faza 2** | Nagłówek / `Zespół` | Zarządza `Member` `(F2)` | Brak | Odczyt listy `(F2)` | Pełny (Multi-WS + `Viewer`) `(F2)` | Brak |
| **F-20** | Tablica Decyzyjna, *Agreement Meter*, `@mention`, *Activity Feed* | 6b. Współpraca | **Faza 2** | `Puls` / `Decyzje` | Pełny `(F2)` | Brak (prywatne) | Pełny `(F2)` | Pełny per WS `(F2)` | Odczyt + Głos `(F2)` |
| **F-21** | Zaproszenia `Owner`, monitoring `~20 RPM`, kwoty użytkowników | 7. Administracja | **MVP** | `/admin` | Brak | **Pełny** | Brak | Brak | Brak |
| **F-22** | Kondycja 7 portali, alerty `ack`, diagnostyka, kopie ZIP `restore`, audyt | 7. Administracja | **MVP** | `/admin` | Brak | **Pełny** | Brak | Brak | Brak |

---

## 5. Niezmienniki przekrojowe (Wymagania niefunkcjonalne `MyFramework`)

* **Ergonomia Mobile-First & WCAG 2.2 AA:** układ projektowany pod smartfony `375–430 px` (progresywny desktop `>=768px`/`>=992px`), cele dotykowe `>=48×48 px` w strefie kciuka, `viewport-fit=cover` + `env(safe-area-inset-bottom)`, kontrast `>=4.5:1`, obsługa motywu `light / dark / auto`.
* **5 obowiązkowych stanów UX (`tabler-skill`):** `Loading` (`.placeholder-glow`, `.btn-loading`, `.text-shimmer`), `Populated`, `Empty` (`.empty` z jasnym CTA), `Validation 422 / Conflict 409 / Quota 403` (`parseFastApiError()` z przeniesieniem fokusu), `Destructive` (`.modal.modal-sm` + `.modal-status.bg-danger` + `confirm=true` + `.toast`).
* **Ochrona kosztowa i wydajność:** każda interakcja na katalogu, filtrach, porównywarce, raportach i mapie (F2) to `0 RPM` (`<200 ms`); skraping 7 portali ograniczony przez harmonogram, coalescing Redis per miasto, okno ciszy R8 i dzienną pulę żetonów; `src/service-worker.ts` jawnie omija `/api/*` i `text/event-stream`.
* **Bezpieczeństwo i izolacja:** twardy RBAC egzekwowany po stronie backendu FastAPI, sesja `PyJWT` (`HttpOnly; Secure; SameSite=Lax`), wszystkie zasoby domenowe od MVP powiązane z `workspace_id`, brak dostępu ról klienckich do `/admin` i brak dostępu `PlatformAdmin` do prywatnych notatek/komentarzy użytkowników.

---

## 6. Źródła

* real-estate-agent-user_scope.md — zatwierdzona specyfikacja `v2.0` (`[DECISION] D1–D10`, Use Cases i kontrakt OpenAPI 3.1).
* UX_layout_real-estate-agent_v1.md — założenia Mobile-First PWA, fundament `MyFramework`, 5 person RBAC, Warianty A i B.
* Załączona Tabela 3 („Mapa widoków i formatek mobilnej aplikacji Tabler”) — 9 widoków mobilnych, formatki i endpointy bazowe.
* real-estate-pwa-mockups2.html oraz real-estate-pwa-mockups.html — interaktywne makiety przepływów i modelu kosztowego skrapera.
* rynek_app_real_estate.md — benchmarki UX liderów rynkowych.
