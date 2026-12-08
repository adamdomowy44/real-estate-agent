# 📘 Szablon A (Bottom Tab Bar + Drill-Down) — User Guide (OpenPencil)

## 💡 Idea i meritum szablonu

- **Dla kogo:** aplikacje B2C i lekkie B2B z **3–5 głównymi modułami** oraz wyraźnym podziałem między codzienną pracą operacyjną a ustawieniami (np. serwis terenowy, aplikacje klienckie, zarządzanie zadaniami).
- **Meritum wzorca:** stały **dolny pasek kart (`TabBar`)** w strefie kciuka. Każda zakładka utrzymuje własny, płytki stos nawigacji *drill-down* (`Lista → Szczegóły → Edycja`, maks. 3 poziomy), więc użytkownik przełącza konteksty jednym tapnięciem bez utraty stanu.
- **Ryzyko i wbudowana mitygacja:** rozbudowana konfiguracja potrafi wydłużyć drill-down do 4–5 poziomów → w szablonie ustawienia mają **maks. 3 poziomy**, a głębsze opcje realizuje rozwijany **akordeon („Zaawansowane”)** wewnątrz ekranu `A6`.

---

## 📦 Pliki zestawu

| Plik | Rola |
| --- | --- |
| szablon-a-bottom-tab.op | Gotowy projekt OpenPencil (`v0.8.6`, 9 ekranów `390×844`, Light + Dark, 81 przejść) |
| szablon-a-params.json | Parametry domeny, marki, modułów, KPI i ustawień |
| szablon-a-design.md | Specyfikacja tokenów i layoutu dla `set_design_md` |
| generate_szablon_a.mjs | Generator `.op` (Node.js ESM, zero zależności) |

---

## 🚀 1. Otwarcie w OpenPencil

1. Otwórz edytor: `http://localhost:3100/` (kontener `openpencil-openpencil-web-1`).
2. Wczytaj szablon-a-bottom-tab.op przez **File → Open** lub **drag & drop** na kanwę.
3. **Podgląd klikalny:** kliknij **Play / Preview** w prawym górnym rogu (działają 4 karty `TabBar`, drill-down, `Back` i toasty).

> [!NOTE]
> Dla headless MCP (`podman exec -i openpencil-openpencil-web-1 /app/op-host-web-server --mcp /workspace/exports/<plik>.op`): aktywny kontener montuje `/workspace/exports`. Skopiuj tam plik `.op` albo odtwórz kontener z compose.yaml.

---

## 🗺️ 2. Co jest na każdej zakładce i ekranie

Szablon realizuje **4 główne zakładki w `TabBar`** (`Pulpit`, `Zadania`, `Raporty`, `Ustawienia`) oraz ich ekrany podrzędne *drill-down* i stany brzegowe (łącznie **9 ekranów** w jednym rzędzie, odstęp `80 pt`):

| Zakładka / Ekran | Trasa (`screen`) | Zawartość i komponenty | Główne przejścia |
| --- | --- | --- | --- |
| **Karta 1:** `A1_Pulpit` | `/` | Large title `Pulpit`, 3 kafelki KPI (`Otwarte zlecenia`, `Na dziś`, `Po terminie`), lista 5 ostatnich zleceń (`ListRow` 2-liniowy ze statusem), `TabBar` (aktywna karta 1) | KPI → `/zadania`; wiersz zlecenia → `/szczegoly`; `+` → `/edycja` |
| **Karta 2:** `A2_Lista` | `/zadania` | `TopAppBar` z `SearchField` i przyciskiem `+`, chipy filtrów (`Wszystkie` / `Otwarte` / `Zamknięte` + podgląd stanów), lista 8 zleceń (`ListRow` ze statusem i chevronem), `TabBar` (karta 2) | Wiersz → `/szczegoly`; `+` → `/edycja`; chipy → `/stany-pusty`, `/stany-ladowanie` |
| *Drill-down 2.1:* `A3_Szczegoly` | `/szczegoly` | `TopAppBar` (`Back` + `⋯`), nagłówek zlecenia + badge statusu, 3 sekcje `ListGroup` (`Informacje`, `Osoby`, `Historia`), główny przycisk CTA w dolnej 1/3 ekranu, `TabBar` | `Back` → `pop`; CTA / Edytuj → `/edycja`; `⋯` → `toast` |
| *Drill-down 2.2:* `A4_Edycja` | `/edycja` | `TopAppBar` (`Anuluj` / `Zapisz`), formularz w `ListGroup`: natywne `text_input`, `select`, pole z walidacją inline (`$danger`), `text_area`, `switch` („Wymaga podpisu klienta”); `TabBar` ukryty (`hide_tabbar_on_edit: true`) | `Anuluj` → `pop`; `Zapisz` → `toast` + `pop` |
| **Karta 3:** `A8_Raporty` | `/raporty` | Podsumowanie realizacji (KPI SLA), wykres słupkowy tygodniowy (7 dni), skrócona lista raportów okresowych (`ListRow`), `TabBar` (karta 3) | Wiersz raportu → `/zadania` |
| **Karta 4:** `A5_Ustawienia` | `/ustawienia` | Karta profilu użytkownika (avatar, imię, rola, e-mail), `ListGroup` z 6 grupami konfiguracji (`Konto i profil`, `Powiadomienia`, `Synchronizacja offline`, `Bezpieczeństwo`, `Ustawienia modułów`, `O aplikacji`), wiersz destrukcyjny „Wyloguj” (`$danger`), `TabBar` (karta 4) | Dowolna grupa → `/ustawienia-grupa`; `Wyloguj` → `toast` |
| *Drill-down 4.1:* `A6_UstawieniaGrupa` | `/ustawienia-grupa` | `TopAppBar` (`Back`), `ListGroup` z natywnymi przełącznikami `switch` i stopkami opisowymi, rozwinięty akordeon **„Zaawansowane”** (zastępuje 4. poziom zagłębienia), `TabBar` | `Back` → `pop` |
| *Stan:* `A7a_StanPusty` | `/stany-pusty` | Wariant `A2_Lista` bez danych: ikona, tytuł, opis, główny przycisk CTA (`Nowe zlecenie`) i reset filtrów | CTA → `/edycja`; reset → `/zadania` |
| *Stan:* `A7b_StanLadowania` | `/stany-ladowanie` | Wariant `A2_Lista` w trakcie ładowania: skeletony wyszukiwarki, chipów i wierszy listy (`$skeleton-base`/`$skeleton-hi`) | Powrót do listy → `/zadania` |

