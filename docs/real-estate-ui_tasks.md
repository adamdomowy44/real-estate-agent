# real-estate-ui_tasks.md

> Plan wdrażania UX na makiecie OpenPencil w podejściu `szablon-a-bottom-tab` (Bottom Tab Bar + Drill-Down) dla aplikacji `real-estate-agent`. Makieta obejmuje **dwie aplikacje modelowane wspólnie w jednym pliku `.op`**: mobilną PWA `Owner` (Szablon A) oraz **Admin App** (`/admin`, osobny shell desktop-first).

## 1. Metryka i zakres

| Pole | Wartość |
|---|---|
| Aplikacja | `real-estate-agent` — Mobile-First PWA (`375–430 px`) + Admin App (`1440×900`) |
| Szablon | `szablon-a-bottom-tab` (Szablon A: 4 zakładki + drill-down) |
| Zakres | MVP Faza 1: mobilna PWA `Owner` (Szablon A) + **Admin App** (`/admin`, osobny shell) — modelowane wspólnie w jednym `.op` |
| Poza zakresem | Faza 2 (Mapa, Współpraca, Telegram) |
| Narzędzie | OpenPencil MCP (`/mcp` HTTP lub `--mcp` STDIO) |
| Źródła | `docs/frd_real-estate-agent_v2.md`, `OpenPencil/templates/user_guide_szablon_a.md`, archiwum: `docs/archive/` (`analiza_funkcjonalna.md`, `real-estate-agent-user_scope.md`, `szablony_mobile.md`) |

## 2. Założenia Szablonu A

- **4 zakładki `TabBar`:** `Oferty` · `Shortlista` · `Wyszukiwania` · `Więcej` (twardy limit 5).
- **Ramka:** `390 × 844 pt`, siatka `8 pt`, marginesy boczne `16 pt`.
- **`TabBar`:** `390 × 83` (`49` pasek + `34` `HomeIndicator`).
- **Drill-down:** maks. 3 poziomy na zakładkę (`Lista → Szczegóły → Edycja`).
- **`hide_tabbar_on_edit: true`** dla ekranów edycji (Triage, Kreator).
- **Nazewnictwo warstw:** `TabBar/<Ekran>/<Komponent>`.
- **`events.onTap`:** `replace` (przełączenie zakładki), `push` (drill-down), `pop` (powrót), `toast` (potwierdzenie).

### 2.1. Admin App (osobny shell, modelowany wspólnie)

- **Rola:** wyłącznie `PlatformAdmin` (`ROL-01`).
- **Layout:** desktop-first + responsywny; **bez `TabBar`**; własny `AdminShell` (sidebar + topbar).
- **Ramka:** `1440 × 900 pt` (desktop) + wariant `390 × 844 pt` (dostęp awaryjny).
- **Nawigacja:** `Operacje` (SCR-14) · `Zarządzanie` (SCR-15).
- **Współdzielone tokeny:** te same `$primary`, `$surface`, `$text`, `$outline` co PWA.
- **Nazewnictwo warstw:** `Admin/<Ekran>/<Komponent>`.
- **Modelowanie:** obie aplikacje na jednej kanwie, w osobnych regionach (`TabBar/*` vs `Admin/*`).

## 3. Mapa ekranów (Szablon A → `real-estate-agent`)

