"""Detect breaking OpenAPI changes and their blast radius in the CASE-LLM model (U-20).

Two jobs:

1. Diff the working-tree ``openapi.json`` against a git ref and report breaking changes
   (removed operations/schemas/properties, retyped properties).
2. For every changed operation, walk the model graph (page edges + ``crossReferences``) up to
   ``--max-depth`` hops (default 2) and print the affected page/node/label so a reviewer sees
   *what the contract change touches*, not just that it broke.

Fail-closed: when the base ref is unreadable the tool exits with ``2``. Pass
``--allow-missing-base`` to consciously bypass that (e.g. a fresh repo without ``origin/main``).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import deque
from pathlib import Path
from typing import Any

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


def _xref_targets(value: Any, page_id: str) -> list[tuple[str, str]]:
    """Normalise a ``crossReferences`` payload into ``(pageId, nodeId)`` pairs."""
    targets: list[tuple[str, str]] = []
    for entry in value if isinstance(value, list) else []:
        if isinstance(entry, str):
            targets.append((page_id, entry))
        elif isinstance(entry, dict) and entry.get("targetNodeId"):
            targets.append((str(entry.get("targetPageId") or page_id), str(entry["targetNodeId"])))
    return targets


def build_model_graph(doc: dict) -> tuple[dict[tuple[str, str], set[tuple[str, str]]], dict[tuple[str, str], str], dict[str, tuple[str, str]]]:
    """Return ``(adjacency, labels, operationId -> (pageId, nodeId))``.

    Edges are undirected on purpose: a contract change on an API node affects both the
    services it calls and the clients that depend on it.
    """
    graph: dict[tuple[str, str], set[tuple[str, str]]] = {}
    labels: dict[tuple[str, str], str] = {}
    op_nodes: dict[str, tuple[str, str]] = {}

    for page in doc.get("pages", []):
        page_id = str(page.get("id"))
        for node in page.get("nodes", []):
            key = (page_id, str(node.get("id")))
            labels[key] = str(node.get("label", key[1]))
            graph.setdefault(key, set())
            attrs = node.get("attributes") or {}
            op_id = attrs.get("operationId")
            if isinstance(op_id, str) and op_id:
                op_nodes[op_id] = key


        for edge in page.get("edges", []):
            source = (page_id, str(edge.get("source")))
            target = (page_id, str(edge.get("target")))
            graph.setdefault(source, set()).add(target)
            graph.setdefault(target, set()).add(source)

        for node in page.get("nodes", []):
            key = (page_id, str(node.get("id")))
            for target in _xref_targets(node.get("crossReferences"), page_id):
                graph.setdefault(key, set()).add(target)
                graph.setdefault(target, set()).add(key)

    return graph, labels, op_nodes


def blast_radius(
    graph: dict[tuple[str, str], set[tuple[str, str]]],
    labels: dict[tuple[str, str], str],
    start: tuple[str, str],
    max_depth: int,
) -> list[dict[str, Any]]:
    """BFS over the model graph; returns one entry per reachable node with its distance."""
    seen: dict[tuple[str, str], int] = {start: 0}
    queue: deque[tuple[tuple[str, str], int]] = deque([(start, 0)])
    while queue:
        node, depth = queue.popleft()
        if depth >= max_depth:
            continue
        for neighbour in sorted(graph.get(node, ())):
            if neighbour in seen:
                continue
            seen[neighbour] = depth + 1
            queue.append((neighbour, depth + 1))
    return [
        {
            "page": page_id,
            "node": node_id,
            "label": labels.get((page_id, node_id), node_id),
            "depth": depth,
        }
        for (page_id, node_id), depth in sorted(seen.items(), key=lambda item: (item[1], item[0]))
    ]


def render_markdown(report: dict[str, Any]) -> str:
    lines = ["## OpenAPI contract diff", ""]
    if report.get("base_unavailable"):
        lines.append("> Base ref unavailable - blast radius not evaluated (fail-closed).")
        return "\n".join(lines) + "\n"

    lines.append(f"**Breaking changes:** {len(report['breaking'])}")
    lines.append(f"**Additive changes:** {len(report['info'])}")
    if report["breaking"]:
        lines += ["", "| Breaking change |", "|---|"]
        lines += [f"| `{entry}` |" for entry in report["breaking"]]

    if report["blast"]:
        lines += ["", "### Blast radius", "", "| Operation | Page | Node | Label | Depth |", "|---|---|---|---|---|"]
        for item in report["blast"]:
            lines.append(
                f"| `{item['operationId']}` | {item['page']} | `{item['node']}` | {item['label']} | {item['depth']} |"
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect breaking OpenAPI changes and model blast radius.")
    parser.add_argument("--current", default="openapi.json")
    parser.add_argument("--base-ref", default="origin/main")
    parser.add_argument("--allow-breaking", action="store_true")
    parser.add_argument("--allow-missing-base", action="store_true")
    parser.add_argument(
        "--case-file",
        default="docs/real-estate-agent/arch/real-estate-agent.case.json",
    )
    parser.add_argument("--max-depth", type=int, default=2)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--comment-file", default="")
    args = parser.parse_args()

    current = load_current(args.current)
    base = load_base(args.base_ref, args.current)
    if base is None:
        message = f"openapi:diff: base ref '{args.base_ref}' unavailable"
        if not args.allow_missing_base:
            print(f"{message}; failing closed (pass --allow-missing-base to bypass)", file=sys.stderr)
            report = {"base_unavailable": True, "breaking": [], "info": [], "blast": []}
            if args.comment_file:
                Path(args.comment_file).write_text(render_markdown(report), encoding="utf-8")
            if args.format == "json":
                print(json.dumps(report, indent=2, ensure_ascii=False))
            return 2
        print(f"{message}; continuing because --allow-missing-base was given", file=sys.stderr)
        report = {"base_unavailable": True, "breaking": [], "info": [], "blast": []}
        if args.comment_file:
            Path(args.comment_file).write_text(render_markdown(report), encoding="utf-8")
        if args.format == "json":
            print(json.dumps(report, indent=2, ensure_ascii=False))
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

    blast: list[dict[str, Any]] = []
    case_path = Path(args.case_file)
    if case_path.exists():
        graph, labels, op_nodes = build_model_graph(json.loads(case_path.read_text(encoding="utf-8")))
        for op_id in sorted(changed_ops):
            start = op_nodes.get(op_id)
            if start is None:
                blast.append(
                    {"operationId": op_id, "page": "-", "node": "-", "label": "(no node in case.json)", "depth": 0}
                )
                continue
            for item in blast_radius(graph, labels, start, args.max_depth):
                blast.append({"operationId": op_id, **item})

    report = {"breaking": breaking, "info": info, "changed_operations": sorted(changed_ops), "blast": blast}

    if args.comment_file:
        Path(args.comment_file).write_text(render_markdown(report), encoding="utf-8")

    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        for line in info:
            print(f"INFO  {line}")
        for line in breaking:
            print(f"BREAK {line}")
        for item in blast:
            print(
                f"BLAST {item['operationId']} -> {item['page']}/{item['node']} "
                f"({item['label']}) depth={item['depth']}"
            )

    if breaking and not args.allow_breaking:
        if args.format == "text":
            print(f"openapi:diff FAILED ({len(breaking)} breaking change(s))")
        return 1
    if args.format == "text":
        print(f"openapi:diff PASS ({len(breaking)} breaking, {len(info)} additive)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
