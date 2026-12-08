### 📄 Specyfikacja Wymagań Funkcjonalnych (FRD): `real-estate-agent` (Mobile-First PWA na `MyFramework`)

Wersja: `v2.0` · Data: `2026-12-02` · Przeznaczenie: **Dokument źródłowy (Single Source of Truth) dla UX/GUI (OpenPencil `.op` + MCP + agent kodujący), Architektów IT i Analityków Biznesowych**

---

#### 1. Metryka i Zakres (Scope)

* **Cel biznesowy:** Automatyzacja monitorowania 7 polskich portali nieruchomości (Otodom, OLX, Gratka, Adresowo, Domplace, KupBezposrednio, Bezposrednio), deduplikacja oraz weryfikacja ofert (LLM) w modelu współdzielonego katalogu (`~20 RPM`), dostarczona jako mobilna aplikacja PWA (`375–430 px`) skracająca codzienny triage ofert jedną ręką do ~60 sekund.
* **W zakresie (In-Scope — MVP / Faza 1):** Zamknięty dostęp `invite-only` (`/invite/{token}`), sesja SSR (`PyJWT` `HttpOnly`), logowanie/reset hasła, dwufazowy onboarding PWA + Web Push (VAPID, iOS `standalone` Soft-Prompt), 4-zakładkowe PWA dla `Owner` (`Oferty` · `Shortlista` · `Wyszukiwania` · `Więcej`), zasięg całej Polski (`Location & Street Picker` TERYT ULIC + limit aktywnych miast), 3-krokowy kreator profili z podglądem `0 RPM` i harmonogramem, Asystent filtrów/kryteriów (Hermes Agent, Read-Only `Pydantic StrictModel`), katalog `Nowe`/`Wszystkie` + `Offcanvas` filtrów `0 RPM`, detal oferty + `sources[]` + historia cen + triage (`1–5`, notatka, `mute_future`), Porównywarka 2-kolumnowa (`0 RPM`), świadome uruchamianie skanów (pula żetonów/dzień, blokada okna ciszy R8, 4-etapowy stepper SSE z pracą w tle), raporty natywne/HTML + ponowna wysyłka `0 RPM` (`force_unmark`), odbiorcy E-mail (*double opt-in*, kłódka ostatniego adresu, SMTP), macierz `Instant vs Digest`, izolowany reset historii Workspace (`confirm=true`) oraz odseparowana sekcja `/admin` dla `PlatformAdmin` (zaproszenia, kondycja 7 portali, budżet `~20 RPM`, kwoty, tryby diagnostyczne `preview`/`pre_sweep`/`cron_expr`, kopie ZIP `restore`, dziennik audytu).
* **Poza zakresem (Out-of-Scope — Faza 2):** Role `Member` (Współkupujący), `Doradca` (Multi-Workspace), `Viewer` (Klient doradcy), *Workspace Switcher*, Tablica Decyzyjna (*Agreement Meter*, głosowanie, `@mention`, *Activity Feed*), pełnoekranowa Mapa Polski (`tabler-map.js` + MapLibre GL JS v6 + 3-stanowy Bottom Sheet), Porównywarka 3. oferty + kalkulator raty oraz kanał `Telegram` — model danych i kontrakt API od MVP wymuszają scoping `workspace_id`.
* **Założenia i ograniczenia:** Stos `MyFramework` (SvelteKit 2 + Svelte 5 + `@tabler/core@1.7.5` + FastAPI + Pydantic v2 + OpenAPI 3.1 + `ResourceStream` SSE); brak płatnych API portali (limit ekstraktora `~20 RPM`, *City-Level Ingestion* + *Redis coalescing*, systemowe okno ciszy R8); deduplikacja ofert między 7 portalami przez kanoniczny klucz `{key}` z tablicą źródeł `sources[]`; iOS Safari wymaga trybu `display: standalone` i bezpośredniego gestu użytkownika dla `Notification.requestPermission()`; WCAG 2.2 AA, cele dotykowe `>=48×48 px`, `viewport-fit=cover`, `env(safe-area-inset-bottom)`, 5 stanów UX (`Loading`, `Populated`, `Empty`, `422/409/403`, `Destructive`); retencja RODO: dezaktywacja konta przez `ROL-01` i twarda anonimizacja Workspace po 30 dniach.

---

#### 2. Role i Aktorzy Systemowi

| ID Roli | Nazwa Roli | Typ | Etap | Opis i odpowiedzialność w systemie |
| --- | --- | --- | --- | --- |
| **ROL-01** | Operator (`PlatformAdmin`) | Człowiek | **MVP** | Zarządza w `/admin` zaproszeniami `Owner`, kondycją 7 portali, budżetem `~20 RPM`, kwotami użytkowników, diagnostyką skanera, kopiami ZIP (`restore`) i audytem. Brak wglądu w prywatne notatki/komentarze. |
| **ROL-02** | Kupujący indywidualny (`Owner` — Personal) | Człowiek | **MVP** | Obsługuje własny Workspace w 4-zakładkowym PWA: profile TERYT, harmonogramy, skany w puli żetonów, katalog `0 RPM`, triage, Porównywarka, Asystent Read-Only, raporty, Push/SMTP i izolowany reset historii. |
| **ROL-03** | Współkupujący (`Member` — Shared) | Człowiek | **Faza 2** | Przegląda bazę `0 RPM`, robi triage/głosuje, komentuje `@mention`, używa porównywarki i własnego Push; bez edycji harmonogramów, zużywania żetonów skanu i zarządzania Workspace. |
| **ROL-04** | Doradca (`Owner` — Multi-Workspace) | Człowiek | **Faza 2** | Pełne uprawnienia `Owner` w wielu izolowanych Workspace (*Workspace Switcher*), zaprasza `Viewer`, wysyła zestawienia HTML klientom. |
| **ROL-05** | Klient doradcy (`Viewer` — Shared) | Człowiek | **Faza 2** | Odczyt przypisanych ofert, historii cen, porównywarki i raportów, głosowanie i komentarze; bez edycji kryteriów, skanowania i ustawień Workspace. |
| **SYS-01** | Skraper 7 Portali + Weryfikator LLM + Redis | System | **MVP** | Asynchronicznie pobiera oferty per miasto (`<=20 RPM`, coalescing), deduplikuje (`{key}` + `sources[]`), normalizuje ulice (TERYT), weryfikuje szczegóły (LLM) i streamuje statusy SSE (`Last-Event-ID`). |
| **SYS-02** | Serwer Powiadomień (Web Push VAPID / SMTP) | System | **MVP** | Dostarcza powiadomienia Push (VAPID, deep-link, cisza nocna, `Instant`/`Digest`), raporty HTML (`render_report.py`), linki *double opt-in* i wiadomości testowe SMTP. |
| **SYS-03** | Asystent Kryteriów (Hermes Agent Read-Only) | System | **MVP** | Zamienia *Prompt Chips* lub tekst naturalny na propozycję zmian zwalidowaną `Pydantic StrictModel` i wylicza liczbę trafień `0 RPM` bez zapisu i bez wywoływania `SYS-01`. |
| **SYS-04** | Usługa Słowników TERYT ULIC | System | **MVP** | Udostępnia hierarchiczny indeks prefiksowy `Miasto -> Dzielnica -> Ulica` (`GET /dictionaries/locations`) oraz weryfikuje liczbę unikalnych miast względem kwoty. |

