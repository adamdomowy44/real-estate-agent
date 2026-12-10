# Usprawnienia ekosystemu Unity (`v0.2`): proces, narzędzia, śledzenie postępów

> Data analizy bazowej: `2026-12-10` · Ostatnia weryfikacja: `2026-12-10` (weryfikacja wykonawcza #2 — dziennik w §9.4) · Zakres: `unity-platform` (`CASE_LLM`, `MyFramework`, `hatchet-bundle`, `OpenPencil`) i `real-estate-agent` (katalogi bez `.*` i `node_modules`) · Dokumenty bazowe: `Unity_new_app_guide_v01.md`, `case_llm_devops_v02.md`, `requrements_template_for_unity_app.md`.  
> **Uwaga:** sekcje `1–7` dokumentują stan wyjściowy (**baseline**) przed wdrożeniem poprawek; aktualny, zweryfikowany stan wykonania znajduje się w **§8.4 i §9**.

## TL;DR

Proces MDAE (F1–F6, bramki H1–H3) był na starcie spójny koncepcyjnie, ale **nieodtwarzalny i niemierzalny**: praca Dnia 0b leżała poza kontrolą wersji, Reverse-Sync (F5) niszczył historię modelu, a postęp był rozproszony w 4 ręcznych miejscach. Większość poprawek `U-01..U-20` (w tym wszystkie szybkie regresje lokalne) została wdrożona w monorepo `unity-platform` (`v0.2.4`) i `real-estate-agent`. Wszystkie lokalne bramki CI (`docs:check`, `requirements:check`, `sensitive:check`, `status:check --strict`, `security:check`, `pytest`, `ruff`) oraz `task ci` przechodzą zielono po naprawie `ruff` (`2026-12-10`, `6` auto-fixów w `apps/api/alembic/`) — pełny bilans podają **§8.4, §9.2 i §9.4**.

## 1. Metoda i stan faktyczny (baseline przed poprawkami)

### 1.1 Co zweryfikowano wykonaniem (nie tylko lekturą)

| Test | Wynik |
|---|---|
| `check_case_docs.py` na `real-estate-agent.case.json` | `PASS`: 7 stron, 152 węzły, 0 cykli |
| Renderowanie startera szablonu (`jinja2`) i `check_case_docs.py` | starter ma **3 strony, 13 węzłów** i też daje `PASS`, więc bramka nie wymusza struktury `P0–P6` |
| `git status` / `git log` w `real-estate-agent` i `MyFramework` | patrz tabela 1.2 |
| SHA-256 `real-estate-agent.case.json` vs wartość w `requrements_real-estate-agent_for_unity_app.md` §10 | `d0a8e17f…` vs `b37fc4b5…`: wpisany hash jest nieaktualny |
| Statystyka atrybutów postępu w `real-estate-agent.case.json` | patrz tabela 1.3 |

### 1.2 Stan kontroli wersji (fakty)

| Komponent | Git | Stan |
|---|---|---|
| `real-estate-agent` | tak, **brak remote** | 1 commit (`day-0`); **45 ścieżek zmienionych vs `HEAD`**, w tym 16 usuniętych/przeniesionych. Nieśledzone: `workflows/`, `llm/`, `docs/unity/`, `docs/real-estate-agent/`, `tools/check_case_docs.py`, `infra/pyinfra/` |
| `MyFramework` | tak, **brak remote** | 1 commit, tag `v0.1.0`; **32 ścieżki zmienione/nowe**: cały generator Unity (`docs`, `Taskfile`, `tools`, skille, `infra`) jest nieśledzony |
| `CASE_LLM`, `hatchet-bundle`, `OpenPencil` | **nie** | brak wersjonowania; dokumenty przypinają `CASE-LLM v0.2.0`, `OpenPencil v0.8.6` bez artefaktu, który to gwarantuje |
| Testy | | `real-estate-agent`: 10 funkcji testowych (API + kontrakty workflowów), **0 testów web**, **0 testów PostgreSQL/RLS/Alembic** (brak katalogu `alembic/`); `CASE_LLM`: 96 testów, brak CI |

### 1.3 Stan śledzenia postępu w `real-estate-agent.case.json`

| Metryka | Wartość |
|---|---|
| Węzły z `implementation_status` | 49 / 152 (32%); wartości: `in_progress` 19, `not_started` 17, `out_of_scope` 7, `n/a` 4, `done` 2 |
| `slice_progress` | 21 węzłów; wartości to wolny tekst, np. `SL-01:h1_pending, SL-05:todo` |
| `slice_id` | 108 węzłów, **25 różnych kombinacji** zapisanych jako CSV w stringu |
| `test_ids` | 21 węzłów; wartości `N5..N9` to **identyfikatory abstrakcyjne**, nie nazwy testów |
| `last_change` | `day-0:baseline` 75, `SL-01:h1-modify` 58, `SL-01:draft` 12; `h1-modify` nie występuje w słowniku z `case_llm_devops_v02.md` (`:draft/:new/:modified`) |
| Rozmiar pliku | 267 KB, 6552 linie, 159 par `position` (każdy `autoLayout` zmienia współrzędne) |

## 2. Znaleziska krytyczne (P0)

### F-01 Dzień 0b nie istnieje w VCS, więc cykl życia `copier update` nie działa

* **Fakt:** tabela 1.2. `.copier-answers.yml` w `real-estate-agent` wskazuje `_commit: v0.1.0` i nie zawiera `app_prefix` ani flag `include_*`; tag `v0.1.0` nie zawiera modułów Unity, które aplikacja już używa. `Unity_new_app_guide_v01.md:136` obiecuje `uvx copier update`.
* **Ryzyko:** (a) `copier copy` z taga wygeneruje projekt bez `docs:check`, `Taskfile`, skilli; (b) `copier update` w `real-estate-agent` da konflikty w ~30 plikach; (c) `.github/workflows/ci.yml` wymaga nieśledzonego `tools/check_case_docs.py`, więc po sklonowaniu repo CI padnie; (d) brak remote: brak kopii zapasowej i brak uruchamialnego GitHub Actions.
* **Poprawka:** `U-01` (commit, tag `v0.2.0`, `copier update --pretend` na `real-estate-agent`) + `U-02` (test „świeżej generacji” w CI szablonu).
* **Pokrewne:** `copier.yml` ma sprzężenie flag. Gate 5 w `ci.yml.jinja` używa `tools/check_case_docs.py` (warunek `include_case_llm_mdae`), ale plik powstaje tylko przy `include_taskfile`. Kombinacja `include_taskfile=false` + `include_case_llm_mdae=true` daje zepsuty CI. Pole `include_oci_quadlet` generuje wyłącznie `worker@.container.jinja`, a pełne Quadlet/`pyinfra` leżą w `MyFramework/tools/infra/` poza szablonem; `real-estate-agent/infra/pyinfra/` zawiera tylko `README.md` odwołujące się do nieistniejącego `infra/quadlet/`.

### F-02 Reverse-Sync (F5) jest nieidempotentny i destrukcyjny

* **Fakt:** `case_llm_devops_v02.md:143` każe odświeżyć `P3`/`P4` przez `import_artifact`, a `real-estate-agent_user_guide.md` §5 wymusza `mode="new_page"`. Kod `CASE_LLM/mcp/toolHandlers.ts:601-649` w tym trybie **zawsze dodaje nową stronę** (`page-<N+1>`), **nadpisuje pola najwyższego poziomu dokumentu** treścią nowej strony i ustawia `activePageId` na nią. Nie ma aktualizacji w miejscu ani scalania po kluczu.
* **Skutki:** (a) każdy F5 tworzy duplikat `P3`/`P4`; (b) tracą się `description` (`Dlaczego/Co`), `slice_id`, `releases`, `last_change`, `implementation_status`, `test_ids` i `crossReferences` do starych węzłów; (c) `activePageId != "page-0"` łamie własną bramkę `docs:check`; (d) odwzorowanie `P3→page-4`, `P4→page-5`, `P5→page-3` rozjeżdża się po pierwszym syncu; (e) odtwarzanie opisów robi agent ręcznie, 150+ operacji na iterację.
* **Poprawka (docelowa):** nowy tryb `mode="merge_page"` z `targetPageId` i kluczem tożsamości (`label` klasy, `operationId` endpointu); polityka: zachowaj atrybuty procesowe, oznacz zniknięte węzły `status=removed` zamiast kasować, zwróć raport `{added, changed, removed}`. **Interim (M):** `tools/sync_case.py` generujący listę operacji `apply_patch` z `openapi.json` i AST Pydantic o stabilnych ID (`ep-<operationId>`, `cls-<Nazwa>`), aplikowaną przez MCP z `expectedRevision`. Wariant 3 (tylko prompt dla agenta) odrzucony: nieodtwarzalny.
* **Dodatkowo:** w starterze nadaj ID stron zgodne z kodami (`page-p0..page-p6`); tylko nowe aplikacje, bez migracji `real-estate-agent`.

### F-03 Brak jednego źródła prawdy dla postępu

* **Fakt:** status wycinków jest utrzymywany ręcznie w 4 miejscach: (1) tabela §9.1 w `requrements_real-estate-agent_for_unity_app.md`, (2) atrybuty węzłów w `*.case.json`, (3) tabela §6.2 w `case_llm_devops_v02.md`, (4) wiadomości w sesji agenta. `docs/delivery_tasks.md` jest wskazywany jako cel (`requrements_template_for_unity_app.md:117-119`, §9), ale w repo go **nie ma** (usunięty). Bramki H1–H3 to „jawne `APPROVE`” bez zapisu: kto, kiedy, jaka rewizja modelu.
* **Skutki:** nie da się odpowiedzieć „ile wycinków jest w którym `F`, co blokuje, ile razy H1 wróciło z `MODIFY`”. `test_ids=N5` nie łączy wymagania z testem, więc po `SL-01` można zamknąć wycinek bez żadnego testu `N5`.
* **Poprawka:** `U-05` (SSoT `delivery/slices.yaml` + projekcje), `U-06` (`pytest` markers + `trace_check`). Szczegóły w sekcji 4.1.

### F-04 Okablowanie DEV zawiera 4 usterki, które psują obiecany „E2E na DEV”

1. **Token Hatchet nie dociera do kontenerów.** `Unity_new_app_guide_v01.md:80` każe wkleić `HATCHET_CLIENT_TOKEN` do `apps/api/.env`. `infra/compose.dev.yml` nie ma `env_file`, używa `${HATCHET_CLIENT_TOKEN:-}`, a `Taskfile` `dev:up` nie przekazuje `--env-file`. Compose interpoluje zmienne z `.env` katalogu projektu (`infra/`) lub z powłoki, nie z `apps/api/.env`. Brak `infra/.env` w repo. **Hipoteza do weryfikacji w `U-03` (S):** worker startuje z pustym tokenem, a smoke-test „rejestracja workera w `:8888`” (F6) kończy się błędem lub fałszywym sukcesem.
2. **Stack DEV domyślnie nie używa PostgreSQL.** `DB_BACKEND: ${DB_BACKEND:-tinydb}` w `api` i `worker`. Plik TinyDB w kontenerze `api` nie jest współdzielony z `worker`, więc teza „worker współdzieli repozytoria PostgreSQL z `api`” (`case_llm_devops_v02.md:26`) nie jest prawdą w konfiguracji domyślnej. `APP_ENV` domyślnie `staging`, choć zbiór środowisk w `config.py` to `prototype|staging|production`, a DEV nie jest żadnym z nich.
3. **`HEALTHCHECK` obrazu wspólnego.** `Containerfile.api` definiuje `HEALTHCHECK` na `:8000/health`, a `worker` używa tego samego obrazu z `command:`. **Hipoteza:** jeśli format obrazu zachowuje `HEALTHCHECK`, worker będzie `unhealthy` (brak serwera HTTP). Do sprawdzenia: `podman inspect`; poprawka: `healthcheck: disable: true` lub osobny test.
4. **Brak migracji i testów na PostgreSQL.** `pyproject.toml` ma extra `postgres` (Alembic), ale `alembic/` nie istnieje, a CI (`ci.yml`) nie ma serwisów PostgreSQL/Redis. Testy `N5–N9`, które mają być bramką `SL-01`, wymagają RLS, czyli PostgreSQL. `Schemathesis` działa na TinyDB.

### F-05 Bootstrap nowej aplikacji (`0 → 1`) nie zamyka się w obecnym stanie

| # | Rozbieżność | Dowód |
|---|---|---|
| 1 | Dokumenty procesu żyją w repo aplikacji, nie w szablonie ani platformie | `docs/unity/` jest w `real-estate-agent`; `template/` zawiera tylko `docs/arch/<slug>.case.json`; nowy projekt nie dostanie przewodnika ani szablonu wymagań |
| 2 | Dwie kopie przewodnika, już rozjechane | `MyFramework/Unity_new_app_guide_v01.md` vs `real-estate-agent/docs/unity/unity_new_app_guide_v01.md` różnią się w 3 miejscach (m.in. zdanie o eksporcie, wzorzec wypełniony) |
| 3 | Ścieżki: referencja ≠ szablon | szablon: `docs/arch/<slug>.case.json`; `real-estate-agent`: `docs/real-estate-agent/arch/…` zaszyte w `Taskfile.yml`, `ci.yml`, `AGENTS.md`; guide i skille wskazują `docs/arch/` |
| 4 | Ścieżki bezwzględne | `Taskfile.yml:48,53` → `C:\GitHub\_space_Antigravity\hatchet-bundle\scripts\platform-up.ps1`; linki `file:///c:/GitHub/…` w całej dokumentacji; `powershell` wymusza Windows (CI Linux nie uruchomi `platform:*`) |
| 5 | `OpenPencil` zamontowany tylko na jedną aplikację | `OpenPencil/compose.yaml`: `../real-estate-agent/OpenPencil/exports:/workspace/exports`; Krok 4 przewodnika (`open_document /workspace/exports/<slug>.op`) nie zadziała dla nowej aplikacji |
| 6 | Martwe odwołania | `docs/frd_<slug>.md`, `docs/arch/architektura_<slug>.md`, `docs/delivery_tasks.md` w szablonie wymagań §1.3 i `doc_ref`; `.agentignore` wskazuje `docs/frd_real-estate-agent_v2.md`; reqs §5.1 cytuje `architektura_real-estate-agent.md`; wszystkie usunięte |
| 7 | Szablon wymagań nie jest uniwersalny | 56 KB z wypełnioną treścią domeny (`Argon2id`, `PyJWT`, `N9` Push, `invite-only`); dwóch dostawców LLM wymaganych także dla aplikacji bez LLM; `N5–N9` zaczyna od `N5` (brak definicji `N1–N4`) |
| 8 | Konwencja Multi-App nie jest wykonywana w kodzie | `register-app-tenant.ps1:68-75` emituje `HATCHET_APP_PREFIX`, `HATCHET_WORKER_POOL`, `HATCHET_RPM_LIMIT_KEY`; `config.py` nie ma tych pól; `hatchet_client.py:7-8` ma na stałe `portal-global-rpm` i `re-python-pool` (bez prefiksu `rea`). Generyczny szablon zawiera słowo domenowe `PORTAL_GLOBAL_RPM_LIMIT` (`compose.dev.yml.jinja`) |

**Poprawka:** `U-08` (jedno miejsce dla dokumentów procesu), `U-09` (przenośność ścieżek), `U-11` (mount `OpenPencil`), `U-13` (parametryzacja prefiksu).

## 3. Znaleziska ważne (P1/P2)

### 3.1 Analiza i bramka `docs:check`

| Problem | Dowód | Konsekwencja |
|---|---|---|
| Bramka sprawdza **składnię**, nie treść | `check_case_docs.py:121-123`: tabela „Dlaczego/Co” wykrywana przez `"Co" in pdesc`; opis węzła przez prefiks `Dlaczego:` i fragment ` Co:` | `100% Why/What` można osiągnąć pustymi frazami (efekt Goodharta) |
| Brak wymuszenia struktury | starter z 3 stronami przechodzi | bramka nie gwarantuje `P0–P6`, RTM ani `UC→FN→endpoint` |
| Druga implementacja Tarjana | Python w `check_case_docs.py` vs TypeScript w `CASE_LLM/src/domain/diagnosticsService.ts` | dryf semantyczny; dwie kopie skryptu (`real-estate-agent/tools` 8451 B vs `template/…/tools` 7861 B) już się różnią |
| Brak walidacji „pola wrażliwe nie w DTO” | szablon §4.2 wymaga listy pól zabronionych, nic jej nie sprawdza | najważniejszy niezmiennik bezpieczeństwa (`password_hash`, `token_hash`, `token_version`) jest tylko deklaracją |
| Spójność identyfikatorów (`UC/FN/BR/SCR/SL/N`) sprawdzana dopiero po zbudowaniu modelu | szablon §10.2: ręczna checklista | błędy w wymaganiach wykrywane po 15–25 operacjach `apply_patch` |
| Szum w `git diff` | `autoLayout: true` w każdym `apply_patch`, 159 `position` | przegląd H1 przez diff tekstowy niepraktyczny; scalanie gałęzi niewykonalne |

### 3.2 Rozmiar wycinka i rytm

* **`SL-01` przekracza własny Slice Budget** (`3–6` endpointów): 7 tras `/auth/*` (preview, accept, login, logout, me, reset request, reset confirm), 6 encji, shell PWA + `AdminShell` + `SCR-01` z 3 trasami. W `case.json` 56 węzłów ma `slice_id=SL-01`. Reguła „1–3 dni” nie jest mierzona.
* **Brak DoR/DoD i limitu WIP.** `OPEN-01..03` (`[NO DATA]`) blokują `SL-01` (SMTP), `SL-03` (modele LLM), a nie mają terminu ani właściciela; bramka H1 nie sprawdza, czy zależne `OPEN-*` są zamknięte.
* **Pętla prototypowania jest wydłużona.** `ScenarioMiddleware`/`UxScenarioBar`/TinyDB (tryb `prototype`) to „opcjonalny” krok F3 (`case_llm_devops_v02.md:129`), mimo że to najtańszy sposób walidacji kontraktu z interesariuszem przed Alembic/RLS.

### 3.3 UX: `OpenPencil` → `SvelteKit` + `Tabler`

| Problem | Dowód |
|---|---|
| Dwa właściciele `.op` | `generate_szablon_a.mjs` (generator) i MCP `openpencil-live`; `AGENTS.md` zabrania ręcznej edycji, ale nie wskazuje zasady „generator tylko do bootstrapu”. Ponowne uruchomienie generatora nadpisze ekrany wycinków (`szablon-a-params.json` ma dane demo „Aplikacja Biznesowa”) |
| Rozjazd tokenów i parametrów | `szablon-a-design.md`: font Inter, `#0F62FE`, styl iOS (Bottom Tab Bar), cel dotyku **44×44 pt**; proces: **≥48×48**; implementacja: `Tabler 1.7.5` `data-bs-theme-base=slate`, `primary=blue`. Brak wspólnego źródła tokenów i mapowania komponentów `.op` → `Tabler` |
| Brak weryfikacji wdrożonego UX | `apps/web` nie ma żadnego testu (`vitest`/`playwright`/a11y); „5 stanów UX” i „≥48 pt” sprawdza się tylko wzrokowo w F2, a w F4 nikt tego nie egzekwuje |
| Macierz 5 stanów jest niepełna dla PWA + SSE + agentów | brak stanu `Degraded/Partial` (np. skan `3/7` źródeł, failover `MOD-02`) i `Offline/Reconnecting` (SSE `Last-Event-ID`) |
| Nieaktualne odwołania | `.agentignore` (nieistniejące pliki); `user_openpencil_guide.md` odwołuje się do `Penpot/penpot-projects/` |
| DEV ≠ PROD | `Containerfile.web` (DEV): `vite preview` + `adapter-auto`; obraz produkcyjny wg `tools/infra/Containerfile.web`: `adapter-node`; F6 „pakowanie OCI” nie testuje obrazu produkcyjnego |

### 3.4 Rozwiązania agentowe (`Hatchet` + `Instructor` + `LiteLLM`)

* **Sprzeczność:** modele `MOD-01/02` są `[NO DATA]` (`OPEN-02`), a `config.py` i `.env.example` mają wpisane `openai/gpt-4o-mini` oraz `anthropic/claude-3-5-haiku-latest` (alias `latest`, niedeterministyczny).
* **Brak warstwy jakości LLM:** testy `test_workflows_contracts.py` sprawdzają walidację `StrictModel` i listę modeli routera; **brak** zestawu złotych przykładów (golden set), brak regresji jakości ekstrakcji `listing_verifier`, brak testu failover poza mockiem.
* **Brak obserwowalności end-to-end:** jedyny widok to UI `:8888`; brak korelacji `trace_id` API → zdarzenie Hatchet → wywołanie LLM → zdarzenie SSE; brak budżetu kosztu per `workspace_id` (jest tylko `RateLimit` RPM).
* **Dane niezaufane:** `listing_verifier` przetwarza treść z portali (wejście niezaufane); „brak narzędzi OS/browser” ogranicza skutki, ale nie ma testu, który to potwierdza (np. ogłoszenie z instrukcją w treści), ani sanityzacji pól `quality_flags` i `explanation_pl` przed renderem.
* **Testowalność:** workflowy mają `retries=3/4`, `CANCEL_NEWEST`, `GROUP_ROUND_ROBIN`, ale brak testów idempotencji i powtórki (replay) na PostgreSQL; `hatchet-lite` nie jest uruchamiany w CI.
* **Teza bez dowodu:** „skalowanie do `1000+` tenantów” (`case_llm_devops_v02.md:30`, P5) opiera się na `hatchet-lite` w jednym kontenerze; w materiałach brak testu obciążeniowego ani limitu. Do czasu `U-14` traktować jako założenie, nie fakt.

### 3.5 DevOps i F6

| Obszar | Luka |
|---|---|
| Wersje | `HATCHET_IMAGE_TAG=latest` (`compose.yaml`, `.env.template`, `quadlet/platform/hatchet-lite.container`); brak `uv.lock` (API instalowane z zakresów `>=`: `hatchet-sdk>=1.0.0`, `litellm>=1.60.0`); brak Dependabot/Renovate |
| Bezpieczeństwo w CI | `tools/tasks/ci.yml` (`MyFramework`) ma `pip-audit`, `npm audit`, `trivy`, ale `trivy … \|\| true` nigdy nie blokuje; `task ci` w Unity w ogóle nie zawiera bramki bezpieczeństwa; `hatchet-bundle/.env` używa `HATCHET_PG_PASSWORD=changeme_dev_only` (sprawdzone), README podaje domyślne konto `admin@example.com / Admin123!!` |
| Backup | `deploy_stack.py` nie wymusza świeżego backupu (`backup_all.py` to osobny, ręczny krok); lokalnie brak skryptu `restore`; „próbne odtworzenie” istnieje tylko jako fragment w `MyFramework_user_guide_v3.md` §4.5 |
| Migracje | Alembic uruchamiany przed restartem usług bez polityki expand/contract (stara wersja `api`/`worker` pracuje na nowym schemacie); `rollback.py` cofa tylko tag obrazu, nie schemat |
| Smoke | `case_llm_devops_v02.md:150,154` obiecuje weryfikację rejestracji puli workerów; `deploy_stack.py` i `rollback.py` sprawdzają tylko `/health` i SSE |
| Quadlet | placeholdery `<region>.ocir.io/<tenancy-namespace>/<project-slug>`; opis workera na stałe `re-python-pool`; brak `Requires=hatchet-lite.service` dla workera |
| Spójność narzędzi | `MyFramework_user_guide_v3.md` §1.1 deklaruje „jeden interfejs operacyjny” (`Task`), a `AGENTS.md` (§2.0) wymienia równolegle `npm run export:api` i `task contract:*`; `tools/README.md` odwołuje się do `…_user_guide_v2.md` (istnieje `v3`); `tools/tasks/ci.yml` sprawdza dryf w `src/lib/api/generated`, a Unity używa `src/client` |
| Model procesu | `MyFramework_developer_guide_v3.md` (Sprint 0–5, `PulseBoard`) i `case_llm_devops_v02.md` (Vertical Slice F1–F6) opisują dwa konkurencyjne procesy bez wskazania, który jest obowiązujący |

## 4. Proponowane rozwiązania (projekt)

### 4.1 Śledzenie postępu: jedno źródło prawdy i projekcje

| Opcja | Zalety | Wady | Decyzja |
|---|---|---|---|
| A. Status w atrybutach `case.json` (stan obecny) | zero nowych artefaktów | wolny tekst, CSV, brak walidacji typów, szum diffów, 32% pokrycia | odrzucona jako SSoT, zostaje jako **projekcja** |
| B. `delivery/slices.yaml` (+ JSON Schema) jako SSoT, projekcje do `case.json` i `STATUS.md` | walidowalny, mały, diff czytelny, kompatybilny z istniejącym `task` | nowy plik do utrzymania; wymaga skryptu projekcji | **wybrana** |
| C. GitHub Issues/Projects | UI, historia | wymaga remote (brak); dane poza repo; agent bez dostępu offline | opcja po `U-01`, jako widok, nie SSoT |

**Zawartość rekordu wycinka (pola, nie kod):** `id`, `uc[]`, `fn[]`, `phase` (`F1..F6`), `gates.h1|h2|h3` (`status`, `approved_by`, `approved_at`, `case_revision` SHA-256 stron objętych przeglądem, `comment`), `budget` (limity vs stan: ekrany, endpointy, migracje), `tests[]` (identyfikatory `pytest` + markery `uc`/`nfr`), `blockers[]` (`OPEN-*`), `deployed_sha`, `started_at`, `done_at`.

**Wynik:**

```mermaid
flowchart LR
    SlicesYaml["delivery/slices.yaml SSoT postepu"] --> StatusCmd["task status raport w terminalu"]
    SlicesYaml --> StatusMd["docs/STATUS.md generowany"]
    SlicesYaml --> CaseProjection["Projekcja atrybutow do case.json przez MCP"]
    PytestMarkers["pytest markers uc i nfr"] --> TraceCheck["trace_check w task ci"]
    OpenApiJson["openapi.json"] --> TraceCheck
    CaseJson["case.json test_ids i endpoints"] --> TraceCheck
    TraceCheck --> SlicesYaml
    GitTags["Tagi git sl-NN-h1 sl-NN-done"] --> StatusCmd
```

**Reguły:**

1. `trace_check` działa w trybie zakresu wycinka: egzekwuje powiązania dopiero dla wycinków z `phase >= F4`.
2. Każdy `test_ids` w modelu musi mieć ≥1 test `pytest` z markerem; każdy marker musi wskazywać istniejące `UC`/`N`.
3. H1/H2/H3 zapisuje się jako rekord z `case_revision`; CI ostrzega, gdy strony zatwierdzone na H1 zmieniły się po akceptacji bez nowego zapisu.
4. Hash rewizji **nie** jest wpisywany do dokumentów prozy (§10 reqs) — generowany w `STATUS.md`.
5. Słownik `implementation_status` i `last_change` w JSON Schema: `not_started|in_progress|h1_approved|h2_approved|implemented|dev_ready|done|out_of_scope`; `n/a` i `h1-modify` wycofane.

**Metryki procesu (z `slices.yaml` + git):** czas fazy `F1..F6`, liczba zwrotów H1/H2 (`MODIFY`), odsetek wycinków mieszczących się w budżecie, pokrycie `N`-ID testami, liczba incydentów dryfu kontraktu w CI, czas od `H3` do `done`.

### 4.2 Prototypowanie: skrócona pętla F1–F3

```mermaid
flowchart LR
    F0Ready["F0 Definition of Ready: OPEN zamkniete i budzet slice"] --> F1Hld["F1 HLD CASE-LLM"]
    F1Hld --> H1Gate{"H1 zapis z case_revision"}
    H1Gate -->|"APPROVE"| F2Ux["F2 OpenPencil i screen-map"]
    H1Gate -->|"MODIFY"| F1Hld
    F2Ux --> H2Gate{"H2 zapis"}
    H2Gate -->|"APPROVE"| F3Contract["F3 StrictModel i openapi"]
    H2Gate -->|"MODIFY"| F2Ux
    F3Contract --> F3bProto["F3b Prototyp w kodzie APP_ENV prototype i ScenarioBar"]
    F3bProto --> H2bGate{"Przeglad 7 stanow UX"}
    H2bGate -->|"OK"| F4Impl["F4 Implementacja PG Alembic RLS"]
    H2bGate -->|"zmiana kontraktu"| F3Contract
```

Zmiany względem `v0.2`:

1. **F0 (DoR):** wycinek startuje, gdy zamknięte `OPEN-*` ze swojego zakresu i `budget` mieści się w limicie (dla `SL-01`: podział na `SL-01a` invite/accept/login/me oraz `SL-01b` reset/logout/`AdminShell`).
2. **F3b obowiązkowy** dla wycinków z UI: `APP_ENV=prototype` + TinyDB + `ScenarioMiddleware` (`normal, slow, empty, 422, 409, 401, 500`) dają klikalny prototyp na realnym `openapi.json`, zanim powstanie migracja. Seed z modeli Pydantic (generatory danych przez `Hypothesis`, już obecny w stacku) zamiast ręcznych `db.json`.
3. **`screen-map.json`** (SSoT mapowania UX): `SCR-xx` ↔ węzeł `.op` ↔ trasa SvelteKit ↔ `operationId[]` ↔ stany. CI sprawdza, że trasa istnieje, a każdy `operationId` jest w `openapi.json`.
4. **`design-tokens.json`** jako źródło dla `szablon-a-design.md` (`set_design_md`) oraz zmiennych `Tabler` (`data-bs-theme-*`, CSS custom properties); jeden próg dotyku (**48 pt**, wyrównać `szablon-a-design.md:36`).
5. **Zasada jednego pisarza `.op`:** generator tylko do bootstrapu pliku (`--out` do nowej ścieżki); po `H2` wyłącznie MCP.
6. **Macierz stanów 5 → 7:** dodać `Degraded/Partial` (częściowe źródła, failover LLM) i `Offline/Reconnecting` (PWA + SSE).
7. **Weryfikacja UX w CI (po `U-12`):** `Playwright` uruchamia każdy `SCR` w stanach z `ScenarioBar` w trybie Light/Dark, sprawdza `axe-core` (kontrast, cele dotyku) i porównuje zrzut z `get_screenshot` z `.op` z tolerancją.

### 4.3 Analiza: `docs:check` v2 i walidacja wymagań

| Reguła | Typ | Efekt |
|---|---|---|
| Walidator dokumentu wejściowego (`tools/check_requirements.py`): rejestry ID (`ROL/SYS/UC/FN/BR/SCR/SL/N`), referencje wzajemne, brak duplikatów, kolumny `Dlaczego/Co` niepuste i **≥ N znaków, nie powtarzające etykiety** | przed F1 | błędy wykrywane zanim agent zbuduje model |
| Wymagana struktura stron dla modelu nie-starterowego: `P0..P6`, `activePageId`, TOC, `note-guide-p<n>` | `docs:check` | poprawia sygnał bramki |
| `UC → FN → endpoint → test` kompletność (według `slices.yaml` i fazy) | `trace_check` | RTM jako kod, nie proza |
| **Pola wrażliwe w `openapi.json`:** lista z `P3` (`password_hash`, `token_hash`, `opt_in_token_hash`, `token_version`, `VAPID_PRIVATE_KEY`) nie występuje w żadnym schemacie odpowiedzi | `task ci` | deterministyczna ochrona przed wyciekiem |
| Jedna implementacja grafowa: wywołanie `run_diagnostics` z `dist/case-llm-mcp.mjs` przez `stdio` w CI (`CASE_LLM` publikowany jako wersjonowany artefakt) albo test parytetu z plikami wzorcowymi | CI | koniec dwóch Tarjanów |
| Wykrywanie zmian łamiących w `openapi.json` względem `main` (reguła „Ask first” z `AGENTS.md` egzekwowana przez CI), z listą węzłów do `analyze_blast_radius` | PR | automatyczny raport wpływu zamiast ręcznego |
| Stabilny format `*.case.json` (posortowane klucze) i `autoLayout` tylko dla nowych stron | `CASE_LLM` | czytelny diff, możliwe scalanie |

### 4.4 Zmiany w narzędziach (kierunek)

| Narzędzie | Utrzymać | Zmienić / dodać |
|---|---|---|
| `CASE_LLM` (MCP) | `expectedRevision`, atomowy zapis, `llm_context`, `blast radius` | `merge_page` (F-02); narzędzie zapytań po atrybutach i raport zbiorczy statusu (obecnie 8 narzędzi, brak odczytu agregatów); tryb CLI/headless dla CI; wersjonowanie (git + tag); stabilny format pliku |
| `MyFramework` (Copier) | struktura `apps/api`, `apps/web`, `Taskfile`, skille | test świeżej generacji; `docs/unity/` w szablonie lub osobny `unity-platform`; wypełnione `include_oci_quadlet` (Quadlet + `pyinfra` z `tools/infra/`); usunięcie nazw domenowych (`PORTAL_*`) |
| `hatchet-bundle` | izolacja sieci/baz, skrypty `ps1`, loopback `:8888` | przypięty SemVer; skrypty wieloplatformowe lub wywołania przez `Taskfile`; automatyzacja tenant + token (PoC); `restore-hatchet`; ocena `hatchet-lite` pod obciążeniem |
| `OpenPencil` | `lint_document`, `get_screenshot`, kontener przypięty `v0.8.6` | mount wielu aplikacji; `screen-map.json`; `design-tokens.json`; zasada jednego pisarza |
| CI (`GitHub Actions`) | 5 bramek | serwisy PostgreSQL 16 + Redis 7 (+ `hatchet-lite`); `pip-audit`, `npm audit`, `trivy` blokujące; budowa obu obrazów; `task doctor`; `trace_check`; testy web |
| Stos LLM | `Instructor` + `StrictModel`, `LiteLLM Router`, zero narzędzi | golden set + replay (nagrane odpowiedzi portali i LLM); przypięte ID modeli; budżet kosztu per `workspace_id`; `trace_id` w `StrictInput`; test iniekcji w treści ogłoszenia |

Narzędzia spoza materiałów (`Playwright`, `axe-core`, `Renovate`/Dependabot, detektor zmian łamiących OpenAPI, warstwa tracingu, narzędzie ewaluacji LLM) są **propozycjami do PoC**; dobór wymaga weryfikacji w kontekście organizacji.

## 5. Plan wdrożenia usprawnień

Skala: `S` < 0,5 dnia · `M` 1–2 dni · `L` ≥ 3 dni (szacunki własne, bez danych historycznych).

| ID | Priorytet | Rozmiar | Działanie | Kryterium akceptacji (mierzalne) |
|---|---|---|---|---|
| `U-01` | P0 | S | Commit/tag: `MyFramework v0.2.0`; commit `real-estate-agent`; `git init` + tag dla `CASE_LLM`, `hatchet-bundle`, `OpenPencil` lub monorepo `unity-platform`; `platform.lock` (wersje, SHA `case-llm-mcp.mjs`); remote | `git status` czysty w 5 katalogach; `copier update --pretend` w `real-estate-agent` bez konfliktów w plikach `core/` |
| `U-02` | P0 | M | Test świeżej generacji w CI szablonu: domyślne odpowiedzi + macierz flag; po generacji `task ci` | zielony dla ≥ 4 kombinacji; naprawione sprzężenie `include_taskfile`/`include_case_llm_mdae` |
| `U-03` | P0 | S | `env_file` (`required: false`) lub `--env-file` w `dev:up`; `DB_BACKEND=postgres` w stacku DEV; `healthcheck: disable` dla `worker`; `APP_ENV` zgodne z enumeracją | worker łączy się z tokenem z `apps/api/.env`; `podman ps` bez `unhealthy` |
| `U-04` | P0 | M→L | Reverse-Sync: interim `tools/sync_case.py` (stabilne ID), docelowo `merge_page` w `CASE_LLM` | F5 nie tworzy stron; `activePageId=page-0` po syncu; atrybuty procesowe zachowane (test z plikiem wzorcowym) |
| `U-05` | P0 | M | `delivery/slices.yaml` + JSON Schema + `task status` + `docs/STATUS.md` + zapis bramek H1–H3; migracja stanu `SL-01..SL-07` | jeden raport statusu; 0 ręcznie edytowanych tabel statusu w `reqs` i `devops` |
| `U-06` | P1 | M→L | CI z PostgreSQL/Redis; inicjalizacja `alembic/`; testy `N5–N7` na RLS; markery `uc`/`nfr`; `trace_check` | `trace_check` PASS dla `SL-01`; `N5/N7` uruchamiane w CI |
| `U-07` | P1 | M | `docs:check` v2 (sekcja 4.3), walidator wymagań, test pól wrażliwych | starter z 3 stronami: `FAIL` dla trybu pełnego; sztucznie dodane `password_hash` w DTO: `FAIL` |
| `U-08` | P1 | S→M | Jedna lokalizacja dokumentów procesu (`unity-platform/docs` lub `template/docs/unity` zarządzane Copierem); usunięcie duplikatów; linki względne | 1 kopia `Unity_new_app_guide`; 0 linków `file:///c:/…` |
| `U-09` | P1 | S→M | `UNITY_PLATFORM_DIR` w `Taskfile`; skrypty `platform-up`/`register-app-tenant` przez `uv`/Python lub `Task` | `task platform:status` działa na Linux (CI) |
| `U-10` | P1 | S | Przypięcie `hatchet-lite`, `uv.lock`, ID modeli LLM; Renovate/Dependabot; `pip-audit` + `npm audit` + `trivy` blokujące | brak tagów `latest` w `compose`/Quadlet; CI pada na CRITICAL |
| `U-11` | P1 | M | `OpenPencil`: mount wielu aplikacji, `screen-map.json`, `design-tokens.json`, 48 pt, zasada jednego pisarza | nowa aplikacja otwiera swój `.op` w kontenerze bez zmiany `compose.yaml` |
| `U-12` | P1 | M→L | Testy web: `Playwright` + `ScenarioBar` (7 stanów) + `axe-core`; porównanie z `.op` | każdy `SCR` MVP ma test dla 7 stanów; 0 naruszeń `axe` poziomu serious/critical |
| `U-13` | P1 | S | `config.py` czyta `HATCHET_APP_PREFIX`, `HATCHET_WORKER_POOL`, `HATCHET_RPM_LIMIT_KEY`; `PORTAL_*` → `EXTERNAL_*` w szablonie; decyzja: izolacja przez tenant **albo** prefiks | brak stałych `re-python-pool`/`portal-global-rpm` w kodzie |
| `U-14` | P2 | L | Warstwa jakości LLM: golden set, nagrania (replay), test iniekcji, `trace_id`, budżet kosztu, przypięte modele po decyzji `OPEN-02` | regresja jakości blokuje CI; `trace_id` widoczny w workflow, LLM i SSE |
| `U-15` | P2 | M→L | F6: polityka expand/contract, backup jako zależność `deploy_stack`, `restore` + próba odtworzenia, smoke rejestracji workera, rollback schematu lub „forward-fix”; Quadlet/`pyinfra` w szablonie | `H3` zawiera wynik próby odtworzenia z ostatnich 7 dni |
| `U-16` | P2 | S | `task doctor`: preflight (Podman, `hatchet-net`, porty, token, mount `.op`, wersje z `platform.lock`) zastępuje ręczny Krok 0 | jedno polecenie, kod wyjścia ≠ 0 przy każdej niezgodności |
| `U-17` | P2 | M | PoC automatyzacji tenant + token Hatchet; zmiana domyślnego hasła przy bootstrapie | `register-app-tenant` zapisuje token do `.env` (`chmod 600` na Linux) bez kopiowania ręcznego |
| `U-18` | P2 | S | Pilnowanie rozmiaru wycinka w `slices.yaml` (budżet vs stan); podział `SL-01` | alert w `task status`, gdy `endpoints > 6` lub `screens > 3` |
| `U-19` | P2 | M | `CASE_LLM`: stabilny format pliku, layout tylko dla nowych stron, zapytania/agregaty | diff PR zmieniającego 1 węzeł ≤ 20 linii |
| `U-20` | P2 | M | Wykrywanie zmian łamiących `openapi.json` + raport `blast radius` w PR | PR z usuniętym polem: czerwony check + lista węzłów |

**Kolejność:** `U-01` → `U-03` → `U-05` → `U-04` → `U-02` → `U-06` → `U-07` → pozostałe. `U-01` i `U-05` odblokowują pomiar; bez nich pozostałe poprawki nie mają jak wykazać efektu.

## 6. Rozbieżności terminologiczne (quality check)

| # | Termin / parametr | Wariant A | Wariant B | Rekomendacja |
|---|---|---|---|---|
| 1 | Klucz limitu RPM | `portal-global-rpm` (kod, `case_llm_devops_v02.md`, README `hatchet-bundle`, skill szablonu) | `<app_prefix>:external-global-rpm` (szablon wymagań §0, §6) | jeden termin generyczny `<prefix>:external-global-rpm`; „portal” zostaje w domenie `real-estate-agent` |
| 2 | Pula workerów | `re-python-pool` (kod, 7 wystąpień) | `<app_prefix>-python-pool` → `rea-python-pool` | czytać z `HATCHET_WORKER_POOL` |
| 3 | `tenant` | tenant Hatchet (jedna aplikacja/środowisko) | tenant domenowy (`workspace_id`, RLS) | rozdzielić: `hatchet-tenant` vs `workspace` |
| 4 | Cel dotyku | `≥48×48 px/pt` (proces, AGENTS) | `44×44 pt` (`szablon-a-design.md`) | 48 pt; jednostka `pt` w `.op`, `px` w CSS |
| 5 | Ścieżka modelu | `docs/arch/<slug>.case.json` (szablon, guide, skille) | `docs/<slug>/arch/…` (`real-estate-agent`) | jedna konwencja w `copier.yml` |
| 6 | Kody stron vs ID | `P3`, `P4`, `P5` | `page-4`, `page-5`, `page-3` | ID zgodne z kodem (`page-p3`) w nowych aplikacjach |
| 7 | „Bramki” | `H1–H3` (człowiek) | „5 bramek jakości” (`F5`), `Gate 1–5` w CI, „6 bramek” w `tools/tasks/ci.yml` | nazwy: `H1–H3` (decyzyjne) i `Q1–Qn` (automatyczne), jeden spis |
| 8 | Środowiska | `DEV`, `Staging`, `Zdalny DEV` | `APP_ENV=prototype|staging|production`; stack DEV ustawia `staging` | tabela mapowania nazwa procesu ↔ `APP_ENV` |
| 9 | Wersje | przewodnik `v0.1`, proces `v0.2`, szablon wymagań `v1.0`/„Unity Blueprint v4”, `copier.yml v4`, tag `v0.1.0`, `CASE-LLM v0.2.0` | | jeden manifest wersji ekosystemu (`platform.lock`) |
| 10 | Interfejs operacyjny | `task contract:*` | `npm run export:api` / `sync:api` (`AGENTS.md`) | tylko `task` |
| 11 | Hasło/hasła domyślne vs dokument | `[NO DATA]` dla `MOD-01/02` | wartości domyślne w `config.py` | usunąć wartości domyślne lub zamknąć `OPEN-02` |

## 7. Krytyka własna i ograniczenia

* **Wykonano:** `docs:check`, render startera, `git status/log`, SHA-256, statystyki `case.json`, odczyt kodu `workflows/`, `llm/`, `infra/`, `CASE_LLM/mcp/`.
* **Nie wykonano:** `task ci`, `pytest`, `podman`, `copier copy/update`. Zatem: (a) punkt F-04.1 (interpolacja `.env` w Compose) i F-04.3 (`HEALTHCHECK` w obrazie OCI) są **hipotezami** do potwierdzenia w `U-03`; (b) zachowanie `copier` względem tagu i zmian lokalnych (F-01) nie zostało sprawdzone, a skutek zależy od `vcs_ref`; (c) liczby testów (`17/17` z dokumentów) nie zweryfikowano, policzono funkcje testowe (10).
* **Wyłączone ze źródeł:** katalogi `.*`, w tym lokalne `.agents/skills` w `real-estate-agent`; użyto ich kopii szablonowych z `MyFramework/template`. Zawartość lokalna może się różnić (git pokazuje zmiany w tych skillach).
* **Szacunki rozmiaru** `S/M/L` to założenia; brak danych historycznych czasu iteracji, co samo jest wnioskiem F-03.
* **Draft → krytyka → poprawka:** pierwsza wersja zawierała ~35 uwag; zawężono do 5 punktów P0 (każdy z dowodem w pliku i kryterium akceptacji), a uwagi o charakterze preferencji (np. nazewnictwo plików `requrements_*`, literówka w nazwie, `Hermes`-owe pozostałości usuniętego skilla) pominięto.
* **Rozstrzygnięto:** trzy otwarte decyzje (izolacja Hatchet, topologia repozytoriów, proces obowiązujący) — rekomendacje i uzasadnienie w sekcji 8.

## 8. Rekomendowane decyzje (rozstrzygnięcie otwartych punktów)

### 8.1 Izolacja Hatchet: tenant per aplikacja **i** prefiks kluczy (nie „albo")

**Decyzja:** granica izolacji = **tenant per aplikacja per środowisko**; prefiks = **konwencja nazewnicza** (klucze `RateLimit`, zdarzenia, nazwa puli). Obie reguły obowiązują, ale pełnią różne funkcje.

| Warstwa | Mechanizm | Odpowiada za |
|---|---|---|
| Bezpieczeństwo i budżet | `hatchet-tenant` (`<slug>-dev`, `<slug>-prod`) + osobny `HATCHET_CLIENT_TOKEN` | zakres tokenu, limity i concurrency per tenant, rewokacja per aplikacja, separacja UI |
| Nazewnictwo i obserwowalność | `<app_prefix>:` w kluczach/eventach, `<app_prefix>-python-pool` | czytelność logów, brak kolizji nazw, grep w metrykach |

**Dlaczego nie prefiks-only:** jeden wyciek tokenu daje dostęp do kolejek i historii uruchomień wszystkich aplikacji; `RateLimit` i `ConcurrencyExpression` są rozliczane per tenant, więc prefiks nie daje separacji budżetu ani rewokacji. **Dlaczego nie tenant-only:** nazwy puli i kluczy zlewają się w logach i metrykach; prefiks jest darmowy i już wymagany przez szablon (`app_prefix` 2–8 znaków).

**Koszt i mitygacja:** utworzenie tenanta i tokenu jest dziś ręczne (UI `:8888`); `register-app-tenant.ps1` tylko drukuje instrukcję. Do czasu `U-17` skrypt ma kończyć się błędem, gdy tenant/token nie istnieje; docelowo automatyzacja przez API Hatchet. Kod musi czytać `HATCHET_APP_PREFIX`, `HATCHET_WORKER_POOL`, `HATCHET_RPM_LIMIT_KEY` (`U-13`), a nie stałe `portal-global-rpm`/`re-python-pool`.

### 8.2 Repozytoria: monorepo platformy + osobne repozytoria aplikacji

**Decyzja:** jedno repozytorium **`unity-platform`** dla komponentów platformy i **osobne repozytoria** dla aplikacji generowanych przez Copier.

| Repozytorium | Zawartość | Cykl wydania |
|---|---|---|
| `unity-platform` (monorepo) | `CASE_LLM/`, `hatchet-bundle/`, `OpenPencil/`, `MyFramework/` (szablon), `docs/unity/`, `platform.lock`, CI platformy | tag `vX.Y.Z` całej platformy |
| `<app>` (np. `real-estate-agent`) | kod aplikacji + `docs/<slug>/` + `.copier-answers.yml` | niezależny, per aplikacja |

**Dlaczego:** komponenty platformy są wersjonowane i wydawane razem (`CASE-LLM v0.2.0`, `OpenPencil v0.8.6`, `hatchet-bundle`, szablon), więc zmiana przekrojowa (narzędzie MCP + skill + dokument + szablon) idzie w jednym PR z jednym tagiem. Aplikacje mają niezależne sekrety, wdrożenia, kontrolę dostępu i potencjalnie zespoły — Copier jest zaprojektowany dokładnie pod przepływ szablon → repozytoria pochodne z `copier update`.

**Trade-offy:** CI monorepo musi budować 4 komponenty (mitygacja: filtry ścieżek); `dist/case-llm-mcp.mjs` (3,8 MB) publikować jako artefakt wydania przypięty SHA w `platform.lock`, nie wendorować do aplikacji; bez submodułów Git (trudne dla agentów i scalania).

**Odrzucono:** jeden wielki monorepo z aplikacjami (sprzęga kadencję wydań, sekrety i dostęp) oraz w pełni osobne repozytoria komponentów platformy (to stan obecny: dryf, ścieżki `C:\…`, zdublowane dokumenty).

### 8.3 Proces: Vertical Slice F1–F6 obowiązuje, Sprint 0–5 staje się cookbookiem

**Decyzja:** procesem obowiązującym jest **Vertical Slice F1–F6 z bramkami H1–H3** (`case_llm_devops_v02.md`). `MyFramework_developer_guide_v3.md` (Sprint 0–5) degradować do **przewodnika implementacyjnego** (wzorce `CRUDRouter`, SSE, Alembic, Quadlet), bez statusu równoległego procesu.

**Dlaczego:** F1–F6 to jedyny proces spięty z `CASE-LLM`, `OpenPencil`, `Hatchet`, Reverse-Sync oraz skillami i `Taskfile`; Sprint 0–5 powstał przed integracją ekosystemu, jest przykładem jednej aplikacji (`PulseBoard`) i nie ma bramek modelu ani UX. Utrzymywanie obu odtwarza dokładnie ten dryf, który wykryła analiza (dwa zestawy bramek, dwa przepływy dokumentów).

**Co zaabsorbować z Sprint 0–5 (nie tracić wartości):**

| Element Sprint 0–5 | Miejsce w F1–F6 |
|---|---|
| Bramki bezpieczeństwa (`pip-audit`, `npm audit`, `trivy`) | bramki automatyczne `Q*` (`U-10`) |
| Migracje expand/contract, backup + próba odtworzenia, runbook, go-live | F6 (`U-15`) |
| DoD per user story | DoR/DoD per slice (F0) |
| Walking skeleton | bootstrap Dnia 0 (już istnieje) |

**Nazewnictwo:** `H1–H3` = bramki decyzyjne człowieka; `Q1–Qn` = bramki automatyczne. Jeden rejestr w `docs/unity`. To usuwa sprzeczność „5 bramek” (F5) vs „6 bramek” (`tools/tasks/ci.yml`).

### 8.4 Zweryfikowany status wdrożenia (`2026-12-10`, pełna kolejność `U-01..U-20`)

| Pozycja | Status | Zweryfikowany stan i realne braki |
|---|---|---|
| `ADR-Unity-001..003` | ✅ zapisane | `real-estate-agent/docs/unity/case_llm_devops_v02.md` §8 |
| `U-01` baseline | ⚠️ częściowo | `unity-platform` (`main`, tagi `v0.2.0..v0.2.4`, `0` dirty) i `real-estate-agent` (`refactor/hatchet-migration`, tagi `day-0`, `v0.2.0`, `1` dirty: `db.json`); oryginały z katalogu głównego **usunięte**, `CASE_LLM/dist` zbudowany, `hatchet-bundle/.env` przeniesiony, `platform.lock` zaktualizowany (SHA MCP `190504…`, SHA SPA `029517…`, digest `hatchet-lite`, `unity_platform: v0.2.4`). **Braki:** brak remote; `.copier-answers.yml` nadal `_commit: v0.1.0` i nie zawiera `app_prefix`, `include_taskfile`, `include_case_llm_mdae`, `include_oci_quadlet` (są tylko `include_docker`, `include_github_ci`, `include_agent_skills`), a `_src_path` jest ścieżką bezwzględną Windows (`C:\GitHub\…`), więc `copier update` poza tą maszyną nie zadziała; nie uruchomiono `copier update --pretend` |
| `U-02` smoke szablonu | ⚠️ częściowo | `unity-platform/MyFramework/.github/workflows/template-smoke.yml` istnieje; `check_case_docs.py` przeniesiony do `{% if include_case_llm_mdae %}tools{% endif %}/` (sprzężenie z `include_taskfile` usunięte); test szablonu `:external-global-rpm` naprawiony. **Braki:** workflow leży w `MyFramework/.github/workflows/`, a root monorepo `unity-platform` nie ma katalogu `.github/` — GitHub Actions go nie uruchomi (wymagany workflow w root lub `workflow_call`); dodatkowo testuje tylko `--defaults` (nie macierz ≥4 flag) i nie został uruchomiony (brak remote) |
| `U-03` okablowanie DEV | ⚠️ częściowo | `real-estate-agent/infra/compose.dev.yml`: `env_file` (`required: false`), `APP_ENV=prototype`, `DB_BACKEND=postgres`, worker `healthcheck: disable`; `Taskfile.yml` `dev:up` → `dev:migrate`; CRUD na PostgreSQL 16 (`create 201`, `list 200`) zweryfikowany na Podman. **Braki:** brak testu pełnego `task dev:up` E2E z `worker` + `hatchet-net` (lokalnie brak `apps/api/.env`, `HATCHET_CLIENT_TOKEN` i wyłączony `:8888`); `template/.../compose.dev.yml.jinja` nadal ma `DB_BACKEND=tinydb` |
| `U-04` Reverse-Sync | ✅ wdrożone | `import_artifact(mode="merge_page", targetPageId)` w `unity-platform/CASE_LLM/mcp/toolHandlers.ts` + `mergePage.test.ts`; `dist/case-llm-mcp.mjs` przebudowany; zaktualizowane `case_llm_mcp_guide.md`, `case_llm_devops_v02.md` i `real-estate-agent_user_guide.md`. **Uwaga:** `mergeImportedPage` zachowuje `PROCESS_ATTR_KEYS`, oznacza zniknięte węzły `status=removed` i zwraca raport, ale **zastępuje krawędzie strony krawędziami z artefaktu**; `mergePage.test.ts` używa pustych `edges`, więc zachowanie relacji nie jest pokryte testem |
| `U-05` SSoT postępu | ⚠️ częściowo | `delivery/slices.yaml` (8 wycinków: `SL-01a/b`, `SL-02..07`), `slices.schema.json`, `tools/status.py`, `tools/gate.py` (`task gate:approve`), `docs/STATUS.md` (`task status:check` PASS); z `requrements_real-estate-agent_for_unity_app.md` §9.1 i `case_llm_devops_v02.md` §6.2 usunięto ręczne kolumny statusu i wyrównano `SL-01a/b` z odesłaniem do `slices.yaml`. **Brak:** automatyczna projekcja `slices.yaml` → `*.case.json` |
| `U-06` CI DB + RLS | ⚠️ częściowo | `U-06a` + `SL-01` F4a wdrożone: serwisy CI PostgreSQL 16 + Redis 7, `alembic/` + `0001_identity_core.py`, modele ORM + `AsyncSQLAlchemyRepository` (z koercją JSON→UUID/datetime/Decimal) + `workspace_session` RLS (`set_config`), markery `uc`/`nfr`, `N5` PASS na PostgreSQL 16, `N7` partial (brak `/auth/register`). **Braki (`U-06b`):** `trace_check` (markery `pytest` ↔ `case.json` `test_ids` ↔ `slices.yaml`), pełne `N7` (po `SL-01` F4b), `N6` (po `SL-06`) |
| `U-07` bramki analizy | ⚠️ częściowo | `tools/check_requirements.py` (`UC=9, FN=12, BR=12, SCR=15, N=5, OPEN=3`, duplikaty, referencje `slices.yaml`), `tools/check_sensitive_fields.py` (`0` wycieków), `--strict-structure` w `tools/check_case_docs.py` i w kopii szablonu (wszystkie bramki PASS). **Braki:** obie kopie **nie są identyczne** (`real-estate-agent` 9119 B, szablon 8770 B; inny argparse i docstring, wersja w szablonie wymaga pozycyjnego `case_file`), `check_case_docs.py` nadal sprawdza `Dlaczego/Co` składniowo (`"Co" in pdesc`), nadal dwie implementacje Tarjana (Python vs TS) |
| `U-08` monorepo | ⚠️ częściowo | `unity-platform` utworzone przez `git subtree` (`CASE_LLM`, `hatchet-bundle`, `OpenPencil`, `MyFramework`), ścieżki przepisane, oryginały z katalogu głównego usunięte. **Braki (`U-08b`):** `docs/unity/` nadal w `real-estate-agent`, `Unity_new_app_guide_v01.md` nadal zdublowany (`unity-platform/MyFramework/` vs `real-estate-agent/docs/unity/`), linki `file:///c:/…` pozostały |
| `U-09` przenośność | ✅ zaakceptowane | `UNITY_PLATFORM_DIR` sparametryzowany w `Taskfile.yml`; Windows-only dla `platform:up` zaakceptowane; `tools/doctor.py` stanowi wieloplatformową ścieżkę statusu (`platform_up.py` tylko przy wymogu Linux DEV) |
| `U-10` wersje/skany | ✅ wdrożone | `hatchet-lite` przypięty digestem `sha256:6704fc99…` w `compose.yaml`, `.env.template`, README, Quadlet i `platform.lock`; `apps/api/uv.lock`, `renovate.json` (RE + MF), Trivy blokujący w `MyFramework/tools/tasks/ci.yml`, `task security:check` + Gate 9 (`pip-audit` + `npm audit --omit=dev --audit-level=high`, PASS) w `real-estate-agent`, usunięte domyślne modele w `config.py` |
| `U-11` UX tokeny | ⚠️ częściowo | jawne mounty per app w `unity-platform/OpenPencil/compose.yaml` (`real-estate-agent` legacy root), `OpenPencil/screen-map.json` (7 stanów), `OpenPencil/templates/design-tokens.json`, cel dotyku `48 × 48 pt` w `szablon-a-design.md`. **Braki:** brak walidacji `screen-map.json` w CI (trasy SvelteKit + `operationId` vs `openapi.json`) i brak wpięcia `design-tokens.json` do Tabler/generatora (`generate_szablon_a.mjs` czyta tylko `szablon-a-params.json`) |
| `U-12` testy web | ❌ nie wdrożone | `apps/web` nadal bez testów (`Playwright`, `axe-core`, 7 stanów UX, porównanie z `.op`) |
| `U-13` prefiks w kodzie | ⚠️ częściowo | `real-estate-agent`, szablon (`config.py.jinja`, `hatchet_client.py.jinja`, `worker_main.py.jinja`, `test_workflows_contracts.py.jinja`, skill `myframework-hatchet-bridge`) oraz `hatchet-bundle` (`register-app-tenant.ps1`, `README.md`) spójne na `external-global-rpm` i `EXTERNAL_GLOBAL_RPM_LIMIT`; `0` pozostałości `portal-global-rpm` w kodzie platformy. **Braki:** stała `re-python-pool` nadal w `MyFramework/tools/infra/quadlet/worker@.container` (`Description`), w `real-estate-agent/apps/api/src/real_estate_agent/workflows/worker_main.py` (docstring) oraz w prozie `P5` pliku `*.case.json`; kryterium „brak stałych `re-python-pool`” nie spełnione |
| `U-14` jakość LLM | ⚠️ częściowo | `OPEN-02` zamknięte (`MOD-01=openai/gpt-4o-mini`, `MOD-02=anthropic/claude-3-5-haiku-20241022`), `trace_id` w `StrictInput`, golden set + replay schematu (`test_llm_golden.py`), pole `llm_budget_usd_per_workspace` (RE + szablon). **Braki:** egzekwowanie budżetu, live eval LLM, test iniekcji, propagacja `trace_id` do logów/SSE |
| `U-15` F6 hardening | ⚠️ częściowo | bramka świeżego backupu `<24h` i worker smoke w `deploy_stack.py`, `restore_drill.py` + `vps:restore-drill`, polityka expand/contract w `case_llm_devops_v02.md`. **Braki:** wykonanie restore drill na OCI; pełne Quadlet/`pyinfra` nadal w `MyFramework/tools/infra/` zamiast w `MyFramework/template` (`include_oci_quadlet` generuje tylko `worker@.container.jinja`); polityka rollbacku schematu |
| `U-16` doctor | ✅ wdrożone | `tools/doctor.py` + `task doctor` (narzędzia, `hatchet-net`, porty, `.env`/token, `platform.lock`, pin digestu `hatchet-lite`, mount OpenPencil). Drobny brak: nie weryfikuje SHA-256 `case-llm-mcp.mjs` z `platform.lock`. Powtórzony przebieg: `3 required failure(s)` (`:8888`, `apps/api/.env`, `HATCHET_CLIENT_TOKEN`) + `WARN` dla portu `3100` (OpenPencil) |
| `U-17` tenant/token | ⚠️ częściowo | `register-app-tenant.ps1` fail-fast przy braku `hatchet-net`. **Braki:** PoC API Hatchet (tworzenie tenanta/tokenu) i automatyzacja zmiany domyślnego hasła |
| `U-18` budżet wycinka | ✅ wdrożone | `SL-01` → `SL-01a` (4 endpointy) + `SL-01b` (3); `status.py --check --strict` aktywny w `Taskfile.yml` i `.github/workflows/ci.yml` (PASS) |
| `U-19` stabilny JSON | ⚠️ częściowo | sortowanie kluczy w `serializeDocumentToJson` (`sortJsonKeys`) + test `stableJson.test.ts`; `apply_patch` ma `autoLayout` `default: false`. **Braki:** `import_artifact` ma `autoLayout` `default: true` i uruchamia ELK na importowanych węzłach przed scaleniem (także w `merge_page`), więc „tylko nowe strony” nie jest wyegzekwowane; brak narzędzia MCP do zapytań/agregatów po atrybutach |
| `U-20` breaking changes | ⚠️ częściowo | `tools/openapi_diff.py` + `task contract:diff` + Gate 8 (`fetch-depth: 0`) + mapowanie `BLAST` (`operationId → węzeł P4`). **Braki:** pełny traversal `analyze_blast_radius` i komentarz na PR; przy braku `origin/main` `task contract:diff` wypisuje `base ref 'origin/main' unavailable; skipping` i kończy się kodem `0` (fail-open, nie fail-closed) |

## 9. Status: co pozostało (zweryfikowane `2026-12-10`)

### 9.1 Otwarte pozycje wymagające decyzji, środowiska lub kolejnego wycinka

| ID | Pozostało | Blokada |
|---|---|---|
| `U-01` | remote + push; aktualizacja `.copier-answers.yml` (`_commit`, `app_prefix`, flagi `include_*`) i zamiana bezwzględnego `_src_path` na URL/ścieżkę przenośną; `copier update --pretend` | brak URL remote |
| `U-02` | przeniesienie `template-smoke` do root `.github/workflows` (obecnie `MyFramework/.github/…` — GitHub Actions go nie widzi), uruchomienie w CI + macierz ≥4 kombinacji flag | workflow poza root repo; brak remote/CI |
| `U-03` | pełny smoke `task dev:up` z `worker` + `hatchet-net`; `DB_BACKEND=postgres` w szablonie | brak `apps/api/.env` + `HATCHET_CLIENT_TOKEN` + uruchomionego `:8888` |
| `U-05` | projekcja `slices.yaml` → `*.case.json` | decyzja o formacie nadpisywania atrybutów |
| `U-06b` | `trace_check` (markery `pytest` ↔ `case.json` ↔ `slices.yaml`), pełne `N7` + `N6` | `SL-01` F4b (endpointy auth), `SL-06` |
| `U-07` | semantyczne sprawdzenie `Dlaczego/Co`, ujednolicenie dwóch kopii `check_case_docs.py` (9119 B vs 8770 B) i jedna implementacja Tarjana (TS zamiast duplikatu Python) | publikacja artefaktu `CASE_LLM` |
| `U-08b` | przeniesienie `docs/unity/` do `unity-platform`, usunięcie duplikatu przewodnika i linków `file:///c:/…` | decyzja o ścieżkach czytanych przez agentów |
| `U-11` | walidacja `screen-map.json` w CI + wpięcie `design-tokens.json` do Tabler/generatora | po ekranach `SL-01a` |
| `U-12` | `Playwright` + `axe-core` + 7 stanów UX + visual regression vs `.op` | `npm install` + przeglądarki |
| `U-13` | usunięcie stałej `re-python-pool` z `worker@.container` (`Description`) i `worker_main.py` (docstring); decyzja, czy proza `P5` w `*.case.json` też ma być generyczna | brak blokady technicznej |
| `U-14` | egzekwowanie budżetu kosztu, live eval LLM, test iniekcji, propagacja `trace_id` do SSE | klucze/budżet live LLM + `SL-03` |
| `U-15` | restore drill na OCI; pełne Quadlet/`pyinfra` w `MyFramework/template`; polityka rollbacku schematu | host OCI + porządki szablonu |
| `U-16` | weryfikacja SHA-256 `case-llm-mcp.mjs` względem `platform.lock` w `doctor.py` | brak blokady technicznej |
| `U-17` | automatyzacja tenant/token przez API Hatchet + zmiana domyślnego hasła | brak potwierdzonych endpointów API Hatchet |
| `U-19` | `autoLayout` tylko dla nowych stron + zapytania/agregaty MCP po atrybutach | rozwój `CASE_LLM` |
| `U-20` | traversal `analyze_blast_radius` + komentarz na PR; fail-closed zamiast `skipping` przy braku `origin/main` | remote/PR + integracja MCP |

### 9.2 Zweryfikowany wynik bramek (`2026-12-10`, weryfikacja #2)

| Bramka / Komponent | Wynik |
|---|---|
| `real-estate-agent`: `task docs:check` (`--strict-structure`) | `PASS` (7 stron, 152 węzły, `activePageId=page-0`, 0 cykli, 0 `doc_ref`, 100% Why/What) |
| `real-estate-agent`: `task requirements:check` | `PASS` (8 wycinków; `UC=9`, `FN=12`, `BR=12`, `SCR=15`, `N=5`, `OPEN=3`) |
| `real-estate-agent`: `task sensitive:check` | `PASS` (`0` pól wrażliwych w schematach `openapi.json`) |
| `real-estate-agent`: `task status:check` (`--strict`) | `PASS` (`docs/STATUS.md` aktualny, `0` naruszeń budżetu; `6` ostrzeżeń: `OPEN-01`/`OPEN-03` i `H1 pending` dla `SL-01a`) |
| `real-estate-agent`: `task security:check` | `PASS` (`pip-audit`: `0` podatności; `npm audit --omit=dev --audit-level=high`: `0` podatności) |
| `real-estate-agent`: `pytest` | `PASS` — `21 passed, 1 skipped` (`test_rls.py` bez `DATABASE_URL`) |
| `real-estate-agent`: `ruff check .` (`apps/api`) | `PASS` — po `ruff check --fix .` (`6` auto-fixów: `env.py:7 I001`, `versions/0001_identity_core.py:9 I001 + UP035`, `:15/:16/:17 UP007`); wersja `ruff==0.17.6` przypięta w `apps/api/pyproject.toml` i `apps/api/uv.lock` (koniec dryfu `>=0.8.0`) |
| `real-estate-agent`: `task ci` | `PASS` — pełny przebieg po naprawie `ruff` (`test:api`, `contract:check`, `test:web`, `docs:check`, `requirements:check`, `sensitive:check`, `status:check`, `security:check`) |
| `real-estate-agent`: `task doctor` | `FAIL (3)`: `:8888` zamknięty, brak `apps/api/.env`, pusty `HATCHET_CLIENT_TOKEN`; `WARN`: port `3100` (OpenPencil) zamknięty; pozostałe `PASS` (w tym `hatchet-net`, digest pin `hatchet-lite`, mount OpenPencil, brak weryfikacji SHA-256 bundla MCP) |
| `real-estate-agent`: `task contract:diff` | `SKIP` — `base ref 'origin/main' unavailable; skipping`, kod wyjścia `0` (brak remote) |
| `unity-platform/CASE_LLM` | `98 passed` (8 plików, w tym `mergePage.test.ts` i `stableJson.test.ts`), `dist/case-llm-mcp.mjs` zbudowany (`SHA-256: 190504ab…`, `3 788 318 B`) |

### 9.3 Kolejność

1. `U-01` remote + `U-02` CI (workflow do root `.github/workflows`).
2. `SL-01` F4b → `U-06b` (`N7` + `trace_check`) i pełny smoke `U-03` (`task dev:up`).
3. `U-12` testy web + `U-11` walidacja `screen-map.json`.
4. `U-14` budżet/live eval, `U-17` API PoC, `U-08b` konsolidacja `docs/unity/`, `U-15` restore drill na OCI, `U-13` docstringi/Quadlet.

### 9.4 Dziennik weryfikacji #2 (`2026-12-10`) — co uruchomiono i co to zmieniło

| Sprawdzenie | Wynik wykonania | Wpływ na dokument |
|---|---|---|
| `git -C unity-platform status/log/tag/remote` | `main`, `0` dirty, tagi `v0.2.0..v0.2.4`, **brak remote** | §8.4 `U-01` bez zmian poza precyzją `.copier-answers.yml` |
| `git -C real-estate-agent status/log/tag/remote` | `refactor/hatchet-migration`, `?? db.json`, tagi `day-0`, `v0.2.0`, **brak remote** | zgodne z §8.4 |
| `task docs:check` | `PASS` (7/152/`page-0`/0 cykli/100%) | bez zmian |
| `task requirements:check` / `sensitive:check` | `PASS` / `PASS` | bez zmian |
| `task status:check --strict` | `PASS`, `6` ostrzeżeń | uzupełniono liczbę ostrzeżeń |
| `task security:check` | `PASS` (0 podatności w obu audytach) | bez zmian |
| `pytest -q` + `ruff check .` | `21 passed, 1 skipped` / `FAIL` `6` błędów w `alembic/` → **naprawione** `ruff check --fix .`, ponowny `ruff` `PASS`, `task ci` `PASS` | **korekta TL;DR i §9.2**; kod `apps/api/alembic/**` poprawiony |
| `task doctor` | `FAIL (3)` + `WARN` `3100` | doprecyzowano §8.4 `U-16` i §9.2 |
| `task contract:diff` | `SKIP`, exit `0` | dopisano fail-open w `U-20` |
| `npx vitest run` w `CASE_LLM` | `98 passed` (8 plików) | potwierdzono §9.2 |
| odczyt `copier.yml`, `template-smoke.yml`, `template/**` | workflow w `MyFramework/.github/` (root bez `.github/`); szablon `DB_BACKEND=tinydb`; `include_oci_quadlet` → tylko `worker@.container.jinja` | **nowe znalezisko w `U-02`** |
| porównanie obu `check_case_docs.py` | 9119 B vs 8770 B, różne `argparse`/docstring | **korekta `U-07`** (kopie nie są zsynchronizowane) |
| `rg "re-python-pool"` w kodzie | `worker@.container:2`, `worker_main.py:1`, proza `P5` w `.case.json` | **degradacja `U-13` z ✅ na ⚠️** |
| `rg "file:///c:"` / `_space_Hermes` | `127` wystąpień `file:///c:/…` poza tym dokumentem (`+5` w tym dokumencie), w tym `14` odwołań do nieistniejącego `C:\GitHub\_space_Hermes\real-estate-pwa-mockups\…` | potwierdzono `U-08b` (linki martwe, nie tylko bezwzględne) |
| `rg "design-tokens"` w kodzie | brak konsumenta w `generate_szablon_a.mjs` ani w `apps/web` | potwierdzono brak wpięcia `U-11` |
| `apps/web` (`package.json`, katalogi) | brak `test`, `vitest`, `playwright`, `axe`, brak katalogu testów | potwierdzono `U-12` ❌ |

## Źródła

* `unity-platform/MyFramework/Unity_new_app_guide_v01.md`, `unity-platform/MyFramework/copier.yml`, `unity-platform/MyFramework/README.md`, `unity-platform/MyFramework/MyFramework_user_guide_v3.md`, `unity-platform/MyFramework/MyFramework_developer_guide_v3.md`
* `unity-platform/MyFramework/template/**` (`Taskfile`, `ci.yml.jinja`, `compose.dev.yml.jinja`, skille `*.jinja`, `AGENTS.md.jinja`, starter `*.case.json.jinja`), `unity-platform/MyFramework/tools/**` (`Taskfile.yml`, `tasks/*.yml`, `infra/pyinfra/*`, `infra/quadlet/*`), `unity-platform/MyFramework/.github/workflows/template-smoke.yml`
* `real-estate-agent/docs/unity/*` (`case_llm_devops_v02.md`, `requrements_template_for_unity_app.md`, `unity_new_app_guide_v01.md`), `real-estate-agent/docs/real-estate-agent/*` (wymagania, podręcznik, `real-estate-agent.case.json`), `real-estate-agent/docs/STATUS.md`, `real-estate-agent/delivery/*`
* `real-estate-agent/{AGENTS.md,Taskfile.yml,.agentignore,.copier-answers.yml,.github/workflows/ci.yml,platform.lock,renovate.json,tools/*,infra/*,apps/api/**,apps/web/**,OpenPencil/**}` — w tym `apps/api/pyproject.toml` (konfiguracja `ruff`, brak przypięcia wersji), `apps/api/uv.lock`, `apps/api/alembic/**`, `OpenPencil/templates/design-tokens.json`
* `unity-platform/hatchet-bundle/{README.md,compose.yaml,.env.template,scripts/*.ps1,tailscale/serve.json}` (zawartość `.env` sprawdzono wyłącznie pod kątem obecności i domyślnego hasła w baseline)
* `unity-platform/CASE_LLM/{case_llm_mcp_guide.md,package.json,mcp/toolHandlers.ts,src/codecs/jsonCodec.ts,tests/unit/*}`, `unity-platform/OpenPencil/{compose.yaml,user_openpencil_guide.md}`
