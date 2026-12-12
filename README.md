# Real Estate Agent

Mobile-First PWA for Polish real-estate monitoring on MyFramework and Hatchet

Wygenerowano z szablonu **MyFramework (Copier)** — architektura **Contract-First (OpenAPI 3.1)** z bezinwazyjnym przejściem od prototypu UX (`TinyDBRepository` + `ScenarioMiddleware`) do produkcji (`AsyncSQLAlchemyRepository` + PostgreSQL + Alembic + Schemathesis) oraz publicznym frontendem **SvelteKit (Svelte 5) + Tabler 1.7.5 + `@hey-api/openapi-ts` + `@tanstack/svelte-query`**.

---

## 1. Szybki start — Tryb Prototypowania UX (Dzień 0)

### Backend (`apps/api` — Python 3.11+ / `uv`)

```powershell
cd apps/api
uv venv
.\.venv\Scripts\Activate.ps1
uv pip install -e ".[prototype,dev]"
copy .env.example .env
uvicorn real_estate_agent.main:app --reload --port 8000
```

* Swagger UI: `http://localhost:8000/docs`
* Kontrakt OpenAPI 3.1: `http://localhost:8000/openapi.json`
* Strumień SSE w czasie rzeczywistym: `http://localhost:8000/items/events` (`text/event-stream`, obsługa `Last-Event-ID`)

### Frontend (`apps/web` — SvelteKit + Tabler 1.7.5)

```powershell
cd apps/web
npm install
copy .env.example .env
npm run dev
```

* Aplikacja lokalna: `http://localhost:5173`
* **PWA i Mobile UX:** projekt zawiera `static/manifest.webmanifest` (`display: standalone`), ikony (`icon.svg`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png`), `viewport-fit=cover` + `env(safe-area-inset-bottom)` oraz natywny `src/service-worker.ts` (precache statyczny z jawnym pominięciem `/api/*` i strumieni SSE `text/event-stream`). Na ekranach `<768px` tabele przełączają się na `.list-group`, a modale formularzy na `.modal-fullscreen-sm-down`.
* W trybie `DEV` w lewym dolnym rogu aktywny jest pasek **UX Scenario Bar** sterujący nagłówkami `X-Proto-*` (`normal`, `slow`, `empty`, `422`, `409`, `401`, `500`, motyw `Light/Dark`). W buildzie produkcyjnym jest całkowicie usuwany przez Vite (`import.meta.env.DEV`).

### Eksport kontraktu OpenAPI 3.1 i synchronizacja klienta TypeScript

Po każdej zmianie modeli Pydantic w `apps/api/src/real_estate_agent/schemas/` uruchom z katalogu głównego:

```powershell
npm run export:api   # eksportuje deterministyczny openapi.json (tools/export_openapi.py)
npm run sync:api     # generuje SDK TypeScript do apps/web/src/client/
# lub: task contract:check
```

---

## 2. Testy, bramki CI i dokumentacja projektu

```powershell
task ci   # contract:check -> test:api (ruff + pytest + Schemathesis) -> test:web (check + build)
task dev:up   # lokalny stos DEV (postgres, redis, api, worker, web, caddy na hatchet-net)
```

### Kluczowa dokumentacja (SSoT)

* `real-estate-agent/AGENTS.md` — hierarchia SSoT i szybka referencja komend.
* **Dokumentacja `real-estate-agent` (`docs/real-estate-agent/`):**
  * `real-estate-agent/docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md` — jedyna skonsolidowana specyfikacja wymagań MVP, architektury v2, `Hatchet`, `real-estate-ui` (`R0.1–R4.6`, `A1.1–A1.3`, `S1–S5`) i planu wycinków `SL-01..SL-07`.
  * `real-estate-agent/docs/real-estate-agent/arch/real-estate-agent.case.json` — 7-stronicowy model `CASE-LLM` (`P0–P6`, format `Dlaczego / Co`).
  * `real-estate-agent/docs/real-estate-agent/real-estate-agent_user_guide.md` — podręcznik obsługi `CASE-LLM`, `OpenPencil`, `MyFramework`, `Hatchet` (`hatchet-bundle`), `Podman`/`OCI`.
* **Dokumentacja ogólna Unity / MDAE (`../unity-platform/docs/unity/`):**
  * [README.md](../unity-platform/docs/unity/README.md) — spis dokumentów, hierarchia pierwszeństwa i reguły utrzymania.
  * [unity_adr_register.md](../unity-platform/docs/unity/unity_adr_register.md) — rejestr decyzji architektonicznych (`ADR-Unity-000..008`).
  * [unity_process_standard.md](../unity-platform/docs/unity/unity_process_standard.md) — standard procesu DevOps / MDAE (`v0.3`, `F1–F6`, `H1–H3`, `Q1–Q18`).
  * [unity_platform_reference.md](../unity-platform/docs/unity/unity_platform_reference.md) — komponenty, warstwowy SSoT, mapa `P0–P6`, komendy, topologia i limity zasobów.
  * [unity_new_app_guide.md](../unity-platform/docs/unity/unity_new_app_guide.md) — przewodnik startu nowej aplikacji Unity (`v0.2`, Kroki `0–6`).
  * [requrements_template_for_unity_app.md](../unity-platform/docs/unity/requrements_template_for_unity_app.md) — uniwersalny szablon wejściowy wymagań (`v1.1`).

### Skille projektu (`.agents/skills/`)

* `mdae-vertical-slice-devops` — orkiestracja pętli E2E Vertical Slice (`F1–F6`, bramki `H1–H3`).
* `case-llm-mdae-sync` — synchronizacja, analiza wpływu i diagnostyka `docs/real-estate-agent/arch/real-estate-agent.case.json`.
* `real-estate-ssot-guard` — kontrola spójności artefaktów SSoT.
* `myfastapi` — konwencje `CRUDRouter`, `ScenarioMiddleware`, `EventBroker` (SSE), `CRUDRepository` i PostgreSQL.
* `myframework-hatchet-bridge` — kontrakt `apps/api` + `worker` ↔ `hatchet-bundle` po sieci `hatchet-net` oraz brama `Instructor + LiteLLM Router`.
* `openpencil-svelte-tabler` — tłumaczenie makiet `.op` (Szablon A + `/admin`) na SvelteKit 2 + Tabler 1.7.5.
* `tabler` — lokalna dokumentacja Tabler 1.7.5 i mapowanie OpenAPI 3.1 na komponenty SvelteKit.


---

## 3. Ścieżka produkcyjna (Zero przepisywania UI i routingu)

1. **Backend:** zainstaluj grupę produkcyjną `uv pip install -e ".[postgres]"` (bez `tinydb`), ustaw `APP_ENV=production`, `DB_BACKEND=postgres` oraz `DATABASE_URL=postgresql+asyncpg://...`, podepnij modele SQLAlchemy 2.0 pod `AsyncSQLAlchemyRepository` i skonfiguruj migracje Alembic.
2. **Kontrakt:** uruchom `pytest tests/test_contract.py` (**Schemathesis**) w CI — weryfikuje 100% zgodności produkcji z kontraktem OpenAPI 3.1.
3. **Frontend:** ustaw `VITE_API_BASE_URL` na docelowy adres API, podmień docelowe ikony marki w `apps/web/static/` (`icon.svg`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png`) i zbuduj paczkę produkcyjną (`npm run build`).
4. **Aktualizacja ze źródłowego szablonu:** uruchom `uvx copier update` w katalogu głównym projektu.
