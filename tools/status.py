"""Progress SSoT for Unity delivery waves and slices (U-05, L-03).

Reads ``delivery/slices.yaml`` (``version: 2``), validates the ``waves[]`` / ``risk`` /
``state`` / ``HD-HR-HP`` contract, renders ``docs/STATUS.md`` and prints a summary.
PyYAML is the only dependency (declared in apps/api dev extras).

Consistency rules (``Q10``):

1. Every ``slice.wave`` exists in ``waves[]``, the slice id is listed by that wave and no
   slice id appears in two waves.
2. ``state`` in ``{in_progress, implemented, dev_ready, done}`` requires ``wave.hd == approved``.
3. ``risk`` in ``{R2, R3}`` and ``state`` in ``{implemented, dev_ready, done}`` requires
   ``gates.hr.status == approved``.
4. ``state == done`` requires ``deployed_sha`` and ``done_at`` (plus the HD/HR gates above).
5. A slice other than the first one in its wave declaring ``budget.migrations > 0`` is only
   an informational warning: ``render()`` names the first slice as the wave migration owner.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

SLICE_STATES = {
    "not_started",
    "in_progress",
    "implemented",
    "dev_ready",
    "done",
    "out_of_scope",
}
ACTIVE_STATES = {"in_progress", "implemented", "dev_ready", "done"}
IMPLEMENTED_STATES = {"implemented", "dev_ready", "done"}
RISKS = {"R1", "R2", "R3"}
GATE_STATUS = {"not_started", "pending", "approved", "rejected"}
ID_PATTERNS = {
    "id": re.compile(r"^SL-\d{2}[a-z]?$"),
    "wave": re.compile(r"^W\d{1,2}$"),
    "slice_ref": re.compile(r"^SL-\d{2}[a-z]?$"),
    "uc": re.compile(r"^UC-\d{2}$"),
    "fn": re.compile(r"^FN-\d{2}$"),
    "test": re.compile(r"^N\d$"),
    "blocker": re.compile(r"^OPEN-\d{2}$"),
}
BUDGET_KEYS = ("screens", "endpoints", "migrations")
GATE_KEYS = ("hd", "hr", "hp")


def _validate_gate(where: str, gate: object) -> list[str]:
    if not isinstance(gate, dict):
        return [f"{where} must be a mapping"]
    errors: list[str] = []
    if gate.get("status") not in GATE_STATUS:
        errors.append(f"{where}.status must be one of {sorted(GATE_STATUS)}")
    for key in ("approved_by", "approved_at", "requested_at", "comment"):
        if gate.get(key) is not None and not isinstance(gate.get(key), str):
            errors.append(f"{where}.{key} must be a string or null")
    revision = gate.get("case_revision")
    if revision is not None and not (
        isinstance(revision, str) and re.fullmatch(r"[a-f0-9]{64}", revision)
    ):
        errors.append(f"{where}.case_revision must be a 64-char SHA-256 or null")
    return errors


def _validate_waves(doc: dict) -> tuple[list[str], dict[str, dict]]:
    waves = doc.get("waves")
    if not isinstance(waves, list) or not waves:
        return ["waves must be a non-empty list"], {}

    errors: list[str] = []
    index: dict[str, dict] = {}
    for idx, wave in enumerate(waves):
        where = f"waves[{idx}]"
        if not isinstance(wave, dict):
            errors.append(f"{where} must be a mapping")
            continue
        wid = wave.get("id")
        if not isinstance(wid, str) or not ID_PATTERNS["wave"].match(wid):
            errors.append(f"{where}.id must match W1..W99")
        elif wid in index:
            errors.append(f"duplicate wave id {wid}")
        else:
            index[wid] = wave
        if not isinstance(wave.get("title"), str) or not wave["title"].strip():
            errors.append(f"{where}.title must be a non-empty string")
        listed = wave.get("slices")
        if not isinstance(listed, list) or not listed:
            errors.append(f"{where}.slices must be a non-empty list")
        else:
            for ref in listed:
                if not isinstance(ref, str) or not ID_PATTERNS["slice_ref"].match(ref):
                    errors.append(f"{where}.slices has invalid slice id {ref!r}")
        errors.extend(_validate_gate(f"{where}.hd", wave.get("hd")))
    return errors, index


def validate(doc: dict) -> list[str]:
    """Return every schema + ``Q10`` consistency error (empty list means valid)."""
    if not isinstance(doc, dict):
        return ["root must be a mapping"]
    errors: list[str] = []
    if doc.get("version") != 2:
        errors.append("version must be 2")

    wave_errors, waves = _validate_waves(doc)
    errors.extend(wave_errors)

    release_gate = doc.get("release_gate")
    if not isinstance(release_gate, dict):
        errors.append("release_gate must be a mapping")
    else:
        errors.extend(_validate_gate("release_gate.hp", release_gate.get("hp")))

    slices = doc.get("slices")
    if not isinstance(slices, list) or not slices:
        return errors + ["slices must be a non-empty list"]

    seen: set[str] = set()
    for idx, slice_doc in enumerate(slices):
        where = f"slices[{idx}]"
        if not isinstance(slice_doc, dict):
            errors.append(f"{where} must be a mapping")
            continue
        sid = slice_doc.get("id")
        if not isinstance(sid, str) or not ID_PATTERNS["id"].match(sid):
            errors.append(f"{where}.id must match SL-NN")
        elif sid in seen:
            errors.append(f"duplicate slice id {sid}")
        else:
            seen.add(sid)
        if not isinstance(slice_doc.get("title"), str) or not slice_doc["title"].strip():
            errors.append(f"{where}.title must be a non-empty string")
        wave_id = slice_doc.get("wave")
        if not isinstance(wave_id, str) or not ID_PATTERNS["wave"].match(wave_id):
            errors.append(f"{where}.wave must match W1..W99")
        if slice_doc.get("risk") not in RISKS:
            errors.append(f"{where}.risk must be one of {sorted(RISKS)}")
        if slice_doc.get("state") not in SLICE_STATES:
            errors.append(f"{where}.state must be one of {sorted(SLICE_STATES)}")
        for key, pat in (("uc", "uc"), ("fn", "fn"), ("tests", "test"), ("blockers", "blocker")):
            values = slice_doc.get(key, [])
            if not isinstance(values, list):
                errors.append(f"{where}.{key} must be a list")
                continue
            for value in values:
                if not isinstance(value, str) or not ID_PATTERNS[pat].match(value):
                    errors.append(f"{where}.{key} has invalid id {value!r}")
        gates = slice_doc.get("gates")
        if not isinstance(gates, dict):
            errors.append(f"{where}.gates must be a mapping")
        else:
            errors.extend(_validate_gate(f"{where}.gates.hr", gates.get("hr")))
        budget = slice_doc.get("budget")
        if not isinstance(budget, dict):
            errors.append(f"{where}.budget must be a mapping")
        else:
            for key in BUDGET_KEYS:
                limit = budget.get(f"{key}_max")
                if not isinstance(limit, int) or limit < 0:
                    errors.append(f"{where}.budget.{key}_max must be a non-negative int")
                value = budget.get(key)
                if value is not None and (not isinstance(value, int) or value < 0):
                    errors.append(f"{where}.budget.{key} must be null or a non-negative int")
        errors.extend(consistency(where, slice_doc, waves))
    errors.extend(collect_duplicates(doc))
    return errors


def gate_status(document: dict | None, gate: str) -> str:
    return (((document or {}).get(gate) or {}).get("status")) or "not_started"


def consistency(where: str, slice_doc: dict, waves: dict[str, dict]) -> list[str]:
    """``Q10`` rules 1-4 between ``wave``, ``risk``, ``state`` and the ``HD``/``HR`` gates."""
    errors: list[str] = []
    slice_id = slice_doc.get("id")
    wave_id = slice_doc.get("wave")
    state = slice_doc.get("state")
    risk = slice_doc.get("risk")

    wave = waves.get(wave_id) if isinstance(wave_id, str) else None
    if wave is None:
        errors.append(f"{where}: wave {wave_id} is not declared in waves[]")
    else:
        listed = wave.get("slices") or []
        if slice_id not in listed:
            errors.append(f"{where}: slice {slice_id} is missing from {wave_id}.slices")
        if gate_status(wave, "hd") != "approved" and state in ACTIVE_STATES:
            errors.append(
                f"{where}: state {state} requires {wave_id}.hd approved "
                f"(got {gate_status(wave, 'hd')})"
            )

    measures = gate_status(slice_doc.get("gates"), "hr")
    if risk in {"R2", "R3"} and state in IMPLEMENTED_STATES and measures != "approved":
        errors.append(f"{where}: state {state} with risk {risk} requires HR approved (got {measures})")

    if state == "done":
        for field in ("deployed_sha", "done_at"):
            if not slice_doc.get(field):
                errors.append(f"{where}: state done requires {field}")
    return errors


def collect_duplicates(doc: dict) -> list[str]:
    """Rule 1: no slice id may be listed by two different waves."""
    errors: list[str] = []
    owner: dict[str, str] = {}
    for wave in doc.get("waves") or []:
        if not isinstance(wave, dict):
            continue
        wave_id = str(wave.get("id"))
        for ref in wave.get("slices") or []:
            previous = owner.get(str(ref))
            if previous is not None and previous != wave_id:
                errors.append(f"slice {ref} listed by both {previous} and {wave_id}")
            else:
                owner[str(ref)] = wave_id
    return errors


def _wave_index(doc: dict) -> dict[str, dict]:
    return {
        str(wave.get("id")): wave
        for wave in (doc.get("waves") or [])
        if isinstance(wave, dict)
    }


def warnings(doc: dict) -> list[str]:
    """Informational findings: budgets, blockers, pending gates, migration ownership."""
    out: list[str] = []
    slices = doc.get("slices") or []
    waves = _wave_index(doc)

    for slice_doc in slices:
        sid = slice_doc.get("id", "?")
        budget = slice_doc.get("budget") or {}
        for key in BUDGET_KEYS:
            value, limit = budget.get(key), budget.get(f"{key}_max")
            if isinstance(value, int) and isinstance(limit, int) and value > limit:
                out.append(f"{sid}: {key} {value} > {limit} (Slice Budget)")
        for blocker in slice_doc.get("blockers", []):
            out.append(f"{sid}: open blocker {blocker}")
        if gate_status(slice_doc.get("gates"), "hr") == "pending":
            out.append(f"{sid}: HR pending approval")
        migrations = budget.get("migrations")
        wave_id = slice_doc.get("wave")
        wave = waves.get(str(wave_id)) or {}
        listed = [str(ref) for ref in (wave.get("slices") or [])]
        if (
            isinstance(migrations, int)
            and migrations > 0
            and listed
            and sid != listed[0]
        ):
            out.append(
                f"{sid}: migrations {migrations} declared away from wave owner {listed[0]} "
                f"(informational)"
            )

    for wave in doc.get("waves") or []:
        if gate_status(wave, "hd") == "pending":
            out.append(f"{wave.get('id')}: HD pending approval")
    if gate_status((doc.get("release_gate") or {}), "hp") == "pending":
        out.append("HP pending approval")
    return out


def render(doc: dict) -> str:
    """Render ``docs/STATUS.md`` with the wave table, slice table and the HP gate."""
    slices = doc.get("slices") or []
    waves = _wave_index(doc)

    counts: dict[str, int] = {}
    for slice_doc in slices:
        state = str(slice_doc.get("state", "?"))
        counts[state] = counts.get(state, 0) + 1

    hp = (doc.get("release_gate") or {}).get("hp") or {}
    lines = [
        "# Status wycinków Unity (generated)",
        "",
        "> Plik generowany przez `task status` z `delivery/slices.yaml`. Nie edytuj ręcznie.",
        f"> Aktualizacja danych: {doc.get('updated', '?')}",
        "",
        "## Podsumowanie",
        "",
        "| Stan | Liczba |",
        "|---|---|",
    ]
    for state in sorted(counts):
        lines.append(f"| `{state}` | {counts[state]} |")
    lines.append(f"| Fale | {len(waves)} |")

    lines += [
        "",
        "## Fale",
        "",
        "| Fala | Tytuł | Wycinki | HD |",
        "|---|---|---|---|",
    ]
    for wave_id in sorted(waves):
        wave = waves[wave_id]
        listed = ", ".join(f"`{ref}`" for ref in wave.get("slices") or []) or "—"
        lines.append(
            f"| `{wave_id}` | {wave.get('title')} | {listed} | `{gate_status(wave, 'hd')}` |"
        )

    lines += [
        "",
        "## Wycinki",
        "",
        "| Slice | Fala | Ryzyko | Stan | HR | Budżet | Testy | Blokery |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for slice_doc in slices:
        sid = slice_doc.get("id")
        budget = slice_doc.get("budget") or {}
        budget_cell = " / ".join(
            f"{budget.get(key) if budget.get(key) is not None else '?'}≤{budget.get(f'{key}_max', '?')}"
            for key in BUDGET_KEYS
        )
        tests = ", ".join(slice_doc.get("tests", [])) or "—"
        blockers = ", ".join(slice_doc.get("blockers", [])) or "—"
        lines.append(
            f"| `{sid}` | `{slice_doc.get('wave')}` | `{slice_doc.get('risk')}` | "
            f"`{slice_doc.get('state')}` | `{gate_status(slice_doc.get('gates'), 'hr')}` | "
            f"{budget_cell} | {tests} | {blockers} |"
        )

    lines += [
        "",
        "## Wydanie (HP)",
        "",
        "| Bramka | Status | Zatwierdził | Data | Komentarz |",
        "|---|---|---|---|---|",
        f"| `HP` | `{hp.get('status', '?')}` | {hp.get('approved_by') or '—'} | "
        f"{hp.get('approved_at') or '—'} | {hp.get('comment') or '—'} |",
    ]

    alerts = warnings(doc)
    lines += ["", "## Alerty", ""]
    lines += [f"- {alert}" for alert in alerts] if alerts else ["- brak"]
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate delivery/slices.yaml (v2 waves) and render docs/STATUS.md."
    )
    parser.add_argument("--slices", default="delivery/slices.yaml")
    parser.add_argument("--out", default="docs/STATUS.md")
    parser.add_argument("--check", action="store_true", help="Fail if docs/STATUS.md is stale.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail on Slice Budget violations (blockers/gates stay warnings).",
    )
    args = parser.parse_args()

    slices_path = Path(args.slices)
    if not slices_path.exists():
        print(f"status: missing {slices_path}", file=sys.stderr)
        return 1
    doc = yaml.safe_load(slices_path.read_text(encoding="utf-8"))
    errors = validate(doc)
    if errors:
        print(f"status: {len(errors)} validation error(s):", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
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

    alerts = warnings(doc)
    for alert in alerts:
        print(f"status: warning: {alert}", file=sys.stderr)
    budget_warnings = [alert for alert in alerts if "(Slice Budget)" in alert]
    if args.strict and budget_warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
