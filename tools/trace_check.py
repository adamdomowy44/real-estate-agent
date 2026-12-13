"""Test traceability gate for Unity slices (U-06b).

Cross-checks three artefacts:

1. ``apps/api/tests/**/*.py`` - pytest markers ``@pytest.mark.uc("UC-01")`` /
   ``@pytest.mark.nfr("N5")`` (module-level ``pytestmark`` is supported too),
2. ``docs/arch/real-estate-agent.case.json`` - ``attributes.test_ids``
   on every page,
3. ``delivery/slices.yaml`` - ``tests[]`` per slice, plus ``state`` and ``risk``.

Rules
-----
R1 coverage   Every test id required by an *active* slice (``state`` in
              ``{in_progress, implemented, dev_ready, done}``) has at least one marker.
              ``--all`` widens this to every slice regardless of state.
R2 resolution Every marker id must exist in the requirements registry
              (``UC-NN`` / ``FN-NN`` / ``N5..N9`` parsed from the requirements doc).
R3 subset     For slices in ``{implemented, dev_ready, done}``: ``tests[]`` must be a
              subset of the ids covered by markers.
R4 model      Every ``test_ids`` id found in ``*.case.json`` must have a marker
              (reported as a gap; fails with ``--strict-model`` or ``--all``).

``--slice SL-01a`` scopes R1/R3/R4 to the ids referenced by that slice, which is the
mode wired into ``task ci``: unfinished slices must not create false red builds.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path
from typing import Iterable

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_MODEL = "docs/real-estate-agent/arch/real-estate-agent.case.json"
DEFAULT_SLICES = "delivery/slices.yaml"
DEFAULT_REQUIREMENTS = "docs/requrements_real-estate-agent_for_unity_app.md"
DEFAULT_TESTS = "apps/api/tests"

ID_RE = re.compile(r"\b(?:UC-\d{2}|FN-\d{2}|BR-\d{2}|N[5-9])\b")
TEST_ID_RE = re.compile(r"^(?:UC-\d{2}|N[5-9])$")
MODEL_ID_RE = re.compile(r"(?:UC-\d{2}|N[5-9])")
ACTIVE_STATES = {"in_progress", "implemented", "dev_ready", "done"}
IMPLEMENTED_STATES = {"implemented", "dev_ready", "done"}

MARKER_NAMES = {"uc", "nfr"}


class Marker:
    """One ``pytest.mark.<kind>(<ids>)`` occurrence."""

    def __init__(self, kind: str, ids: list[str], where: str, bare: bool = False) -> None:
        self.kind = kind
        self.ids = ids
        self.where = where
        self.bare = bare

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"Marker({self.kind}, {self.ids}, {self.where})"


def _marker_from_node(node: ast.AST, where: str) -> Marker | None:
    """Parse ``pytest.mark.<kind>`` / ``pytest.mark.<kind>("ID", ...)``."""
    if not isinstance(node, ast.Call):
        return None
    func = node.func
    if not (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Attribute)):
        return None
    if not isinstance(func.value.value, ast.Name) or func.value.value.id != "pytest":
        return None
    if func.value.attr != "mark" or func.attr not in MARKER_NAMES:
        return None

    ids: list[str] = []
    for arg in node.args:
        values: Iterable[ast.AST] = arg.elts if isinstance(arg, ast.List | ast.Tuple) else [arg]
        for value in values:
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                ids.extend(part.strip() for part in re.split(r"[,\s]+", value.value) if part.strip())
    return Marker(func.attr, ids, where, bare=not node.args)


def collect_markers(tests_dir: Path) -> tuple[dict[str, list[str]], list[Marker]]:
    """Return ``id -> ["file.py::test_name", ...]`` plus markers without ids."""
    coverage: dict[str, list[str]] = {}
    bare: list[Marker] = []

    for path in sorted(tests_dir.rglob("*.py")):
        try:
            rel = path.relative_to(REPO_ROOT).as_posix()
        except ValueError:  # --tests pointing outside the repo (e.g. a temp fixture)
            rel = path.relative_to(tests_dir).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

        module_markers: list[Marker] = []
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == "pytestmark" for target in node.targets
            ):
                values = (
                    node.value.elts
                    if isinstance(node.value, ast.List | ast.Tuple)
                    else [node.value]
                )
                for value in values:
                    marker = _marker_from_node(value, rel)
                    if marker:
                        module_markers.append(marker)
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                for decorator in node.decorator_list:
                    marker = _marker_from_node(decorator, f"{rel}::{node.name}")
                    if marker:
                        _record(coverage, bare, marker)

        for marker in module_markers:
            if marker.bare or not marker.ids:
                bare.append(marker)
                continue
            for marker_id in marker.ids:
                coverage.setdefault(marker_id, []).append(f"{marker.where} (module)")

    return coverage, bare


def _record(coverage: dict[str, list[str]], bare: list[Marker], marker: Marker) -> None:
    if marker.bare or not marker.ids:
        bare.append(marker)
        return
    for marker_id in marker.ids:
        coverage.setdefault(marker_id, []).append(marker.where)


def collect_model_ids(model_path: Path) -> dict[str, list[str]]:
    """Return ``test id -> [node id, ...]`` from every page's ``attributes.test_ids``."""
    document = json.loads(model_path.read_text(encoding="utf-8"))
    found: dict[str, list[str]] = {}
    for page in document.get("pages", []):
        for node in _iter_nodes(page):
            attrs = node.get("attributes") or {}
            raw = attrs.get("test_ids")
            if not raw:
                continue
            values = raw if isinstance(raw, list) else re.split(r"[,\s]+", str(raw))
            for value in values:
                for test_id in MODEL_ID_RE.findall(str(value)):
                    found.setdefault(test_id, []).append(str(node.get("id")))
    return found