---

#### 3. Mapa Głównych Funkcjonalności (Epiki / Moduły)

| ID Funkcji | Moduł | Nazwa Funkcjonalności | Priorytet | Etap | Powiązane Role |
| --- | --- | --- | --- | --- | --- |
| **FN-01** | IAM & PWA | Onboarding `invite-only`, sesja SSR `PyJWT`, reset hasła, instalacja PWA, Soft-Prompt Web Push (VAPID), cisza nocna, motyw | Must | **MVP** | ROL-01, ROL-02, SYS-02 *(F2: ROL-03..05)* |
| **FN-02** | Kryteria & TERYT | 3-krokowy kreator profili z licznikiem `0 RPM`, Location & Street Picker (Polska), harmonogram `Schedule`, soft-delete | Must | **MVP** | ROL-02, SYS-04 *(F2: ROL-04)* |
| **FN-03** | Asystent | Propozycje zmian filtrów `0 RPM` i kryteriów/harmonogramu (`Prompt Chips` -> `Pydantic StrictModel` Read-Only) | Must | **MVP** | ROL-02, SYS-03 *(F2: ROL-03, ROL-04)* |
| **FN-04** | Skanowanie (`~20 RPM`) | Świadomy start skanu (pula żetonów, okno R8) i 4-etapowy Live Stepper SSE z pracą w tle + Push | Must | **MVP** | ROL-01, ROL-02, SYS-01, SYS-02 *(F2: ROL-04)* |
| **FN-05** | Katalog (`0 RPM`) | Domyślny Inbox `Nowe` / `Wszystkie`, pasek rytmu agenta, baner R8, karty 4-danowe (`sources[]`) i `Offcanvas` filtrów | Must | **MVP** | ROL-02 *(F2: ROL-03..05)* |
| **FN-06** | Triage & Decyzja | Detal oferty, lista źródeł i oś historii cen (`.timeline`/`.sparkline`), triage (`1–5`, notatka, `mute_future`), Shortlista, Porównywarka 2-kol. | Must | **MVP** | ROL-02 *(F2: ROL-03..05)* |
| **FN-07** | Raporty & Dostawa | Archiwum raportów natywnych/HTML (`iframe`), ponowna wysyłka (`force_unmark`), odbiorcy *double opt-in* + kłódka, `Instant/Digest` | Must | **MVP** | ROL-02, SYS-02 *(F2: ROL-03..05)* |
| **FN-08** | Higiena Workspace | Izolowany reset historii widzianych/odrzuconych w Workspace (`confirm=true` + serwerowy snapshot ZIP) | Must | **MVP** | ROL-02 *(F2: ROL-04)* |
| **FN-09** | Administracja `/admin` | Zaproszenia `Owner`, reset hasła/RODO, kondycja 7 portali (`.tracking`), budżet `~20 RPM`, kwoty, diagnostyka (`preview`/`pre_sweep`/`cron_expr`), ZIP `restore`, audyt | Must | **MVP** | ROL-01, SYS-01 |
| **FN-10** | Mapa (`0 RPM`) | Pełnoekranowa Mapa Polski (`tabler-map.js` + OpenFreeMap) + 3-stanowy Bottom Sheet | Should | **Faza 2** | ROL-02, ROL-03, ROL-04, ROL-05 |
| **FN-11** | Współpraca | *Workspace Switcher*, zaproszenia `Member`/`Viewer`, Tablica Decyzyjna, *Agreement Meter*, `@mention`, *Activity Feed* | Should | **Faza 2** | ROL-02, ROL-03, ROL-04, ROL-05, SYS-02 |
| **FN-12** | Rozszerzenia | Porównywarka 3. oferty + kalkulator raty oraz opcjonalny kanał `Telegram` | Could | **Faza 2** | ROL-02, ROL-03, ROL-04, ROL-05, SYS-02 |

---

#### 4. Przypadki Użycia (Use Cases)

##### Przypadek użycia 1: Aktywacja konta `invite-only`, logowanie, reset hasła i Web Push PWA

* **ID i Nazwa:** `UC-01: Rejestracja z zaproszenia, zarządzanie sesją/hasłem i aktywacja Web Push (VAPID)`
* **Aktor główny:** `ROL-02` (Kupujący)
* **Warunki wstępne:** `ROL-01` wygenerował jednorazowy link `/invite/{token}` ważny 72h (lub konto jest już aktywne dla `/login`).
* **Główny przepływ:**
1. Aktor otwiera `/invite/{token}`, ustawia hasło (`pwdlib[argon2]`) i loguje się (sesja SSR `PyJWT` w cookie `HttpOnly`); kolejne logowania/wylogowania odbywają się przez `/login` i `/logout`. Adres z zaproszenia staje się domyślnym, automatycznie zweryfikowanym odbiorcą e-mail.
2. W trybie przeglądarki aplikacja wyświetla baner instalacji PWA (iOS: *Udostępnij -> Dodaj do ekranu początkowego*; Android: `beforeinstallprompt`).
3. Po uruchomieniu w trybie `display: standalone` i utworzeniu 1. wyszukiwania (`UC-02`), aplikacja pokazuje kartę **Soft-Prompt Web Push**.
4. Aktor klika `Włącz powiadomienia`, zatwierdza dialog systemowy, a system zapisuje subskrypcję VAPID w `SYS-02` (`POST /push/subscriptions`).
* **Przepływy alternatywne / Błędy:**
* **1a. Token zaproszenia wygasł lub został użyty:** HTTP `410 Gone`, ekran z prośbą o nowy link od `ROL-01`.
* **1b. Zapomniane hasło lub wygaśnięcie sesji `PyJWT`:** Przy wygaśnięciu sesji przekierowanie na `/login` z zachowaniem docelowego URL. Reset hasła: self-service `POST /auth/password-reset/request` (jednorazowy token e-mail TTL 30 min, zawsze HTTP `200` bez enumeracji kont + rate-limit) lub awaryjny link resetu wygenerowany przez `ROL-01` w `/admin`.
* **1c. Wniosek o usunięcie konta (RODO):** `ROL-02` wysyła zgłoszenie z zakładki `Więcej`; dezaktywację konta wykonuje `ROL-01` w `/admin` (twarda anonimizacja Workspace po 30 dniach).
* **4a. Wybór `Może później` lub stan `denied`:** Brak systemowego promptu; przełącznik i instrukcja odblokowania dostępne wyłącznie w zakładce `Więcej`.
* **Warunki końcowe:** Konto posiada aktywny Personal Workspace, chroniony zweryfikowany adres e-mail oraz aktywną subskrypcję Web Push na urządzeniu.
* **Reguły biznesowe (BR):** `BR-01`, `BR-02`.

---

##### Przypadek użycia 2: Zarządzanie profilem wyszukiwania (TERYT) i harmonogramem

