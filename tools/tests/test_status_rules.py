"""Tests for the ``Q10`` wave/slice rules (L-03) and the HD/HR/HP gates."""

from __future__ import annotations

import status
import yaml
from gate import main as gate_main


def _gate(state: str = "not_started", **overrides) -> dict:
    base = {
        "status": state,
        "approved_by": None,
        "approved_at": None,
        "requested_at": None,
        "case_revision": None,
        "comment": None,
    }
    base.update(overrides)
    return base


def _wave(wave_id: str = "W1", slices: tuple[str, ...] = ("SL-01",), hd: dict | None = None) -> dict:
    return {"id": wave_id, "title": "fala", "slices": list(slices), "hd": hd or _gate()}


def _slice(**overrides) -> dict:
    base = {
        "id": "SL-01",
        "title": "slice",
        "wave": "W1",
        "risk": "R1",
        "state": "not_started",
        "uc": ["UC-01"],
        "fn": ["FN-01"],
        "gates": {"hr": _gate()},
        "budget": {
            "screens": None,
            "screens_max": 3,
            "endpoints": None,
            "endpoints_max": 6,
            "migrations": None,
            "migrations_max": 2,
        },
        "tests": [],
        "blockers": [],
        "deployed_sha": None,
        "started_at": None,
        "done_at": None,
    }
    base.update(overrides)
    return base


def _doc(*slices, waves: list[dict] | None = None, hp: dict | None = None) -> dict:
    doc = {
        "version": 2,
        "updated": "2026-12-13",
        "waves": waves or [_wave()],
        "release_gate": {"hp": hp or _gate()},
        "slices": list(slices),
    }
    return doc


# --- Q10 rule 1: wave <-> slice membership ------------------------------------------------

def test_slice_wave_must_be_declared():
    doc = _doc(_slice(wave="W9"))
    assert any("wave W9 is not declared" in e for e in status.validate(doc))


def test_slice_must_be_listed_by_its_wave():
    doc = _doc(_slice(id="SL-02"), waves=[_wave(slices=("SL-01",))])
    assert any("missing from W1.slices" in e for e in status.validate(doc))


def test_slice_listed_by_two_waves_is_rejected():
    doc = _doc(
        _slice(),
        waves=[_wave("W1", ("SL-01",)), _wave("W2", ("SL-01",))],
    )
    assert status.collect_duplicates(doc) == ["slice SL-01 listed by both W1 and W2"]
    assert "slice SL-01 listed by both W1 and W2" in status.validate(doc)


# --- Q10 rule 2: active state requires HD -----------------------------------------------

def test_active_state_requires_hd_approved():
    doc = _doc(_slice(state="in_progress"))
    assert any("requires W1.hd approved" in e for e in status.validate(doc))

    approved = _doc(_slice(state="in_progress"), waves=[_wave(hd=_gate("approved"))])
    assert status.validate(approved) == []


# --- Q10 rule 3: R2/R3 implemented requires HR ------------------------------------------

def test_risk_r2_implemented_requires_hr_approved():
    doc = _doc(
        _slice(risk="R2", state="implemented"),
        waves=[_wave(hd=_gate("approved"))],
    )
    assert any("risk R2 requires HR approved" in e for e in status.validate(doc))

    approved = _doc(
        _slice(risk="R2", state="implemented", gates={"hr": _gate("approved")}),
        waves=[_wave(hd=_gate("approved"))],
    )
    assert status.validate(approved) == []


def test_risk_r1_implemented_does_not_require_hr():
    doc = _doc(_slice(risk="R1", state="implemented"), waves=[_wave(hd=_gate("approved"))])
    assert status.validate(doc) == []


# --- Q10 rule 4: done requires sha, done_at and the gates -------------------------------

def test_done_requires_deployed_sha_and_done_at():
    doc = _doc(_slice(state="done"), waves=[_wave(hd=_gate("approved"))])
    errors = status.validate(doc)
    assert any("state done requires deployed_sha" in e for e in errors)
    assert any("state done requires done_at" in e for e in errors)

    done = _doc(
        _slice(
            risk="R2",
            state="done",
            gates={"hr": _gate("approved")},
            deployed_sha="abc1234",
            done_at="2026-12-13",
        ),
        waves=[_wave(hd=_gate("approved"))],
    )
    assert status.validate(done) == []


def test_done_r2_without_hr_is_rejected_even_with_sha():
    doc = _doc(
        _slice(state="done", risk="R3", deployed_sha="abc1234", done_at="2026-12-13"),
        waves=[_wave(hd=_gate("approved"))],
    )
    assert any("risk R3 requires HR approved" in e for e in status.validate(doc))


# --- Q10 rule 5: migration ownership is informational -----------------------------------

def test_migrations_on_non_owner_slice_is_a_warning_only():
    second = _slice(id="SL-02", budget={"screens": None, "screens_max": 3, "endpoints": None,
                                       "endpoints_max": 6, "migrations": 1, "migrations_max": 2})
    doc = _doc(_slice(), second, waves=[_wave(slices=("SL-01", "SL-02"))])

    assert status.validate(doc) == []
    assert any("away from wave owner SL-01 (informational)" in w for w in status.warnings(doc))


