"""Projection tests for ``delivery/slices.yaml`` -> ``*.case.json`` (U-05).

The projection is pure Python up to ``--write`` (which talks to the CASE-LLM MCP), so the
contract can be tested offline: same inputs -> no drift, YAML change -> drift.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml

TOOLS_DIR = Path(__file__).resolve().parents[3] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import project_status


_CONSISTENT = {
    # status -> (phase, (h1, h2, h3), deployed)
    "h1_approved": ("F2", ("approved", "not_started", "not_started"), False),
    "h2_approved": ("F3", ("approved", "approved", "not_started"), False),
    "implemented": ("F5", ("approved", "approved", "not_started"), False),
    "dev_ready": ("F6", ("approved", "approved", "pending"), False),
    "done": ("F6", ("approved", "approved", "approved"), True),
}


def _slice(slice_id: str, status: str, tests: list[str] | None = None) -> dict:
    # Keep phase/gates coherent with status: tools/status.py validates the state machine (G-08).
    phase, gates, deployed = _CONSISTENT.get(status, ("F1", ("pending", "not_started", "not_started"), False))
    gate = {
        name: {"status": state, "approved_by": None, "approved_at": None,
               "case_revision": None, "comment": None}
        for name, state in zip(("h1", "h2", "h3"), gates)
    }
    return {
        "id": slice_id,
        "title": f"Slice {slice_id}",
        "uc": ["UC-01"],
        "fn": ["FN-01"],
        "phase": phase,
        "status": status,
        "gates": gate,
        "budget": {"screens_max": 1, "endpoints_max": 1, "migrations_max": 1,
                   "screens": 0, "endpoints": 0, "migrations": 0},
        "tests": tests or ["N5"],
        "blockers": [],
        "deployed_sha": "abcdef1" if deployed else None,
        "started_at": None,
        "done_at": "2026-12-10" if deployed else None,
    }


def _model(nodes: list[dict]) -> dict:
    return {
        "schemaVersion": "1.0",
        "projectName": "fixture",
        "activePageId": "page-0",
        "pages": [{"id": "page-0", "name": "P0: Fixture", "nodes": nodes, "edges": []}],
    }


def _write(tmp_path: Path, slices: list[dict], nodes: list[dict], updated: str = "2026-12-10"):
    slices_path = tmp_path / "slices.yaml"
    slices_path.write_text(
        yaml.safe_dump({"version": 1, "updated": updated, "slices": slices}, allow_unicode=True),
        encoding="utf-8",
    )
    model_path = tmp_path / "fixture.case.json"
    model_path.write_text(json.dumps(_model(nodes), ensure_ascii=False), encoding="utf-8")
    return model_path, slices_path


def _node(node_id: str, slice_id: str, node_type: str = "component", **attrs) -> dict:
    return {
        "id": node_id,
        "type": node_type,
        "label": node_id,
        "attributes": {"slice_id": slice_id, "description": "Dlaczego: x. Co: y.", **attrs},
    }


def _run(model_path: Path, slices_path: Path, *extra: str) -> int:
    return project_status.main(
        ["--model", str(model_path), "--slices", str(slices_path), "--quiet", *extra]
    )


def test_projection_is_clean_when_model_matches_yaml(tmp_path: Path) -> None:
    projected = {
        "implementation_status": "in_progress",
        "slice_progress": "h1=pending h2=not_started h3=not_started",
        "last_change": "2026-12-10:in_progress",
    }
    model_path, slices_path = _write(
        tmp_path, [_slice("SL-01a", "in_progress")], [_node("api", "SL-01", **projected)]
    )
    assert _run(model_path, slices_path, "--check") == 0


def test_status_change_in_yaml_is_detected_before_write(tmp_path: Path) -> None:
    projected = {
        "implementation_status": "in_progress",
        "slice_progress": "h1=pending h2=not_started h3=not_started",
        "last_change": "2026-12-10:in_progress",
    }
    model_path, slices_path = _write(
        tmp_path, [_slice("SL-01a", "in_progress")], [_node("api", "SL-01", **projected)]
    )
    assert _run(model_path, slices_path, "--check") == 0

    changed = yaml.safe_load(slices_path.read_text(encoding="utf-8"))
    changed["slices"][0] = _slice("SL-01a", "done")
    slices_path.write_text(yaml.safe_dump(changed, allow_unicode=True), encoding="utf-8")
    assert _run(model_path, slices_path, "--check") == 1


def test_notes_and_groups_are_skipped(tmp_path: Path) -> None:
    model_path, slices_path = _write(
        tmp_path,
        [_slice("SL-01a", "in_progress")],
        [_node("guide", "SL-01", node_type="note"), _node("grp", "SL-01", node_type="group")],
    )
    assert _run(model_path, slices_path, "--check") == 0
    assert project_status.compute_changes(
        project_status.load_slices(slices_path)["slices"], "2026-12-10",
        project_status.load_model_nodes(model_path),
    ) == {}


def test_shared_node_uses_most_advanced_status(tmp_path: Path) -> None:
    model_path, slices_path = _write(
        tmp_path,
        [_slice("SL-01a", "in_progress"), _slice("SL-05", "done")],
        [_node("shared", "SL-01, SL-05")],
    )
    changes = project_status.compute_changes(
        project_status.load_slices(slices_path)["slices"],
        "2026-12-10",
        project_status.load_model_nodes(model_path),
    )
    assert next(iter(changes.values()))["implementation_status"] == "done"


def test_out_of_scope_only_when_all_owners_are_out_of_scope(tmp_path: Path) -> None:
    model_path, slices_path = _write(
        tmp_path,
        [_slice("SL-01a", "out_of_scope"), _slice("SL-05", "not_started")],
        [_node("shared", "SL-01, SL-05")],
    )
    changes = project_status.compute_changes(
        project_status.load_slices(slices_path)["slices"],
        "2026-12-10",
        project_status.load_model_nodes(model_path),
    )
    assert next(iter(changes.values()))["implementation_status"] == "not_started"


def test_invalid_slices_document_is_rejected(tmp_path: Path) -> None:
    _model_path, slices_path = _write(tmp_path, [_slice("BAD", "in_progress")], [_node("api", "SL-01")])
    with pytest.raises(SystemExit):
        project_status.load_slices(slices_path)
