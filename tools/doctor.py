"""Preflight doctor for the Unity DEV workbench (U-16)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLATFORM_DIR = Path(os.environ.get("UNITY_PLATFORM_DIR", r"C:\GitHub\_space_Antigravity\unity-platform"))


def tcp(host: str, port: int, timeout: float = 0.6) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def run(cmd: list[str]) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None


def mcp_bundle_check(lock_path: Path, platform_dir: Path) -> tuple[bool, str]:
    """Compare ``dist/case-llm-mcp.mjs`` with ``platform.lock`` (U-16).

    Returns ``(ok, detail)``; the detail names both hashes so a stale lock or an unbuilt
    bundle is immediately actionable.
    """
    if not lock_path.exists():
        return False, f"missing {lock_path}"
    try:
        import yaml

        lock = yaml.safe_load(lock_path.read_text(encoding="utf-8")) or {}
    except Exception as error:  # noqa: BLE001 - a corrupt lock must not crash preflight
        return False, f"unreadable lock: {error}"

    case_llm = (lock.get("components") or {}).get("case_llm") or {}
    bundle_rel = str(case_llm.get("mcp_bundle") or "").strip()
    expected = str(case_llm.get("mcp_bundle_sha256") or "").strip().lower()
    if not bundle_rel or not expected:
        return False, "platform.lock lacks components.case_llm.mcp_bundle(_sha256)"

    candidates = [
        platform_dir / bundle_rel,
        platform_dir.parent / bundle_rel,
    ]
    if bundle_rel.startswith("unity-platform/"):
        candidates.append(platform_dir / bundle_rel.split("/", 1)[1])
    bundle = next((path for path in candidates if path.exists()), None)
    if bundle is None:
        return False, f"bundle not found: {bundle_rel}"

    actual = hashlib.sha256(bundle.read_bytes()).hexdigest()
    if actual == expected:
        return True, "match"
    return False, f"expected {expected[:12]}, got {actual[:12]}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the local Unity DEV workbench.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    checks: list[dict[str, object]] = []

    def add(name: str, ok: bool, detail: str, required: bool = True) -> None:
        checks.append({"name": name, "ok": ok, "detail": detail, "required": required})

    add("python>=3.11", sys.version_info >= (3, 11), sys.version.split()[0])
    for tool in ("uv", "node", "npm", "task", "podman", "git"):
        path = shutil.which(tool)
        add(tool, path is not None, path or "not found")

    net = run(["podman", "network", "inspect", "hatchet-net"])
    add("hatchet-net", net is not None and net.returncode == 0, "podman network inspect")

    for name, port, required in (
        ("CASE_LLM", 4173, False),
        ("OpenPencil", 3100, False),
        ("Hatchet UI", 8888, True),
    ):
        listening = tcp("127.0.0.1", port)
        add(f"port {port} ({name})", listening, "listening" if listening else "closed", required)

    env_file = ROOT / "apps" / "api" / ".env"
    token = ""
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith("HATCHET_CLIENT_TOKEN="):
                token = line.split("=", 1)[1].strip()
    add("apps/api/.env", env_file.exists(), str(env_file))
    add("HATCHET_CLIENT_TOKEN", bool(token), "set" if token else "empty/missing")

    lock = ROOT / "platform.lock"
    add("platform.lock", lock.exists(), str(lock))

    bundle_ok, bundle_detail = mcp_bundle_check(lock, PLATFORM_DIR)
    add("MCP bundle SHA-256", bundle_ok, bundle_detail)

    compose = PLATFORM_DIR / "hatchet-bundle" / "compose.yaml"
    if compose.exists():
        text = compose.read_text(encoding="utf-8", errors="ignore")
        add("hatchet-lite pinned (compose)", "hatchet-lite:latest" not in text, "digest pin")
    quadlet = (
        PLATFORM_DIR
        / "MyFramework"
        / "tools"
        / "infra"
        / "quadlet"
        / "platform"
        / "hatchet-lite.container"
    )
    if quadlet.exists():
        text = quadlet.read_text(encoding="utf-8", errors="ignore")
        add("hatchet-lite pinned (quadlet)", ":latest" not in text, "digest pin")

    op_mount = ROOT / "OpenPencil" / "exports"
    add("OpenPencil exports mount", op_mount.exists(), str(op_mount), required=False)

    failures = [c for c in checks if c["required"] and not c["ok"]]
    if args.json:
        print(json.dumps({"checks": checks, "failures": len(failures)}, indent=2))
    else:
        for check in checks:
            mark = "PASS" if check["ok"] else ("FAIL" if check["required"] else "WARN")
            print(f"[{mark}] {check['name']}: {check['detail']}")
        print(f"\n{len(failures)} required failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
