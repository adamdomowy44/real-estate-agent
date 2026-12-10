"""Validate slices.yaml references against the consolidated requirements doc (U-07)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate slices.yaml against the requirements document.")
    parser.add_argument("--slices", default="delivery/slices.yaml")
    parser.add_argument(
        "--requirements",
        default="docs/real-estate-agent/requrements_real-estate-agent_for_unity_app.md",
    )
    args = parser.parse_args()

    slices_path = Path(args.slices)
    req_path = Path(args.requirements)
    for path in (slices_path, req_path):
        if not path.exists():
            print(f"requirements:check: missing {path}", file=sys.stderr)
            return 1

    doc = yaml.safe_load(slices_path.read_text(encoding="utf-8"))
    text = req_path.read_text(encoding="utf-8")
    match = re.search(r"### 9\.2(.*?)(?=\n### 9\.3)", text, re.DOTALL)
    n_section = match.group(1) if match else ""

    errors: list[str] = []
    for s in doc.get("slices", []):
        sid = s.get("id", "?")
        for key in ("uc", "fn", "blockers"):
            for token in s.get(key, []):
                if token not in text:
                    errors.append(f"{sid}: {key} token {token} not found in requirements")
        for token in s.get("tests", []):
            if token not in n_section:
                errors.append(f"{sid}: test {token} not defined in requirements §9.2")

    if errors:
        print(f"requirements:check FAILED ({len(errors)} issue(s)):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"requirements:check PASS ({len(doc.get('slices', []))} slices)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