| ID | Zakładka | Ekran | SCR | UC | FN | Typ | Operacje MCP | Zależności |
|---|---|---|---|---|---|---|---|---|
| **R0.1** | Auth | Invite / Login / Reset | SCR-01 | UC-01 | FN-01 | full (bez `TabBar`) | `insert_node`, `update_node` | T0.5 |
| **R1.1** | Oferty | Oferty (Inbox-Zero) | SCR-02 | UC-05 | FN-05 | root | `insert_node`, `update_node` | T0.5 |
| **R1.2** | Oferty | Offcanvas filtrów `0 RPM` | SCR-06 | UC-05 | FN-05 | overlay | `insert_node` | R1.1 |
| **R1.3** | Oferty | Asystent (Prompt Chips) | SCR-07 | UC-03 | FN-03 | overlay | `insert_node` | R1.1 |
| **R1.4** | Oferty | Detal oferty + `sources[]` + oś cen | SCR-08 | UC-05 | FN-06 | drill | `insert_node`, `update_node` | R1.1 |
| **R1.5** | Oferty | Triage (edit) | SCR-08 | UC-05 | FN-06 | drill/edit | `insert_node`, `update_node` | R1.4 |
| **R1.6** | Oferty | Raport (karty / HTML) | SCR-11 | UC-06 | FN-07 | drill | `insert_node` | R1.1 |
| **R2.1** | Shortlista | Shortlista (3 podzakładki) | SCR-03 | UC-05 | FN-06 | root | `insert_node`, `update_node` | T0.5 |
| **R2.2** | Shortlista | Porównywarka 2-kolumnowa | SCR-09 | UC-05 | FN-06 | drill | `insert_node` | R2.1 |
| **R3.1** | Wyszukiwania | Wyszukiwania (profile) | SCR-04 | UC-02, UC-04 | FN-02, FN-04 | root | `insert_node`, `update_node` | T0.5 |
| **R3.2** | Wyszukiwania | Kreator 3-krokowy | SCR-10 | UC-02 | FN-02 | drill/edit | `insert_node`, `update_node` | R3.1 |
| **R3.3** | Wyszukiwania | Location & Street Picker (TERYT) | SCR-10 | UC-02 | FN-02 | overlay | `insert_node` | R3.2 |
| **R3.4** | Wyszukiwania | Modal kosztu skanu | SCR-12 | UC-04 | FN-04 | modal | `insert_node` | R3.1 |
| **R3.5** | Wyszukiwania | Live Stepper SSE (4 etapy) | SCR-12 | UC-04 | FN-04 | banner | `insert_node` | R3.4 |
| **R4.1** | Więcej | Więcej (sekcje) | SCR-05 | UC-01, UC-06, UC-07 | FN-01, FN-07, FN-08 | root | `insert_node`, `update_node` | T0.5 |
| **R4.2** | Więcej | Push settings (urządzenia, cisza, `Instant/Digest`) | SCR-05 | UC-01 | FN-01 | drill | `insert_node` | R4.1 |
| **R4.3** | Więcej | Archiwum raportów + resend | SCR-05 | UC-06 | FN-07 | drill | `insert_node` | R4.1 |
| **R4.4** | Więcej | Odbiorcy e-mail (`double opt-in`, kłódka) | SCR-05 | UC-06 | FN-07 | drill | `insert_node` | R4.1 |
| **R4.5** | Więcej | Reset historii (destructive) | SCR-05 | UC-07 | FN-08 | destructive | `insert_node` | R4.1 |
| **R4.6** | Więcej | Soft-Prompt Web Push / iOS | SCR-13 | UC-01 | FN-01 | modal | `insert_node` | R4.1 |
| **A1.1** | Admin | Operacje (kondycja 7 portali, alerty, budżet) | SCR-14 | UC-08 | FN-09 | admin root | `insert_node`, `update_node` | T0.5 |
| **A1.2** | Admin | Zarządzanie (zaproszenia, kwoty, diagnostyka, ZIP, audyt) | SCR-15 | UC-08 | FN-09 | admin root | `insert_node`, `update_node` | T0.5 |
| **A1.3** | Admin | Modal `restore` / dezaktywacja RODO (destructive) | SCR-15 | UC-08 | FN-09 | destructive | `insert_node` | A1.2 |
| **S1** | — | Loading (`.placeholder-glow`) | — | — | — | state | `duplicate_node` | R1.1, R2.1, R3.1, R4.1 |
| **S2** | — | Empty (Inbox Zero) | — | — | — | state | `duplicate_node` | R1.1, R2.1, R3.1 |
| **S3** | — | Error (`422`/`409`/`403`/`410`) | — | — | — | state | `duplicate_node` | R1.1, R3.1, R4.4 |
| **S4** | — | Destructive (reset / archiwizacja) | — | — | — | state | `duplicate_node` | R4.5 |
| **S5** | Admin | Empty (brak alertów) / Error (`403` dla innych ról) | — | — | — | state | `duplicate_node` | A1.1 |

## 4. Kolejność wdrażania (phases)

```mermaid
flowchart TD
    P0["Phase 0: Fundament (Design System + komponenty + shell)"] --> P1["Phase 1: Auth (SCR-01)"]
    P1 --> P2["Phase 2: Oferty (SCR-02, 06, 07, 08, 11)"]
    P2 --> P3["Phase 3: Shortlista (SCR-03, 09)"]
    P3 --> P4["Phase 4: Wyszukiwania (SCR-04, 10, 12)"]
    P4 --> P5["Phase 5: Więcej (SCR-05, 13)"]
    P5 --> P5b["Phase 5b: Admin App (SCR-14, 15)"]
    P5b --> P6["Phase 6: Stany UX (5 stanów)"]
    P6 --> P7["Phase 7: Interakcje i nawigacja"]
    P7 --> P8["Phase 8: Audyt i eksport"]
```