* **ID i Nazwa:** `UC-02: Tworzenie, edycja, wstrzymanie i archiwizacja profilu wyszukiwania`
* **Aktor główny:** `ROL-02` (Kupujący)
* **Warunki wstępne:** Użytkownik jest zalogowany; przy dodawaniu nowego miasta aktywna liczba miast w planie nie przekracza limitu (np. `<3`).
* **Główny przepływ:**
1. W zakładce `Wyszukiwania` Aktor uruchamia 3-krokowy kreator (`.modal-fullscreen-sm-down` + `.steps`) lub wybiera `Edytuj` na istniejącym profilu.
2. *Krok 1:* Wprowadza nazwę, typ (`Mieszkania`/`Domy`), rynek oraz wybiera lokalizacje (`🏙️ Miasto`, `📍 Dzielnica`, `🛣️ Ulica`) z `SYS-04` (`GET /dictionaries/locations`).
3. *Krok 2:* Określa budżet max (obsługa skrótu `1.9m`), min. `m²`, min. pokoje oraz świeżość ogłoszeń (dni).
4. *Krok 3:* System odpytuje bazę lokalną (`POST /searches/preview-count`, `0 RPM`) i wyświetla licznik pasujących ofert; Aktor ustawia dni (`Pn–Nd`), godzinę, opóźnienie raportu e-mail i klika `Zapisz`.
5. System zapisuje profil (`POST /searches`, `PATCH /searches/{id}/criteria`, `PATCH /searches/{id}/schedule`) i wyznacza `next_run_at`. Aktor może przełączyć status harmonogramu (`Aktywne` / `Wstrzymane`) lub usunąć profil (`DELETE /searches/{id}` — soft-delete `archived_at`).
* **Przepływy alternatywne / Błędy:**
* **2a. Wybór nowego miasta ponad limit planu:** HTTP `403 Quota`, komunikat o braku limitu dla dodatkowych dzielnic/ulic w już wybranych miastach.
* **3a. Niepoprawny budżet (np. `<100 000 PLN`):** HTTP `422` obsłużony przez `parseFastApiError()` z przeniesieniem fokusu na pole.
* **5a. Usunięcie profilu (`DELETE /searches/{id}`):** Wymaga potwierdzenia w modalu; profil otrzymuje `archived_at`, natychmiast zwalnia slot miasta w kwocie planu, a historyczne oferty i raporty pozostają w bazie Workspace.
* **Warunki końcowe:** Profil jest zapisany/zaktualizowany (`next_run_at`) lub zarchiwizowany bez zużycia żetonu ręcznego skanu.
* **Reguły biznesowe (BR):** `BR-03`, `BR-04`.

---

##### Przypadek użycia 3: Propozycja zmian przez Asystenta Read-Only

* **ID i Nazwa:** `UC-03: Modyfikacja filtrów lokalnych lub kryteriów przez Asystenta (Hermes Agent)`
* **Aktor główny:** `ROL-02` (Kupujący)
* **Warunki wstępne:** Użytkownik znajduje się w zakładce `Oferty` lub `Wyszukiwania`.
* **Główny przepływ:**
1. Aktor otwiera szufladę `.offcanvas-bottom` i wybiera chip intencji (np. *„Obniż budżet o 10% + wymagaj windy”*) lub wpisuje/dyktuje polecenie.
2. `SYS-03` (`POST /assistant/propose`) zwraca obiekt zmian zwalidowany przez `Pydantic StrictModel` wraz z licznikiem pasujących ofert w bazie zebranej (`0 RPM`).
3. Aktor weryfikuje kartę podglądu zmian i zatwierdza ją jednym dotknięciem `Zastosuj`.
4. Frontend aplikuje filtry lokalne (`GET /listings`) lub wysyła `PATCH /searches/{id}/criteria` / `schedule`.
* **Przepływy alternatywne / Błędy:**
* **2a. Propozycja narusza limit miast lub nie przechodzi walidacji `StrictModel`:** System odrzuca propozycję i wyświetla konkretny powód (`403`/`422`) bez zmian w stanie aplikacji.
* **Warunki końcowe:** Filtry lub profil są zaktualizowane wyłącznie po jawnym zatwierdzeniu użytkownika.
* **Reguły biznesowe (BR):** `BR-05`.

---

##### Przypadek użycia 4: Świadomy skan 7 portali i śledzenie SSE w tle

* **ID i Nazwa:** `UC-04: Ręczne uruchomienie skanu z limitem żetonów i monitoring SSE`
* **Aktor główny:** `ROL-02` (Kupujący)
* **Warunki wstępne:** Profil wyszukiwania istnieje; nie obowiązuje okno ciszy R8; dzienna pula żetonów `>0`.
* **Główny przepływ:**
1. Aktor wybiera `Skanuj teraz` przy profilu w `Wyszukiwania`.
2. System wyświetla modal kosztu: świeżość danych miasta, szacowany czas (`~2–4 min`), koszt `1 żetonu` i informację o *Redis coalescing* per miasto.
3. Po potwierdzeniu (`POST /searches/{id}/runs` z `mode="full_scan"`) `SYS-01` uruchamia skan, a aplikacja otwiera 4-etapowy stepper SSE (`GET /runs/{id}/events`: `Kolejka -> Pre-sweep -> Weryfikacja LLM -> Raport e-mail`).
4. Aktor może kliknąć `Działaj w tle i powiadom Web Push` i zamknąć aplikację; po zakończeniu `SYS-02` wysyła Push z deep-linkiem do wyników.
* **Przepływy alternatywne / Błędy:**
* **1a. Aktywne okno ciszy R8 lub pula żetonów `0/3`:** Przycisk startu zablokowany; modal wskazuje czas odblokowania / `next_run_at` i linkuje do bazy lokalnej (`0 RPM`).
* **3a. Zerwanie zasięgu mobilnego:** `ResourceStream` automatycznie wznawia strumień z nagłówkiem `Last-Event-ID`.
* **Warunki końcowe:** Pula żetonów zmniejszona o 1; nowe dopasowania i korekty cen widoczne w `Oferty`, raport zapisany w archiwum.
* **Reguły biznesowe (BR):** `BR-06`, `BR-07`.

---

##### Przypadek użycia 5: Triage (Inbox-Zero), deduplikacja `{key}`, historia cen i Porównywarka 2-kolumnowa

* **ID i Nazwa:** `UC-05: Ocena nowych ofert, analiza detalu/źródeł i porównanie faworytów (0 RPM)`
* **Aktor główny:** `ROL-02` (Kupujący)
* **Warunki wstępne:** W zebranej bazie Workspace znajdują się dopasowane oferty (`GET /listings`).
* **Główny przepływ:**
1. Zakładka `Oferty` otwiera domyślny widok `Nowe` z paskiem rytmu agenta, chipem `Wszystkie w bazie` i kartami w Regule 4 danych (najniższa aktywna cena spośród `sources[]`, `zł/m²`, `.trending`, badge najtańszego portalu + chip `+N portale`, metraż/pokoje/winda, adres, flagi braków danych).
2. Aktor wykonuje 1-tap `Odrzuć` lub `Ulubiona` na karcie (`PATCH /listings/{key}/triage`) albo otwiera pełnoekranowy detal (`GET /listings/{key}`), sprawdza listę źródeł i cen per portal (`sources[]`), oś historii cen (`.timeline`/`.sparkline`), dodaje ocenę `1–5`, notatkę i opcjonalnie włącza `mute_future`.
3. W zakładce `Shortlista` (`Ulubione` / `Kontakt i Wizyty` / `Odrzucone`) Aktor uruchamia `Porównaj (2)` i zestawia dwie oferty w 2-kolumnowym widoku z przypiętym nagłówkiem ceny i podświetleniem korzystniejszych wartości.
* **Przepływy alternatywne / Błędy:**
* **1a. Brak nieocenionych ofert:** Wyświetlany stan `.empty` (*Inbox Zero*) z informacją o dacie ostatniego skanu i CTA do `Shortlisty` / `Wszystkie w bazie`.
* **1b. Ogłoszenie zniknęło ze wszystkich `sources[]`:** Oferta na `Shortliście` otrzymuje badge `Wycofana` (bez usuwania notatek ani historii cen); jeśli zniknęła tylko z części portali, cena główna przelicza się na najniższą z pozostałych aktywnych źródeł.
* **3a. Mniej niż 2 oferty w grupie:** Porównywarka wyświetla komunikat o wymaganych min. 2 ofertach.
* **Warunki końcowe:** Zaktualizowany status triage, licznik badge w `Oferty` oraz wykluczenie ofert `mute_future` z przyszłych wydań.
* **Reguły biznesowe (BR):** `BR-08`, `BR-12`.

