"""Contract diff + blast radius tests (U-20).

Each test builds a throw-away git repo so the tool's ``git show <ref>:openapi.json`` path is
exercised for real, without touching the project history.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
TOOL = TOOLS_DIR / "openapi_diff.py"

BASE_OPENAPI = {
    "openapi": "3.1.0",
    "paths": {
        "/items": {
            "get": {"operationId": "items_list", "responses": {"200": {"description": "ok"}}},
            "post": {"operationId": "items_create", "responses": {"201": {"description": "ok"}}},
        }
    },
    "components": {"schemas": {"Item": {"properties": {"id": {"type": "string"}}}}},
}

CASE = {
    "pages": [
        {
            "id": "page-1",
            "nodes": [
                {"id": "api", "label": "API", "type": "component", "attributes": {"operationId": "items_list"}},
                {
                    "id": "service",
                    "label": "Service",
                    "type": "component",
                    "attributes": {},
                    "crossReferences": [{"targetPageId": "page-1", "targetNodeId": "db"}],
                },
                {"id": "db", "label": "Database", "type": "component", "attributes": {}},
                {"id": "far", "label": "Far away", "type": "component", "attributes": {}},
            ],
            "edges": [
                {"id": "e1", "source": "api", "target": "service"},
                {"id": "e2", "source": "db", "target": "far"},
            ],
        }
    ]
}


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def _repo(tmp_path: Path, current: dict | None = None) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "openapi.json").write_text(json.dumps(BASE_OPENAPI), encoding="utf-8")
    (repo / "case.json").write_text(json.dumps(CASE), encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "base")
    if current is not None:
        (repo / "openapi.json").write_text(json.dumps(current), encoding="utf-8")
    return repo


def _run(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(TOOL), "--case-file", "case.json", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_missing_base_fails_closed(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    proc = _run(repo, "--base-ref", "origin/nope")
    assert proc.returncode == 2
    assert "failing closed" in (proc.stdout + proc.stderr)


def test_allow_missing_base_bypasses_the_gate(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    proc = _run(repo, "--base-ref", "origin/nope", "--allow-missing-base")
    assert proc.returncode == 0


def test_removed_operation_is_breaking_and_reports_blast_radius(tmp_path: Path) -> None:
    current = json.loads(json.dumps(BASE_OPENAPI))
    del current["paths"]["/items"]["get"]
    repo = _repo(tmp_path, current=current)

    proc = _run(repo, "--base-ref", "HEAD")
    assert proc.returncode == 1
    assert "BREAK removed operation GET /items" in proc.stdout
    assert "BLAST items_list" in proc.stdout

    proc_json = _run(repo, "--base-ref", "HEAD", "--format", "json")
    report = json.loads(proc_json.stdout)
    assert report["breaking"] == ["removed operation GET /items"]

    depths = {(item["node"], item["depth"]) for item in report["blast"] if item["operationId"] == "items_list"}
    assert ("api", 0) in depths
    assert ("service", 1) in depths  # page edge
    assert ("db", 2) in depths  # crossReference reached in the second hop
    assert "far" not in json.dumps(report["blast"])  # third hop exceeds --max-depth 2


def test_comment_file_is_written(tmp_path: Path) -> None:
    current = json.loads(json.dumps(BASE_OPENAPI))
    del current["paths"]["/items"]["get"]
    repo = _repo(tmp_path, current=current)

    proc = _run(repo, "--base-ref", "HEAD", "--comment-file", "blast.md")
    assert proc.returncode == 1
    markdown = (repo / "blast.md").read_text(encoding="utf-8")
    assert "## OpenAPI contract diff" in markdown
    assert "removed operation GET /items" in markdown
    assert "| `items_list` |" in markdown


def test_max_depth_limits_the_walk(tmp_path: Path) -> None:
    current = json.loads(json.dumps(BASE_OPENAPI))
    del current["paths"]["/items"]["get"]
    repo = _repo(tmp_path, current=current)

    proc = _run(repo, "--base-ref", "HEAD", "--format", "json", "--max-depth", "1")
    report = json.loads(proc.stdout)
    nodes = {item["node"] for item in report["blast"] if item["operationId"] == "items_list"}
    assert nodes == {"api", "service"}
