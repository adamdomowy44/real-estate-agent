"""Slice lifecycle: Definition-of-Ready start and gate-checked done (L-03, U-05).

``start``
    1. DoR: no open ``blockers`` (unless ``--allow-deferred``), Slice Budget not exceeded,
       the slice wave gate ``hd`` is ``approved`` and WIP (``in_progress``) stays below 2.
    2. Risk hint: keywords in the title / UC / FN / paths suggest ``R3`` (auth, login,
       password, payment, contract), ``R2`` (hatchet, llm, rls, trgm, sse, push) or ``R1``.
       A declared risk lower than the suggestion only warns — the human keeps the call.
    3. Writes ``state: in_progress`` and ``started_at: YYYY-MM-DD`` when ``started_at`` is null.

``done``
    1. ``R2``/``R3`` require ``gates.hr.status == approved``; every slice requires its
       wave ``hd`` gate approved.
    2. Writes ``state: done``, ``deployed_sha: <sha>`` and ``done_at: YYYY-MM-DD``.

YAML is patched line-by-line so comments and ordering in ``delivery/slices.yaml`` survive.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

import yaml

RISK_ORDER = {"R1": 1, "R2": 2, "R3": 3}
RISK_KEYWORDS = {
    "R3": ("auth", "login", "password", "payment", "contract"),
    "R2": ("hatchet", "llm", "rls", "trgm", "sse", "push"),
}
BUDGET_KEYS = ("screens", "endpoints", "migrations")
MAX_WIP = 2
DONE_ALLOWED_STATES = {"in_progress", "implemented", "dev_ready"}


def _slice_index(document: dict) -> dict[str, dict]:
    return {
        str(item.get("id")): item
        for item in (document.get("slices") or [])
        if isinstance(item, dict)
    }


def _wave_index(document: dict) -> dict[str, dict]:
    return {
        str(item.get("id")): item
        for item in (document.get("waves") or [])
        if isinstance(item, dict)
    }


def _gate_status(document: dict | None, gate: str) -> str:
    return (((document or {}).get(gate) or {}).get("status")) or "not_started"


def suggest_risk(slice_doc: dict) -> str:
    """Return the risk class suggested by the slice title, UC/FN ids and declared paths."""
    haystack = " ".join(
        [
            str(slice_doc.get("title", "")),
            " ".join(str(item) for item in slice_doc.get("uc") or []),
            " ".join(str(item) for item in slice_doc.get("fn") or []),
            " ".join(str(item) for item in slice_doc.get("paths") or []),
        ]
    ).lower()
    for risk in ("R3", "R2"):
        if any(keyword in haystack for keyword in RISK_KEYWORDS[risk]):
            return risk
    return "R1"


def _block(text: str, slice_id: str) -> tuple[int, int] | None:
    header = re.compile(rf"^  - id: {re.escape(slice_id)}\n", re.MULTILINE)
    match = header.search(text)
    if not match:
        return None
    following = re.compile(r"^  - id: ", re.MULTILINE).search(text, match.end())
    end = following.start() if following else len(text)
    return match.start(), end


def _patch_field(block: str, field: str, value: str) -> str:
    return re.sub(rf"^    {field}: .*$", f"    {field}: {value}", block, count=1, flags=re.MULTILINE)


def _blockers(slice_doc: dict) -> list[str]:
    return [str(item) for item in slice_doc.get("blockers") or []]


def _budget_overruns(slice_doc: dict) -> list[str]:
    budget = slice_doc.get("budget") or {}
    overruns: list[str] = []
    for key in BUDGET_KEYS:
        value, limit = budget.get(key), budget.get(f"{key}_max")
        if isinstance(value, int) and isinstance(limit, int) and value > limit:
            overruns.append(f"{key} {value} > {limit}")
    return overruns


def _wip_count(document: dict, excluding: str) -> int:
    return sum(
        1
        for slice_doc in document.get("slices") or []
        if isinstance(slice_doc, dict)
        and slice_doc.get("state") == "in_progress"
        and str(slice_doc.get("id")) != excluding
    )


def _load(path: Path) -> dict | None:
    if not path.exists():
        print(f"slice: missing {path}", file=sys.stderr)
        return None
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict):
        print(f"slice: {path} must be a mapping", file=sys.stderr)
        return None
    return document


def start(args: argparse.Namespace) -> int:
    path = Path(args.slices)
    document = _load(path)
    if document is None:
        return 2

    slices = _slice_index(document)
    slice_doc = slices.get(args.slice_id)
    if slice_doc is None:
        print(f"slice: unknown slice {args.slice_id}", file=sys.stderr)
        return 2

    current_state = str(slice_doc.get("state") or "")
    if current_state != "not_started":
        print(
            f"slice: cannot start {args.slice_id}: current state is '{current_state}' "
            "(only 'not_started' slices can be started)",
            file=sys.stderr,
        )
        return 1

    wave_id = str(slice_doc.get("wave") or "")
    wave = _wave_index(document).get(wave_id)
    if wave is None:
        print(f"slice: {args.slice_id} references unknown wave {wave_id}", file=sys.stderr)
        return 1

    blockers = _blockers(slice_doc)
    if blockers and not args.allow_deferred:
        print(
            f"slice: DoR failed for {args.slice_id}: open blocker(s) {', '.join(blockers)} "
            "(use --allow-deferred to accept the deferral)",
            file=sys.stderr,
        )
        return 1

    overruns = _budget_overruns(slice_doc)
    if overruns:
        print(
            f"slice: DoR failed for {args.slice_id}: Slice Budget exceeded ({'; '.join(overruns)})",
            file=sys.stderr,
        )
        return 1

    if _gate_status(wave, "hd") != "approved":
        print(
            f"slice: DoR failed for {args.slice_id}: {wave_id}.hd is "
            f"{_gate_status(wave, 'hd')} (run: task gate:approve GATE=hd ...)",
            file=sys.stderr,
        )
        return 1

    wip = _wip_count(document, excluding=args.slice_id)
    if wip >= MAX_WIP:
        print(
            f"slice: DoR failed for {args.slice_id}: WIP limit {MAX_WIP} reached "
            f"({wip} slice(s) already in_progress)",
            file=sys.stderr,
        )
        return 1

    suggested = suggest_risk(slice_doc)
    declared = str(slice_doc.get("risk") or "R1")
    if RISK_ORDER.get(declared, 0) < RISK_ORDER[suggested]:
        print(
            f"slice: warning: {args.slice_id} declares risk {declared} but the title/UC hints "
            f"at {suggested}",
            file=sys.stderr,
        )

    text = path.read_text(encoding="utf-8")
    bounds = _block(text, args.slice_id)
    if bounds is None:
        print(f"slice: {args.slice_id} block not found in {path}", file=sys.stderr)
        return 1
    start, end = bounds
    block = text[start:end]
    block = _patch_field(block, "state", "in_progress")
    if re.search(r"^    started_at: (null|~)?$", block, re.MULTILINE):
        block = _patch_field(block, "started_at", datetime.now(UTC).strftime("%Y-%m-%d"))
    path.write_text(text[:start] + block + text[end:], encoding="utf-8", newline="\n")

    print(f"slice: {args.slice_id} started (wave {wave_id}, risk {declared}, suggested {suggested})")
    return 0


def done(args: argparse.Namespace) -> int:
    path = Path(args.slices)
    document = _load(path)
    if document is None:
        return 2

    slices = _slice_index(document)
    slice_doc = slices.get(args.slice_id)
    if slice_doc is None:
        print(f"slice: unknown slice {args.slice_id}", file=sys.stderr)
        return 2

    current_state = str(slice_doc.get("state") or "")
    if current_state not in DONE_ALLOWED_STATES:
        print(
            f"slice: cannot close {args.slice_id}: current state is '{current_state}' "
            f"(expected one of {sorted(DONE_ALLOWED_STATES)})",
            file=sys.stderr,
        )
        return 1

    wave_id = str(slice_doc.get("wave") or "")
    wave = _wave_index(document).get(wave_id)
    if wave is None:
        print(f"slice: {args.slice_id} references unknown wave {wave_id}", file=sys.stderr)
        return 1

    if _gate_status(wave, "hd") != "approved":
        print(
            f"slice: done failed for {args.slice_id}: {wave_id}.hd is "
            f"{_gate_status(wave, 'hd')}",
            file=sys.stderr,
        )
        return 1

    risk = str(slice_doc.get("risk") or "R1")
    if risk in {"R2", "R3"} and _gate_status(slice_doc.get("gates"), "hr") != "approved":
        print(
            f"slice: done failed for {args.slice_id}: risk {risk} requires HR approved "
            f"(got {_gate_status(slice_doc.get('gates'), 'hr')})",
            file=sys.stderr,
        )
        return 1

    if not args.sha.strip():
        print("slice: --sha must be non-empty", file=sys.stderr)
        return 2

    text = path.read_text(encoding="utf-8")
    bounds = _block(text, args.slice_id)
    if bounds is None:
        print(f"slice: {args.slice_id} block not found in {path}", file=sys.stderr)
        return 1
    start, end = bounds
    block = text[start:end]
    block = _patch_field(block, "state", "done")
    block = _patch_field(block, "deployed_sha", args.sha.strip())
    block = _patch_field(block, "done_at", datetime.now(UTC).strftime("%Y-%m-%d"))
    path.write_text(text[:start] + block + text[end:], encoding="utf-8", newline="\n")

    print(f"slice: {args.slice_id} done (sha {args.sha.strip()}, risk {risk}, wave {wave_id})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Slice lifecycle gate (start/done).")
    subparsers = parser.add_subparsers(dest="command", required=True)

    start_parser = subparsers.add_parser("start", help="Run DoR checks and start a slice")
    start_parser.add_argument("--slice", required=True, dest="slice_id")
    start_parser.add_argument("--slices", default="delivery/slices.yaml")
    start_parser.add_argument(
        "--allow-deferred",
        action="store_true",
        help="Accept declared blockers instead of failing DoR",
    )

    done_parser = subparsers.add_parser("done", help="Run release checks and close a slice")
    done_parser.add_argument("--slice", required=True, dest="slice_id")
    done_parser.add_argument("--sha", required=True)
    done_parser.add_argument("--slices", default="delivery/slices.yaml")

    args = parser.parse_args(argv)
    if args.command == "start":
        return start(args)
    return done(args)


if __name__ == "__main__":
    sys.exit(main())
