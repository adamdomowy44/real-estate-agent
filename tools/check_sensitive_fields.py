"""Fail if sensitive field names leak into OpenAPI schemas (U-07)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

FORBIDDEN = {
    "password_hash",
    "token_hash",
    "opt_in_token_hash",
    "token_version",
    "vapid_private_key",
    "smtp_password",
    "jwt_secret_key",
    "llm_main_api_key",
    "llm_fb1_api_key",
    "hatchet_client_token",
}


def walk(node: object, path: str, hits: list[str]) -> None:
    if isinstance(node, dict):
        props = node.get("properties")
        if isinstance(props, dict):
            for name in props:
                if name.lower() in FORBIDDEN:
                    hits.append(f"{path}.properties.{name}")
        for key, value in node.items():
            walk(value, f"{path}.{key}", hits)
    elif isinstance(node, list):
        for idx, value in enumerate(node):
            walk(value, f"{path}[{idx}]", hits)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check OpenAPI schemas for sensitive fields.")
    parser.add_argument("--openapi", default="openapi.json")
    args = parser.parse_args()

    path = Path(args.openapi)
    if not path.exists():
        print(f"sensitive:check: missing {path}", file=sys.stderr)
        return 1
    doc = json.loads(path.read_text(encoding="utf-8"))
    hits: list[str] = []
    walk(doc.get("components", {}).get("schemas", {}), "components.schemas", hits)

    if hits:
        print(f"sensitive:check FAILED ({len(hits)} issue(s)):", file=sys.stderr)
        for hit in hits:
            print(f"  - {hit}", file=sys.stderr)
        return 1

    print("sensitive:check PASS (0 sensitive fields in schemas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
