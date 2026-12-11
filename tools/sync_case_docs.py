"""Keep the CASE-LLM docs gate in sync with the Unity platform template (U-07).

The template copy at ``<platform>/MyFramework/template/*tools*/check_case_docs.py`` is the
canonical implementation; this repository carries a byte-identical vendored copy so the app
CI can run standalone. ``--check`` fails when the copies drift.

Usage:
    uv run --project apps/api python tools/sync_case_docs.py          # copy canon -> repo
    uv run --project apps/api python tools/sync_case_docs.py --check  # fail on drift

Environment:
    UNITY_PLATFORM  path to the platform checkout (default: ../unity-platform)
"""

from __future__ import annotations

import argparse
import filecmp
import os
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PLATFORM = REPO_ROOT.parent / "unity-platform"

CANON_RELATIVE = Path("MyFramework") / "template" / "{% if include_case_llm_mdae %}tools{% endif %}"
FILES = (
    Path("check_case_docs.py"),
    Path("tests") / "conftest.py",
    Path("tests") / "test_check_case_docs.py",
)


def canon_dir() -> Path:
    return Path(os.environ.get("UNITY_PLATFORM", DEFAULT_PLATFORM)) / CANON_RELATIVE


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync the canonical CASE-LLM docs gate.")
    parser.add_argument("--check", action="store_true", help="fail instead of copying")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    source_root = canon_dir()
    if not source_root.is_dir():
        print(
            f"sync_case_docs: canonical template not found at {source_root}\n"
            "Set UNITY_PLATFORM to the platform checkout.",
            file=sys.stderr,
        )
        return 2

    drift: list[str] = []
    for relative in FILES:
        source = source_root / relative
        target = REPO_ROOT / "tools" / relative
        if not source.exists():
            print(f"sync_case_docs: missing canonical file {source}", file=sys.stderr)
            return 2
        if not target.exists() or not filecmp.cmp(source, target, shallow=False):
            drift.append(relative.as_posix())
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)

    if args.check:
        if drift:
            print("tools:sync:check FAILED - drifted files:")
            for relative in drift:
                print(f"  - tools/{relative}")
            return 1
        if not args.quiet:
            print("tools:sync:check PASS (canon and vendored copy are identical)")
        return 0

    if not args.quiet:
        print(f"tools:sync: copied {len(drift)} file(s) from {source_root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
