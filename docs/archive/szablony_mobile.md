# Szablony mobile dla OpenPencil (ZSeven-W)

> Specyfikacja trzech bazowych szablonów nawigacji mobilnej, przygotowana jako wejście do generacji ekranów w OpenPencil (prompt → wieloekranowy projekt na kanwie `.op`) i dalszej personalizacji pod nowe aplikacje.

---

### 0. Jak używać tego pliku

| Krok | Co robisz | Po co |
|---|---|---|
| 1 | Wypełniasz **Parametry aplikacji** (sekcja 1) | Jeden zestaw zmiennych steruje wszystkimi trzema szablonami |
| 2 | Importujesz sekcję **2. Wspólny design.md** jako specyfikację projektu | OpenPencil obsługuje import/generację `design.md` (kolory, typografia, komponenty, reguły layoutu) — wszystkie ekrany dziedziczą ten sam język wizualny |
| 3 | Wybierasz szablon (A, B lub C) wg **macierzy decyzyjnej** (sekcja 6) | Dobór wzorca do liczby modułów i głębokości konfiguracji |
| 4 | Wklejasz **Prompt generacyjny** wybranego szablonu na kanwę | Generacja kompletu ekranów |
| 5 | Przy wielu ekranach dzielisz pracę wg sekcji **Podział dla Agent Teams** | Równoległa generacja regionów kanwy, wspólna nawigacja scalana na końcu |
| 6 | Weryfikujesz wynik wg **Checklisty akceptacyjnej** szablonu | Kontrola zgodności przed eksportem do kodu |

**Konwencja zmiennych:** `{{NAZWA}}` — wartość do podstawienia. Wartości domyślne podano w nawiasach kwadratowych.

**Założenia jawne (do potwierdzenia):**
- Ramka bazowa: telefon **390 × 844 pt** (klasa iPhone 14/15); wariant Android **412 × 915 dp**.
- Siatka **8 pt**, marginesy boczne **16 pt**.
- Minimalny obszar dotyku: **44 × 44 pt** (iOS HIG) / **48 × 48 dp** (Material 3).
- Język interfejsu: polski; długość etykiet planowana z zapasem ~30% na tłumaczenia.
- Szablony opisują strukturę i komponenty — nie zawierają surowej składni `.op`; plik `.op` powstaje w wyniku generacji.

---

### 1. Parametry aplikacji (wspólne)

```yaml
app:
  name: "{{APP_NAME}}"                 # [Aplikacja Biznesowa]
  domain: "{{DOMAIN}}"                 # np. serwis terenowy, CRM, fintech, IoT
  platform_style: "{{PLATFORM}}"       # [ios] | android | neutral
  theme: "{{THEME}}"                   # [light] | dark | both
  primary_object: "{{OBJECT}}"         # główny obiekt biznesowy, np. "Zlecenie"
  primary_object_plural: "{{OBJECTS}}" # np. "Zlecenia"
  primary_action: "{{PRIMARY_ACTION}}" # np. "Nowe zlecenie"
  user_role: "{{ROLE}}"                # np. "Technik serwisu"

modules:                               # lista modułów biznesowych (kolejność = priorytet)
  - { id: "{{MOD1_ID}}", label: "{{MOD1}}", icon: "{{ICON1}}" }  # [dashboard, Pulpit, home]
  - { id: "{{MOD2_ID}}", label: "{{MOD2}}", icon: "{{ICON2}}" }  # [tasks, Zadania, checklist]
  - { id: "{{MOD3_ID}}", label: "{{MOD3}}", icon: "{{ICON3}}" }  # [reports, Raporty, chart]
  # ... dowolna liczba; szablon A używa maks. 4 + Ustawienia

settings_groups:                       # grupy konfiguracji
  - "{{SET1}}"   # [Konto i profil]
  - "{{SET2}}"   # [Powiadomienia]
  - "{{SET3}}"   # [Synchronizacja i dane offline]
  - "{{SET4}}"   # [Bezpieczeństwo]
  - "{{SET5}}"   # [Ustawienia modułów]
  - "{{SET6}}"   # [O aplikacji]

kpi:                                   # dane do widżetów/kart pulpitu
  - { label: "{{KPI1}}", value: "{{KPI1_VAL}}" }  # [Otwarte zlecenia, 12]
  - { label: "{{KPI2}}", value: "{{KPI2_VAL}}" }  # [Na dziś, 5]
  - { label: "{{KPI3}}", value: "{{KPI3_VAL}}" }  # [Po terminie, 2]
```

