"""Deterministic tests for tools/smoke.py (G-02-SMOKE).

The suite never touches the network: every HTTP case runs against an in-process
``http.server`` on port 0 and every Caddy case runs against a temporary file.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

import smoke

SSE_BUFFERING_HEADER = "X-Accel-Buffering"


def _make_handler(sse_buffering: str | None) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802 - http.server API
            if self.path.startswith("/api/health"):
                body = json.dumps({"status": "ok"}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path.startswith("/api/items/events"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                if sse_buffering is not None:
                    self.send_header(SSE_BUFFERING_HEADER, sse_buffering)
                self.end_headers()
                self.wfile.write(b"event: heartbeat\ndata: {}\n\n")
                return
            if self.path.startswith("/hatchet"):
                self.send_response(200)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *_args: object) -> None:
            """Keep pytest output clean."""

    return Handler


@pytest.fixture()
def mock_server() -> Iterator[object]:
    """Start a parametrisable HTTP server and yield a ``start(sse_buffering)`` factory."""
    servers: list[ThreadingHTTPServer] = []

    def start(sse_buffering: str | None = "no") -> str:
        server = ThreadingHTTPServer(("127.0.0.1", 0), _make_handler(sse_buffering))
        servers.append(server)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        host, port = server.server_address[0], server.server_address[1]
        return f"http://{host}:{port}"

    try:
        yield start
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()


@pytest.fixture()
def no_caddyfile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the Caddy check at a path that does not exist (isolation skipped)."""
    path = tmp_path / "absent-Caddyfile"
    monkeypatch.setattr(smoke, "CADDYFILE", path)
    return path


def test_dry_run_prints_json_plan_without_network(
    capsys: pytest.CaptureFixture[str], no_caddyfile: Path
) -> None:
    assert smoke.main(["--dry-run"]) == 0

    plan = json.loads(capsys.readouterr().out)
    assert plan["base_url"] == smoke.DEFAULT_BASE_URL
    assert plan["timeout"] == smoke.DEFAULT_TIMEOUT
    names = [check["name"] for check in plan["checks"]]
    assert names == ["health", "sse", "caddy"]
    assert plan["checks"][0]["url"] == f"{smoke.DEFAULT_BASE_URL}{smoke.DEFAULT_HEALTH_PATH}"


def test_dry_run_includes_hatchet_check_when_url_is_given(
    capsys: pytest.CaptureFixture[str], no_caddyfile: Path
) -> None:
    assert smoke.main(["--dry-run", "--hatchet-url", "http://127.0.0.1:7077"]) == 0

    plan = json.loads(capsys.readouterr().out)
    assert [check["name"] for check in plan["checks"]][-1] == "hatchet"


def test_all_checks_pass_against_mock_stack(
    mock_server: object, no_caddyfile: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base_url = mock_server("no")  # type: ignore[operator]

    assert smoke.main(["--base-url", base_url, "--timeout", "5"]) == 0

    output = capsys.readouterr().out
    assert "[PASS] health" in output
    assert "[PASS] sse" in output
    assert "smoke: PASS (3 check(s))" in output


def test_sse_without_buffering_header_fails(
    mock_server: object, no_caddyfile: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base_url = mock_server(None)  # type: ignore[operator]

    assert smoke.main(["--base-url", base_url, "--timeout", "5"]) == 1

    output = capsys.readouterr().out
    assert "[FAIL] sse" in output
    assert "X-Accel-Buffering" in output


def test_caddyfile_exposing_hatchet_ports_fails(
    mock_server: object, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    caddyfile = tmp_path / "Caddyfile"
    caddyfile.write_text(
        ":8080 {\n    handle_path /api/* {\n        reverse_proxy api:8000\n    }\n}\n"
        ":7077 {\n    reverse_proxy hatchet:7077\n}\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(smoke, "CADDYFILE", caddyfile)
    base_url = mock_server("no")  # type: ignore[operator]

    assert smoke.main(["--base-url", base_url, "--timeout", "5"]) == 1


def test_caddy_isolation_accepts_the_packaged_edge_config(tmp_path: Path) -> None:
    caddyfile = tmp_path / "Caddyfile"
    caddyfile.write_text(
        ":8080 {\n    handle_path /api/* {\n        reverse_proxy api:8000\n    }\n}\n",
        encoding="utf-8",
    )

    result = smoke.check_caddy_isolation(caddyfile)

    assert result.ok is True
    assert result.name == "caddy"
