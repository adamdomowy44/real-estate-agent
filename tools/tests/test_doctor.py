"""Unit tests for the MCP bundle SHA-256 preflight (U-16)."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from doctor import mcp_bundle_check  # noqa: E402


def _workspace(tmp_path: Path, *, declared: str | None, bundle: bytes | None = b"bundle"):
    platform = tmp_path / "unity-platform"
    dist = platform / "CASE_LLM" / "dist"
    dist.mkdir(parents=True)
    if bundle is not None:
        (dist / "case-llm-mcp.mjs").write_bytes(bundle)

    lock = tmp_path / "platform.lock"
    sha = declared if declared is not None else hashlib.sha256(bundle or b"").hexdigest()
    lock.write_text(
        "platform: unity\ncomponents:\n  case_llm:\n"
        '    version: "0.2.0"\n'
        '    mcp_bundle: "unity-platform/CASE_LLM/dist/case-llm-mcp.mjs"\n'
        f'    mcp_bundle_sha256: "{sha}"\n',
        encoding="utf-8",
    )
    return lock, platform


def test_matching_hash_passes(tmp_path: Path) -> None:
    lock, platform = _workspace(tmp_path, declared=None)
    ok, detail = mcp_bundle_check(lock, platform)
    assert ok is True
    assert detail == "match"


def test_stale_lock_is_detected(tmp_path: Path) -> None:
    stale = "0" * 64
    lock, platform = _workspace(tmp_path, declared=stale)
    ok, detail = mcp_bundle_check(lock, platform)
    assert ok is False
    assert "expected 000000000000" in detail
    assert "got " in detail


def test_rebuilt_bundle_is_detected(tmp_path: Path) -> None:
    lock, platform = _workspace(tmp_path, declared=None)
    (platform / "CASE_LLM" / "dist" / "case-llm-mcp.mjs").write_bytes(b"rebuilt bundle")
    ok, detail = mcp_bundle_check(lock, platform)
    assert ok is False
    assert "got " in detail


def test_missing_bundle_fails(tmp_path: Path) -> None:
    lock, platform = _workspace(tmp_path, declared=None, bundle=None)
    ok, detail = mcp_bundle_check(lock, platform)
    assert ok is False
    assert "bundle not found" in detail


def test_lock_without_case_llm_entry_fails(tmp_path: Path) -> None:
    lock = tmp_path / "platform.lock"
    lock.write_text("platform: unity\ncomponents: {}\n", encoding="utf-8")
    ok, detail = mcp_bundle_check(lock, tmp_path / "unity-platform")
    assert ok is False
    assert "lacks components.case_llm" in detail


def test_missing_lock_fails(tmp_path: Path) -> None:
    ok, detail = mcp_bundle_check(tmp_path / "absent.lock", tmp_path)
    assert ok is False
    assert "missing" in detail
