# `unity-platform` — alternatywy i porównanie

## ⚡ TL;DR

`unity-platform` to **Layered SSoT + Vertical Slice + 3 bramki człowieka (`H1–H3`)**: wzorzec procesu, a nie pojedyncze narzędzie. Żadna znaleziona platforma nie pokrywa wszystkich warstw naraz. Najbliższe są stosy złożone z: **GitHub Spec Kit / OpenSpec** (wymagania) + **Structurizr (C4) MCP** (model architektury) + **Penpot / Figma MCP** (UX) + **Hatchet / Temporal** (orkiestracja) + **Copier / Backstage** (scaffolding). Najmniejszy zestaw zachowujący kontrolę: zostaw `Copier` + `Hatchet` + kontrakt `Pydantic → OpenAPI`, a własne `CASE_LLM` i `OpenPencil` zastąp standardowymi narzędziami (§6).

---

## 1. Założenia i rozbieżność źródeł

| # | Kwestia | Decyzja przyjęta w dokumencie |
|---|---|---|
| Z1 | Prompt mówi: „tylko udostępnione katalogi, bez źródeł zewnętrznych”, a zadanie: „szukaj głęboko w Internecie”. | **Katalogi lokalne** = jedyne źródło faktów o `unity-platform`. **Internet** = jedyne źródło faktów o alternatywach. Nie mieszam obu. |
| Z2 | Wyniki wyszukiwania to streszczenia wtórne (blogi, fora, strony producentów); część to linki przekierowujące. | Traktuję je jako **niezweryfikowane**. Oceny „Pros/Cons” alternatyw są oznaczone jako wynik wyszukiwania, nie testu. |
| Z3 | „Głęboka analiza” obejmuje 8 zapytań w 5 kategoriach (§2). | Brak benchmarków własnych; wnioski jakościowe. |

---

## 2. Czym jest `unity-platform` (stan z repozytorium)

**Źródła:** `unity-platform/README.md`, `copier.yml`, `hatchet-bundle/README.md`, `CASE_LLM/case_llm_mcp_guide.md`, `MyFramework/Unity_new_app_guide_v01.md`, `../unity-platform/docs/unity/case_llm_devops_v02.md`.

| Warstwa | Komponent | Rola |
|---|---|---|
| Scaffolding | `MyFramework` (`Copier ≥ 9`, flagi `include_*`) | Generuje repo aplikacji; `copier update` propaguje poprawki szablonu |
| Wymagania | `requrements_<slug>_for_unity_app.md` (sekcje `0–9`, `Dlaczego / Co`, `[NO DATA]`) | Jeden dokument wejściowy zamiast FRD + architektury + UX + backlogu |
| Model HLD | `CASE_LLM` (SPA + serwer MCP `case-llm`, `*.case.json`, `P0–P6`) | `apply_patch` + `expectedRevision` (SHA-256), `run_diagnostics` (Tarjan SCC), `analyze_blast_radius`, `export_view(llm_context)` |
| UX | `OpenPencil` (`*.op`, MCP `openpencil-live`) | Makieta, `lint_document`, zrzuty Light/Dark |
| Kontrakt | `Pydantic v2 StrictModel → OpenAPI 3.1 → @hey-api/openapi-ts` | Wykonywalny SSoT API, test `Schemathesis` |
| Orkiestracja | `hatchet-bundle` (`hatchet-lite`, `hatchet-postgres`, `hatchet-net`) + `Instructor` + `LiteLLM Router` | Workflowy, `RateLimit ≤15 RPM`, failover `MOD-01 → MOD-02`, multi-app przez tenanty |
| Wdrożenie | `Podman Compose` → `Quadlet` + `pyinfra` (OCI ARM64) | DEV → OCI |
| Kontrola | `delivery/slices.yaml`, `task ci`, `task docs:check`, bramki `H1–H3` | Człowiek zatwierdza HLD, UX, migrację |