---

##### Przypadek użycia 6: Raporty HTML, ponowna wysyłka, odbiorcy SMTP i reguły `Instant vs Digest`

* **ID i Nazwa:** `UC-06: Podgląd raportu HTML, ponowna wysyłka (0 RPM), odbiorcy i macierz alertów`
* **Aktor główny:** `ROL-02` (Kupujący)
* **Warunki wstępne:** Wygenerowano co najmniej jeden raport (`GET /reports`) lub skonfigurowano adres e-mail.
* **Główny przepływ:**
1. W `Więcej` (lub przez skrót `HTML ↗` na pasku wydania w `Oferty`) Aktor otwiera raport (`GET /reports/{id}`), przełącza `Karty natywne` / `Podgląd HTML (iframe)` i sprawdza kartę `Najlepsza okazja cenowa`.
2. Aktor klika `Wyślij ponownie`, wybiera zweryfikowanych odbiorców, opcjonalnie zaznacza `force_unmark` i zleca wysyłkę (`POST /reports/{id}/resend`) przez `SYS-02`.
3. W sekcji odbiorców Aktor dodaje nowy adres e-mail z wyborem profili (`POST /email/recipients`), weryfikuje go przez *double opt-in* i może wysłać test (`POST /email/test`) oraz sprawdzić dziennik SMTP (`GET /email/deliveries`).
4. W sekcji reguł powiadomień (`PATCH /push/preferences`) Aktor zarządza podziałem `Instant` (domyślnie: spadek ceny faworyta, wybrane ulice z kadencją `Instant`, zakończenie skanu) vs `Digest` (poranne/wieczorne podsumowanie pozostałych ofert).
* **Przepływy alternatywne / Błędy:**
* **2a. Odbiorca oczekuje na *double opt-in*:** Checkbox zablokowany do czasu potwierdzenia adresu.
* **3a. Próba usunięcia ostatniego chronionego adresu (kłódka):** Zablokowane w UI oraz HTTP `409 Conflict` na `DELETE /email/recipients/{addr}`; podmiana wymaga najpierw dodania i potwierdzenia (*double opt-in*) nowego adresu.
* **Warunki końcowe:** Raport wysłany ze snapshotu (`0 RPM`) bez ponownego skrapowania portali; reguły `Instant vs Digest` zapisane per użytkownik.
* **Reguły biznesowe (BR):** `BR-09`.

---

##### Przypadek użycia 7: Izolowany reset historii Workspace

* **ID i Nazwa:** `UC-07: Wyczyszczenie historii widzianych i odrzuconych w Workspace`
* **Aktor główny:** `ROL-02` (Kupujący)
* **Warunki wstępne:** Użytkownik jest `Ownerem` aktywnego Workspace.
* **Główny przepływ:**
1. W zakładce `Więcej` Aktor wybiera `Resetuj historię widzianych`.
2. System otwiera modal destruktive (`.modal.modal-sm` + `.modal-status.bg-danger`) z wyborem zakresu (`Starsze niż 7 dni` / `Cała historia`), ostrzeżeniem o izolacji i informacją o automatycznym snapshotcie ZIP po stronie serwera.
3. Aktor zaznacza obowiązkowy checkbox `confirm=true` i zatwierdza (`POST /history/maintenance/reset`).
4. System tworzy snapshot, czyści stan widzianych/odrzuconych wyłącznie w `workspace_id` Aktora i wyświetla `.toast`.
* **Przepływy alternatywne / Błędy:**
* **3a. Brak zaznaczenia `confirm=true`:** Przycisk zatwierdzenia nieaktywny; API odrzuca żądanie z HTTP `422`.
* **Warunki końcowe:** Wyczyszczone oferty wracają jako `Nowe` w kolejnym dopasowaniu lokalnym; katalog globalny i inne Workspace pozostają nienaruszone.
* **Reguły biznesowe (BR):** `BR-10`.

---

##### Przypadek użycia 8: Administracja platformy w `/admin`

* **ID i Nazwa:** `UC-08: Zarządzanie dostępem, kondycją 7 portali, budżetem RPM i kopiami ZIP`
* **Aktor główny:** `ROL-01` (Operator `PlatformAdmin`)
* **Warunki wstępne:** Użytkownik uwierzytelniony z rolą `PlatformAdmin` na trasie `/admin`.
* **Główny przepływ:**
1. Aktor generuje zaproszenie `invite-only` dla nowego `Ownera` (`POST /admin/invites`), generuje awaryjny link resetu hasła, dezaktywuje konto (RODO -> anonimizacja po 30 dniach) lub modyfikuje kwotę miast/skanów (`PATCH /admin/users/{id}/quotas`).
2. Monitoruje siatkę kondycji 7 portali (`GET /portals/health`, `.tracking`) oraz utylizację budżetu `~20 RPM` (`GET /admin/rpm-budget`).
3. W razie błędu portalu potwierdza alert (`POST /alerts/{id}/ack`), uruchamia diagnostyczny `POST /searches/{id}/runs` (`mode="pre_sweep"` / `"preview"`) lub podgląda niezweryfikowanych kandydatów (`GET /searches/{id}/preview/latest`).
4. Przegląda log audytu (`GET /audit`) lub w sytuacji awaryjnej przywraca kopię ZIP (`POST /history/backups/{id}/restore` przez modal destruktive).
* **Przepływy alternatywne / Błędy:**
* **0a. Próba wejścia na `/admin` przez inną rolę:** Natychmiastowe HTTP `403 Forbidden`.
* **Warunki końcowe:** Każda akcja administracyjna zapisana w niezmiennym dzienniku audytu.
* **Reguły biznesowe (BR):** `BR-11`.

*(Uwaga dla Fazy 2 — `UC-09: Wspólna selekcja w Shared Workspace`: `ROL-02`/`ROL-03`/`ROL-04`/`ROL-05` głosują `Tak`/`Dyskusja`/`Pas`, co automatycznie klasyfikuje ofertę w zakładkach `Do oceny`/`Spór`/`Faworyci`/`Odrzucone`; próba głosu `Pas` na ofercie oznaczonej przez partnera jako `Tak` wymusza uzasadnienie w modalu i wysyła natychmiastowy Web Push `@mention`. Reguła pierwszeństwa: w Shared Workspace pojedynczy `ROL-03` nie może jednostronnie włączyć `mute_future` ani przenieść oferty do `Odrzucone`, jeśli inny członek oddał głos `Tak` — oferta trafia wówczas do zakładki `Spór`.)*

---