**Uzasadnienie kolejności:** fundament i shell muszą istnieć przed jakimkolwiek ekranem; Auth jest wejściem do PWA; zakładki budowane są w kolejności priorytetu triage (`Oferty` → `Shortlista` → `Wyszukiwania` → `Więcej`); Admin App dochodzi po domknięciu PWA (osobny shell, wspólne tokeny); stany i interakcje obejmują obie aplikacje; audyt zamyka pracę.

## 5. Backlog zadań

### Phase 0 — Fundament (`DONE` · `2026-12-07` · `779` węzłów w `OpenPencil/exports/real-estate-ui.op`)

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T0.1** | Import design systemu | `set_design_md` z `szablon-a-design.md` | Tokeny `$primary`, `$surface`, `$text`, `$outline` widoczne w Variables | — |
| **T0.2** | Kolory marki Light/Dark | `set_variable_color` (`primary`, `Mode: Light` / `Dark`) | `$primary` = `#0F62FE` / `#4589FF` | T0.1 |
| **T0.3** | Osie motywu | `set_active_axis_value` (`Mode: Light` / `Dark`) | Przełączenie Light/Dark działa na wszystkich ekranach | T0.1 |
| **T0.4** | Komponenty wspólne | `insert_node` × `StatusBar`, `HomeIndicator`, `TopAppBar` (large/back), `TabBar` (4 pozycje), `ListRow`, `Card`, `Chip`, `EmptyState`, `Skeleton`, `Snackbar` | Komponenty jako master, nie kopie warstw | T0.1 |
| **T0.5** | Shell 4 zakładek | `insert_node` × 4 ramki `390×844` z `TabBar` (aktywne indeksy `0..3`) | 4 ekrany root z poprawnym `TabBar` | T0.4 |

### Phase 1 — Auth

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T1.1** | SCR-01 Invite/Login/Reset | `insert_node`, `update_node` | Formularz hasła, `btn-loading`, link resetu; brak `TabBar` | T0.5 |
| **T1.2** | Stany Auth | `duplicate_node`, `update_node` | `410` (wygasły token), `422` (`parseFastApiError()` + fokus) | T1.1 |

### Phase 2 — Oferty

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T2.1** | SCR-02 Oferty (Inbox-Zero) | `insert_node`, `update_node` | Pasek rytmu (ostatni skan, `⚡ 2/3`, baner R8), karta wydania `HTML ↗`, chipy `Nowe/Wszystkie/Spadki`, karty 4-danowe, pasek triage `>=48×48` | T0.5 |
| **T2.2** | SCR-06 Offcanvas filtrów | `insert_node` | Typ, TERYT chipy, cena, `m²`, pokoje, portale, rynek, „Ukryj odrzucone”, wyszukiwarka | T2.1 |
| **T2.3** | SCR-07 Asystent | `insert_node` | Prompt Chips, pole tekstowe, karta propozycji `StrictModel`, licznik `0 RPM`, `Zastosuj` | T2.1 |
| **T2.4** | SCR-08 Detal oferty | `insert_node`, `update_node` | Galeria, `.datagrid`, tabela `sources[]`, `.timeline` + `.sparkline`, CTA `Otwórz ogłoszenie ↗` | T2.1 |
| **T2.5** | SCR-08 Triage (edit) | `insert_node`, `update_node` | Status `.nav-segmented`, ocena `1–5`, notatka, `mute_future`; `TabBar` ukryty | T2.4 |
| **T2.6** | SCR-11 Raport | `insert_node` | Przełącznik `Karty / HTML (iframe)`, karta `Najlepsza okazja cenowa` | T2.1 |

### Phase 3 — Shortlista

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T3.1** | SCR-03 Shortlista | `insert_node`, `update_node` | `.nav-tabs` (`Ulubione` / `Kontakt i Wizyty` / `Odrzucone`), karty kompaktowe, badge `Wycofana`, CTA `Porównaj (2)` | T0.5 |
| **T3.2** | SCR-09 Porównywarka | `insert_node` | 2 kolumny, przypięty nagłówek ceny, zielone wyróżnienie lepszej wartości, zero scrolla poziomego | T3.1 |

