"""Verify that relative documentation links resolve (U-08b).

Scans ``docs/**/*.md`` (when present) and ``README.md`` for Markdown links, rejects
absolute ``file:///`` URLs outright and checks relative targets on disk. Links that point
into the sibling ``unity-platform`` checkout are reported as external (an application-only
CI checkout cannot see them), matching the doc_ref policy in ``check_case_docs.py``.

Usage:
    uv run --project apps/api python tools/check_doc_links.py [--strict-external]
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from urllib.parse import unquote

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SKIP_SCHEMES = ("http://", "https://", "mailto:", "#", "tel:")


def markdown_files() -> list[pathlib.Path]:
    docs_dir = REPO_ROOT / "docs"
    files = sorted(docs_dir.rglob("*.md")) if docs_dir.exists() else []
    readme = REPO_ROOT / "README.md"
    if readme.exists():
        files.append(readme)
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check relative documentation links.")
    parser.add_argument("--strict-external", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    broken: list[tuple[str, str]] = []
    file_urls: list[tuple[str, str]] = []
    external: list[tuple[str, str]] = []

    for path in markdown_files():
        text = path.read_text(encoding="utf-8")
        for match in LINK.finditer(text):
            target = match.group(1)
            if target.startswith("file:///"):
                file_urls.append((path.relative_to(REPO_ROOT).as_posix(), target))
                continue
            if target.startswith(SKIP_SCHEMES):
                continue
            clean = unquote(target.split("#", 1)[0])
            if not clean:
                continue
            resolved = (path.parent / clean).resolve()
            if resolved.exists():
                continue
            if clean.startswith("../unity-platform/"):
                external.append((path.relative_to(REPO_ROOT).as_posix(), clean))
                continue
            broken.append((path.relative_to(REPO_ROOT).as_posix(), clean))

    if not args.quiet:
        for origin, target in file_urls:
            print(f"  [ABS]   {origin} -> {target}")
        for origin, target in broken:
            print(f"  [BROKEN] {origin} -> {target}")
        for origin, target in external:
            print(f"  [EXT]   {origin} -> {target}")

    failures = len(file_urls) + len(broken) + (len(external) if args.strict_external else 0)
    print(
        f"docs:links {'PASS' if not failures else 'FAIL'} "
        f"(absolute={len(file_urls)}, broken={len(broken)}, external={len(external)})"
    )
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