#### 5. Macierz Dostępów i Uprawnień (RBAC / CRUD)

Operacje: **C** – Create (Tworzenie), **R** – Read (Odczyt), **U** – Update (Edycja), **D** – Delete (Usuwanie), **E** – Execute (Akcja specjalna / zmiana stanu), **-** – Brak dostępu (HTTP `403`).

| Zasób / Obiekt / Akcja | Etap | ROL-01 (Admin) | ROL-02 (Owner) | ROL-03 (Member - F2) | ROL-04 (Doradca - F2) | ROL-05 (Viewer - F2) | Warunki dodatkowe (ABAC / kontekst) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Zaproszenia `invite-only` (`Owner`), reset hasła i dezaktywacja konta (RODO)** | **MVP** | CRDE | - | - | - | - | Wyłącznie `/admin`; tokeny zaproszeń 72h; `D`/`E` = awaryjny reset hasła, dezaktywacja konta i anonimizacja Workspace po 30 dniach. |
| **Konto własne (sesja, reset hasła), Web Push, cisza nocna, motyw** | **MVP** | RUE | CRUE | CRUE | CRUE | CRUE | Brak `D` dla konta (wniosek RODO do `ROL-01`); `E` = testowy Push / self-service reset hasła (TTL 30 min); `D` wyłącznie dla własnych subskrypcji Push (`user_id == sub`). |
| **Słowniki lokalizacji TERYT ULIC** | **MVP** | R | R | R | R | R | Liczenie unikalnych miast per `workspace_id` względem kwoty planu (`403 Quota`). |
| **Profile wyszukiwania i kryteria** | **MVP** | R | CRUD | - | CRUD | - | Scoped do `workspace_id`. `D` = soft-delete (`archived_at`) natychmiast zwalniający slot miasta; historia ofert/raportów zachowana. |
| **Harmonogram (`Schedule`: dni/godzina)** | **MVP** | RU | RU | - | RU | - | Pole zaawansowane `cron_expr` wyłącznie dla `ROL-01`. |
| **Asystent filtrów/kryteriów (`SYS-03`)** | **MVP** | - | E | E | E | - | Zawsze Read-Only (`Pydantic StrictModel`). `ROL-03` wyłącznie filtry `0 RPM`. |
| **Uruchomienie skanu 7 portali (Live Run)** | **MVP** | RE | RE | R | RE | - | `ROL-02`/`ROL-04`: wyłącznie `mode="full_scan"` (limit żetonów/dzień + blokada R8); `preview`/`pre_sweep` wyłącznie `ROL-01` (HTTP `403` dla innych). `ROL-03`: tylko podgląd SSE. |
| **Katalog ofert (`{key}` + `sources[]`), filtry `0 RPM`, historia cen** | **MVP** | - | R | R | R | R | Scoped do `workspace_id`; karta pokazuje najniższą aktywną cenę z `sources[]`, badge `Wycofana` po zniknięciu ze wszystkich źródeł; `ROL-05` widzi przypisane oferty. |
| **Triage (`1–5`, status, notatka, `mute_future`)** | **MVP** | - | CRU | CRU | CRU | - | Ścisła prywatność: brak dostępu `ROL-01`. W Shared Workspace (F2) `mute_future`/odrzucenie oferty z głosem `Tak` partnera jest blokowane (przejście do `Spór`). `ROL-05` używa głosów/komentarzy (F2). |
| **Porównywarka ofert (`0 RPM`)** | **MVP** / F2 | - | R | R | R | R | MVP: 2 kolumny; F2: 3. oferta + kalkulator raty. |
| **Raporty HTML i ponowna wysyłka (`resend`)** | **MVP** | - | RE | R | RE | R | `E` = `POST /reports/{id}/resend` (`force_unmark`, `0 RPM`); scoped do `workspace_id`. |
| **Odbiorcy e-mail (*double opt-in*) i SMTP** | **MVP** | - | CRDE | - | CRDE | - | `E` = test SMTP; ostatni odbiorca zablokowany przed `D` (`409 Conflict`). |
| **Izolowany reset historii Workspace** | **MVP** | - | E | - | E | - | Wymaga `confirm=true`; czyści wyłącznie własny `workspace_id` z serwerowym snapshotem ZIP. |
| **Kondycja 7 portali, alerty `ack`, budżet `~20 RPM`, kwoty** | **MVP** | RUE | - | - | - | - | Wyłącznie sekcja `/admin`; `E` = potwierdzenie alertu (`ack`) / ponowienie skanu. |
| **Kopie zapasowe ZIP (`backups` / `restore`)** | **MVP** | RE | - | - | - | - | Wyłącznie sekcja `/admin`; `E` = odtworzenie kopii (`restore` z modalem destruktive). |
| **Logi audytowe (`GET /audit`)** | **MVP** | R | - | - | - | - | Rekordy niezmienne (append-only). Nikt nie posiada uprawnień `U` ani `D`. |
| **Mapa Polski (`tabler-map.js`) + Bottom Sheet** | **Faza 2** | - | R | R | R | R | Wyłącznie na bazie zebranej (`0 RPM`), scoped do `workspace_id`. |
| **Multi-Workspace (*Switcher*) i zaproszenia `Member`/`Viewer`** | **Faza 2** | - | CRD | R | CRD | - | `ROL-02` zaprasza `Member`; `ROL-04` zarządza wieloma WS i zaprasza `Viewer`. |
| **Tablica Decyzyjna, głosy, komentarze `@mention`, *Activity Feed*** | **Faza 2** | - | CRE | CRE | CRE | CRE | Brak dostępu `ROL-01`; głos `Pas` przy faworycie partnera wymaga komentarza. |

---

#### 6. Inwentarz Ekranów (`SCR`), Graf Nawigacji i 5 Stanów UI (Wejście dla OpenPencil + Tabler 1.7.5)

##### 6.1. Graf nawigacji aplikacji (MVP)

```mermaid
flowchart TD
    AuthInvite["SCR-01: Invite / Login / Reset Hasla"] -->|"ROL-02 Sesja SSR"| ShellPwa["PWA Shell: 4 Zakladki Dolne + Safe Area"]
    AuthInvite -->|"ROL-01 Sesja SSR"| AdminShell["Admin Shell: /admin (Desktop-First + Responsive)"]

    ShellPwa --> ScrOffers["SCR-02: Oferty (Domyslnie: Nowe Inbox-Zero)"]
    ShellPwa --> ScrShortlist["SCR-03: Shortlista (Ulubione / Wizyty / Odrzucone)"]
    ShellPwa --> ScrSearches["SCR-04: Wyszukiwania i Harmonogramy"]
    ShellPwa --> ScrMore["SCR-05: Wiecej (Raporty, Push, E-mail, Reset)"]

    ScrOffers --> ScrFilter["SCR-06: Offcanvas Filtrow 0 RPM"]
    ScrOffers --> ScrAssistant["SCR-07: Szuflada Asystenta (Prompt Chips)"]
    ScrOffers --> ScrDetail["SCR-08: Detal Oferty + Zrodla + Os Cen + Triage"]
    ScrOffers --> ScrReport["SCR-11: Podglad Raportu (Karty / HTML iframe) + Resend"]

    ScrShortlist --> ScrDetail
    ScrShortlist --> ScrCompare["SCR-09: Porownywarka 2-Kolumnowa (0 RPM)"]

    ScrSearches --> ScrWizard["SCR-10: Kreator 3-Krokowy + Location Picker TERYT"]
    ScrSearches --> ScrScan["SCR-12: Modal Kosztu Skanu + Live Stepper SSE"]
    ScrSearches --> ScrAssistant

    ScrMore --> ScrReport
    ScrMore --> ScrPushModal["SCR-13: Soft-Prompt Web Push / Instrukcja iOS"]

    AdminShell --> ScrAdminOps["SCR-14: /admin Portale (.tracking), Alerty, Budzet RPM"]
    AdminShell --> ScrAdminUsers["SCR-15: /admin Zaproszenia, Kwoty, Diagnostyka, Backupy, Audyt"]
```

