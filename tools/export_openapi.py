"""Deterministically export OpenAPI 3.1 JSON from FastAPI without starting a server."""

from __future__ import annotations

import json
from pathlib import Path

from real_estate_agent.main import app

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "openapi.json"


def main() -> None:
    spec = app.openapi()
    OUT.write_text(
        json.dumps(spec, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"Exported {OUT} ({len(spec.get('paths', {}))} paths, {len(spec.get('components', {}).get('schemas', {}))} schemas)")


if __name__ == "__main__":
    main()