---

### 2. Wspólny design.md (specyfikacja stylu)

> Do importu w OpenPencil jako specyfikacja projektu. Wszystkie trzy szablony korzystają z tych samych tokenów, więc zmiana marki = zmiana tej sekcji.

#### 2.1 Kolory (tokeny semantyczne)

| Token | Light | Dark | Zastosowanie |
|---|---|---|---|
| `color.primary` | `{{PRIMARY}}` [#0F62FE] | [#4589FF] | akcje główne, aktywna zakładka, FAB |
| `color.on-primary` | #FFFFFF | #FFFFFF | tekst/ikona na primary |
| `color.surface` | #FFFFFF | #161616 | tło ekranów |
| `color.surface-variant` | #F4F4F4 | #262626 | karty, grupy list, arkusze |
| `color.outline` | #E0E0E0 | #393939 | separatory, obramowania |
| `color.text` | #161616 | #F4F4F4 | tekst podstawowy |
| `color.text-secondary` | #525252 | #C6C6C6 | podpisy, metadane |
| `color.success` | #24A148 | #42BE65 | status OK |
| `color.warning` | #F1C21B | #F1C21B | status ostrzeżenia |
| `color.danger` | #DA1E28 | #FA4D56 | błąd, akcje destrukcyjne |
| `color.scrim` | #000000 @ 40% | #000000 @ 60% | tło pod szufladą / arkuszem |

#### 2.2 Typografia

| Token | Rozmiar / interlinia | Waga | Użycie |
|---|---|---|---|
| `type.display` | 28 / 34 | 700 | wartości KPI |
| `type.title-l` | 22 / 28 | 600 | tytuł ekranu (large title) |
| `type.title-m` | 17 / 22 | 600 | tytuł paska, nagłówek karty |
| `type.body` | 16 / 22 | 400 | treść, wiersze list |
| `type.label` | 14 / 20 | 500 | etykiety pól, chipy |
| `type.caption` | 12 / 16 | 400 | metadane, etykiety zakładek |

Font: `{{FONT}}` [SF Pro dla iOS / Roboto dla Android / Inter dla neutral].

#### 2.3 Odstępy, promienie, cienie

- `space`: 4, 8, 12, 16, 24, 32, 48
- `radius`: sm 8 · md 12 · lg 16 · sheet 24 (górne rogi arkusza) · full 999 (FAB, chipy)
- `elevation`: 0 (płaskie listy) · 1 (karty) · 3 (FAB, pasek dolny) · 5 (arkusz, szuflada)

#### 2.4 Biblioteka komponentów wspólnych

| Komponent | Wymiary bazowe | Warianty / stany |
|---|---|---|
| `StatusBar` | 390 × 47 | light / dark |
| `HomeIndicator` | 390 × 34 (safe area) | — |
| `TopAppBar` | 390 × 56 (+ large title 52) | z back / z hamburgerem / z wyszukiwaniem / z akcjami (maks. 2 ikony) |
| `ListRow` | 390 × 56 (1 linia) / 72 (2 linie) | z ikoną, z chevronem `›`, z toggle, z wartością, destrukcyjny |
| `ListGroup` | szerokość − 32, radius md | nagłówek grupy + stopka opisowa |
| `Toggle` | 51 × 31 | on / off / disabled |
| `Accordion` | wiersz 56 + treść | zwinięty / rozwinięty |
| `Card` | min. 171 × 120 (siatka 2 kol.) | KPI / akcja / lista skrócona / wykres |
| `SearchField` | (390 − 32) × 44 | pusty / z tekstem / aktywny z podpowiedziami |
| `Chip` | wys. 32 | filtr / wybrany / statusowy |
| `EmptyState` | pełny obszar treści | ikona + tytuł + opis + CTA |
| `Skeleton` | jak element docelowy | ładowanie |
| `Snackbar` | (390 − 32) × 48, nad paskiem dolnym | info / z akcją „Cofnij” |

#### 2.5 Reguły layoutu (wspólne)

1. Treść nigdy nie wchodzi pod `StatusBar` ani `HomeIndicator` (safe areas).
2. Elementy interaktywne ≥ 44 pt; odstęp między nimi ≥ 8 pt.
3. Akcje główne w dolnej 1/3 ekranu (strefa kciuka); akcje destrukcyjne nigdy jako jedyny przycisk w strefie kciuka.
4. Maks. 2 ikony akcji w `TopAppBar`; reszta w menu „⋯”.
5. Każda lista ma zaprojektowane stany: dane / ładowanie (`Skeleton`) / pusto (`EmptyState`) / błąd.
6. Nazwy warstw w `.op`: `PascalCase` wg wzorca `{{Template}}/{{Screen}}/{{Component}}` — ułatwia eksport do kodu.

---

### 3. Szablon A — Dolny pasek kart + drill-down (Bottom Tab Bar)

#### 3.1 Profil zastosowania

- **Kiedy:** 3–5 modułów głównych, wyraźny podział praca codzienna ↔ ustawienia; aplikacje B2C i lekkie B2B.
- **Zaleta kluczowa:** ergonomia kciuka, przełączanie modułów bez utraty stanu (każda zakładka ma własny stos nawigacji).
- **Ryzyko:** głęboka konfiguracja = wiele poziomów drill-down. **Mitygacja w szablonie:** maks. 3 poziomy w Ustawieniach + akordeony zamiast czwartego poziomu.

#### 3.2 Mapa nawigacji

```mermaid
flowchart TD
  TabBar["Dolny pasek kart"]
  TabBar --> TabDashboard["Zakładka 1: Pulpit"]
  TabBar --> TabModule2["Zakładka 2: Moduł 2"]
  TabBar --> TabModule3["Zakładka 3: Moduł 3"]
  TabBar --> TabSettings["Zakładka 4/5: Ustawienia"]
  TabModule2 --> ObjectList["Lista obiektów"]
  ObjectList --> ObjectDetail["Szczegóły obiektu"]
  ObjectDetail --> ObjectEdit["Edycja obiektu"]
  TabSettings --> SettingsGroup["Grupa ustawień"]
  SettingsGroup --> SettingsDetail["Ekran opcji z toggle i akordeonami"]
```

#### 3.3 Specyfikacja komponentu `TabBar`

| Parametr | Wartość |
|---|---|
| Liczba pozycji | 3–5 (twardy limit); pozycja ostatnia = `{{SETTINGS_LABEL}}` [Ustawienia] lub [Profil] |
| Wysokość | iOS: 49 + 34 safe area = 83 pt · Android (Material 3): 80 dp |
| Pozycja | ikona 24 + etykieta `type.caption`; aktywna: `color.primary` + wskaźnik (Android: pigułka 64 × 32) |
| Stany | aktywna / nieaktywna / z badge (liczba ≤ 99, potem „99+”) |
| Zachowanie | ponowne tapnięcie aktywnej zakładki = powrót do korzenia stosu + scroll do góry |

#### 3.4 Inwentarz ekranów (do wygenerowania)

| # | Ekran | Kluczowe elementy |
|---|---|---|
| A1 | Pulpit | large title `{{MOD1}}`, 3 karty KPI (`{{KPI1..3}}`), sekcja „Ostatnie {{OBJECTS}}” (5 × `ListRow` 2-liniowy), `TabBar` (zakładka 1 aktywna) |
| A2 | Lista obiektów | `TopAppBar` z wyszukiwaniem, chipy filtrów (Wszystkie / Otwarte / Zamknięte), lista 8 × `ListRow` ze statusem i chevronem, `TabBar` (zakładka 2) |
| A3 | Szczegóły obiektu | `TopAppBar` z back i „⋯”, nagłówek obiektu + chip statusu, sekcje `ListGroup` (Informacje, Osoby, Historia), przycisk główny `{{PRIMARY_ACTION}}` w strefie kciuka |
| A4 | Edycja obiektu | formularz w `ListGroup`, „Anuluj” / „Zapisz” w `TopAppBar`, walidacja inline |
| A5 | Ustawienia (korzeń) | nagłówek profilu (avatar, `{{ROLE}}`), `ListGroup` × `{{SET1..6}}` z chevronami, wiersz „Wyloguj” (`color.danger`) |
| A6 | Ustawienia — szczegół grupy | `ListGroup` z `Toggle`, `Accordion` „Zaawansowane” rozwinięty, stopki opisowe |
| A7 | Stany | A2 w wariancie `EmptyState` + A2 w wariancie `Skeleton` |

#### 3.5 Prompt generacyjny (do wklejenia w OpenPencil)

```text
Wygeneruj 7 ekranów mobilnych 390x844 dla aplikacji "{{APP_NAME}}" (domena: {{DOMAIN}}, użytkownik: {{ROLE}}).
Wzorzec nawigacji: dolny pasek kart (Bottom Tab Bar) z 4 pozycjami: {{MOD1}}, {{MOD2}}, {{MOD3}}, {{SETTINGS_LABEL}}.
Każda zakładka ma własny stos drill-down: lista -> szczegóły -> edycja (maks. 3 poziomy).
Ekrany: A1 Pulpit (3 karty KPI: {{KPI1}}, {{KPI2}}, {{KPI3}} + lista ostatnich {{OBJECTS}}),
A2 Lista {{OBJECTS}} z wyszukiwaniem i chipami filtrów, A3 Szczegóły {{OBJECT}} z sekcjami i przyciskiem "{{PRIMARY_ACTION}}" na dole,
A4 Edycja {{OBJECT}} (formularz grupowany), A5 Ustawienia: nagłówek profilu + grupy {{SET1}}..{{SET6}} z chevronami,
A6 Szczegół grupy ustawień z przełącznikami i akordeonem "Zaawansowane", A7 stan pusty i stan ładowania listy.
Pasek kart wysokości 83 (z safe area), ikona 24 + etykieta 12, aktywna zakładka w kolorze primary.
Stosuj specyfikację design.md projektu: tokeny kolorów, typografii, siatka 8, marginesy 16, cele dotyku min. 44.
Ułóż ekrany na kanwie w jednym rzędzie od A1 do A7, odstęp 80. Nazwy warstw: TabBar/{{Ekran}}/{{Komponent}}.
```

#### 3.6 Podział dla Agent Teams

| Agent / region | Ekrany | Odpowiedzialność wspólna |
|---|---|---|
| Agent 1 | A1, A7 | — |
| Agent 2 | A2, A3, A4 | — |
| Agent 3 | A5, A6 | — |
| Scalenie | wszystkie | jeden komponent `TabBar` (instancje z różnym stanem aktywnym), jednolity `TopAppBar` |

#### 3.7 Checklista akceptacyjna

- [ ] `TabBar` ma 3–5 pozycji i jest instancją jednego komponentu na wszystkich ekranach głównych
- [ ] Ekrany drill-down (A3, A4, A6) mają przycisk powrotu i zachowują `TabBar` (A4 może go ukryć — decyzja: `{{HIDE_TABBAR_ON_EDIT}}` [tak])
- [ ] Ustawienia ≤ 3 poziomy; czwarty poziom zastąpiony akordeonem
- [ ] Przycisk `{{PRIMARY_ACTION}}` w dolnej 1/3 ekranu
- [ ] Zaprojektowane stany pusty i ładowania

---

### 4. Szablon B — Szuflada boczna + FAB + Master-Detail (Navigation Drawer)

#### 4.1 Profil zastosowania

- **Kiedy:** > 5 modułów, rozbudowana administracja; ERP, CRM, narzędzia admina.
- **Zaleta kluczowa:** praktycznie nieograniczona skalowalność menu, grupowanie dziesiątek ekranów konfiguracyjnych.
- **Ryzyka i mitygacje w szablonie:**
  - słaba ergonomia (hamburger w górnym rogu) → gest krawędziowy + FAB w strefie kciuka + sekcja „Ostatnio używane” na górze szuflady;
  - niska odkrywalność ukrytych opcji → licznik/badge przy pozycjach szuflady, wyszukiwarka w nagłówku szuflady.

#### 4.2 Mapa nawigacji

```mermaid
flowchart TD
  Drawer["Szuflada boczna"]
  Drawer --> SectionOperations["Sekcja: Operacje"]
  Drawer --> SectionResources["Sekcja: Zasoby"]
  Drawer --> SectionConfig["Sekcja: Konfiguracja"]
  SectionOperations --> MasterList["Master: lista obiektów"]
  MasterList --> FabAction["FAB: akcja główna"]
  MasterList --> DetailScreen["Detail: szczegóły obiektu"]
  DetailScreen --> TopTabOverview["Top Tab: Podgląd"]
  DetailScreen --> TopTabActivity["Top Tab: Aktywność"]
  DetailScreen --> TopTabConfig["Top Tab: Konfiguracja"]
  SectionConfig --> ConfigModules["Konfiguracja modułów"]
  ConfigModules --> ConfigDetail["Ekran parametrów modułu"]
```

#### 4.3 Specyfikacja komponentów kluczowych

| Komponent | Parametry |
|---|---|
| `NavigationDrawer` | szerokość 312 (maks. 360 dp wg Material 3, nie więcej niż ekran − 56); `color.scrim` na reszcie ekranu; nagłówek: avatar + `{{ROLE}}` + `SearchField` |
| `DrawerSection` | nagłówek `type.caption` wersalikami; pozycje 56 wys., ikona 24, badge po prawej; aktywna: pigułka `color.primary` @ 12% |
| Sekcje domyślne | `{{DRAWER_SECTIONS}}` [Ostatnio używane (3) · Operacje · Zasoby · Raporty · Konfiguracja · Pomoc] |
| `FAB` | 56 × 56 (wariant rozszerzony: wys. 56, ikona + `{{PRIMARY_ACTION}}`); 16 od prawej i dolnej krawędzi safe area; chowa się przy scrollu w dół |
| `TopTabs` | wys. 48, 2–4 zakładki, wskaźnik 3 pt `color.primary`; przewijalne przy > 3 |

#### 4.4 Inwentarz ekranów

| # | Ekran | Kluczowe elementy |
|---|---|---|
| B1 | Master — lista | `TopAppBar` z hamburgerem, tytułem `{{OBJECTS}}` i ikoną wyszukiwania; chipy filtrów; 10 × `ListRow` 2-liniowy ze statusem; rozszerzony `FAB` |
| B2 | Szuflada otwarta | B1 przykryty scrimem + `NavigationDrawer` z sekcjami `{{DRAWER_SECTIONS}}`, aktywna pozycja `{{OBJECTS}}` |
| B3 | Detail — Podgląd | `TopAppBar` z back i „⋯”, nagłówek obiektu, `TopTabs` (Podgląd · Aktywność · Konfiguracja), karty z danymi biznesowymi |
| B4 | Detail — Aktywność | `TopTabs` (aktywna: Aktywność), oś czasu zdarzeń |
| B5 | Detail — Konfiguracja | `TopTabs` (aktywna: Konfiguracja), `ListGroup` z toggle, polami wartości i wierszem destrukcyjnym „Archiwizuj” |
| B6 | Konfiguracja — korzeń | lista modułów `{{MODULES}}` z opisem 2-liniowym i chevronem |
| B7 | Konfiguracja — parametry modułu | wielopoziomowe `ListGroup`, akordeony, przycisk „Zapisz” na dole |
| B8 | Stany | B1 pusty z CTA `{{PRIMARY_ACTION}}` + B1 w trybie ładowania |

#### 4.5 Prompt generacyjny

```text
Wygeneruj 8 ekranów mobilnych 390x844 dla aplikacji "{{APP_NAME}}" (domena: {{DOMAIN}}, użytkownik: {{ROLE}}).
Wzorzec nawigacji: szuflada boczna (Navigation Drawer) + pływający przycisk akcji (FAB) + Master-Detail.
Szuflada szerokości 312 z nagłówkiem (avatar, rola, pole wyszukiwania) i sekcjami: {{DRAWER_SECTIONS}}; scrim 40% na reszcie ekranu.
Ekrany: B1 lista {{OBJECTS}} (Master) z hamburgerem, chipami filtrów i rozszerzonym FAB "{{PRIMARY_ACTION}}" w prawym dolnym rogu,
B2 ten sam ekran z otwartą szufladą, B3-B5 szczegóły {{OBJECT}} z górnymi zakładkami Podgląd / Aktywność / Konfiguracja (po jednym ekranie na zakładkę),
B6 korzeń konfiguracji z listą modułów {{MODULES}}, B7 parametry wybranego modułu (grupy, przełączniki, akordeony, przycisk Zapisz na dole),
B8 stan pusty i stan ładowania listy.
Stosuj specyfikację design.md projektu: tokeny kolorów i typografii, siatka 8, marginesy 16, cele dotyku min. 48.
Ułóż ekrany w dwóch rzędach: Master i szuflada (B1, B2, B8) oraz Detail i konfiguracja (B3-B7), odstęp 80.
Nazwy warstw: Drawer/{{Ekran}}/{{Komponent}}.
```

#### 4.6 Podział dla Agent Teams

| Agent / region | Ekrany | Odpowiedzialność wspólna |
|---|---|---|
| Agent 1 | B1, B2, B8 | komponent `NavigationDrawer` i `FAB` |
| Agent 2 | B3, B4, B5 | komponent `TopTabs` |
| Agent 3 | B6, B7 | wzorzec ekranów konfiguracyjnych |
| Scalenie | wszystkie | spójny `TopAppBar` (hamburger na korzeniach, back na detalach) |

#### 4.7 Checklista akceptacyjna

- [ ] Hamburger tylko na ekranach korzeniowych; ekrany Detail mają back
- [ ] Szuflada zawiera sekcję „Ostatnio używane” i wyszukiwarkę
- [ ] `FAB` występuje wyłącznie na ekranach Master i nie zasłania ostatniego wiersza listy (dolny padding listy ≥ 88)
- [ ] `TopTabs` rozdzielają podgląd biznesowy od konfiguracji obiektu
- [ ] Akcje destrukcyjne tylko w `color.danger`, nigdy w `FAB`

---

### 5. Szablon C — Pulpit z wyszukiwarką + arkusze dolne (Dashboard Hub + Bottom Sheets)

#### 5.1 Profil zastosowania

- **Kiedy:** średnia lub duża liczba procesów, potrzeba szybkiej edycji w kontekście; narzędzia terenowe, fintech, IoT.
- **Zaleta kluczowa:** globalna wyszukiwarka funkcji i ustawień + edycja w arkuszach bez utraty kontekstu.
- **Ryzyko:** przeładowany pulpit. **Mitygacja w szablonie:** twardy limit **6 kafelków** na pierwszym ekranie (siatka 2 × 3), reszta w „Wszystkie funkcje”; personalizacja kolejności kafelków.

#### 5.2 Mapa nawigacji

```mermaid
flowchart TD
  Hub["Pulpit: siatka kafelków"]
  Hub --> GlobalSearch["Globalna wyszukiwarka"]
  GlobalSearch --> SearchResults["Wyniki: funkcje, ustawienia, obiekty"]
  Hub --> TileWidget["Kafelek procesu"]
  TileWidget --> QuickSheet["Arkusz: szybka akcja"]
  TileWidget --> ProcessScreen["Ekran procesu"]
  TileWidget --> GearIcon["Ikona koła zębatego"]
  GearIcon --> ConfigSheet["Arkusz: konfiguracja kafelka lub modułu"]
  ConfigSheet --> ConfigSheetFull["Arkusz rozwinięty do pełnej wysokości"]
  Hub --> AllFunctions["Wszystkie funkcje"]
  SearchResults --> ConfigSheet
```

#### 5.3 Specyfikacja komponentów kluczowych

| Komponent | Parametry |
|---|---|
| `GlobalSearch` | `SearchField` 358 × 44 pod tytułem pulpitu, przyklejony przy scrollu; podpowiedzi pogrupowane: Funkcje · Ustawienia · `{{OBJECTS}}` |
| `HubTile` | 171 × 140 (2 kolumny, odstęp 16); ikona procesu, tytuł, wartość KPI `type.display`, trend/status; ikona ⚙ 24 w prawym górnym rogu (obszar dotyku 44) |
| `HubTile` warianty | KPI · lista skrócona (3 pozycje) · szeroki 358 × 140 z mini-wykresem · akcja (CTA) |
| `BottomSheet` | radius górny 24, uchwyt 36 × 5; detenty: **medium ~50%** (~420) i **large ~90%** (~760); scrim 40%; zamykanie gestem w dół i przyciskiem „Gotowe” |
| `SheetHeader` | tytuł `type.title-m`, akcja „Gotowe” po prawej, opcjonalnie segment control |
| Nawigacja globalna | brak paska dolnego; pulpit = korzeń; powrót z ekranu procesu przez back |

#### 5.4 Inwentarz ekranów

| # | Ekran | Kluczowe elementy |
|---|---|---|
| C1 | Pulpit | powitanie + `{{ROLE}}`, `GlobalSearch`, siatka 6 × `HubTile` (`{{MOD1..6}}`, wartości `{{KPI}}`), link „Wszystkie funkcje” |
| C2 | Wyszukiwanie aktywne | klawiatura, wyniki pogrupowane (Funkcje / Ustawienia / `{{OBJECTS}}`) z wyróżnieniem dopasowania |
| C3 | Arkusz szybkiej akcji (medium) | C1 pod scrimem + `BottomSheet` z formularzem `{{PRIMARY_ACTION}}` (3–4 pola) i przyciskiem głównym |
| C4 | Arkusz konfiguracji (medium) | C1 pod scrimem + `BottomSheet` „Ustawienia {{MOD1}}”: toggle, wybór zakresu danych, kolejność na pulpicie |
| C5 | Arkusz konfiguracji (large) | C4 rozwinięty: dodatkowe `ListGroup` i akordeon „Zaawansowane” |
| C6 | Ekran procesu | `TopAppBar` z back i ⚙, lista/oś danych procesu, akcje kontekstowe |
| C7 | Wszystkie funkcje | lista wszystkich modułów i grup ustawień z możliwością przypięcia do pulpitu |
| C8 | Stany | C1 przy pierwszym uruchomieniu (kafelki-zaślepki + onboarding) + C1 w trybie ładowania |

#### 5.5 Prompt generacyjny

```text
Wygeneruj 8 ekranów mobilnych 390x844 dla aplikacji "{{APP_NAME}}" (domena: {{DOMAIN}}, użytkownik: {{ROLE}}).
Wzorzec nawigacji: pulpit-hub z globalną wyszukiwarką i arkuszami dolnymi (Bottom Sheets); brak dolnego paska kart.
C1 Pulpit: powitanie, pole wyszukiwania 358x44 przyklejone u góry, siatka 2x3 kafelków 171x140 dla modułów {{MODULES}}
z wartościami KPI i ikoną koła zębatego w rogu każdego kafelka, link "Wszystkie funkcje".
C2 aktywne wyszukiwanie z wynikami w grupach Funkcje / Ustawienia / {{OBJECTS}}.
C3 arkusz dolny w wysokości ~50% z formularzem "{{PRIMARY_ACTION}}" nad przyciemnionym pulpitem.
C4 arkusz dolny ~50% z konfiguracją kafelka {{MOD1}} (przełączniki, zakres danych, kolejność), C5 ten sam arkusz rozwinięty do ~90% z sekcją Zaawansowane.
C6 ekran procesu z powrotem i ikoną koła zębatego, C7 lista wszystkich funkcji z przypinaniem, C8 stan pierwszego uruchomienia i stan ładowania.
Arkusze: górne rogi 24, uchwyt 36x5, przycisk Gotowe w nagłówku, scrim 40%.
Stosuj specyfikację design.md projektu: tokeny kolorów i typografii, siatka 8, marginesy 16, cele dotyku min. 44.
Ułóż ekrany w jednym rzędzie od C1 do C8, odstęp 80. Nazwy warstw: Hub/{{Ekran}}/{{Komponent}}.
```

#### 5.6 Podział dla Agent Teams

| Agent / region | Ekrany | Odpowiedzialność wspólna |
|---|---|---|
| Agent 1 | C1, C2, C8 | komponenty `HubTile` i `GlobalSearch` |
| Agent 2 | C3, C4, C5 | komponent `BottomSheet` z detentami medium/large |
| Agent 3 | C6, C7 | — |
| Scalenie | wszystkie | spójność ikony ⚙ i wejść do arkuszy |

#### 5.7 Checklista akceptacyjna

- [ ] Pulpit ma maks. 6 kafelków; nadmiar dostępny w „Wszystkie funkcje”
- [ ] Wyszukiwarka zwraca również ustawienia (nie tylko obiekty)
- [ ] Każda konfiguracja otwiera się jako arkusz nad bieżącym ekranem (kontekst widoczny pod scrimem)
- [ ] Arkusz ma dwa detenty, uchwyt i jawny przycisk zamknięcia
- [ ] Akcje w arkuszu w dolnej części (strefa kciuka)

---

### 6. Macierz decyzyjna i porównanie

| Cecha | A: Dolny pasek | B: Szuflada | C: Pulpit + arkusze |
|---|---|---|---|
| Liczba modułów głównych | 3–5 | > 5 | 4–12 (6 na pulpicie) |
| Ergonomia jednej ręki | bardzo wysoka | niska (mitygowana FAB) | wysoka |
| Głębokość konfiguracji | średnia (≤ 3 poziomy) | bardzo wysoka | płytka, w kontekście |
| Odkrywalność funkcji | wysoka | niska | wysoka (wyszukiwarka) |
| Zachowanie kontekstu | stos per zakładka | niskie (pełne przejścia) | bardzo wysokie (arkusze) |
| Liczba ekranów szablonu | 7 | 8 | 8 |
| Najlepsze zastosowanie | B2C, lekkie B2B | ERP, CRM, admin | teren, fintech, IoT |

```mermaid
flowchart TD
  Start["Nowa aplikacja"] --> ModuleCount{"Ile modułów głównych?"}
  ModuleCount -->|"3-5"| ConfigDepth{"Konfiguracja głębsza niż 3 poziomy?"}
  ModuleCount -->|"powyżej 5"| ContextNeed{"Kluczowa edycja w kontekście?"}
  ConfigDepth -->|"nie"| TemplateA["Szablon A: Dolny pasek"]
  ConfigDepth -->|"tak"| ContextNeed
  ContextNeed -->|"tak"| TemplateC["Szablon C: Pulpit + arkusze"]
  ContextNeed -->|"nie"| TemplateB["Szablon B: Szuflada"]
```

**Wariant hybrydowy (opcjonalny):** A + arkusze z C (pasek kart, a konfiguracja obiektów w `BottomSheet`) — sprawdza się, gdy moduły mieszczą się w 3–5 zakładkach, a edycja ma zachować kontekst.

---

### 7. Lista kontrolna personalizacji nowej aplikacji

- [ ] Wypełnione wszystkie zmienne `{{...}}` z sekcji 1 (brak pozostawionych nawiasów w promptach)
- [ ] Tokeny marki podmienione w sekcji 2.1 i 2.2
- [ ] Wybrany szablon zgodnie z sekcją 6; decyzja zapisana w `design.md` projektu
- [ ] Wygenerowane ekrany przeszły checklistę akceptacyjną szablonu
- [ ] Komponenty wspólne (`TabBar` / `NavigationDrawer` / `BottomSheet`) są komponentami z instancjami, nie kopiami warstw
- [ ] Sprawdzony wariant dark (jeśli `{{THEME}}` = both)
- [ ] Projekt `.op` zapisany w repozytorium przed eksportem do kodu