```mermaid
flowchart LR
    Req["requrements_slug_for_unity_app.md"] --> Case["CASE_LLM: *.case.json P0-P6 (MCP case-llm)"]
    Case -->|"H1 APPROVE"| Pencil["OpenPencil: *.op (MCP openpencil-live)"]
    Pencil -->|"H2 APPROVE"| Contract["Pydantic StrictModel to OpenAPI 3.1 to TS SDK"]
    Contract --> Impl["FastAPI + SvelteKit + Hatchet workflows + LLM gateway"]
    Impl --> Ci["task ci: contract:check, pytest, Schemathesis, svelte-check, docs:check"]
    Ci -->|"Reverse-Sync"| Case
    Ci -->|"H3 APPROVE"| Oci["Podman Quadlet + pyinfra (DEV / OCI)"]
    Copier["MyFramework (Copier)"] -.->|"copier copy / update"| Impl
    Hatchet["hatchet-bundle (hatchet-net)"] <-->|"gRPC :7077"| Impl
```

---

## 3. Mapa alternatyw per warstwa

| Warstwa `unity-platform` | Alternatywy (wynik wyszukiwania) | Typ |
|---|---|---|
| Proces / wymagania → kod | **GitHub Spec Kit**, **Kiro**, **OpenSpec**, **BMAD-METHOD** | Spec-Driven Development (SDD) |
| Model HLD (`CASE_LLM`) | **Structurizr** (DSL, C4) + serwery MCP dla Structurizr; Mermaid | Architecture-as-Code |
| UX (`OpenPencil`) | **Penpot MCP** (open source, CSS Grid/Flexbox), **Figma MCP** (Dev Mode, Code Connect) | Design-as-Code |
| Orkiestracja (`Hatchet`) | **Temporal**, **Inngest**, **Restate**, **Prefect** | Durable execution |
| Agenci / LLM gateway | **LangGraph Platform**, **Mastra**, **Pydantic AI**, **Dify**, **Langflow** | Frameworki agentowe |
| Scaffolding (`Copier`) | **Backstage Software Templates**, **Cookiecutter** | Platform engineering |
| Szybki prototyp | **Lovable**, **Bolt.new**, **v0**, **Replit Agent** | Prototype-first |
| Backend/Full-stack z kontraktem | **Encore**, **Wasp**, **Supabase** | Framework / BaaS |
| Wykonawca kodu | **Cursor**, **Claude Code** | Agent kodujący |

---

## 4. Najciekawsze opcje (kompletne stosy)

### Opcja A — SDD + Architecture/Design-as-Code (modułowa, otwarta)

`GitHub Spec Kit` (constitution → spec → plan → tasks) **lub** `OpenSpec` (delty dla brownfield) + `Structurizr` z MCP + `Penpot MCP` + `Temporal`/`Hatchet` + `Copier`.

```mermaid
flowchart LR
    Spec["Spec Kit / OpenSpec: constitution, spec, plan, tasks (Markdown w repo)"] --> Dsl["Structurizr DSL: model C4 w Git (MCP waliduje)"]
    Dsl --> Design["Penpot MCP: tokeny, layout CSS Grid/Flex"]
    Design --> Agent["Cursor / Claude Code (agent kodujący)"]
    Agent --> Code["FastAPI + OpenAPI + SDK"]
    Code --> Ci["CI: testy kontraktowe"]
    Ci --> Pr["Pull Request: bramka człowieka"]
    Pr -->|"merge"| Deploy["Deploy"]
    Dsl -.->|"patch DSL po zmianie kodu"| Agent
    Code <--> Wf["Temporal / Hatchet"]
```

| Pros | Cons |
|---|---|
| Każdy element wymienny; brak własnego kodu narzędziowego do utrzymania | Brak jednego `*.case.json` z diagnostyką SCC / SPOF i `blast radius` (Structurizr: model + widoki, walidacja parsera) |
| Spec Kit jest agent-agnostyczny; OpenSpec ma minimalną ceremonię | Brak natywnych bramek `H1–H3` — trzeba je zamodelować jako PR/review + CI |
| Penpot: open source, self-hosted, layout zgodny z CSS | Wielość narzędzi (5–6) vs 4 w `unity-platform`; sklejka na Tobie |
| Duża społeczność, mniejszy bus-factor niż prywatne `CASE_LLM` | Spec Kit narzuca stały przepływ — sztywny przy drobnych poprawkach |

### Opcja B — Kiro (zintegrowane IDE SDD)

`requirements.md` (notacja EARS) → `design.md` → `tasks.md` w jednym IDE.

