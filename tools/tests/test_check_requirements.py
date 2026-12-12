"""Regression tests for tools/check_requirements.py (section boundary resilience)."""

from __future__ import annotations

import sys
from pathlib import Path

import check_requirements


def _write_minimal_slices(path: Path, blockers: list[str] | None = None) -> None:
    blocker_list = ", ".join(blockers or ["OPEN-01"])
    path.write_text(
        f"""version: 1
updated: "2026-12-12"
slices:
  - id: SL-01
    title: "Auth"
    uc: [UC-01]
    fn: [FN-01]
    phase: F1
    status: in_progress
    gates:
      h1: {{status: pending, approved_by: null, approved_at: null, case_revision: null, comment: null}}
      h2: {{status: not_started, approved_by: null, approved_at: null, case_revision: null, comment: null}}
      h3: {{status: not_started, approved_by: null, approved_at: null, case_revision: null, comment: null}}
    budget:
      screens_max: 3
      endpoints_max: 6
      migrations_max: 2
      screens: 1
      endpoints: 2
      migrations: 0
    tests: [N5]
    blockers: [{blocker_list}]
    deployed_sha: null
    started_at: null
    done_at: null
""",
        encoding="utf-8",
    )


def _minimal_requirements(*, scr_heading: str, with_section_10: bool) -> str:
    tail = "\n## 10. Status\n\nOK\n" if with_section_10 else "\n"
    return f"""# Req

### 2.3 Przypadki użycia
| `UC-01` | Auth |

### 2.4 Moduły
| `FN-01` | IAM |

### 2.5 RBAC
| ROL-01 | UC-01 |

### 2.6 Reguły
| `BR-01` | Invite-only |

## 3. C4

### {scr_heading} Ekrany
| `SCR-01` | `/login` |

### 8.4 Backlog

## 9. Plan

### 9.2 Testy
* **`N5`** — RLS

### 9.3 Sizing

### 9.4 Otwarte decyzje
| `OPEN-01` | SMTP | `SL-01` | `[NO DATA]` |{tail}"""


def _run_main(monkeypatch, slices_path: Path, req_path: Path) -> int:
    monkeypatch.setattr(
        sys,
        "argv",
        ["check_requirements.py", "--slices", str(slices_path), "--requirements", str(req_path)],
    )
    return check_requirements.main()


def test_accepts_template_without_section_10_and_8_2_screens(tmp_path: Path, monkeypatch, capsys) -> None:
    slices = tmp_path / "slices.yaml"
    req = tmp_path / "req.md"
    _write_minimal_slices(slices)
    req.write_text(_minimal_requirements(scr_heading="8.2", with_section_10=False), encoding="utf-8")

    rc = _run_main(monkeypatch, slices, req)
    out = capsys.readouterr().out
    assert rc == 0
    assert "SCR=1" in out
    assert "OPEN=1" in out


def test_accepts_legacy_8_3_screens_with_section_10(tmp_path: Path, monkeypatch, capsys) -> None:
    slices = tmp_path / "slices.yaml"
    req = tmp_path / "req.md"
    _write_minimal_slices(slices)
    req.write_text(_minimal_requirements(scr_heading="8.3", with_section_10=True), encoding="utf-8")

    rc = _run_main(monkeypatch, slices, req)
    out = capsys.readouterr().out
    assert rc == 0
    assert "SCR=1" in out
    assert "OPEN=1" in out


def test_rejects_unknown_open_blocker_without_section_10(tmp_path: Path, monkeypatch) -> None:
    slices = tmp_path / "slices.yaml"
    req = tmp_path / "req.md"
    _write_minimal_slices(slices, blockers=["OPEN-99"])
    req.write_text(_minimal_requirements(scr_heading="8.2", with_section_10=False), encoding="utf-8")

    assert _run_main(monkeypatch, slices, req) == 1
