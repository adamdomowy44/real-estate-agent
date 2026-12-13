"""Progress SSoT for Unity vertical slices (U-05).

Reads ``delivery/slices.yaml``, validates it, writes ``docs/STATUS.md`` and prints
a summary. PyYAML is the only dependency (declared in apps/api dev extras).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

SLICE_STATUS = {
    "not_started",
    "in_progress",
    "h1_approved",
    "h2_approved",
    "implemented",
    "dev_ready",
    "done",
    "out_of_scope",
}
GATE_STATUS = {"not_started", "pending", "approved", "rejected"}
PHASES = {"F1", "F2", "F3", "F4", "F5", "F6"}
ID_PATTERNS = {
    "id": re.compile(r"^SL-\d{2}[a-z]?$"),
    "uc": re.compile(r"^UC-\d{2}$"),
    "fn": re.compile(r"^FN-\d{2}$"),
    "test": re.compile(r"^N\d$"),
    "blocker": re.compile(r"^OPEN-\d{2}$"),
}
BUDGET_KEYS = ("screens", "endpoints", "migrations")


def validate(doc: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(doc, dict):
        return ["root must be a mapping"]
    if doc.get("version") != 1:
        errors.append("version must be 1")
    slices = doc.get("slices")
    if not isinstance(slices, list) or not slices:
        return errors + ["slices must be a non-empty list"]

    seen: set[str] = set()
    for idx, s in enumerate(slices):
        where = f"slices[{idx}]"
        if not isinstance(s, dict):
            errors.append(f"{where} must be a mapping")
            continue
        sid = s.get("id")
        if not isinstance(sid, str) or not ID_PATTERNS["id"].match(sid):
            errors.append(f"{where}.id must match SL-NN")
        elif sid in seen:
            errors.append(f"duplicate slice id {sid}")
        else:
            seen.add(sid)
        if not isinstance(s.get("title"), str) or not s["title"].strip():
            errors.append(f"{where}.title must be a non-empty string")
        for key, pat in (("uc", "uc"), ("fn", "fn"), ("tests", "test"), ("blockers", "blocker")):
            values = s.get(key, [])
            if not isinstance(values, list):
                errors.append(f"{where}.{key} must be a list")
                continue
            for v in values:
                if not isinstance(v, str) or not ID_PATTERNS[pat].match(v):
                    errors.append(f"{where}.{key} has invalid id {v!r}")
        if s.get("phase") not in PHASES:
            errors.append(f"{where}.phase must be one of {sorted(PHASES)}")
        if s.get("status") not in SLICE_STATUS:
            errors.append(f"{where}.status must be one of {sorted(SLICE_STATUS)}")
        gates = s.get("gates")
        if not isinstance(gates, dict):
            errors.append(f"{where}.gates must be a mapping")
        else:
            for g in ("h1", "h2", "h3"):
                gate = gates.get(g)
                if not isinstance(gate, dict):
                    errors.append(f"{where}.gates.{g} must be a mapping")
                    continue
                if gate.get("status") not in GATE_STATUS:
                    errors.append(f"{where}.gates.{g}.status must be one of {sorted(GATE_STATUS)}")
        budget = s.get("budget")
        if not isinstance(budget, dict):
            errors.append(f"{where}.budget must be a mapping")
        else:
            for k in BUDGET_KEYS:
                mx = budget.get(f"{k}_max")
                if not isinstance(mx, int) or mx < 0:
                    errors.append(f"{where}.budget.{k}_max must be a non-negative int")
                val = budget.get(k)
                if val is not None and (not isinstance(val, int) or val < 0):
                    errors.append(f"{where}.budget.{k} must be null or a non-negative int")
        errors.extend(consistency(where, s))
    return errors


PHASE_ORDER = {p: i + 1 for i, p in enumerate(sorted(PHASES))}


def gate_status(s: dict, gate: str) -> str:
    return ((s.get("gates") or {}).get(gate) or {}).get("status", "not_started")


def consistency(where: str, s: dict) -> list[str]:
    """Cross-checks between ``phase``, ``status`` and ``gates`` (G-08 / N-02).

    The state machine (standard section 3) has no tool enforcement; these rules make
    impossible combinations fail Q10 instead of silently passing.
    """
    errors: list[str] = []
    phase, status = s.get("phase"), s.get("status")
    order = PHASE_ORDER.get(phase, 0)
    h1, h2 = gate_status(s, "h1"), gate_status(s, "h2")
    if h1 == "approved" and order < PHASE_ORDER["F2"]:
        errors.append(f"{where}: h1 approved requires phase >= F2 (got {phase})")
    if h2 == "approved" and order < PHASE_ORDER["F3"]:
        errors.append(f"{where}: h2 approved requires phase >= F3 (got {phase})")
    if order >= PHASE_ORDER["F4"] and h1 != "approved":
        errors.append(f"{where}: phase >= F4 requires h1 approved (got {h1})")
    if status == "done":
        if not all(gate_status(s, g) == "approved" for g in ("h1", "h2", "h3")):
            errors.append(f"{where}: status done requires h1..h3 approved")
        if phase != "F6":
            errors.append(f"{where}: status done requires phase F6 (got {phase})")
        for field in ("deployed_sha", "done_at"):
            if not s.get(field):
                errors.append(f"{where}: status done requires {field}")
    return errors


def warnings(doc: dict) -> list[str]:
    out: list[str] = []
    for s in doc.get("slices", []):
        sid = s.get("id", "?")
        budget = s.get("budget") or {}
        for k in BUDGET_KEYS:
            val, mx = budget.get(k), budget.get(f"{k}_max")
            if isinstance(val, int) and isinstance(mx, int) and val > mx:
                out.append(f"{sid}: {k} {val} > {mx} (Slice Budget)")
        for b in s.get("blockers", []):
            out.append(f"{sid}: open blocker {b}")
        gates = s.get("gates") or {}
        for g in ("h1", "h2", "h3"):
            if (gates.get(g) or {}).get("status") == "pending":
                out.append(f"{sid}: {g.upper()} pending approval")
    return out


def render(doc: dict) -> str:
    slices = doc.get("slices", [])
    counts: dict[str, int] = {}
    for s in slices:
        status = s.get("status", "?")
        counts[status] = counts.get(status, 0) + 1
    lines = [
        "# Status wycinków Unity (generated)",
        "",
        "> Plik generowany przez `task status` z `delivery/slices.yaml`. Nie edytuj ręcznie.",
        f"> Aktualizacja danych: {doc.get('updated', '?')}",
        "",
        "## Podsumowanie",
        "",
        "| Status | Liczba |",
        "|---|---|",
    ]
    for status in sorted(counts):
        lines.append(f"| `{status}` | {counts[status]} |")
    lines += [
        "",
        "## Wycinki",
        "",
        "| Slice | Faza | Status | H1 | H2 | H3 | Budżet (ekrany/endpointy/migracje) | Testy | Blokery |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for s in slices:
        gates = s.get("gates") or {}
        gate_cell = " / ".join(str((gates.get(k) or {}).get("status", "?")) for k in ("h1", "h2", "h3"))
        b = s.get("budget") or {}
        budget_cell = " / ".join(
            f"{b.get(k) if b.get(k) is not None else '?'}≤{b.get(f'{k}_max', '?')}"
            for k in BUDGET_KEYS
        )
        tests = ", ".join(s.get("tests", [])) or "—"
        blockers = ", ".join(s.get("blockers", [])) or "—"
        lines.append(
            f"| `{s.get('id')}` | {s.get('phase')} | `{s.get('status')}` | {gate_cell} | "
            f"{budget_cell} | {tests} | {blockers} |"
        )
    warns = warnings(doc)
    lines += ["", "## Alerty", ""]
    lines += [f"- {w}" for w in warns] if warns else ["- brak"]
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate slices.yaml and render docs/STATUS.md.")
    parser.add_argument("--slices", default="delivery/slices.yaml")
    parser.add_argument("--out", default="docs/STATUS.md")
    parser.add_argument("--check", action="store_true", help="Fail if docs/STATUS.md is stale.")
    parser.add_argument("--strict", action="store_true", help="Fail on Slice Budget violations (blockers/gates stay warnings).")
    args = parser.parse_args()

    slices_path = Path(args.slices)
    if not slices_path.exists():
        print(f"status: missing {slices_path}", file=sys.stderr)
        return 1
    doc = yaml.safe_load(slices_path.read_text(encoding="utf-8"))
    errors = validate(doc)
    if errors:
        print(f"status: {len(errors)} validation error(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    content = render(doc)
    out_path = Path(args.out)
    if args.check:
        current = out_path.read_text(encoding="utf-8") if out_path.exists() else ""
        if current != content:
            print(f"status: {out_path} is stale; run 'task status'", file=sys.stderr)
            return 1
        print(f"status: {out_path} up to date")
    else:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8", newline="\n")
        print(f"status: wrote {out_path}")

    warns = warnings(doc)
    for w in warns:
        print(f"status: warning: {w}", file=sys.stderr)
    budget_warns = [w for w in warns if "(Slice Budget)" in w]
    if args.strict and budget_warns:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