| Pros | Cons |
|---|---|
| Najniższy próg wejścia; wszystko w jednym narzędziu | **Vendor/IDE lock-in** (wg wyników: powiązany z własnym IDE, ekosystem AWS) |
| Wymagania w EARS → testowalne | Brak modelu architektury z diagnostyką grafu, brak UX i orkiestracji |
| | Gorsza kontrola nad kontekstem LLM niż `export_view(llm_context)` |

### Opcja C — Prototype-first: Lovable / Bolt / v0 / Replit → Cursor / Claude Code

| Pros | Cons |
|---|---|
| Najszybsze `0 → demo` (minuty); domyślnie React + Supabase | **Prototype-to-production cliff**: refaktoryzacja auth, env, ograniczeń DB po eksporcie |
| Dobre do walidacji UX z interesariuszami | Brak SSoT; ryzyko dryftu i regresji przy kolejnych promptach |
| Eksport do GitHub | Brak bramek, modelu HLD, orkiestracji agentów |

### Opcja D — Framework z kontraktem: Encore / Wasp + Supabase

| Pros | Cons |
|---|---|
| Encore: infrastruktura wyprowadzana z kodu, tracing, błędy w czasie kompilacji (szybka pętla zwrotna dla agenta) | Encore: TypeScript/Go — **zmiana języka** względem Python/FastAPI |
| Wasp: deklaratywna konfiguracja (auth, routing, joby) — mało boilerplate | Wasp: React + Node/Prisma, nie FastAPI/Svelte |
| Supabase: Postgres, auth, API „z pudełka”, integracja z narzędziami prototypowymi | Brak warstwy HLD, wymagań i procesu bramek; orkiestracja agentów poza zakresem |

### Opcja E — Low-code agentowe: Dify / Langflow

| Pros | Cons |
|---|---|
| Wizualna kanwa, gotowe RAG, dashboard, eval (Dify) | Logika w UI, nie w Git → słabsza kontrola wersji i review |
| Szybki prototyp przepływów agentowych | Nie obejmuje UX aplikacji, kontraktu API, procesu DevOps |
| | Langflow: głównie prototypowanie (wg wyników: ograniczone eval) |

---

## 5. Porównanie warstwa po warstwie

### 5.1 Orkiestracja: `Hatchet` vs alternatywy

| Silnik | Model | Mocna strona | Słabość | Wniosek dla `unity-platform` |
|---|---|---|---|---|
| **Hatchet** (obecny) | Kolejka zadań + workflowy, współbieżność, routing | Limity współbieżności i `RateLimit` pod dostawców LLM; wspólna instancja multi-tenant | Mniejszy ekosystem niż Temporal | **Zostaje** — wymóg `≤15 RPM` i `GROUP_ROUND_ROBIN` wprost pasuje |
| **Temporal** | Deterministyczny replay | Dojrzałość, polyglot, długie oczekiwanie na człowieka | Krzywa uczenia (determinizm), ciężki self-hosting | Upgrade przy zadaniach o wysokiej stawce |
| **Inngest** | Kroki zdarzeniowe, serverless | Najszybszy start, TypeScript | Koszt „per step” przy dynamicznych pętlach agentów | Słabe dopasowanie (Python, self-host) |
| **Restate** | Rozproszony log, pojedynczy binarny plik | Lekki; bez ograniczeń replay | Młodszy ekosystem | Kandydat alternatywny |
| **Prefect** | DAG danych | Pipeline'y danych / RAG batch | Słaby dla reaktywnych pętli agentów | Nie dla `domain_api_facade` |

### 5.2 Model HLD: `CASE_LLM` vs Structurizr

| Kryterium | `CASE_LLM` (`*.case.json`) | Structurizr (DSL) |
|---|---|---|
| Format | JSON, zapis przez MCP (`apply_patch`) | Tekst DSL, diff-friendly w Git |
| Walidacja | Zod + `run_diagnostics` (SCC, nieopisane węzły) | Parser DSL (hierarchia C4) |
| Analiza wpływu | `analyze_blast_radius` wbudowany | Brak odpowiednika w wynikach wyszukiwania `[NO DATA]` |
| Kontekst dla LLM | `export_view(llm_context)` | Model jako zwięzła mapa (mniej tokenów, wg wyników) |
| Ryzyko | Narzędzie własne; wąska społeczność | Standard C4; mniejszy zakres typów diagramów (activity/BPMN → inne narzędzie) |

### 5.3 Zbiorcza macierz

