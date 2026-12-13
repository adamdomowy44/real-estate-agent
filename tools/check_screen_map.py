"""Validate ``OpenPencil/screen-map.json`` against the app, the contract and the UX barrel (U-11, L-02).

Checks (code-first, fully deterministic — there is no ``[PENDING]`` state):

1. Structure: ``version: 1``, unique ``code``, exactly the seven UX states.
2. Routes: every declared ``route`` resolves to ``apps/web/src/routes/**/+page.svelte``.
3. Operations: every ``operationId`` exists in ``openapi.json``.
4. UX barrel: ``apps/web/src/lib/components/ux/index.ts`` declares all seven ``UX_STATES``.

``openpencilNode`` is optional (L-02): the mockup reference is documentation, not a gate.
Any mismatch is a hard FAIL (exit ``1``) — no partial/transitional states.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_MAP = "OpenPencil/screen-map.json"
DEFAULT_OPENAPI = "openapi.json"
DEFAULT_ROUTES = "apps/web/src/routes"
DEFAULT_UX_BARREL = "apps/web/src/lib/components/ux/index.ts"

UX_STATES = {"loading", "populated", "empty", "error", "destructive", "degraded", "offline"}
REQUIRED_SCREEN_FIELDS = ("code", "route", "operationIds", "states")
STATE_LITERAL_RE = re.compile(r"'([a-z_]+)'")


def route_files(routes_dir: Path) -> set[str]:
    """Return SvelteKit route patterns, e.g. ``/invite/[token]``."""
    patterns: set[str] = set()
    for page in sorted(routes_dir.rglob("+page.svelte")):
        relative = page.parent.relative_to(routes_dir)
        segments = [segment for segment in relative.parts if segment]
        patterns.add("/" + "/".join(segments) if segments else "/")
    return patterns


def operation_ids(openapi_path: Path) -> set[str]:
    document = json.loads(openapi_path.read_text(encoding="utf-8"))
    found: set[str] = set()
    for path_item in (document.get("paths") or {}).values():
        for operation in path_item.values():
            if isinstance(operation, dict) and operation.get("operationId"):
                found.add(str(operation["operationId"]))
    return found


def declared_ux_states(barrel_path: Path) -> set[str]:
    """Return the UX state literals declared by the shared ``ux/index.ts`` barrel."""
    text = barrel_path.read_text(encoding="utf-8")
    return {literal for literal in STATE_LITERAL_RE.findall(text) if literal in UX_STATES}


def validate(
    screen_map: dict,
    routes: set[str],
    operations: set[str],
    ux_states: set[str],
) -> list[str]:
    errors: list[str] = []

    if screen_map.get("version") != 1:
        errors.append(f"version must be 1, found {screen_map.get('version')!r}")

    map_states = set(screen_map.get("states") or [])
    missing_map_states = sorted(UX_STATES - map_states)
    extra_map_states = sorted(map_states - UX_STATES)
    if missing_map_states or extra_map_states:
        errors.append(
            "states must be exactly the seven UX states "
            f"(missing={missing_map_states}, unknown={extra_map_states})"
        )

    barrel_missing = sorted(UX_STATES - ux_states)
    if barrel_missing:
        errors.append(f"ux/index.ts: UX_STATES is missing {barrel_missing}")

    screens = screen_map.get("screens")
    if not isinstance(screens, list) or not screens:
        return errors + ["screens must be a non-empty list"]

    seen_codes: set[str] = set()
    for index, screen in enumerate(screens):
        where = f"screens[{index}]"
        if not isinstance(screen, dict):
            errors.append(f"{where} must be an object")
            continue
        missing_fields = [field for field in REQUIRED_SCREEN_FIELDS if field not in screen]
        if missing_fields:
            errors.append(f"{where} is missing {missing_fields}")
            continue

        code = str(screen["code"])
        route = str(screen["route"])
        if code in seen_codes:
            errors.append(f"{where}: duplicate code {code}")
        seen_codes.add(code)

        states = set(screen.get("states") or [])
        unknown = sorted(states - UX_STATES)
        if unknown:
            errors.append(f"{code}: unknown state(s) {unknown}")
        missing = sorted(UX_STATES - states)
        if missing:
            errors.append(f"{code}: must declare all seven states, missing {missing}")

        if route not in routes:
            errors.append(f"{code}: route {route} has no +page.svelte (routes: {sorted(routes)})")
        operation_list = [str(item) for item in (screen.get("operationIds") or [])]
        for operation in operation_list:
            if operation not in operations:
                errors.append(f"{code}: operationId {operation} missing from openapi.json")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate OpenPencil/screen-map.json (U-11).")
    parser.add_argument("--map", default=DEFAULT_MAP)
    parser.add_argument("--openapi", default=DEFAULT_OPENAPI)
    parser.add_argument("--routes", default=DEFAULT_ROUTES)
    parser.add_argument("--ux-barrel", default=DEFAULT_UX_BARREL, dest="ux_barrel")
    parser.add_argument(
        "--mode",
        default="code",
        choices=["code"],
        help="Only the deterministic code-first mode exists (no [PENDING] screens).",
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    map_path = (REPO_ROOT / args.map).resolve()
    openapi_path = (REPO_ROOT / args.openapi).resolve()
    routes_dir = (REPO_ROOT / args.routes).resolve()
    barrel_path = (REPO_ROOT / args.ux_barrel).resolve()

    for path, label in (
        (map_path, "screen map"),
        (openapi_path, "openapi.json"),
        (routes_dir, "routes dir"),
    ):
        if not path.exists():
            print(f"screens:check: missing {label} at {path}", file=sys.stderr)
            return 2

    screen_map = json.loads(map_path.read_text(encoding="utf-8"))
    if not barrel_path.exists():
        print(f"  [FAIL] ux barrel missing at {barrel_path}")
        print("FAIL (1 issue(s))")
        return 1
    errors = validate(
        screen_map,
        routes=route_files(routes_dir),
        operations=operation_ids(openapi_path),
        ux_states=declared_ux_states(barrel_path),
    )

    if args.json:
        print(json.dumps({"mode": args.mode, "errors": errors}, indent=2, ensure_ascii=False))
    else:
        print(f"screens:check {map_path.name}: {len(screen_map.get('screens') or [])} screen(s)")
        for error in errors:
            print(f"  [FAIL] {error}")
        print("PASS" if not errors else f"FAIL ({len(errors)} issue(s))")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