##### 6.2. Inwentarz Ekranów i Matryca 5 Stanów UX (`SCR-01–SCR-15`)

| ID | Trasa / Kontener | Aktor | UC | Mobile (`390px`) -> Desktop (`>=992px`) | Kluczowe sloty i komponenty Tabler 1.7.5 | 5 Stanów UX (Loading / Empty / Error / Destructive) |
|---|---|---|---|---|---|---|
| **SCR-01** | `/invite/{token}`, `/login`, `/reset` (Pełny ekran) | ROL-01, ROL-02 | UC-01 | Centrowana karta `.card` -> `.page-center` | Formularz hasła, przycisk logowania, link resetu | Loading: `.btn-loading` · Error: `410` (wygasły token) / `422` (`parseFastApiError()`) |
| **SCR-02** | `/offers` (Zakładka 1) | ROL-02 | UC-05 | 1-kol. lista + dolna nawigacja -> `<aside>` + siatka kart | Pasek rytmu agenta, baner R8 (`.alert`), karta wydania (`HTML ↗`), `.tag-list`, `.card` (4 dane + `+N portale`), stopka `>=48px` | Loading: `.placeholder-glow` (3 szkielety) · Empty: `.empty` (*Inbox Zero* + CTA `Shortlista` / `Wszystkie`) |
| **SCR-03** | `/shortlist` (Zakładka 2) | ROL-02 | UC-05 | `.nav-tabs` + lista kompaktowych kart + CTA `Porównaj (2)` | Zakładki `Ulubione / Kontakt-Wizyty / Odrzucone`, notatka podglądowa, badge `Wycofana` | Loading: `.placeholder-glow` · Empty: `.empty` per zakładka · Error: `<2` oferty do porównania |
| **SCR-04** | `/searches` (Zakładka 3) | ROL-02 | UC-02, UC-04 | Karty profili + pływający CTA `+ Nowe` | Licznik miast (`2/3`) i żetonów (`2/3`), `.form-switch`, `next_run_at`, blokada R8, przycisk `Skanuj teraz` | Loading: `.placeholder-glow` · Empty: `.empty` + CTA `Utwórz 1. wyszukiwanie` · Destructive: modal archiwizacji profilu |
| **SCR-05** | `/more` (Zakładka 4) | ROL-02 | UC-01, UC-06, UC-07 | Stos kart sekcji (`.card`) | Web Push (urządzenia, cisza nocna, `Instant/Digest`, test), Archiwum raportów, Odbiorcy SMTP (kłódka), Motyw, Reset historii, Wniosek RODO | Error: `409` (ostatni odbiorca) · Destructive: `.modal-status.bg-danger` + `confirm=true` (reset historii) |
| **SCR-06** | Nakładka `.offcanvas-bottom` / `.offcanvas-end` | ROL-02 | UC-05 | Dolny arkusz 85% -> panel boczny prawy | Typ, TERYT chipy, zakres ceny, min. `m²`/pokoje, portale, rynek, „Ukryj odrzucone”, wyszukiwarka tekstowa | Empty: brak trafień (`0 ofert`) z przyciskiem `Wyczyść filtry` |
| **SCR-07** | Nakładka `.offcanvas-bottom` + `.chat` | ROL-02 | UC-03 | Dolna szuflada 70% -> boczna szuflada | *Prompt Chips*, pole tekstowe/dyktowanie, karta propozycji `StrictModel` + licznik `0 RPM` + 1-tap `Zastosuj` | Loading: `.text-shimmer` · Error: `403 Quota` / `422` z opisem bez modyfikacji stanu |
| **SCR-08** | Nakładka `.modal-fullscreen-sm-down` -> `.offcanvas-end` | ROL-02 | UC-05 | Pełny ekran + przyklejona stopka CTA -> panel prawy | `.carousel` zdjęć, `.datagrid`, tabela `sources[]` (ceny per portal), `.timeline` + `.sparkline`, formatka Triage (`1–5`, notatka, `mute_future`) | Loading: `.placeholder-glow` · Error: `404` (usunięta oferta) · Fallback: brak zdjęcia/metrażu/windy -> chipy braków |
| **SCR-09** | Nakładka `.modal-fullscreen-sm-down` | ROL-02 | UC-05 | 2-kolumnowa siatka + przypięty nagłówek ceny | Wiersze: `zł/m²`, metraż/pokoje, piętro/winda, korekta ceny, źródło (zielone wyróżnienie lepszej wartości) | Empty: `<2` oferty wybrane |
| **SCR-10** | Nakładka `.modal-fullscreen-sm-down` + `.steps` | ROL-02 | UC-02 | Kreator 3 kroki + zagnieżdżony **Location & Street Picker** | Krok 1: typ + TERYT (`🏙️`/`📍`/`🛣️`, `.tag-list`), Krok 2: budżet `1.9m` + parametry, Krok 3: licznik `0 RPM` + harmonogram | Error: `403 Quota` (limit miast) / `422` (`parseFastApiError()` + fokus) |
| **SCR-11** | Nakładka `.modal-fullscreen-sm-down` + Modal Resend | ROL-02 | UC-06 | Przełącznik `Karty / HTML (iframe)` + przyklejony CTA `Wyślij` | Karta `Najlepsza okazja cenowa`, snapshot HTML, modal wyboru odbiorców + checkbox `force_unmark` | Loading: `.placeholder-glow` · Error: niezweryfikowany odbiorca zablokowany |
| **SCR-12** | Modal kosztu + Baner/Ekran Live Run SSE | ROL-02 | UC-04 | Modal `.modal-sm` -> baner `.steps` (4 etapy) | Świeżość miasta, ~2–4 min, `1 żeton`, coalescing, `.status-dot-animated`, przycisk `Działaj w tle + Push` | Error: blokada okna R8 (`409`) / brak żetonów (`403`) -> powrót do bazy `0 RPM` |
| **SCR-13** | Karta kontekstowa / `.modal-sm` | ROL-02 | UC-01 | Karta w `SCR-02` / modal w `SCR-05` | Instrukcja iOS *Dodaj do ekranu*, karta korzyści Soft-Prompt (`Włącz powiadomienia` / `Może później`) | Stan `denied`: ukryty CTA, wyświetlana instrukcja odblokowania w ustawieniach OS |
| **SCR-14** | `/admin` (Zakładka Operacje) | ROL-01 | UC-08 | Desktop-first tabela/siatka -> responsywne karty | Kondycja 7 portali (`.tracking`), licznik aktywnych miast i budżetu `~20 RPM`, lista alertów z `Potwierdź` (`ack`) i `Ponów skan` | Loading: `.placeholder-glow` · Empty: brak aktywnych alertów · Error: `403` dla innych ról |
| **SCR-15** | `/admin/ops` (Zakładka Zarządzanie) | ROL-01 | UC-08 | Desktop-first zakładki -> responsywne karty | Zaproszenia `Owner`, awaryjny reset hasła, RODO dezaktywacja, kwoty, tryby `preview`/`pre_sweep`/`cron_expr`, lista ZIP `backups/restore`, `GET /audit` | Destructive: `.modal-status.bg-danger` + `confirm=true` dla `restore` i dezaktywacji konta |

