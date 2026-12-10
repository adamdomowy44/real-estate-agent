# Usprawnienia ekosystemu Unity (`v0.3`): otwarty backlog

> Stan na `2026-12-10` · Zakres: `unity-platform` (`CASE_LLM`, `MyFramework`, `hatchet-bundle`, `OpenPencil`) i `real-estate-agent` · Dokument zawiera **wyłącznie pozycje otwarte**; zrealizowane poprawki i analiza bazowa zostały usunięte (historia w `git log`).

## 1. Stan bramek (`2026-12-10`)

| Bramka / Komponent | Wynik |
|---|---|
| `task docs:check` (`--strict-structure`) | `PASS` — 7 stron, 152 węzły, `activePageId=page-0`, 0 cykli, 0 `doc_ref`, 100% Why/What |
| `task requirements:check` | `PASS` — `UC=9`, `FN=12`, `BR=12`, `SCR=15`, `N=5`, `OPEN=3` |
| `task sensitive:check` | `PASS` — 0 pól wrażliwych w `openapi.json` |
| `task status:check --strict` | `PASS` — `docs/STATUS.md` aktualny; 6 ostrzeżeń (`OPEN-01`/`OPEN-03`, `H1 pending` dla `SL-01a`) |
| `task security:check` | `PASS` — `pip-audit` 0, `npm audit` 0 |
| `pytest` | `PASS` — 21 passed, 1 skipped (`test_rls.py` bez `DATABASE_URL`) |
| `ruff check .` (`apps/api`) | `PASS` — `ruff==0.17.6` przypięty w `apps/api/pyproject.toml` i `uv.lock` |
| `task ci` | `PASS` — pełny przebieg |
| `task doctor` | `FAIL (3)` — `:8888` zamknięty, brak `apps/api/.env`, pusty `HATCHET_CLIENT_TOKEN`; `WARN` — port `3100` zamknięty |
| `task contract:diff` | `SKIP` — `origin/main` niedostępny, exit `0` |
| `CASE_LLM` | 98 passed (8 plików); `dist/case-llm-mcp.mjs` `SHA-256: 190504ab…` |

## 2. Otwarte pozycje

| ID | Pozostało | Blokada |
|---|---|---|
| `U-01` | remote + push; `.copier-answers.yml`: `_commit: v0.1.0`, `_src_path` bezwzględny (`C:\GitHub\…`), brak `app_prefix` oraz `include_taskfile`/`include_case_llm_mdae`/`include_oci_quadlet`; `copier update --pretend` | brak URL remote |
| `U-02` | `template-smoke.yml` jest w `MyFramework/.github/workflows/` (root monorepo bez `.github/` → GitHub Actions go nie uruchomi); przenieść do root, dodać macierz ≥4 kombinacji flag | brak remote/CI |
| `U-03` | pełny smoke `task dev:up` z `worker` + `hatchet-net`; `DB_BACKEND=postgres` w `template/.../compose.dev.yml.jinja` (nadal `tinydb`) | brak `apps/api/.env`, `HATCHET_CLIENT_TOKEN`, `:8888` |
| `U-04r` | `merge_page` zastępuje krawędzie strony krawędziami z artefaktu; test `mergePage.test.ts` używa pustych `edges` — brak pokrycia relacji/`crossReferences` | brak blokady |
| `U-05` | projekcja `delivery/slices.yaml` → `*.case.json` | decyzja o formacie nadpisywania atrybutów |
| `U-06b` | `trace_check` (markery `pytest` ↔ `case.json` ↔ `slices.yaml`); pełne `N7` i `N6` | `SL-01` F4b, `SL-06` |
| `U-07` | semantyczne `Dlaczego/Co` (dziś `"Co" in pdesc`); dwie kopie `check_case_docs.py` (9119 B vs 8770 B) do ujednolicenia; jedna implementacja Tarjana (TS zamiast Python) | publikacja artefaktu `CASE_LLM` |
| `U-08b` | `docs/unity/` w repo aplikacji zamiast w `unity-platform`; zdublowany `Unity_new_app_guide_v01.md`; 127 wystąpień `file:///c:/…`, w tym 14 martwych (`_space_Hermes`) | decyzja o ścieżkach czytanych przez agentów |
| `U-11` | brak walidacji `screen-map.json` w CI; `design-tokens.json` bez konsumenta (generator czyta tylko `szablon-a-params.json`) | po ekranach `SL-01a` |
| `U-12` | `apps/web` bez testów: `Playwright` + `axe-core` + 7 stanów UX + visual regression vs `.op` | `npm install` + przeglądarki |
| `U-13` | `re-python-pool` w `worker@.container` (`Description`) i `worker_main.py` (docstring); `Requires=hatchet-lite.service` brak w Quadlet; decyzja o prozie `P5` w `*.case.json` | brak blokady |
| `U-14` | egzekwowanie `llm_budget_usd_per_workspace`; live eval LLM; test iniekcji w treści ogłoszenia; propagacja `trace_id` do logów/SSE (dziś tylko w `StrictInput`) | klucze/budżet live LLM, `SL-03` |
| `U-15` | restore drill na OCI; pełne Quadlet/`pyinfra` w `MyFramework/template` (`include_oci_quadlet` daje tylko `worker@.container.jinja`); polityka rollbacku schematu | host OCI + porządki szablonu |
| `U-16` | weryfikacja SHA-256 `case-llm-mcp.mjs` względem `platform.lock` w `doctor.py` | brak blokady |
| `U-17` | automatyzacja tenant/token przez API Hatchet; zmiana domyślnego hasła przy bootstrapie | brak potwierdzonych endpointów API Hatchet |
| `U-19` | `import_artifact` ma `autoLayout: true` i uruchamia ELK przed scaleniem (`apply_patch` już `false`); brak zapytań/agregatów MCP po atrybutach | rozwój `CASE_LLM` |
| `U-20` | pełny traversal `analyze_blast_radius` + komentarz na PR; fail-closed zamiast `skipping` przy braku `origin/main` | remote/PR + integracja MCP |