Skala: ● pełne · ◐ częściowe · ○ brak. Dla alternatyw — wg wyników wyszukiwania.

| Wymaganie | `unity-platform` | A: SDD + AaC + Penpot | B: Kiro | C: Lovable/Bolt→Cursor | D: Encore/Wasp | E: Dify/Langflow |
|---|---|---|---|---|---|---|
| Szybki prototyp UX | ◐ (`OpenPencil` + TinyDB `ScenarioMiddleware`) | ◐ | ○ | ● | ◐ | ○ |
| Wymagania → kod | ● (dokument `0–9`) | ● | ● | ○ | ○ | ○ |
| Model architektury z analizą grafu | ● | ◐ | ○ | ○ | ○ | ○ |
| Kontrakt wykonywalny (OpenAPI) | ● | ◐ (do dodania) | ○ | ○ | ● (Encore) | ○ |
| Orkiestracja agentów + limity LLM | ● | ◐ (Temporal/Hatchet) | ○ | ○ | ○ | ◐ |
| Bramki człowieka | ● (`H1–H3`) | ◐ (PR) | ◐ | ○ | ○ | ○ |
| Krótka ścieżka do produkcji | ◐ (`Quadlet`, OCI ARM64) | ◐ | ◐ | ○ | ● (Encore) | ○ |
| Liczba narzędzi | 4 platformowe + Podman/Task | 5–6 | 1 | 2 | 1–2 | 1 |
| Ryzyko lock-in / bus-factor | Wysokie (komponenty własne) | Niskie | Wysokie | Średnie | Średnie | Średnie |

---

## 6. Wnioski i rekomendacja

1. **Rdzeń procesu zostaje:** Layered SSoT, Pydantic → OpenAPI → SDK, `Schemathesis`, bramki `H1–H3`, `Copier`. Żadna alternatywa tego nie zastępuje; każda pokrywa fragment.
2. **Największa luka konkurencji = diagnostyka grafu i `blast radius`** — to wyróżnik `CASE_LLM`. Alternatywa (Structurizr) wymaga dobudowania tego samodzielnie `[NO DATA o gotowym odpowiedniku]`.
3. **Najmniejszy zestaw** przy zachowaniu kontroli (propozycja do decyzji, nie wdrożenie):
   - `Copier` (scaffolding + `update`) — bez zmian,
   - `Hatchet` — bez zmian, `Temporal` tylko dla zadań o wysokiej stawce,
   - `Spec Kit` lub `OpenSpec` **zamiast** własnego rytuału tworzenia dokumentu wymagań — pod warunkiem zachowania `Dlaczego / Co` i `[NO DATA]` jako szablonu,
   - `Penpot MCP` jako kandydat do zastąpienia `OpenPencil` (open source, self-hosted, CSS Grid/Flex) — wymaga PoC migracji `*.op` `[NO DATA o kosztach]`,
   - `CASE_LLM` zostaje, dopóki potrzebne są `run_diagnostics` i `analyze_blast_radius`; w przeciwnym razie `Structurizr`.
4. **Nie rekomenduję** Opcji C i E jako zamienników — obie łamią zasadę „artefakt w Git jako SSoT”.

### Decyzje do potwierdzenia

| # | Pytanie | Interpretacje |
|---|---|---|
| D1 | Czy utrzymanie własnych `CASE_LLM` + `OpenPencil` jest akceptowalnym kosztem? | (a) tak — zachowaj; (b) nie — PoC `Structurizr` + `Penpot MCP` |
| D2 | Czy wymagana jest zmiana języka backendu (Encore/Wasp)? | Domyślnie nie — Python/FastAPI |

---

## 7. Krytyka (słabości tego dokumentu)

- Oceny alternatyw pochodzą ze streszczeń wyszukiwania, nie z własnych PoC; brak liczb (czas na slice, koszt tokenów, MTTR).
- Brak weryfikacji aktualnych wersji i licencji (np. dostępność MCP dla Structurizr, limity Figma Dev Mode).
- `unity-platform` jest oceniony wg dokumentacji i struktury plików; nie uruchamiałem `task ci` ani `platform-up.ps1`.
- Macierz 5.3 jest subiektywna (●/◐/○) i nieważona; wagi zależą od priorytetów, których nie podano.
- Pominięto narzędzia obserwacji i ewaluacji LLM (`LangSmith`, `Logfire`, `Langfuse` pojawiły się w wynikach) — `unity-platform` nie ma jawnej warstwy evals `[NO DATA]`; to potencjalna luka wymagająca osobnej analizy.