def _iter_nodes(page: dict) -> Iterable[dict]:
    for node in page.get("nodes", []):
        yield node
        yield from _iter_nodes(node)


def collect_slices(slices_path: Path) -> tuple[list[dict], dict[str, list[str]]]:
    document = yaml.safe_load(slices_path.read_text(encoding="utf-8"))
    return list(document.get("slices", [])), dict(document.get("test_blockers") or {})


def collect_registry(requirements_path: Path) -> set[str]:
    if not requirements_path.exists():
        return set()
    return set(ID_RE.findall(requirements_path.read_text(encoding="utf-8")))


def _state(slice_doc: dict) -> str:
    return str(slice_doc.get("state") or "not_started")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Test traceability gate (U-06b).")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--slices", default=DEFAULT_SLICES)
    parser.add_argument("--requirements", default=DEFAULT_REQUIREMENTS)
    parser.add_argument("--tests", default=DEFAULT_TESTS)
    parser.add_argument("--slice", dest="slice_id", default=None)
    parser.add_argument("--all", action="store_true", help="check every slice, not only active ones")
    parser.add_argument("--strict-model", action="store_true", help="fail on model test_ids without markers")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    model_path = (REPO_ROOT / args.model).resolve()
    slices_path = (REPO_ROOT / args.slices).resolve()
    requirements_path = (REPO_ROOT / args.requirements).resolve()
    tests_dir = (REPO_ROOT / args.tests).resolve()

    coverage, bare = collect_markers(tests_dir)
    model_ids = collect_model_ids(model_path)
    slices, test_blockers = collect_slices(slices_path)
    registry = collect_registry(requirements_path)

    selected = slices
    if args.slice_id:
        selected = [s for s in slices if s.get("id") == args.slice_id]
        if not selected:
            print(f"FAIL unknown slice {args.slice_id}", file=sys.stderr)
            return 2

    required: dict[str, str] = {}
    subset_errors: list[str] = []
    for slice_doc in selected:
        wanted = [t for t in slice_doc.get("tests", []) if TEST_ID_RE.match(str(t))]
        if args.slice_id or args.all or _state(slice_doc) in ACTIVE_STATES:
            for test_id in wanted:
                required.setdefault(test_id, str(slice_doc.get("id")))
        if _state(slice_doc) in IMPLEMENTED_STATES and not args.slice_id:
            covered = {t for t in wanted if t in coverage}
            for missing in sorted(set(wanted) - covered):
                subset_errors.append(f"{slice_doc.get('id')}: tests[] entry {missing} has no marker")

    unresolved = sorted({m for marker in bare for m in marker.ids if m and m not in registry})
    unknown_markers = sorted(
        {
            marker_id
            for marker_id in coverage
            if TEST_ID_RE.match(marker_id) and registry and marker_id not in registry
        }
    )

    if args.slice_id:
        scope_ids = {t for s in selected for t in s.get("tests", [])} | {
            uc for s in selected for uc in s.get("uc", [])
        }
        required = {k: v for k, v in required.items() if k in scope_ids}
        unknown_markers = [m for m in unknown_markers if m in scope_ids]

    gaps = [f"{slice_id}: required test {test_id} has no pytest marker" for test_id, slice_id in sorted(required.items()) if test_id not in coverage]

    model_gaps = [
        f"{test_id}: model test_ids without pytest marker ({', '.join(sorted(set(nodes))[:3])})"
        for test_id, nodes in sorted(model_ids.items())
        if test_id not in coverage
    ]
    if args.slice_id:
        model_gaps = [gap for gap in model_gaps if gap.split(":", 1)[0] in required or gap.startswith(tuple(required))]
    deferred = sorted({f"{test_id} (blocked_by: {', '.join(slices_)})" for test_id, slices_ in test_blockers.items()})
    model_gaps = [gap for gap in model_gaps if gap.split(":", 1)[0] not in test_blockers]

    failures = gaps + subset_errors + [f"unknown id in marker: {m}" for m in unknown_markers]
    if args.strict_model or args.all:
        failures += model_gaps

    report = {
        "slice": args.slice_id,
        "markers": {key: sorted(set(value)) for key, value in sorted(coverage.items())},
        "required": sorted(required),
        "gaps": gaps,
        "model_gaps": model_gaps,
        "deferred": deferred,
        "subset_errors": subset_errors,
        "unknown_markers": unknown_markers,
        "bare_markers": [f"{m.where} ({m.kind})" for m in bare],
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    elif not args.quiet:
        scope = args.slice_id or ("all slices" if args.all else "active slices")
        print(f"trace:check scope={scope}")
        print(f"  markers: {len(coverage)} id(s)")
        for marker_id, places in sorted(coverage.items()):
            print(f"    {marker_id} <- {', '.join(sorted(set(places))[:3])}")
        for gap in failures:
            print(f"  [FAIL] {gap}")
        for gap in model_gaps:
            print(f"  [MODEL] {gap}")
        for entry in deferred:
            print(f"  [DEFERRED] {entry}")
        for marker in report["bare_markers"]:
            print(f"  [WARN] marker without id: {marker}")
        print("PASS" if not failures else f"FAIL ({len(failures)} gap(s))")

    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