## 3. Obowiązujące decyzje

* **Izolacja Hatchet:** tenant per aplikacja per środowisko + osobny `HATCHET_CLIENT_TOKEN`; prefiks `<app_prefix>:` wyłącznie jako konwencja nazewnicza (`RateLimit`, eventy, `<app_prefix>-python-pool`). Nie „albo".
* **Repozytoria:** monorepo `unity-platform` dla komponentów platformy; osobne repozytoria aplikacji generowanych przez Copier; `dist/case-llm-mcp.mjs` jako artefakt wydania z SHA w `platform.lock`; bez submodułów.
* **Proces:** obowiązuje Vertical Slice `F1–F6` z bramkami `H1–H3`; `MyFramework_developer_guide_v3.md` (Sprint 0–5) to cookbook implementacyjny, nie równoległy proces.
* **Nazewnictwo:** `H1–H3` = bramki decyzyjne człowieka, `Q1–Qn` = bramki automatyczne; jeden rejestr w `docs/unity`.
* **DoR/F3b:** wycinek startuje po zamknięciu własnych `OPEN-*` i w budżecie; dla wycinków z UI prototyp `APP_ENV=prototype` + `ScenarioMiddleware` jest obowiązkowy przed migracją.

## 4. Kolejność

1. `U-01` remote + `U-02` CI (workflow do root `.github/workflows`).
2. `SL-01` F4b → `U-06b` (`N7` + `trace_check`) i smoke `U-03` (`task dev:up`).
3. `U-12` testy web + `U-11` walidacja `screen-map.json`.
4. `U-14`, `U-17`, `U-08b`, `U-15`, `U-13`, `U-07`, `U-19`, `U-20`, `U-04r`.

## Źródła

* `unity-platform/MyFramework/{copier.yml,Unity_new_app_guide_v01.md,template/**,tools/**,.github/workflows/template-smoke.yml}`
* `real-estate-agent/{Taskfile.yml,.copier-answers.yml,platform.lock,tools/*,delivery/*,docs/STATUS.md,apps/api/**,apps/web/**,OpenPencil/**}`
* `real-estate-agent/docs/unity/{case_llm_devops_v02.md,requrements_template_for_unity_app.md}`
* `unity-platform/{CASE_LLM/mcp/toolHandlers.ts,CASE_LLM/src/codecs/jsonCodec.ts,hatchet-bundle/**,OpenPencil/compose.yaml}`