---

## 8. Kontrola jakości

### 8.1 Pokrycie wymagań z promptu

| Wymaganie | Status | Gdzie |
|---|---|---|
| Zapoznanie się z `unity-platform` | ✅ | §2 |
| Podobne platformy, wyszukiwanie w sieci | ✅ (8 zapytań, 5 kategorii) | §3, §4 |
| Najciekawsze opcje vs `unity-platform` | ✅ | §4, §5 |
| Architektura z diagramem | ✅ (2 diagramy mermaid) | §2, §4 |
| Porównanie + Pros & Cons | ✅ | §4, §5 |
| Mała liczba narzędzi, automatyzacja, wsparcie LLM | ✅ | §5.3, §6 |
| Kontrola kierunku + obraz zakresu | ◐ — pokryte przez bramki i model C4/HLD; brak alternatywy z równoważnym `blast radius` | §5.2, §6 |
| Struktura: TL;DR, H2/H3, zapis do pliku | ✅ | całość |
| Proces Research→Outline→Draft→Critique→Rework | ✅ (krytyka §7, poprawki uwzględnione w §6) | §7 |
| Konkretnie, bez wypełniaczy | ◐ — dokument obszerny przez 5 kategorii narzędzi | — |

### 8.2 Rozbieżności terminologiczne i niespójności w źródłach lokalnych

| # | Rozbieżność | Wpływ |
|---|---|---|
| T1 | `README.md` w `unity-platform` wymienia katalog `../unity-platform/docs/unity/`, ale w repo go nie ma; dokumenty procesu (`case_llm_devops_v02.md`) leżą w `real-estate-agent/../unity-platform/docs/unity/`. | Dryft dokumentacji platformy |
| T2 | `AGENTS.md`: **7 stanów UX** (`Loading`…`Offline/Reconnecting`); przewodnik `Unity_new_app_guide_v01.md`: **5 stanów** (`Loading`, `Populated`, `Empty`, `Error`, `Destructive`). | Niespójny kryterium H2 |
| T3 | Nazwa pliku `requrements_*` (literówka od `requirements`) jest używana konsekwentnie, w tym w `task requirements:check`. | Kosmetyczna; utrudnia wyszukiwanie |
| T4 | Typy stron `CASE_LLM`: `P3` ↔ `page-4`, `P4` ↔ `page-5`, `P5` ↔ `page-3` — numer `Pn` ≠ numer `page-n`. | Ryzyko pomyłek agenta przy `apply_patch` |
| T5 | Terminy „SDD” (Spec-Driven Development) i „MDAE” (Model-Driven Agent Engineering) oznaczają różne filozofie: SDD = specyfikacja tekstowa jako SSoT; MDAE = model + kontrakt jako SSoT. | Użyte rozdzielnie w tym dokumencie |

---

## 📚 Źródła

**Lokalne:** `unity-platform/README.md`, `copier.yml`, `hatchet-bundle/README.md`, `CASE_LLM/case_llm_mcp_guide.md`, `MyFramework/Unity_new_app_guide_v01.md`, `real-estate-agent/../unity-platform/docs/unity/case_llm_devops_v02.md`, `AGENTS.md`.

**Internet (streszczenia wyszukiwania; linki źródłowe są przekierowaniami, zachowano domeny):**
- SDD: evrone.com, reenbit.com, agileailabs.com, aicodingpatterns.com, ntra.ai, augmentcode.com, github.com (Spec Kit), uvik.net
- Orkiestracja: exabase.io, cenna.io, trigger.dev, workflowbuilder.io, mastra.ai, zenml.io, upstash.com
- Prototype-first: digitalapplied.com, vibecodingacademy.ai, appwrite.io, buildapps.co.uk, newly.app
- Architecture-as-Code: structurizr.com, infoq.com
- Frameworki: supabase.com, encore.dev, lowcodenocode.org, langfuse.com, bestaiagents.org, respan.ai, honeyhive.ai, towardsai.net
- UX: figma.com, penpot.app, better-design.com, uichemy.com
- Scaffolding: reqhiem.dev, dev.to, redhat.com, port.io
