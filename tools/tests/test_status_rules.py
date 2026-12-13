"""Tests for the state-machine consistency rules (G-08 / N-02) and gate --advance."""

from __future__ import annotations

import status
from gate import main as gate_main


def _slice(**overrides) -> dict:
    base = {
        "id": "SL-01",
        "title": "slice",
        "uc": ["UC-01"],
        "fn": ["FN-01"],
        "phase": "F1",
        "status": "not_started",
        "gates": {
            "h1": {"status": "not_started"},
            "h2": {"status": "not_started"},
            "h3": {"status": "not_started"},
        },
        "budget": {"screens": None, "screens_max": 3, "endpoints": None, "endpoints_max": 6,
                   "migrations": None, "migrations_max": 2},
        "tests": [],
        "blockers": [],
    }
    base.update(overrides)
    return base


def _doc(*slices) -> dict:
    return {"version": 1, "updated": "2026-12-13", "slices": list(slices)}


# --- status.consistency rules --------------------------------------------------------------

def test_h1_approved_requires_phase_f2():
    ok = _slice(phase="F2", status="h1_approved",
                gates={"h1": {"status": "approved"}, "h2": {"status": "not_started"},
                       "h3": {"status": "not_started"}})
    assert status.validate(_doc(ok)) == []

    bad = _slice(gates={"h1": {"status": "approved"}, "h2": {"status": "not_started"},
                       "h3": {"status": "not_started"}})
    assert any("h1 approved requires phase >= F2" in e for e in status.validate(_doc(bad)))


def test_h2_approved_requires_phase_f3():
    s = _slice(phase="F3", status="h2_approved",
               gates={"h1": {"status": "approved"}, "h2": {"status": "approved"},
                      "h3": {"status": "not_started"}})
    assert status.validate(_doc(s)) == []

    bad = _slice(phase="F1", status="not_started",
                  gates={"h1": {"status": "approved"}, "h2": {"status": "approved"},
                         "h3": {"status": "not_started"}})
    assert any("h2 approved requires phase >= F3" in e for e in status.validate(_doc(bad)))


def test_phase_f4_requires_h1_approved():
    s = _slice(phase="F4", status="in_progress")
    errors = status.validate(_doc(s))
    assert any("phase >= F4 requires h1 approved" in e for e in errors)


def test_done_requires_gates_deployed_sha_and_phase():
    good = _slice(phase="F6", status="done", deployed_sha="abc1234", done_at="2026-12-13",
                  gates={"h1": {"status": "approved"}, "h2": {"status": "approved"},
                         "h3": {"status": "approved"}})
    assert status.validate(_doc(good)) == []

    bad = _slice(phase="F6", status="done", gates={"h1": {"status": "approved"},
                                                   "h2": {"status": "not_started"},
                                                   "h3": {"status": "approved"}})
    errors = status.validate(_doc(bad))
    assert any("requires h1..h3 approved" in e for e in errors)
    assert any("requires deployed_sha" in e for e in errors)
    assert any("requires done_at" in e for e in errors)


# --- gate.py --advance ----------------------------------------------------------------------

_SLICE_YAML = """version: 1
updated: "2026-12-13"
slices:
  - id: SL-01
    title: "t"
    uc: [UC-01]
    fn: [FN-01]
    phase: F1
    status: in_progress
    gates:
      h1: {status: pending, approved_by: null, approved_at: null, case_revision: null, comment: null}
      h2: {status: not_started, approved_by: null, approved_at: null, case_revision: null, comment: null}
      h3: {status: not_started, approved_by: null, approved_at: null, case_revision: null, comment: null}
    budget:
      screens: 1
      screens_max: 3
      endpoints: 4
      endpoints_max: 6
      migrations: 0
      migrations_max: 2
    tests: []
    blockers: []
    deployed_sha: null
    started_at: "2026-12-07"
    done_at: null
"""


def _run_gate(tmp_path, *extra):
    import yaml

    path = tmp_path / "slices.yaml"
    path.write_text(_SLICE_YAML, encoding="utf-8", newline="\n")
    code = gate_main(["--slices", str(path), "--slice", "SL-01", "--gate", extra[0],
                      "--status", "approved", "--by", "tester", *extra[1:]])
    return code, yaml.safe_load(path.read_text(encoding="utf-8"))["slices"][0]


def test_advance_h1_sets_h1_approved_and_f2(tmp_path):
    code, s = _run_gate(tmp_path, "h1", "--advance")
    assert code == 0 and s["status"] == "h1_approved" and s["phase"] == "F2"
    assert s["gates"]["h1"]["status"] == "approved"


def test_advance_h1_no_ui_sets_f3(tmp_path):
    code, s = _run_gate(tmp_path, "h1", "--advance", "--no-ui")
    assert code == 0 and s["status"] == "h1_approved" and s["phase"] == "F3"


def test_advance_h2_sets_h2_approved_and_f3(tmp_path):
    code, s = _run_gate(tmp_path, "h2", "--advance")
    assert code == 0 and s["status"] == "h2_approved" and s["phase"] == "F3"


def test_advance_h3_keeps_state(tmp_path):
    code, s = _run_gate(tmp_path, "h3", "--advance")
    assert code == 0 and s["status"] == "in_progress" and s["phase"] == "F1"


def test_advance_without_approved_does_not_change_state(tmp_path):
    import yaml

    path = tmp_path / "slices.yaml"
    path.write_text(_SLICE_YAML, encoding="utf-8", newline="\n")
    code = gate_main(["--slices", str(path), "--slice", "SL-01", "--gate", "h1",
                      "--status", "pending", "--advance"])
    s = yaml.safe_load(path.read_text(encoding="utf-8"))["slices"][0]
    assert code == 0 and s["status"] == "in_progress" and s["phase"] == "F1"


def test_no_ui_only_with_h1(tmp_path):
    import yaml

    path = tmp_path / "slices.yaml"
    path.write_text(_SLICE_YAML, encoding="utf-8", newline="\n")
    code = gate_main(["--slices", str(path), "--slice", "SL-01", "--gate", "h2",
                      "--status", "approved", "--no-ui"])
    assert code == 1
    s = yaml.safe_load(path.read_text(encoding="utf-8"))["slices"][0]
    assert s["gates"]["h2"]["status"] == "not_started"
