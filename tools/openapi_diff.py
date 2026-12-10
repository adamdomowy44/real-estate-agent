"""Detect breaking OpenAPI changes between the working tree and a git ref (U-20)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}


def load_current(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_base(ref: str, path: str) -> dict | None:
    try:
        out = subprocess.run(
            ["git", "show", f"{ref}:{path}"],
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(out.stdout)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return None


def operations(doc: dict) -> dict[str, dict]:
    ops: dict[str, dict] = {}
    for path, item in (doc.get("paths") or {}).items():
        for method, op in item.items():
            if method.lower() in HTTP_METHODS:
                ops[f"{method.upper()} {path}"] = op
    return ops


def schema_props(doc: dict) -> dict[str, dict[str, str | None]]:
    out: dict[str, dict[str, str | None]] = {}
    for name, schema in (doc.get("components", {}).get("schemas") or {}).items():
        props = schema.get("properties") or {}
        out[name] = {key: value.get("type") for key, value in props.items()}
    return out


def load_case_operations(path: str) -> dict[str, tuple[str, str, str]]:
    case_path = Path(path)
    if not case_path.exists():
        return {}
    doc = json.loads(case_path.read_text(encoding="utf-8"))
    out: dict[str, tuple[str, str, str]] = {}
    for page in doc.get("pages", []):
        for node in page.get("nodes", []):
            attrs = node.get("attributes") or {}
            op_id = attrs.get("operationId")
            if isinstance(op_id, str) and op_id:
                out[op_id] = (
                    str(page.get("id", "?")),
                    str(node.get("id", "?")),
                    str(node.get("label", "?")),
                )
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect breaking OpenAPI changes.")
    parser.add_argument("--current", default="openapi.json")
    parser.add_argument("--base-ref", default="origin/main")
    parser.add_argument("--allow-breaking", action="store_true")
    parser.add_argument(
        "--case-file",
        default="docs/real-estate-agent/arch/real-estate-agent.case.json",
    )
    args = parser.parse_args()

    current = load_current(args.current)
    base = load_base(args.base_ref, args.current)
    if base is None:
        print(f"openapi:diff: base ref '{args.base_ref}' unavailable; skipping")
        return 0

    breaking: list[str] = []
    info: list[str] = []

    cur_ops, base_ops = operations(current), operations(base)
    for op in sorted(set(base_ops) - set(cur_ops)):
        breaking.append(f"removed operation {op}")
    for op in sorted(set(cur_ops) - set(base_ops)):
        info.append(f"added operation {op}")

    cur_schemas, base_schemas = schema_props(current), schema_props(base)
    for name in sorted(set(base_schemas) & set(cur_schemas)):
        for prop in sorted(set(base_schemas[name]) - set(cur_schemas[name])):
            breaking.append(f"{name}: removed property {prop}")
        for prop in sorted(set(cur_schemas[name]) & set(base_schemas[name])):
            if cur_schemas[name][prop] != base_schemas[name][prop]:
                breaking.append(
                    f"{name}.{prop}: type {base_schemas[name][prop]} -> {cur_schemas[name][prop]}"
                )
    for name in sorted(set(cur_schemas) - set(base_schemas)):
        info.append(f"added schema {name}")
    for name in sorted(set(base_schemas) - set(cur_schemas)):
        breaking.append(f"removed schema {name}")

    case_ops = load_case_operations(args.case_file)
    changed_ops: set[str] = set()
    for op in sorted(set(base_ops) - set(cur_ops)):
        op_id = base_ops[op].get("operationId")
        if op_id:
            changed_ops.add(op_id)
    for op in sorted(set(cur_ops) & set(base_ops)):
        if cur_ops[op] != base_ops[op]:
            op_id = cur_ops[op].get("operationId") or base_ops[op].get("operationId")
            if op_id:
                changed_ops.add(op_id)

    for line in info:
        print(f"INFO  {line}")
    for line in breaking:
        print(f"BREAK {line}")
    for op_id in sorted(changed_ops):
        target = case_ops.get(op_id)
        if target:
            print(f"BLAST {op_id} -> {target[0]}/{target[1]} ({target[2]})")
        else:
            print(f"BLAST {op_id} -> (no node in case.json)")

    if breaking and not args.allow_breaking:
        print(f"openapi:diff FAILED ({len(breaking)} breaking change(s))")
        return 1
    print(f"openapi:diff PASS ({len(breaking)} breaking, {len(info)} additive)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
