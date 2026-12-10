# Design System — Szablon A (Bottom Tab Bar + Drill-Down)

Specyfikacja stylu wyekstrahowana z szablony_mobile.md do importu w OpenPencil (`set_design_md` lub panel Design System).

## Tokeny kolorów (Light / Dark)

| Token | Light | Dark | Zastosowanie |
|---|---|---|---|
| `$primary` | `#0F62FE` | `#4589FF` | akcje główne, aktywna zakładka, fokus |
| `$on-primary` | `#FFFFFF` | `#FFFFFF` | tekst i ikony na `$primary` |
| `$surface` | `#FFFFFF` | `#161616` | tło ekranów |
| `$surface-variant` | `#F4F4F4` | `#262626` | karty, grupy list, pola wyszukiwania |
| `$outline` | `#E0E0E0` | `#393939` | separatory, obramowania |
| `$text` | `#161616` | `#F4F4F4` | tekst podstawowy |
| `$text-secondary` | `#525252` | `#C6C6C6` | podpisy, metadane |
| `$success` | `#24A148` | `#42BE65` | status OK / zrealizowane |
| `$warning` | `#F1C21B` | `#F1C21B` | status ostrzeżenia / oczekujące |
| `$danger` | `#DA1E28` | `#FA4D56` | błąd, po terminie, akcje destrukcyjne |
| `$scrim` | `#00000066` | `#00000099` | tło pod arkuszem / nakładką |

## Typografia (Inter)

- `type-display`: `28 / 34`, waga `700` — wartości KPI
- `type-title-l`: `22 / 28`, waga `600` — large title ekranu
- `type-title-m`: `17 / 22`, waga `600` — tytuł paska, nagłówek karty
- `type-body`: `16 / 22`, waga `400` — treść, wiersze list
- `type-label`: `14 / 20`, waga `500` — etykiety pól, chipy
- `type-caption`: `12 / 16`, waga `400` — metadane, etykiety zakładek

## Siatka, odstępy, promienie i reguły layoutu

- Ramka bazowa: `390 × 844 pt`, siatka `8 pt`, marginesy boczne `16 pt`.
- `space`: `4`, `8`, `12`, `16`, `24`, `32`, `48`.
- `radius`: `sm 8`, `md 12`, `lg 16`, `sheet 24`, `full 999`.
- `StatusBar`: `390 × 47`; `TabBar`: `390 × 83` (`49` pasek + `34` `HomeIndicator`).
- Minimalny cel dotyku: `48 × 48 pt`, odstęp `≥ 8 pt`.
- Konwencja nazewnictwa warstw: `TabBar/<Ekran>/<Komponent>`.