---

## ⚙️ 3. Dwie ścieżki kastomizacji

```mermaid
flowchart LR
  Params["szablon-a-params.json"] --> Gen["generate_szablon_a.mjs"]
  Gen --> OpFile["szablon-a-bottom-tab.op"]
  OpFile --> WebUI["OpenPencil UI (localhost:3100)"]
  OpFile --> McpCli["MCP HTTP (/mcp) lub STDIO (--mcp)"]
  DesignMd["szablon-a-design.md"] --> McpCli
```

### Ścieżka A — Parametryczna (rebranding w 10 s)

Edytuj szablon-a-params.json:

- `app.name`, `app.domain`, `app.primary_object`, `app.primary_object_plural`, `app.primary_action` — nazwy aplikacji, obiektu i przycisków CTA.
- `app.user_name`, `app.user_email`, `app.user_role` — profil w `A1` i `A5`.
- `app.hide_tabbar_on_edit` (`true`/`false`) — ukrywanie `TabBar` na `A4_Edycja`.
- `brand.font_family`, `brand.primary_light`, `brand.primary_dark` — font i kolor akcentu Light/Dark.
- `modules` (3–5 zakładek: `id`, `label`, `icon` z Lucide, `route`, opcjonalny `badge`).
- `kpi` (3 kafelki na `A1`: `label`, `value`, `tone`: `primary` / `success` / `danger`).
- `settings_groups` (6 wierszy na `A5`: `label`, `subtitle`, `icon`).

Wygeneruj nowy plik `.op` (PowerShell z katalogu `OpenPencil\templates`):

```powershell
node .\generate_szablon_a.mjs
node .\generate_szablon_a.mjs --params .\moj-projekt.json --out ..\exports\moj-projekt.op
```

Sprawdź w wynikowym JSON: `"brokenNav": 0`.

### Ścieżka B — Bezpośrednio w OpenPencil (UI lub MCP)

| Cel | W OpenPencil UI | Przez MCP (`/mcp` lub `--mcp`) |
| --- | --- | --- |
| **Light ↔ Dark** | Panel **Variables** → oś `Mode` → `Light` / `Dark` | `set_active_axis_value` (`axis: "Mode"`, `value: "Dark"`) |
| **Zmiana koloru marki** | **Variables** → zmienna `primary` (`Light` i `Dark`) | `set_variable_color` (`name: "primary"`, `theme: { Mode: "Light" }`) |
| **Wczytanie specyfikacji** | Import w panelu Design MD | `set_design_md` z treścią szablon-a-design.md |
| **Edycja warstw** | Podwójny klik na warstwie `TabBar/<Ekran>/<Komponent>` | `update_node` / `insert_node` |
| **Podpięcie linku / przejścia** | Zaznacz obiekt → prawy **Inspector** → **Interactions** → **+ Add interaction** → `On tap` → `Navigate to` / `Back` / `Open URL` | `update_node` z `events.onTap` |
| **Audyt i zrzut ekranu** | Podgląd na kanwie | `lint_document`, `get_screenshot` |

