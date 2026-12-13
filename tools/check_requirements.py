"""Validate slices.yaml references and ID registries against the requirements doc (U-07)."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import yaml


def _section(text: str, start: str, end: str) -> str:
    match = re.search(start + r"(.*?)(?=" + end + r")", text, re.DOTALL)
    return match.group(1) if match else ""


def _ids(section: str, prefix: str) -> list[str]:
    out: list[str] = []
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        found = re.findall(r"(" + prefix + r"-\d{2})", line)
        if found:
            out.append(found[0])
    return out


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

    scr_section = _section(text, r"### 8\.3", r"### 8\.4") or _section(
        text, r"### 8\.2", r"(?:### 8\.3|\n## 9|\Z)"
    )
    raw = {
        "uc": _ids(_section(text, r"### 2\.3", r"### 2\.4"), "UC"),
        "fn": _ids(_section(text, r"### 2\.4", r"### 2\.5"), "FN"),
        "br": _ids(_section(text, r"### 2\.6", r"\n## 3"), "BR"),
        "scr": _ids(scr_section, "SCR"),
        "n": re.findall(r"`(N\d)`", _section(text, r"### 9\.2", r"### 9\.3")),
        "open": _ids(_section(text, r"### 9\.4", r"(?:\n## |\Z)"), "OPEN"),
    }

    errors: list[str] = []
    for key, values in raw.items():
        if key == "scr":
            continue
        duplicates = [value for value, count in Counter(values).items() if count > 1]
        if duplicates:
            errors.append(f"duplicate {key.upper()} definitions: {duplicates}")
    registries = {key: set(values) for key, values in raw.items()}

    for s in doc.get("slices", []):
        sid = s.get("id", "?")
        for key in ("uc", "fn"):
            for token in s.get(key, []):
                if token not in registries[key]:
                    errors.append(f"{sid}: {key} {token} not defined in requirements")
        for token in s.get("tests", []):
            if token not in registries["n"]:
                errors.append(f"{sid}: test {token} not defined in requirements §9.2")
        for token in s.get("blockers", []):
            if token not in registries["open"]:
                errors.append(f"{sid}: blocker {token} not defined in requirements §9.4")

    if errors:
        print(f"requirements:check FAILED ({len(errors)} issue(s)):", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    print(
        "requirements:check PASS "
        f"({len(doc.get('slices', []))} slices; "
        f"UC={len(registries['uc'])} FN={len(registries['fn'])} BR={len(registries['br'])} "
        f"SCR={len(registries['scr'])} N={len(registries['n'])} OPEN={len(registries['open'])})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
