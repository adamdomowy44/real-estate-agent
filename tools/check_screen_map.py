"""Validate ``OpenPencil/screen-map.json`` against the app and the API contract (U-11).

Checks
------
1. Structure: unique ``code``, exactly the seven UX states, only known state names.
2. Routes: every ``route`` resolves to ``apps/web/src/routes/**/+page.svelte``.
3. Operations: every ``operationId`` exists in ``openapi.json``.

Because SL-01a auth screens are still in progress, a fully declared screen whose route and
operations are **both** missing is reported as ``[PENDING]`` instead of a hard failure;
``--strict`` turns those into errors (use it once the screens land). A screen that is half
implemented (route present, operations missing or vice versa) is always an error: that is
real drift, not pending work.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_MAP = "OpenPencil/screen-map.json"
DEFAULT_OPENAPI = "openapi.json"
DEFAULT_ROUTES = "apps/web/src/routes"

UX_STATES = {"loading", "populated", "empty", "error", "destructive", "degraded", "offline"}
REQUIRED_SCREEN_FIELDS = ("code", "route", "openpencilNode", "operationIds", "states")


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


def validate(screen_map: dict, routes: set[str], operations: set[str], strict: bool) -> tuple[list[str], list[str]]:
    """Return ``(errors, pending)``."""
    errors: list[str] = []
    pending: list[str] = []

    if screen_map.get("version") != 1:
        errors.append(f"version must be 1, found {screen_map.get('version')!r}")

    declared_states = set(screen_map.get("states") or [])
    if declared_states != UX_STATES:
        missing = sorted(UX_STATES - declared_states)
        extra = sorted(declared_states - UX_STATES)
        errors.append(f"states must be exactly the seven UX states (missing={missing}, unknown={extra})")

    screens = screen_map.get("screens")
    if not isinstance(screens, list) or not screens:
        return errors + ["screens must be a non-empty list"], pending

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
        if not UX_STATES.issubset(states):
            errors.append(f"{code}: must declare all seven states, missing {sorted(UX_STATES - states)}")

        route_ok = route in routes
        operation_list = [str(item) for item in (screen.get("operationIds") or [])]
        missing_operations = [item for item in operation_list if item not in operations]

        if not route_ok and missing_operations and len(missing_operations) == len(operation_list):
            pending.append(
                f"{code} {route}: route and {len(operation_list)} operationId(s) not implemented yet"
            )
            continue
        if not route_ok:
            errors.append(f"{code}: route {route} has no +page.svelte (routes: {sorted(routes)})")
        for operation in missing_operations:
            errors.append(f"{code}: operationId {operation} missing from openapi.json")

    if strict:
        errors.extend(pending)
        pending = []

    return errors, pending


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate OpenPencil/screen-map.json (U-11).")
    parser.add_argument("--map", default=DEFAULT_MAP)
    parser.add_argument("--openapi", default=DEFAULT_OPENAPI)
    parser.add_argument("--routes", default=DEFAULT_ROUTES)
    parser.add_argument("--strict", action="store_true", help="treat pending screens as errors")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    map_path = (REPO_ROOT / args.map).resolve()
    openapi_path = (REPO_ROOT / args.openapi).resolve()
    routes_dir = (REPO_ROOT / args.routes).resolve()

    for path, label in ((map_path, "screen map"), (openapi_path, "openapi.json"), (routes_dir, "routes dir")):
        if not path.exists():
            print(f"screens:check: missing {label} at {path}", file=sys.stderr)
            return 2

    screen_map = json.loads(map_path.read_text(encoding="utf-8"))
    errors, pending = validate(
        screen_map,
        routes=route_files(routes_dir),
        operations=operation_ids(openapi_path),
        strict=args.strict,
    )

    if args.json:
        print(json.dumps({"errors": errors, "pending": pending}, indent=2, ensure_ascii=False))
    else:
        print(f"screens:check {map_path.name}: {len(screen_map.get('screens') or [])} screen(s)")
        for entry in pending:
            print(f"  [PENDING] {entry}")
        for error in errors:
            print(f"  [FAIL] {error}")
        print("PASS" if not errors else f"FAIL ({len(errors)} issue(s))")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
