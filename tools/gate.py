"""Record a human gate decision in delivery/slices.yaml (U-05)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

GATES = {"h1", "h2", "h3"}
STATUSES = {"not_started", "pending", "approved", "rejected"}

# State transitions applied by ``--advance`` after ``STATUS=approved`` (G-08).
# h3 keeps ``dev_ready``/``F6``: it is already set at the end of F5 (standard section 3).
ADVANCE = {
    "h1": ("h1_approved", "F2"),
    "h2": ("h2_approved", "F3"),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Record a human gate decision in slices.yaml.")
    parser.add_argument("--slices", default="delivery/slices.yaml")
    parser.add_argument("--slice", required=True, dest="slice_id")
    parser.add_argument("--gate", required=True, choices=sorted(GATES))
    parser.add_argument("--status", required=True, choices=sorted(STATUSES))
    parser.add_argument("--by", default=None)
    parser.add_argument("--at", default=None)
    parser.add_argument("--revision", default=None)
    parser.add_argument("--comment", default=None)
    parser.add_argument(
        "--advance",
        action="store_true",
        help="After approved h1/h2, also advance slice status and phase in slices.yaml (G-08)",
    )
    parser.add_argument(
        "--no-ui",
        action="store_true",
        help="With --advance on h1: skip F2 (slice has no UI screens) so the phase becomes F3",
    )
    args = parser.parse_args(argv)

    if args.revision and not re.fullmatch(r"[a-f0-9]{64}", args.revision):
        print("gate: --revision must be a 64-char SHA-256 hex string", file=sys.stderr)
        return 1

    path = Path(args.slices)
    if not path.exists():
        print(f"gate: missing {path}", file=sys.stderr)
        return 1
    text = path.read_text(encoding="utf-8")

    block_re = re.compile(
        rf"(^  - id: {re.escape(args.slice_id)}\n(?:.*\n)*?)(?=^  - id: |\Z)", re.MULTILINE
    )
    match = block_re.search(text)
    if not match:
        print(f"gate: slice {args.slice_id} not found", file=sys.stderr)
        return 1
    block = match.group(1)

    gate_re = re.compile(rf"^      {args.gate}: \{{.*\}}$", re.MULTILINE)
    if not gate_re.search(block):
        print(f"gate: {args.gate} not found in {args.slice_id}", file=sys.stderr)
        return 1

    if args.no_ui and (args.gate != "h1" or not args.advance):
        print("gate: --no-ui applies only to --advance on h1", file=sys.stderr)
        return 1

    approved_at = args.at or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_line = (
        f"      {args.gate}: {{status: {args.status}, "
        f"approved_by: {json.dumps(args.by)}, "
        f"approved_at: {json.dumps(approved_at)}, "
        f"case_revision: {json.dumps(args.revision)}, "
        f"comment: {json.dumps(args.comment)}}}"
    )
    new_block = gate_re.sub(new_line, block, count=1)

    if args.advance:
        if args.status != "approved":
            print("gate: --advance requires STATUS=approved; leaving status/phase unchanged", file=sys.stderr)
        elif args.gate not in ADVANCE:
            print(f"gate: --advance has no transition for {args.gate}; keeping dev_ready/F6")
        else:
            new_status, new_phase = ADVANCE[args.gate]
            if args.gate == "h1" and args.no_ui:
                new_phase = "F3"
            for field, value in (("phase", new_phase), ("status", new_status)):
                field_re = re.compile(rf"^    {field}: .*$", re.MULTILINE)
                if not field_re.search(new_block):
                    print(f"gate: {field} field not found in {args.slice_id}", file=sys.stderr)
                    return 1
                new_block = field_re.sub(f"    {field}: {value}", new_block, count=1)

    updated = text[: match.start(1)] + new_block + text[match.end(1) :]
    path.write_text(updated, encoding="utf-8", newline="\n")
    suffix = ""
    if args.advance and args.status == "approved" and args.gate in ADVANCE:
        phase = "F3" if (args.gate == "h1" and args.no_ui) else ADVANCE[args.gate][1]
        suffix = f" -> status {ADVANCE[args.gate][0]}, phase {phase}"
    print(f"gate: {args.slice_id} {args.gate} -> {args.status}{suffix}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
