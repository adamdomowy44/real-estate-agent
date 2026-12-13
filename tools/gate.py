"""Record a human gate decision in delivery/slices.yaml (U-05, L-03).

Three gates, three scopes:

* ``--gate hd --wave W1``  fala gotowa do developmentu,
* ``--gate hr --slice SL-01``  wycinek gotowy do release (``--advance`` ustawia
  ``state: in_progress`` + ``started_at``, gdy wycinek był ``not_started``),
* ``--gate hp``  release gate całego wydania.

Niepoprawne kombinacje (np. ``hd`` bez ``--wave``, ``hr`` bez ``--slice``) kończą się
kodem wyjścia ``1`` i nie modyfikują pliku.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

GATES = {"hd", "hr", "hp"}
STATUSES = {"not_started", "pending", "approved", "rejected"}
GATE_LINE_INDENT = {"hd": 4, "hr": 6, "hp": 2}


def _gate_line(gate: str, args: argparse.Namespace, approved_at: str | None) -> str:
    indent = " " * GATE_LINE_INDENT[gate]
    payload = {
        "status": args.status,
        "approved_by": args.by,
        "approved_at": approved_at,
        "requested_at": args.requested_at,
        "case_revision": args.revision,
        "comment": args.comment,
    }
    rendered = ", ".join(f"{key}: {json.dumps(value)}" for key, value in payload.items())
    return f"{indent}{gate}: {{{rendered}}}"


def _block(text: str, header: str, terminators: tuple[str, ...]) -> tuple[int, int] | None:
    """Return ``(start, end)`` of a ``  - id: X`` YAML block."""
    header_re = re.compile(rf"^{re.escape(header)}\n", re.MULTILINE)
    match = header_re.search(text)
    if not match:
        return None
    start = match.start()
    end = len(text)
    for terminator in terminators:
        following = re.compile(terminator, re.MULTILINE).search(text, match.end())
        if following and following.start() < end:
            end = following.start()
    return start, end


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Record a human gate decision in slices.yaml.")
    parser.add_argument("--slices", default="delivery/slices.yaml")
    parser.add_argument("--gate", required=True, choices=sorted(GATES))
    parser.add_argument("--wave", default=None, dest="wave_id")
    parser.add_argument("--slice", default=None, dest="slice_id")
    parser.add_argument("--status", required=True, choices=sorted(STATUSES))
    parser.add_argument("--by", default=None)
    parser.add_argument("--at", default=None)
    parser.add_argument("--requested-at", default=None, dest="requested_at")
    parser.add_argument("--revision", default=None)
    parser.add_argument("--comment", default=None)
    parser.add_argument(
        "--advance",
        action="store_true",
        help="With hr + approved: set state=in_progress and started_at when still not_started",
    )
    args = parser.parse_args(argv)

    if args.revision and not re.fullmatch(r"[a-f0-9]{64}", args.revision):
        print("gate: --revision must be a 64-char SHA-256 hex string", file=sys.stderr)
        return 1

    if args.gate == "hd":
        if not args.wave_id:
            print("gate: --gate hd requires --wave", file=sys.stderr)
            return 1
        if args.slice_id:
            print("gate: --gate hd does not accept --slice", file=sys.stderr)
            return 1
    elif args.gate == "hr":
        if not args.slice_id:
            print("gate: --gate hr requires --slice", file=sys.stderr)
            return 1
        if args.wave_id:
            print("gate: --gate hr does not accept --wave", file=sys.stderr)
            return 1
    else:
        if args.wave_id or args.slice_id:
            print("gate: --gate hp does not accept --wave/--slice", file=sys.stderr)
            return 1

    if args.advance and args.gate != "hr":
        print(f"gate: --advance applies only to --gate hr (got {args.gate})", file=sys.stderr)
        return 1

    path = Path(args.slices)
    if not path.exists():
        print(f"gate: missing {path}", file=sys.stderr)
        return 1
    text = path.read_text(encoding="utf-8")

    if args.gate == "hd":
        bounds = _block(
            text,
            f"  - id: {args.wave_id}",
            (r"^  - id: ", r"^release_gate:", r"^slices:"),
        )
        gate_re = re.compile(rf"^ {' ' * (GATE_LINE_INDENT['hd'] - 1)}hd: \{{.*\}}$", re.MULTILINE)
        target = f"wave {args.wave_id}"
    elif args.gate == "hr":
        bounds = _block(text, f"  - id: {args.slice_id}", (r"^  - id: ", r"\Z"))
        gate_re = re.compile(rf"^ {' ' * (GATE_LINE_INDENT['hr'] - 1)}hr: \{{.*\}}$", re.MULTILINE)
        target = f"slice {args.slice_id}"
    else:
        bounds = _block(
            text,
            "release_gate:",
            (r"^waves:", r"^slices:", r"^test_blockers:"),
        )
        gate_re = re.compile(rf"^ {' ' * (GATE_LINE_INDENT['hp'] - 1)}hp: \{{.*\}}$", re.MULTILINE)
        target = "release gate"

    if bounds is None:
        print(f"gate: {target} not found in {path}", file=sys.stderr)
        return 1

    start, end = bounds
    block = text[start:end]
    if not gate_re.search(block):
        print(f"gate: gate {args.gate} not found in {target}", file=sys.stderr)
        return 1

    approved_at = None
    if args.status == "approved":
        approved_at = args.at or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_block = gate_re.sub(_gate_line(args.gate, args, approved_at), block, count=1)

    advanced = False
    if args.advance and args.status == "approved" and args.gate == "hr":
        state_re = re.compile(r"^    state: .*$", re.MULTILINE)
        current_state = state_re.search(new_block)
        if current_state and current_state.group(0).endswith("not_started"):
            new_block = state_re.sub("    state: in_progress", new_block, count=1)
            started_re = re.compile(r"^    started_at: .*$", re.MULTILINE)
            if started_re.search(new_block):
                today = datetime.now(UTC).strftime("%Y-%m-%d")
                new_block = started_re.sub(f"    started_at: {today}", new_block, count=1)
            advanced = True

    updated = text[:start] + new_block + text[end:]
    path.write_text(updated, encoding="utf-8", newline="\n")
    suffix = " -> state in_progress" if advanced else ""
    print(f"gate: {target} {args.gate} -> {args.status}{suffix}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
