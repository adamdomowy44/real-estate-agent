# Status wycinków Unity (generated)

> Plik generowany przez `task status` z `delivery/slices.yaml`. Nie edytuj ręcznie.
> Aktualizacja danych: 2026-12-13

## Podsumowanie

| Stan | Liczba |
|---|---|
| `not_started` | 8 |
| Fale | 3 |

## Fale

| Fala | Tytuł | Wycinki | HD |
|---|---|---|---|
| `W1` | Fala 1 - Auth invite-only, sesja i AdminShell | `SL-01a`, `SL-01b` | `pending` |
| `W2` | Fala 2 - TERYT, SearchProfile, Ingest <=15 RPM, Matcher, Detail i Compare | `SL-02`, `SL-03`, `SL-04` | `not_started` |
| `W3` | Fala 3 - Live SSE/VAPID, Asystent/Raporty, /admin i OCI ARM64 | `SL-05`, `SL-06`, `SL-07` | `not_started` |

## Wycinki

| Slice | Fala | Ryzyko | Stan | HR | Budżet | Testy | Blokery |
|---|---|---|---|---|---|---|---|
| `SL-01a` | `W1` | `R3` | `not_started` | `not_started` | 1≤3 / 4≤6 / 0≤2 | N5, N7 | OPEN-01 |
| `SL-01b` | `W1` | `R3` | `not_started` | `not_started` | 1≤3 / 3≤6 / 0≤2 | N5, N7 | OPEN-01 |
| `SL-02` | `W2` | `R2` | `not_started` | `not_started` | ?≤3 / ?≤6 / ?≤2 | N5, N8 | OPEN-03 |
| `SL-03` | `W2` | `R2` | `not_started` | `not_started` | ?≤3 / ?≤6 / ?≤2 | N8 | — |
| `SL-04` | `W2` | `R1` | `not_started` | `not_started` | ?≤3 / ?≤6 / ?≤2 | — | — |
| `SL-05` | `W3` | `R2` | `not_started` | `not_started` | ?≤3 / ?≤6 / ?≤2 | N8, N9 | — |
| `SL-06` | `W3` | `R2` | `not_started` | `not_started` | ?≤3 / ?≤6 / ?≤2 | N6 | OPEN-01 |
| `SL-07` | `W3` | `R3` | `not_started` | `not_started` | ?≤3 / ?≤6 / ?≤2 | N5, N7 | OPEN-03 |

## Wydanie (HP)

| Bramka | Status | Zatwierdził | Data | Komentarz |
|---|---|---|---|---|
| `HP` | `not_started` | — | — | — |

## Alerty

- SL-01a: open blocker OPEN-01
- SL-01b: open blocker OPEN-01
- SL-02: open blocker OPEN-03
- SL-06: open blocker OPEN-01
- SL-07: open blocker OPEN-03
- W1: HD pending approval