def test_migrations_on_owner_slice_do_not_warn():
    owner = _slice(budget={"screens": None, "screens_max": 3, "endpoints": None,
                           "endpoints_max": 6, "migrations": 1, "migrations_max": 2})
    doc = _doc(owner)

    assert not [w for w in status.warnings(doc) if "informational" in w]


# --- render() ----------------------------------------------------------------------------

def test_render_contains_wave_slice_and_release_tables():
    content = status.render(_doc(_slice()))

    assert "## Fale" in content
    assert "| Fala | Tytuł | Wycinki | HD |" in content
    assert "## Wycinki" in content
    assert "| Slice | Fala | Ryzyko | Stan | HR | Budżet | Testy | Blokery |" in content
    assert "## Wydanie (HP)" in content
    assert "## Alerty" in content


# --- gate.py: hd / hr / hp --------------------------------------------------------------

_SLICE_YAML = """version: 2
updated: "2026-12-13"
waves:
  - id: W1
    title: "fala"
    slices: [SL-01]
    hd: {status: not_started, approved_by: null, approved_at: null, requested_at: null, case_revision: null, comment: null}
release_gate:
  hp: {status: not_started, approved_by: null, approved_at: null, requested_at: null, case_revision: null, comment: null}
slices:
  - id: SL-01
    title: "t"
    wave: W1
    risk: R1
    state: not_started
    uc: [UC-01]
    fn: [FN-01]
    gates:
      hr: {status: not_started, approved_by: null, approved_at: null, requested_at: null, case_revision: null, comment: null}
    budget:
      screens: null
      screens_max: 3
      endpoints: null
      endpoints_max: 6
      migrations: null
      migrations_max: 2
    tests: []
    blockers: []
    deployed_sha: null
    started_at: null
    done_at: null
"""


def _write(tmp_path) -> "object":
    path = tmp_path / "slices.yaml"
    path.write_text(_SLICE_YAML, encoding="utf-8", newline="\n")
    return path


def _load(path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_gate_hd_requires_wave_flag(tmp_path):
    path = _write(tmp_path)
    assert gate_main(["--slices", str(path), "--gate", "hd", "--status", "approved"]) == 1
    assert _load(path)["waves"][0]["hd"]["status"] == "not_started"


def test_gate_hd_rejects_slice_scope(tmp_path):
    path = _write(tmp_path)
    code = gate_main(
        ["--slices", str(path), "--gate", "hd", "--slice", "SL-01", "--status", "approved"]
    )
    assert code == 1


def test_gate_hd_approves_the_wave(tmp_path):
    path = _write(tmp_path)
    code = gate_main(
        [
            "--slices",
            str(path),
            "--gate",
            "hd",
            "--wave",
            "W1",
            "--status",
            "approved",
            "--by",
            "tester",
        ]
    )
    wave = _load(path)["waves"][0]
    assert code == 0
    assert wave["hd"]["status"] == "approved"
    assert wave["hd"]["approved_by"] == "tester"
    assert _load(path)["slices"][0]["gates"]["hr"]["status"] == "not_started"


def test_gate_hr_requires_slice_flag(tmp_path):
    path = _write(tmp_path)
    assert gate_main(["--slices", str(path), "--gate", "hr", "--status", "approved"]) == 1


def test_gate_hr_approves_and_advances_state(tmp_path):
    path = _write(tmp_path)
    code = gate_main(
        [
            "--slices",
            str(path),
            "--gate",
            "hr",
            "--slice",
            "SL-01",
            "--status",
            "approved",
            "--by",
            "tester",
            "--advance",
        ]
    )
    slice_doc = _load(path)["slices"][0]
    assert code == 0
    assert slice_doc["gates"]["hr"]["status"] == "approved"
    assert slice_doc["state"] == "in_progress"
    assert slice_doc["started_at"]
    assert _load(path)["waves"][0]["hd"]["status"] == "not_started"


def test_gate_hr_without_advance_keeps_state(tmp_path):
    path = _write(tmp_path)
    code = gate_main(
        ["--slices", str(path), "--gate", "hr", "--slice", "SL-01", "--status", "approved"]
    )
    assert code == 0
    assert _load(path)["slices"][0]["state"] == "not_started"


def test_gate_hp_approves_release_gate(tmp_path):
    path = _write(tmp_path)
    code = gate_main(
        ["--slices", str(path), "--gate", "hp", "--status", "approved", "--by", "release"]
    )
    assert code == 0
    assert _load(path)["release_gate"]["hp"]["status"] == "approved"
    assert _load(path)["slices"][0]["gates"]["hr"]["status"] == "not_started"


def test_gate_hp_rejects_slice_scope(tmp_path):
    path = _write(tmp_path)
    code = gate_main(
        ["--slices", str(path), "--gate", "hp", "--slice", "SL-01", "--status", "approved"]
    )
    assert code == 1


def test_gate_advance_only_for_hr(tmp_path):
    path = _write(tmp_path)
    code = gate_main(
        [
            "--slices",
            str(path),
            "--gate",
            "hd",
            "--wave",
            "W1",
            "--status",
            "approved",
            "--advance",
        ]
    )
    assert code == 1
