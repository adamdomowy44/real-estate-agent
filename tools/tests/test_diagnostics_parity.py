"""Parity between the Python docs gate and the TypeScript CASE-LLM diagnostics (U-07).

The gate keeps its own Tarjan implementation, but the verdict must be identical to
``run_diagnostics`` from ``dist/case-llm-mcp.mjs`` (CASE_LLM/src/domain/diagnosticsService.ts).
These tests pin:

1. TS diagnostics on every page match the checked-in snapshot (cycles + SPOF node ids),
2. Python ``tarjan_scc_cycles`` reports the same cycles as TS,
3. adding a reverse edge creates the same 2-cycle in both implementations.

Skipped when the platform checkout or Node.js is unavailable (the app repo is standalone).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from check_case_docs import tarjan_scc_cycles

REPO_ROOT = Path(__file__).resolve().parents[2]
MODEL = REPO_ROOT / "docs" / "real-estate-agent" / "arch" / "real-estate-agent.case.json"
SNAPSHOT = Path(__file__).parent / "fixtures" / "diagnostics_snapshot.json"
BUNDLE = Path(
    os.environ.get(
        "CASE_LLM_MCP",
        REPO_ROOT.parent / "unity-platform" / "CASE_LLM" / "dist" / "case-llm-mcp.mjs",
    )
)

pytestmark = pytest.mark.skipif(
    not BUNDLE.exists() or shutil.which("node") is None,
    reason=f"TypeScript diagnostics bundle unavailable ({BUNDLE})",
)


def _mcp_call(arguments: dict) -> dict:
    """Run one ``tools/call run_diagnostics`` over MCP stdio."""
    process = subprocess.Popen(
        ["node", str(BUNDLE)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        bufsize=1,
    )
    assert process.stdin and process.stdout
    for payload in (
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "parity-test", "version": "1"},
            },
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "run_diagnostics", "arguments": arguments},
        },
    ):
        process.stdin.write(json.dumps(payload) + "\n")
        process.stdin.flush()

    while True:
        line = process.stdout.readline()
        if not line:
            stderr = process.stderr.read()[:500] if process.stderr else ""
            process.terminate()
            raise AssertionError(f"run_diagnostics produced no response: {stderr}")
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if message.get("id") == 2:
            process.terminate()
            text = (message["result"].get("content") or [{}])[0].get("text", "")
            return json.loads(text)


def _ts_diagnostics(model_path: Path, page_id: str) -> dict:
    payload = _mcp_call({"filePath": str(model_path), "pageId": page_id})
    assert payload.get("ok") is True, payload
    return payload["diagnostics"]


def _page_ids(model_path: Path) -> list[str]:
    data = json.loads(model_path.read_text(encoding="utf-8"))
    return [str(page["id"]) for page in data["pages"]]


def _python_cycles(model_path: Path, page_id: str) -> list[list[str]]:
    data = json.loads(model_path.read_text(encoding="utf-8"))
    page = next(item for item in data["pages"] if item["id"] == page_id)
    nodes = [node for node in page["nodes"] if node.get("type") not in {"note", "group"}]
    edges = [(str(edge["source"]), str(edge["target"])) for edge in page.get("edges", [])]
    return sorted([sorted(cycle) for cycle in tarjan_scc_cycles([str(n["id"]) for n in nodes], edges)])


def _normalized_cycles(raw: list[dict]) -> list[list[str]]:
    return sorted(
        [sorted([str(node) for node in cycle.get("nodeIds", cycle)]) for cycle in raw]
    )


def test_ts_diagnostics_match_snapshot() -> None:
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    actual = {
        page_id: {
            "cycles": _normalized_cycles(_ts_diagnostics(MODEL, page_id).get("cycles") or []),
            "spof": sorted(
                str(node["nodeId"])
                for node in (_ts_diagnostics(MODEL, page_id).get("spofNodes") or [])
            ),
        }
        for page_id in _page_ids(MODEL)
    }
    assert actual == snapshot


def test_python_tarjan_agrees_with_typescript() -> None:
    for page_id in _page_ids(MODEL):
        ts_cycles = _normalized_cycles(_ts_diagnostics(MODEL, page_id).get("cycles") or [])
        assert _python_cycles(MODEL, page_id) == ts_cycles, page_id


def test_reverse_edge_creates_same_cycle_in_both(tmp_path: Path) -> None:
    data = json.loads(MODEL.read_text(encoding="utf-8"))
    page = next(item for item in data["pages"] if item["id"] == "page-2")
    note_or_group = {
        node["id"] for node in page["nodes"] if node.get("type") in {"note", "group"}
    }
    edge = next(
        item
        for item in page["edges"]
        if item["source"] not in note_or_group and item["target"] not in note_or_group
    )
    page["edges"].append(
        {**edge, "id": f"{edge['id']}-reverse", "source": edge["target"], "target": edge["source"]}
    )
    mutated = tmp_path / "mutated.case.json"
    mutated.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    expected = sorted([sorted([edge["source"], edge["target"]])])
    assert _python_cycles(mutated, "page-2") == expected
    ts_cycles = _normalized_cycles(_ts_diagnostics(mutated, "page-2").get("cycles") or [])
    assert ts_cycles == expected

    # Removing the original edge must clear the cycle in both implementations again.
    page["edges"] = [item for item in page["edges"] if item["id"] != edge["id"]]
    cleared = tmp_path / "cleared.case.json"
    cleared.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    assert _python_cycles(cleared, "page-2") == []
    assert _normalized_cycles(_ts_diagnostics(cleared, "page-2").get("cycles") or []) == []
