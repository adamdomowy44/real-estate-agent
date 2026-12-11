"""Project ``delivery/slices.yaml`` status into ``*.case.json`` (U-05).

``delivery/slices.yaml`` is the SSoT for slice progress; the CASE-LLM model is a
projection of it. This tool computes the attribute diff and (optionally) applies it
transactionally through the CASE-LLM MCP server.

Mapping
-------
``slices[].id``            -> nodes whose ``attributes.slice_id`` lists that slice
                              (``SL-01a`` matches the ``SL-01`` token)
``status``                 -> ``implementation_status``
``gates.h1/h2/h3.status``  -> ``slice_progress`` (``h1=... h2=... h3=...``)
``updated`` + ``status``   -> ``last_change`` (``2026-12-10:in_progress``)

Nodes of type ``note``/``group`` are skipped: they document the model, they are not
implementation units.

Usage
-----
    uv run --project apps/api python tools/project_status.py --check   # exit 1 on drift
    uv run --project apps/api python tools/project_status.py --write   # apply via MCP
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL = "docs/real-estate-agent/arch/real-estate-agent.case.json"
DEFAULT_SLICES = "delivery/slices.yaml"
DEFAULT_BUNDLE = (
    REPO_ROOT.parent / "unity-platform" / "CASE_LLM" / "dist" / "case-llm-mcp.mjs"
)

STATUS_MAP = {
    "not_started": "not_started",
    "in_progress": "in_progress",
    "h1_approved": "in_progress",
    "h2_approved": "in_progress",
    "implemented": "done",
    "dev_ready": "done",
    "done": "done",
    "out_of_scope": "out_of_scope",
}
STATUS_RANK = {"not_started": 0, "in_progress": 1, "done": 2}
PROJECTED_KEYS = ("implementation_status", "slice_progress", "last_change")
SKIP_NODE_TYPES = {"note", "group"}


def base_slice_id(slice_id: str) -> str:
    """``SL-01a`` -> ``SL-01`` (sub-slices share the same model nodes)."""
    return re.sub(r"[a-z]$", "", slice_id)


def slice_tokens(raw: Any) -> set[str]:
    if raw is None:
        return set()
    if isinstance(raw, list):
        values = [str(item) for item in raw]
    else:
        values = re.split(r"[,;]", str(raw))
    return {token.strip() for value in values for token in value.split() if token.strip()}


def slice_progress(gates: dict[str, Any]) -> str:
    parts = []
    for gate in ("h1", "h2", "h3"):
        status = str((gates.get(gate) or {}).get("status", "not_started"))
        parts.append(f"{gate}={status}")
    return " ".join(parts)


def desired_attributes(slice_doc: dict[str, Any], updated: str) -> dict[str, str]:
    mapped = STATUS_MAP.get(str(slice_doc.get("status")), "not_started")
    return {
        "implementation_status": mapped,
        "slice_progress": slice_progress(slice_doc.get("gates") or {}),
        "last_change": f"{updated}:{mapped}",
    }


def load_slices(path: Path) -> dict[str, Any]:
    import status as status_tool  # sibling module: structural validation (tools/status.py)
    import yaml

    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    errors = status_tool.validate(document)
    if errors:
        raise SystemExit("slices.yaml is invalid:\n  - " + "\n  - ".join(errors))
    return document


def load_model_nodes(path: Path) -> list[dict[str, Any]]:
    """Return ``{pageId, id, attributes}`` for every implementation node.

    Node ids are only unique per page (four ids repeat across pages), and
    ``apply_patch`` resolves ``update_node`` inside ``pageId``, so the page must be kept.
    """
    document = json.loads(path.read_text(encoding="utf-8"))
    nodes: list[dict[str, Any]] = []
    for page in document.get("pages", []):
        page_id = str(page.get("id"))
        for node in page.get("nodes", []):
            if str(node.get("type", "")) in SKIP_NODE_TYPES:
                continue
            nodes.append(
                {
                    "pageId": page_id,
                    "id": str(node.get("id")),
                    "attributes": node.get("attributes") or {},
                }
            )
    return nodes


def compute_changes(
    slices: list[dict[str, Any]], updated: str, nodes: list[dict[str, Any]]
) -> dict[str, dict[str, str]]:
    """Return ``node id -> {attribute: new value}`` for every drifted node.

    A node may be listed by several slices (``slice_id: "SL-01, SL-05"``). To stay
    deterministic the most advanced status wins (``done`` > ``in_progress`` >
    ``not_started``); ``out_of_scope`` is used only when every owning slice is
    out of scope.
    """
    candidates: dict[tuple[str, str], list[dict[str, Any]]] = {}
    by_key = {(node["pageId"], node["id"]): node for node in nodes}
    for slice_doc in slices:
        slice_id = str(slice_doc.get("id"))
        tokens = {slice_id, base_slice_id(slice_id)}
        for node in nodes:
            if tokens & slice_tokens(node["attributes"].get("slice_id")):
                candidates.setdefault((node["pageId"], node["id"]), []).append(slice_doc)

    wanted: dict[tuple[str, str], dict[str, str]] = {}
    for key, owners in candidates.items():
        resolved = _resolve_slice(owners)
        target = desired_attributes(resolved, updated)
        current = by_key[key]["attributes"]
        updates = {
            key_name: value
            for key_name, value in target.items()
            if str(current.get(key_name, "")) != value
        }
        if updates:
            wanted[key] = updates
    return wanted


def _resolve_slice(owners: list[dict[str, Any]]) -> dict[str, Any]:
    mapped = [(STATUS_MAP.get(str(slice_doc.get("status")), "not_started"), slice_doc) for slice_doc in owners]
    implemented = [pair for pair in mapped if pair[0] != "out_of_scope"]
    if not implemented:
        return mapped[0][1]
    _, winning = max(implemented, key=lambda pair: STATUS_RANK.get(pair[0], 0))
    return winning


def _display_path(path: Path) -> str:
    try:
        return path.relative_to(REPO_ROOT).as_posix()
    except ValueError:  # explicit --model outside the repo (tests, ad-hoc audits)
        return path.name


def restore_key_order(old: Any, new: Any) -> Any:
    """Rebuild ``new`` using ``old``'s key order so the MCP write produces a minimal diff.

    ``apply_patch`` re-serialises the document in Zod schema order, which rewrites every
    line of the file even when a single attribute changes. Reordering restores the
    on-disk layout; values are untouched.
    """
    if isinstance(old, dict) and isinstance(new, dict):
        ordered: dict[str, Any] = {
            key: restore_key_order(old[key], new[key]) for key in old if key in new
        }
        for key, value in new.items():
            ordered.setdefault(key, value)
        return ordered
    if isinstance(old, list) and isinstance(new, list):
        ids_present = all(isinstance(item, dict) and "id" in item for item in new)
        if ids_present:
            old_by_id = {
                item["id"]: item
                for item in old
                if isinstance(item, dict) and "id" in item
            }
            return [
                restore_key_order(old_by_id[item["id"]], item) if item["id"] in old_by_id else item
                for item in new
            ]
        if len(old) == len(new):
            return [restore_key_order(old_item, new_item) for old_item, new_item in zip(old, new)]
    return new


class McpClient:
    """Minimal JSON-RPC client for the CASE-LLM MCP bundle over stdio."""

    def __init__(self, bundle: Path) -> None:
        self._process = subprocess.Popen(
            ["node", str(bundle)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._next_id = 0
        self._call(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "project-status", "version": "1"},
            },
        )
        self._notify("notifications/initialized")

    def _write(self, payload: dict[str, Any]) -> None:
        assert self._process.stdin
        self._process.stdin.write(json.dumps(payload) + "\n")
        self._process.stdin.flush()

    def _notify(self, method: str) -> None:
        self._write({"jsonrpc": "2.0", "method": method})

    def _call(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        self._next_id += 1
        request_id = self._next_id
        self._write({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params})
        assert self._process.stdout is not None
        while True:
            line = self._process.stdout.readline()
            if not line:
                stderr = self._process.stderr.read()[:1000] if self._process.stderr else ""
                raise SystemExit(f"MCP server closed the connection: {stderr}")
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if message.get("id") == request_id:
                if "error" in message:
                    raise SystemExit(f"MCP error: {message['error']}")
                return message.get("result") or {}

    def tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        result = self._call("tools/call", {"name": name, "arguments": arguments})
        content = result.get("content") or []
        text = content[0].get("text", "") if content else ""
        if result.get("isError"):
            raise SystemExit(f"MCP tool {name} failed: {text}")
        return json.loads(text) if text else {}

    def close(self) -> None:
        self._process.terminate()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Project slices.yaml status into the CASE-LLM model.")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--slices", default=DEFAULT_SLICES)
    parser.add_argument("--bundle", default=str(DEFAULT_BUNDLE))
    parser.add_argument("--check", action="store_true", help="exit 1 when the model drifts from slices.yaml")
    parser.add_argument("--write", action="store_true", help="apply the projection through MCP")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    model_path = (REPO_ROOT / args.model).resolve()
    slices_path = (REPO_ROOT / args.slices).resolve()
    document = load_slices(slices_path)
    updated = str(document.get("updated", ""))
    slices = list(document.get("slices", []))

    nodes = load_model_nodes(model_path)
    changes = compute_changes(slices, updated, nodes)

    report = {
        "model": _display_path(model_path),
        "slices": len(slices),
        "drifted_nodes": len(changes),
        "changes": {f"{page_id}/{node_id}": updates for (page_id, node_id), updates in sorted(changes.items())},
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    elif not args.quiet:
        print(f"status:project {model_path.name}: {len(slices)} slice(s), {len(changes)} drifted node(s)")
        for (page_id, node_id), updates in sorted(changes.items()):
            rendered = ", ".join(f"{key}={value}" for key, value in sorted(updates.items()))
            print(f"  {page_id}/{node_id}: {rendered}")

    if args.write and changes:
        bundle = Path(args.bundle)
        if not bundle.exists():
            print(f"CASE-LLM MCP bundle not found: {bundle}", file=sys.stderr)
            return 2
        before = json.loads(model_path.read_text(encoding="utf-8"))
        client = McpClient(bundle)
        try:
            context = client.tool("get_context", {"filePath": str(model_path)})
            revision = context.get("revision")
            if not revision:
                print("get_context returned no revision", file=sys.stderr)
                return 2
            operations = [
                {
                    "op": "update_node",
                    "pageId": page_id,
                    "nodeId": node_id,
                    "attributesPatch": updates,
                }
                for (page_id, node_id), updates in sorted(changes.items())
            ]
            result = client.tool(
                "apply_patch",
                {
                    "filePath": str(model_path),
                    "expectedRevision": revision,
                    "operations": operations,
                },
            )
            if not args.quiet:
                print(f"status:project wrote {len(operations)} node(s), revision {str(result.get('revision'))[:12]}")
        finally:
            client.close()

        after = json.loads(model_path.read_text(encoding="utf-8"))
        model_path.write_text(
            json.dumps(restore_key_order(before, after), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    if args.check and changes:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