---

#### 7. Maszyny Stanów i Cykle Życia Encji (Model Domenowy)

##### 7.1. Kluczowe encje i zakres izolacji danych

| Encja | Zakres izolacji | Klucz główny | Kluczowe atrybuty domenowe |
|---|---|---|---|
| **Workspace** | Tenant (`workspace_id`) | `workspace_id` | `owner_id`, `type` (`personal` / `shared` F2), `city_quota`, `daily_scan_quota`, `anonymize_after` (RODO) |
| **SearchProfile** | `workspace_id` | `search_id` | `name`, `property_type`, `locations[]` (TERYT), `budget_max`, `schedule_enabled`, `days[]`, `run_time`, `cron_expr` (Admin), `archived_at` |
| **ListingCanonical** | Globalny katalog współdzielony | `canonical_key` (`{key}`) | `city`, `district`, `street`, `area_m2`, `rooms`, `floor`, `sources[]` (`portal`, `url`, `price`, `active`, `last_seen_at`), `price_history[]`, `status` |
| **ListingTriage** | `workspace_id` + `canonical_key` | `(workspace_id, key)` | `status` (`new`/`favorite`/`contact`/`visit`/`rejected`), `rating` (`1..5`), `note`, `mute_future` |
| **ScanRun** | `search_id` (`workspace_id`) | `run_id` | `mode` (`full_scan`/`preview`/`pre_sweep`), `stage`, `portal_statuses[7]`, `token_charged`, `coalesced_city_job_id` |
| **EmailRecipient** | `workspace_id` | `(workspace_id, email)` | `verified_at`, `is_protected`, `search_ids[]` |
| **ReportSnapshot** | `workspace_id` | `report_id` | `run_id`, `html_snapshot`, `best_deal_key`, `delivery_status`, `sent_at` |

##### 7.2. Maszyna stanów `ScanRun` (SSE 4-etapowy)

```mermaid
stateDiagram-v2
    [*] --> Queued: "POST /searches/{id}/runs (OK: R8=off, Quota>0)"
    Queued --> Presweep: "Worker Redis przejal zadanie (coalescing per miasto)"
    Presweep --> LlmVerify: "mode=full_scan i zebrano kandydatow"
    Presweep --> Completed: "mode=preview lub pre_sweep (tylko ROL-01)"
    LlmVerify --> Reporting: "Zweryfikowano szczegoly i dopasowano filtry"
    Reporting --> Completed: "Zapisano snapshot + wyslano Push/SMTP"
    Presweep --> Partial: "Czesc z 7 portali zwrocila blad (utworzono Alert)"
    Partial --> LlmVerify: "Kontynuacja dla dzialajacych portali"
    Queued --> Failed: "Timeout / krytyczny blad kolejki (zwrot zetonu)"
    Presweep --> Failed: "0/7 portali dostepnych (zwrot zetonu + Alert)"
    Completed --> [*]
    Failed --> [*]
```

##### 7.3. Przejścia stanów pozostałych encji

| Encja | Stan początkowy | Zdarzenie / Aktor | Stan końcowy | Warunek / Efekt uboczny |
|---|---|---|---|---|
| **InviteToken** | `PENDING` | `ROL-02` ustawia hasło (`POST /invites/{token}`) | `CONSUMED` | Tworzy konto + Personal Workspace + zweryfikowany chroniony e-mail |
| **InviteToken** | `PENDING` | Upływ 72h lub unieważnienie przez `ROL-01` | `EXPIRED` / `REVOKED` | Dalsze wywołania zwracają `410 Gone` |
| **SearchProfile** | `ACTIVE` | `ROL-02` przełącza `.form-switch` | `PAUSED` | `0 RPM`, brak uruchomień z harmonogramu; slot miasta nadal zajęty |
| **SearchProfile** | `ACTIVE` / `PAUSED` | `ROL-02` potwierdza `DELETE /searches/{id}` | `ARCHIVED` (`archived_at`) | Natychmiast zwalnia slot miasta w limicie; oferty i raporty zachowane |
| **ListingCanonical** | `ACTIVE` | Brak oferty na wszystkich `sources[]` po skanie | `WITHDRAWN` (`Wycofana`) | Karta na `Shortliście` dostaje badge `Wycofana`; notatki i historia cen zachowane |
| **ListingTriage** | `NEW` | 1-tap lub formatka `PATCH /listings/{key}/triage` | `FAVORITE` / `CONTACT` / `VISIT` / `REJECTED` | Aktualizacja badge w `SCR-02`; `mute_future=true` wyklucza z przyszłych raportów |
| **ListingTriage** | `REJECTED` / widziane | `ROL-02` zatwierdza reset (`confirm=true`) | `NEW` | Tworzony snapshot ZIP po stronie serwera; izolowane w `workspace_id` |
| **EmailRecipient** | `PENDING_OPT_IN` | Kliknięcie linku *double opt-in* | `VERIFIED` | Odblokowanie checkboxa w `SCR-11` (wysyłka raportów) |
| **EmailRecipient** | `VERIFIED` (ostatni) | Próba `DELETE /email/recipients/{addr}` | Bez zmian (`409`) | Wymaga najpierw dodania i potwierdzenia nowego odbiorcy (`BR-09`) |

---

#### 8. Matryca Zdarzeń Asynchronicznych (Push/SSE/SMTP) i Katalog Błędów HTTP

##### 8.1. Matryca zdarzeń i powiadomień

| ID | Zdarzenie (Wyzwalacz) | Kanał | Tryb domyślny | Cisza nocna Push? | Deep-link docelowy | Uwagi |
|---|---|---|---|---|---|---|
| **EVT-01** | Zakończenie skanu na żądanie (`UC-04`) | Web Push + SSE | `Instant` | Tak (opóźnia do końca ciszy) | `/offers?edition=latest` | Wysyłany, gdy użytkownik uruchomił skan w tle |
| **EVT-02** | Spadek ceny oferty ze statusem `FAVORITE`/`CONTACT`/`VISIT` | Web Push + E-mail (w raporcie) | `Instant` | Tak | `/offers/{key}` | Priorytetowy alert redukujący potrzebę ręcznych sprawdzeń |
| **EVT-03** | Nowa oferta na wybranej ulicy/profilu z kadencją `Instant` | Web Push | `Instant` | Tak | `/offers/{key}` | Konfigurowalne per profil / preferencje Push |
| **EVT-04** | Poranne/wieczorne wydanie harmonogramowe | E-mail HTML + Web Push | `Digest` | Tak | `/more/reports/{id}` | Zbiorcze podsumowanie chroniące przed *notification fatigue* |
| **EVT-05** | Zmiana etapu `ScanRun` (`1..4`) | SSE (`ResourceStream`) | Real-time | Nie | Aktywny widok `SCR-12` | Wznawianie przez `Last-Event-ID`; omijane przez Service Worker |
| **EVT-06** | Dodanie nowego odbiorcy e-mail / prośba o reset hasła | E-mail SMTP | Transakcyjny | Nie | Link weryfikacyjny / resetu | Token *double opt-in* lub resetu hasła (TTL 30 min) |
| **EVT-07** | Awaria / blokada jednego z 7 portali lub zbliżenie do `20 RPM` | Alert `/admin` (`GET /alerts`) | `Instant` (Ops) | Nie | `/admin` (`SCR-14`) | Widoczne wyłącznie dla `ROL-01` |
| **EVT-08** | Wzmianka `@mention` lub odrzucenie faworyta partnera *(Faza 2)* | Web Push + *Activity Feed* | `Instant` | Tak | `/decide/{key}` | Polubienia partnera trafiają wyłącznie do `Digest` / *Activity Feed* |