### Phase 4 — Wyszukiwania

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T4.1** | SCR-04 Wyszukiwania | `insert_node`, `update_node` | Karty profili, licznik `2/3 miast`, `⚡ 2/3`, `.form-switch`, `next_run_at`, blokada R8, `Skanuj teraz` | T0.5 |
| **T4.2** | SCR-10 Kreator 3-krokowy | `insert_node`, `update_node` | `.steps`, Krok 1 typ + TERYT, Krok 2 budżet `1.9m` + parametry, Krok 3 licznik `0 RPM` + harmonogram; `TabBar` ukryty | T4.1 |
| **T4.3** | SCR-10 Location Picker | `insert_node` | Pełnoekranowy arkusz, kategorie `🏙️`/`📍`/`🛣️`, chipy `.tag-list`, walidacja `403 Quota` | T4.2 |
| **T4.4** | SCR-12 Modal kosztu skanu | `insert_node` | Świeżość miasta, `~2–4 min`, `1 żeton`, coalescing, blokada R8 / `0/3` | T4.1 |
| **T4.5** | SCR-12 Live Stepper SSE | `insert_node` | 4 etapy (`Kolejka → Pre-sweep → Weryfikacja LLM → Raport e-mail`), `.status-dot-animated`, `Działaj w tle + Push` | T4.4 |

### Phase 5 — Więcej

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T5.1** | SCR-05 Więcej | `insert_node`, `update_node` | Sekcje: Web Push, Archiwum raportów, Odbiorcy SMTP, Motyw, Reset historii, RODO | T0.5 |
| **T5.2** | SCR-05 Push settings | `insert_node` | Lista urządzeń, `Wyślij testowy Push`, cisza nocna `22:00–07:00`, `Instant/Digest` | T5.1 |
| **T5.3** | SCR-05 Archiwum raportów | `insert_node` | Badge `Wysłany/Niewysłany`, modal resend, `force_unmark` | T5.1 |
| **T5.4** | SCR-05 Odbiorcy e-mail | `insert_node` | `double opt-in`, kłódka ostatniego adresu, `Wyślij e-mail testowy`, dziennik SMTP | T5.1 |
| **T5.5** | SCR-05 Reset historii | `insert_node` | `.modal-status.bg-danger`, zakres `7 dni`/`Cała historia`, `confirm=true`, snapshot ZIP | T5.1 |
| **T5.6** | SCR-13 Soft-Prompt Push | `insert_node` | Karta korzyści, `Włącz powiadomienia` / `Może później`, instrukcja iOS `standalone` | T5.1 |

### Phase 5b — Admin App (osobny shell, modelowany wspólnie)

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T5b.1** | Admin shell | `insert_node` | Osobny region `Admin/*`, desktop-first `1440×900` + wariant `390×844`, bez `TabBar`, wspólne tokeny | T0.4 |
| **T5b.2** | SCR-14 Operacje | `insert_node`, `update_node` | Kondycja 7 portali (`.tracking`), alerty `ack` + „Ponów skan”, budżet `~20 RPM`, aktywne miasta | T5b.1 |
| **T5b.3** | SCR-15 Zarządzanie | `insert_node`, `update_node` | Zaproszenia `Owner`, reset hasła, RODO, kwoty, `preview`/`pre_sweep`/`cron_expr`, ZIP `backups/restore`, `GET /audit` | T5b.1 |
| **T5b.4** | Admin states | `duplicate_node`, `update_node` | `403` dla innych ról, brak alertów, destructive `restore` + `confirm=true` | T5b.2, T5b.3 |

### Phase 6 — Stany UX

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T6.1** | Loading | `duplicate_node`, `update_node` | `.placeholder-glow` (3 szkielety) dla `Oferty`, `Shortlista`, `Wyszukiwania`, `Więcej` | T2.1, T3.1, T4.1, T5.1 |
| **T6.2** | Empty | `duplicate_node`, `update_node` | `.empty` (*Inbox Zero* + CTA), brak profili, brak raportów | T2.1, T3.1, T5.3 |
| **T6.3** | Error | `duplicate_node`, `update_node` | `422` (`parseFastApiError()` + fokus), `409` (ostatni odbiorca), `403` (quota), `410` (invite) | T1.2, T4.3, T5.4 |
| **T6.4** | Destructive | `duplicate_node`, `update_node` | `.modal.modal-sm` + `.modal-status.bg-danger` + `confirm=true` + `.toast` | T5.5 |
| **T6.5** | Dark mode | `set_active_axis_value` | Wszystkie ekrany i stany w `Mode: Dark` bez regresji kontrastu | T0.3 |

### Phase 7 — Interakcje i nawigacja

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T7.1** | Przełączanie zakładek | `update_node` (`events.onTap: [{ replace: "\"/oferty\"" }]`) | 4 zakładki przełączają się bez stosu historii | T0.5 |
| **T7.2** | Drill-down | `update_node` (`push`) | `Oferty → Detal → Triage`, `Shortlista → Porównywarka`, `Wyszukiwania → Kreator` | T2.4, T3.2, T4.2 |
| **T7.3** | Powrót | `update_node` (`pop`) | `Back` / `Anuluj` wracają do poprzedniego ekranu | T7.2 |
| **T7.4** | Toasty | `update_node` (`toast`) | Potwierdzenia zapisu triage, resend, reset | T2.5, T5.3, T5.5 |

