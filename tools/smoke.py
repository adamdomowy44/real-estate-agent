"""Deterministic DEV/OCI HTTP + SSE + Caddy isolation smoke checks (G-02-SMOKE).

Runs after ``oci:deploy`` and before ``slice:done``: proves the stack answers the
health endpoint, streams SSE without proxy buffering, and that the edge proxy never
exposes the Hatchet control ports (``8888``/``7077``).

Standard library only (``urllib.request``, ``argparse``, ``json``) so the check also
works on a bare host without the ``apps/api`` virtualenv extras.

Usage:
    uv run --project apps/api python tools/smoke.py --dry-run
    uv run --project apps/api python tools/smoke.py --base-url http://127.0.0.1:8080
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
CADDYFILE = REPO_ROOT / "infra" / "Caddyfile"

DEFAULT_BASE_URL = "http://127.0.0.1:8080"
DEFAULT_HEALTH_PATH = "/api/health"
DEFAULT_SSE_PATH = "/api/items/events?_max_events=1"
DEFAULT_TIMEOUT = 5.0
EXPECTED_SSE_CONTENT_TYPE = "text/event-stream"
EXPECTED_SSE_BUFFERING_HEADER = ("X-Accel-Buffering", "no")
FORBIDDEN_CADDY_LISTENERS = (":8888", ":7077")


@dataclass(frozen=True)
class Check:
    """One smoke assertion result."""

    name: str
    ok: bool
    detail: str


def _http_get(url: str, timeout: float) -> tuple[int, dict[str, str], bytes]:
    """Perform one GET and return ``(status, headers, body)`` (body may be empty)."""
    request = urllib.request.Request(url, method="GET", headers={"Accept": "*/*"})
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 - DEV/OCI URL
        headers = {key: value for key, value in response.headers.items()}
        body = response.read(65536)
        return int(response.status), headers, body


def _header(headers: dict[str, str], name: str) -> str | None:
    """Case-insensitive header lookup (``http.server`` and proxies differ in casing)."""
    wanted = name.lower()
    for key, value in headers.items():
        if key.lower() == wanted:
            return value
    return None


def check_health(base_url: str, path: str, timeout: float) -> Check:
    """``GET {base_url}{path}`` must answer HTTP 200 with ``{"status": "ok"}``."""
    url = f"{base_url.rstrip('/')}{path}"
    try:
        status, _headers, body = _http_get(url, timeout)
    except (urllib.error.URLError, OSError, ValueError) as error:
        return Check("health", False, f"GET {url} failed: {error}")

    if status != 200:
        return Check("health", False, f"GET {url} returned HTTP {status}")
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return Check("health", False, f"GET {url} body is not JSON: {error}")
    if not isinstance(payload, dict) or payload.get("status") != "ok":
        return Check("health", False, f"GET {url} status field is not 'ok': {payload!r}")
    return Check("health", True, f"GET {url} -> HTTP 200 status=ok")


def check_sse(base_url: str, path: str, timeout: float) -> Check:
    """``GET {base_url}{path}`` must stream SSE with proxy buffering disabled."""
    url = f"{base_url.rstrip('/')}{path}"
    try:
        request = urllib.request.Request(url, method="GET", headers={"Accept": "text/event-stream"})
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
            status = int(response.status)
            headers = {key: value for key, value in response.headers.items()}
    except (urllib.error.URLError, OSError, ValueError) as error:
        return Check("sse", False, f"GET {url} failed: {error}")

    if status != 200:
        return Check("sse", False, f"GET {url} returned HTTP {status}")
    content_type = _header(headers, "Content-Type") or ""
    if not content_type.startswith(EXPECTED_SSE_CONTENT_TYPE):
        return Check("sse", False, f"GET {url} Content-Type is {content_type!r}")
    header_name, expected = EXPECTED_SSE_BUFFERING_HEADER
    buffering = _header(headers, header_name)
    if buffering != expected:
        return Check(
            "sse",
            False,
            f"GET {url} {header_name} is {buffering!r}, expected {expected!r}",
        )
    return Check("sse", True, f"GET {url} -> HTTP 200 text/event-stream X-Accel-Buffering=no")


def check_caddy_isolation(caddy_path: Path | None = None) -> Check:
    """The edge proxy must not listen on or proxy to the Hatchet control ports."""
    path = Path(caddy_path) if caddy_path is not None else CADDYFILE
    if not path.exists():
        return Check("caddy", True, f"{path} not present; isolation check skipped")
    try:
        config = path.read_text(encoding="utf-8")
    except OSError as error:
        return Check("caddy", False, f"cannot read {path}: {error}")

    exposed = [listener for listener in FORBIDDEN_CADDY_LISTENERS if listener in config]
    if exposed:
        return Check("caddy", False, f"{path} exposes {', '.join(exposed)}")
    return Check("caddy", True, f"{path} exposes no Hatchet control port")


def check_hatchet(hatchet_url: str, timeout: float) -> Check:
    """Optional: ``GET {hatchet_url}`` must answer HTTP 200 outside the domain proxy."""
    try:
        status, _headers, _body = _http_get(hatchet_url, timeout)
    except (urllib.error.URLError, OSError, ValueError) as error:
        return Check("hatchet", False, f"GET {hatchet_url} failed: {error}")
    if status != 200:
        return Check("hatchet", False, f"GET {hatchet_url} returned HTTP {status}")
    return Check("hatchet", True, f"GET {hatchet_url} -> HTTP 200")


def build_plan(args: argparse.Namespace) -> dict[str, Any]:
    """Return the deterministic check plan printed by ``--dry-run``."""
    base_url = args.base_url.rstrip("/")
    checks: list[dict[str, str]] = [
        {
            "name": "health",
            "method": "GET",
            "url": f"{base_url}{args.health_path}",
            "expect": "HTTP 200 and JSON status=ok",
        },
        {
            "name": "sse",
            "method": "GET",
            "url": f"{base_url}{args.sse_path}",
            "expect": "HTTP 200, Content-Type text/event-stream, X-Accel-Buffering: no",
        },
        {
            "name": "caddy",
            "method": "READ",
            "url": str(CADDYFILE),
            "expect": "no :8888 and no :7077 listener",
        },
    ]
    if args.hatchet_url:
        checks.append(
            {
                "name": "hatchet",
                "method": "GET",
                "url": args.hatchet_url,
                "expect": "HTTP 200",
            }
        )
    return {"base_url": base_url, "timeout": args.timeout, "checks": checks}


def run_checks(args: argparse.Namespace) -> int:
    """Execute every check, print a ``[PASS]``/``[FAIL]`` report and return the exit code."""
    results = [
        check_health(args.base_url, args.health_path, args.timeout),
        check_sse(args.base_url, args.sse_path, args.timeout),
        check_caddy_isolation(),
    ]
    if args.hatchet_url:
        results.append(check_hatchet(args.hatchet_url, args.timeout))

    for result in results:
        print(f"[{'PASS' if result.ok else 'FAIL'}] {result.name}: {result.detail}")
    failed = [result.name for result in results if not result.ok]
    if failed:
        print(f"smoke: FAIL ({len(failed)} check(s): {', '.join(failed)})", file=sys.stderr)
        return 1
    print(f"smoke: PASS ({len(results)} check(s))")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DEV/OCI HTTP + SSE + Caddy smoke checks.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--health-path", default=DEFAULT_HEALTH_PATH)
    parser.add_argument("--sse-path", default=DEFAULT_SSE_PATH)
    parser.add_argument("--hatchet-url", default=None)
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the check plan as JSON and exit 0 without network access",
    )
    args = parser.parse_args(argv)

    if args.dry_run:
        print(json.dumps(build_plan(args), indent=2, ensure_ascii=False))
        return 0
    return run_checks(args)


if __name__ == "__main__":
    sys.exit(main())
