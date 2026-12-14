---
name: mdae-vertical-slice-devops
description: >-
  Orchestrate end-to-end Model-Driven Agent Engineering (MDAE) for real-estate-agent:
  wave loop (L0-L3, Gates HD/HR/HP, risk R1-R3, task quick/ci/nightly) wrapping the
  per-slice F1-F6 loop across CASE-LLM, MyFramework, Hatchet, Podman
  Compose, and OCI Quadlet.
---

# MDAE Vertical Slice DevOps (`real-estate-agent`)

## Wave Loop (`L0 → L1–L3 → HP`, `v0.6` / `ADR-Unity-010`)
Deliver 2–3 cohesive slices per wave (`W1..W3`); the wave is the unit of Discovery approval:
1. **`L0` / `L1` (Wave Discovery):** fill `waves[]` + `risk` (`R1`/`R2`/`R3`) in `delivery/slices.yaml` (`version: 2`), prototype wave screens in SvelteKit + `$lib/components/ux` on `ScenarioMiddleware` (`X-Proto-Mock: 1`), update `apps/web/screen-map.json` (`task screens:check`) and `apps/web/src/lib/theme/design-tokens.json` (`task tokens:check`), run `task requirements:check`, `task status:check`, `task contract:freeze`.
2. **`HD` (wave gate):** human runs `task gate:approve GATE=hd WAVE=W1 STATUS=approved BY=…`; without it `task slice:start` fails.
3. **`L2` / `L3` (slices inside wave):** `task slice:start SL=SL-01a` (DoR: no open blockers, Slice Budget, `HD` approved, `WIP < 2`, `state == not_started`) → implement DB/RLS/API/Web/Worker → `task quick` after every step.
4. **`HR` (slice gate for `R2`/`R3`):** `task ci` → `task gate:approve GATE=hr SLICE=SL-01a STATUS=approved BY=… ADVANCE=1`.
5. **Deploy + Smoke (`L3`):** `task dev:up` → `task smoke` (`G-02-SMOKE`) → `task slice:done SL=SL-01a SHA=<sha>` (requires `state in {in_progress, implemented, dev_ready}`, sets `state: done`, `deployed_sha`, `done_at`).
6. **`HP` (release gate):** `task release:check` (`ci` + `nightly` + read-only `--diff-openapi`) → `task gate:approve GATE=hp STATUS=approved BY=…` → OCI ARM64 Quadlet + `pyinfra`.

## Non-Negotiable Rules
1. Never hand-edit `openapi.json`, `apps/web/src/client/`, `docs/STATUS.md`, `docs/real-estate-agent/arch/*.case.json`, or `apps/web/src/lib/theme/tokens.css` (run `task tokens:sync` instead).
2. Never write `*.case.json` from CI or scripts (`ADR-Unity-011`).
3. Never enable `ScenarioMiddleware` outside `APP_ENV=prototype`.
4. Never commit `.env` or secrets (`chmod 600` on hosts).