### Phase 8 — Audyt i eksport

| ID | Zadanie | Operacje MCP | Kryterium akceptacji | Zależności |
|---|---|---|---|---|
| **T8.1** | Audyt dokumentu | `lint_document` | `0` błędów, `brokenNav: 0`, brak `invisible-container` | T7.4 |
| **T8.2** | Zrzuty ekranu | `get_screenshot` | Zrzut każdego ekranu `R0.1–R4.6`, `A1.1–A1.3` + stanów `S1–S5` | T8.1 |
| **T8.3** | Eksport `.op` | — | Plik `OpenPencil/exports/real-estate-ui.op` (kanoniczna makieta) | T8.2 |

## 6. Referencja operacji MCP (OpenPencil)

| Operacja | Zastosowanie w planie |
|---|---|
| `set_design_md` | Import `szablon-a-design.md` (tokeny, typografia, siatka) |
| `set_variable_color` | Kolory `primary` Light/Dark |
| `set_active_axis_value` | Przełączanie `Mode: Light` / `Dark` |
| `insert_node` | Tworzenie ekranów, komponentów, nakładek |
| `update_node` | Etykiety, `events.onTap`, stany, atrybuty |
| `duplicate_node` | Warianty stanów (`S1–S4`) z ekranów bazowych |
| `lint_document` | Audyt spójności i nawigacji |
| `get_screenshot` | Weryfikacja wizualna ekranów |

> Admin App używa tych samych operacji MCP; różni się shellem (`Admin/*`) i brakiem `TabBar`.

**Składnia `events.onTap`:**

```json
{ "onTap": [{ "replace": "\"/oferty\"" }] }
{ "onTap": [{ "push": "\"/detal\"" }] }
{ "onTap": [{ "pop": null }] }
{ "onTap": [{ "toast": "\"Zapisano zmiany\"" }] }
```

## 7. Definition of Done

- [ ] 4 zakładki `TabBar` (`Oferty`, `Shortlista`, `Wyszukiwania`, `Więcej`) jako instancje jednego komponentu.
- [ ] Admin App (`Admin/*`) na tej samej kanwie, osobny shell desktop-first, bez `TabBar`.
- [ ] `brokenNav: 0` i `lint_document` bez błędów.
- [ ] Wszystkie ekrany `R0.1–R4.6` + `A1.1–A1.3` + stany `S1–S5` na kanwie.
- [ ] 5 stanów UX: `Loading`, `Populated`, `Empty`, `Error (422/409/403/410)`, `Destructive`.
- [ ] Light + Dark bez regresji kontrastu (`>=4.5:1`).
- [ ] Cele dotykowe `>=48×48 pt`, `TabBar` w strefie kciuka.
- [ ] `hide_tabbar_on_edit` aktywny na `Triage` i `Kreator`.
- [ ] Nazewnictwo warstw `TabBar/<Ekran>/<Komponent>`.

## 8. Ryzyka i mitygacje

| Ryzyko | Mitygacja |
|---|---|
| Przekroczenie 5 zakładek | Szablon A ma twardy limit; `real-estate-agent` ma dokładnie 4 — bez ryzyka |
| 4. poziom drill-down | Ustawienia w `Więcej` maks. 3 poziomy; głębsze opcje w akordeonie |
| Długie polskie etykiety | `height: "fit_content"` w `ListRow`, zapas ~30% na tłumaczenia |
| `text_area` z `\n` | Nie używać znaków nowej linii w wartościach domyślnych |
| `invisible-container` | Nie dodawać teł `StatusBar`/`TopAppBar`/`HomeIndicator` (`fill: []`) |
| Kolejność warstw przy `layout: "none"` | `children[0]` na wierzchu (odwrotnie niż SVG) |
| Admin w tym samym pliku co PWA | Osobny region `Admin/*`, shell desktop-first bez `TabBar`, wspólne tokeny; `lint_document` per region |

## 9. Źródła

- `docs/frd_real-estate-agent_v2.md` — FRD v2.0 (SSoT), UC-01..UC-09, SCR-01..SCR-15.
- `OpenPencil/templates/user_guide_szablon_a.md` — OpenPencil MCP i `events.onTap`.
- `OpenPencil/templates/szablon-a-design.md` — tokeny i layout.
- `docs/archive/` *(wyłącznie historyczne referencje)* — `analiza_funkcjonalna.md`, `real-estate-agent-user_scope.md`, `szablony_mobile.md`.