##### 8.2. Katalog kodów błędów HTTP i deterministycznych reakcji UI

| Kod HTTP / Kod domenowy | Kontekst wystąpienia | Reakcja UI (Komponent Tabler 1.7.5) |
|---|---|---|
| `401 Unauthorized` | Wygaśnięcie sesji `PyJWT` | Przekierowanie na `/login?next={current_url}` + `.toast` informacyjny |
| `403_ADMIN_ONLY` | Próba dostępu roli innej niż `ROL-01` do `/admin` lub endpointów Admin | Ekran błędu `403` / przekierowanie do `/offers` |
| `403_MODE_FORBIDDEN` | Próba wywołania `mode="preview"` lub `"pre_sweep"` przez `ROL-02`/`ROL-04` | Odrzucenie po stronie API + `.toast` błędu uprawnień |
| `403_CITY_QUOTA` | Próba dodania nowego miasta ponad limit planu w `SCR-10` / `SCR-07` | Czerwony komunikat inline pod polem lokalizacji z licznikiem miast (`3/3`) |
| `403_SCAN_QUOTA` | Próba startu skanu przy `0/3` żetonach w `SCR-12` | Modal ostrzegawczy (`.modal-status.bg-warning`) z datą `next_run_at` i CTA powrotu do bazy `0 RPM` |
| `409_R8_WINDOW` | Próba startu skanu w aktywnym oknie ciszy R8 | Zablokowany przycisk + `.alert` z odliczaniem do końca okna R8 |
| `409_LAST_RECIPIENT` | Próba usunięcia ostatniego chronionego odbiorcy e-mail w `SCR-05` | Kłódka w UI + `.toast` z instrukcją dodania i potwierdzenia nowego adresu przed usunięciem |
| `410_INVITE_EXPIRED` | Otwarcie zużytego lub wygasłego (>72h) linku `/invite/{token}` | Dedykowany stan `.empty` na `SCR-01` z instrukcją kontaktu z `ROL-01` |
| `422_VALIDATION` | Błędne dane formularza (np. budżet `<100 000 PLN`, brak `confirm=true`) | `parseFastApiError()` podświetla pole `.is-invalid`, wyświetla `.invalid-feedback` i przenosi fokus |
| `503_PORTAL_DEGRADED` | Niedostępność części portali w trakcie skanu | Dla `ROL-02`: status `Partial` w `SCR-12`; dla `ROL-01`: czerwony blok `.tracking` + alert w `SCR-14` |

---

#### 9. Centralny Rejestr Reguł Biznesowych (BR) i Parametrów Konfigurowalnych

| ID | Reguła biznesowa (skrót normatywny) | Parametr konfigurowalny i wartość domyślna | Kto zmienia | Powiązane UC / SCR |
|---|---|---|---|---|
| **BR-01** | Zgoda Web Push (`Notification.requestPermission`) wywoływana wyłącznie po jawnym kliknięciu użytkownika w trybie `display: standalone` po 1. wyszukiwaniu. | `soft_prompt_after_searches = 1` | Kod | UC-01 / SCR-13 |
| **BR-02** | Osobista cisza nocna Push wstrzymuje wyłącznie powiadomienia użytkownika i nie wpływa na harmonogram `SYS-01`. | `quiet_hours_default = 22:00–07:00` | `ROL-02` | UC-01, UC-06 / SCR-05 |
| **BR-03** | Limit planu zlicza unikalne miasta aktywnych (niezarchiwizowanych) profili; dzielnice/ulice TERYT ULIC kosztują `0 RPM`. | `default_max_active_cities = 3` | `ROL-01` (`/admin`) | UC-02 / SCR-04, SCR-10 |
| **BR-04** | Zaawansowany harmonogram `cron_expr` jest zastrzeżony wyłącznie dla `ROL-01`. | `allow_custom_cron_for_owner = false` | Kod / `ROL-01` | UC-02, UC-08 / SCR-10, SCR-15 |
| **BR-05** | Asystent `SYS-03` działa wyłącznie jako Read-Only (`Pydantic StrictModel`); każda zmiana wymaga 1-tap `Zastosuj`, brak autonomicznego skanowania. | `assistant_readonly = true` (niezmiennik) | Kod | UC-03 / SCR-07 |
| **BR-06** | Równoległe żądania skanu tego samego miasta są łączone (*Redis coalescing*) w ramach globalnego limitu `~20 RPM`; błąd `0/7` portali zwraca żeton. | `global_rpm_cap = 20`, `default_daily_scans = 3` | `ROL-01` (`/admin`) | UC-04 / SCR-12, SCR-14 |
| **BR-07** | Parametr `mode` w `POST /searches/{id}/runs` podlega RBAC: `ROL-02` wyłącznie `full_scan`; `preview`/`pre_sweep` wyłącznie `ROL-01`. | `owner_allowed_modes = ["full_scan"]` | Kod | UC-04, UC-08 / SCR-12, SCR-15 |
| **BR-08** | Wszystkie interakcje na katalogu, filtrach, detalu, triage, porównywarce i raportach działają na bazie lokalnej przy `0 RPM`. | `local_query_slo_ms <= 200` | Kod | UC-05, UC-06 / SCR-02..09 |
| **BR-09** | W każdym Workspace musi istnieć min. 1 zweryfikowany, chroniony odbiorca e-mail (początkowo adres z zaproszenia). | `min_verified_recipients = 1` | Kod | UC-01, UC-06 / SCR-05 |
| **BR-10** | Reset historii Workspace wymaga `confirm=true`, tworzy serwerowy snapshot ZIP i nigdy nie narusza katalogu globalnego; `restore` tylko dla `ROL-01`. | `reset_scopes = ["older_than_7d", "all"]` | Kod | UC-07, UC-08 / SCR-05, SCR-15 |
| **BR-11** | Twarda prywatność: `ROL-01` nie ma dostępu do notatek triage ani komentarzy; retencja RODO anonimizuje dezaktywowany Workspace po 30 dniach. | `invite_ttl = 72h`, `pwd_reset_ttl = 30m`, `gdpr_anonymize_days = 30` | Kod / `ROL-01` | UC-01, UC-08 / SCR-15 |
| **BR-12** | Deduplikacja 7 portali przez kanoniczny `{key}` + `sources[]`; karta pokazuje najniższą aktywną cenę (`+N portale`); `Wycofana` po zniknięciu ze wszystkich źródeł. | `budget_min_pln = 100_000`, `touch_target_min = 48px` | Kod | UC-02, UC-05 / SCR-02, SCR-08 |