#### Składnia `events.onTap` w `.op` / MCP

```json
{ "onTap": [{ "replace": "\"/zadania\"" }] }
{ "onTap": [{ "push": "\"/szczegoly\"" }] }
{ "onTap": [{ "pop": null }] }
{ "onTap": [{ "toast": "\"Zapisano zmiany\"" }] }
```

- `replace` — przełączenie karty `TabBar` (bez stosu historii); `push` — wejście w drill-down; `pop` — powrót (`Back` / `Anuluj`).

---

## 🧩 4. Jak dodać nowy moduł funkcjonalny (np. „Klienci” lub „Magazyn”)

> [!IMPORTANT]
> **Twardy limit Szablonu A:** `TabBar` mieści **maks. 5 zakładek** (ostatnia to zawsze `Ustawienia`). Jeśli potrzebujesz **> 5 modułów**, przełącz się na Szablon B (Navigation Drawer) lub Szablon C (Hub + Bottom Sheets).

### Wariant 1 — Parametrycznie (JSON + `generate_szablon_a.mjs`) — zalecany

1. **Dodaj moduł w szablon-a-params.json** w tablicy `modules` (przed `settings`, łącznie maks. 5 pozycji):
   ```json
   { "id": "clients", "label": "Klienci", "icon": "users", "route": "/klienci" }
   ```
2. **Zwiększ limit kart w generate_szablon_a.mjs:**
   - W funkcji `buildTabBar` zmień `cfg.modules.slice(0, 4)` na `cfg.modules.slice(0, 5)` (oraz zaktualizuj indeks aktywnej karty dla `A5_Ustawienia` i `A6_UstawieniaGrupa` z `3` na `4`).
3. **Dodaj ekran nowego modułu** w `generate_szablon_a.mjs` (skopiuj blok `screenA8` jako `screenA9`):
   - Ustaw `makeScreen(9, "A9_Klienci", "/klienci", [ buildStatusBar(...), buildTopAppBar(...), contentScroll(...), buildTabBar("TabBar/A9_Klienci", 3, "/klienci") ])`.
   - Dopisz `screenA9` do tablicy `doc.children`.
4. **Wygeneruj i zweryfikuj:** uruchom `node .\generate_szablon_a.mjs` i potwierdź `"brokenNav": 0`.

### Wariant 2 — Bezpośrednio w OpenPencil (UI / MCP)

1. Zduplikuj na kanwie ekran `TabBar/A2_Lista` lub `TabBar/A8_Raporty` (`Ctrl+D` w UI lub `duplicate_node` przez MCP) i przesuń go w prawo o `470 px` (`390 + 80`).
2. Nadaj ekranowi nazwę `TabBar/A9_Klienci` oraz trasę `screen: "/klienci"`.
3. W komponencie `TabBar` dodaj 5. pozycję (`ikona 24` + etykieta `Klienci`) i podepnij **Interactions → + Add interaction → On tap → Navigate to `/klienci`** (w MCP: `events.onTap: [{ replace: "\"/klienci\"" }]`).
4. Powtórz dodanie pozycji w `TabBar` pozostałych ekranów (lub zaktualizuj master komponent `TabBar`) i uruchom `lint_document`.

---

## ⚠️ 5. Zasady edycji bez regresji

- **Tokeny zamiast hex:** używaj referencji `$primary`, `$surface`, `$text`, `$outline` — zachowasz automatyczne przełączanie `Light` / `Dark`.
- **Auto-Layout dla wierszy:** utrzymuj `height: "fit_content"` w wierszach list (`ListRow`), aby dłuższe polskie napisy nie ucinały się przy `clipContent: true`.
- **Kontrolka `text_area`:** nie używaj znaków nowej linii `\n` ani zbyt długich wartości domyślnych (CanvasKit renderuje `\n` jako pusty prostokąt i nie zawija linii).
- **Brak nadmiarowych teł:** paski `StatusBar`, `TopAppBar` i `HomeIndicator` mają `fill: []` — nie dodawaj im ręcznie `$surface` (unika ostrzeżeń `invisible-container` w `lint_document`).
- **Kolejność warstw przy `layout: "none"`:** `children[0]` jest na wierzchu (odwrotnie niż w SVG).

---

## 📚 Źródła

- Specyfikacja bazowa: szablony_mobile.md
- Ogólny przewodnik OpenPencil: user_openpencil_guide.md
- Pozostałe szablony: user_guide_szablon_b.md, user_guide_szablon_c.md
- Generator i konfiguracja A: generate_szablon_a.mjs, szablon-a-params.json, szablon-a-design.md
