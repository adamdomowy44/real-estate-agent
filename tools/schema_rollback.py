"""Guarded Alembic downgrade for F6 rollback drills (U-15).

Forward-fix is the default policy for incompatible migrations; this tool exists for the
cases where a schema change must actually be reverted (bad expansion, broken contract) and
for rehearsing that path before it is needed.

Usage:
    uv run --project apps/api python tools/schema_rollback.py            # dry run
    uv run --project apps/api python tools/schema_rollback.py --yes      # downgrade 1 step
    uv run --project apps/api python tools/schema_rollback.py --steps 2 --yes

Safety rails:
- dry run unless ``--yes`` is passed,
- refuses when the database is already at base,
- verifies the revision really moved and prints the resulting head,
- never touches data files; the caller is responsible for a fresh backup.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
API_DIR = REPO_ROOT / "apps" / "api"
REVISION_RE = re.compile(r"^([0-9a-zA-Z_]+)")


def _alembic(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["uv", "run", "alembic", *args],
        cwd=API_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def current_revision() -> str | None:
    """Return the applied revision, or ``None`` when the database is at base.

    ``alembic current`` prints ``<rev> (head)`` for the newest revision and bare ``<rev>``
    for an intermediate one, with ``INFO`` chatter mixed in.
    """
    proc = _alembic("current")
    for line in ((proc.stdout or "") + (proc.stderr or "")).splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("INFO"):
            continue
        match = REVISION_RE.match(stripped)
        if match:
            return match.group(1)
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rollback one or more Alembic revisions.")
    parser.add_argument("--steps", type=int, default=1, help="number of revisions to revert")
    parser.add_argument("--yes", action="store_true", help="actually downgrade (default: dry run)")
    args = parser.parse_args(argv)

    if args.steps < 1:
        print("schema_rollback: --steps must be >= 1", file=sys.stderr)
        return 2
    if not os.environ.get("DATABASE_URL"):
        print("schema_rollback: DATABASE_URL is required", file=sys.stderr)
        return 2

    before = current_revision()
    if before is None:
        print(
            "schema_rollback: database is already at base (nothing to downgrade)",
            file=sys.stderr,
        )
        return 1

    print(f"schema_rollback: current revision {before}, requested -{args.steps}")
    if not args.yes:
        print("schema_rollback: dry run - pass --yes to downgrade")
        return 0

    proc = _alembic("downgrade", f"-{args.steps}")
    if proc.returncode != 0:
        print("schema_rollback: alembic downgrade failed", file=sys.stderr)
        print(proc.stdout[-2000:], file=sys.stderr)
        print(proc.stderr[-2000:], file=sys.stderr)
        return proc.returncode

    after = current_revision()
    if after == before:
        print("schema_rollback: revision did not move; refusing to report success", file=sys.stderr)
        return 1

    print(f"schema_rollback: downgraded {before} -> {after or 'base'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
