"""Tests for tools/slice_lifecycle.py (L-03: DoR start, gate-checked done, risk hints)."""

from __future__ import annotations

import yaml

from slice_lifecycle import main as lifecycle_main
from slice_lifecycle import suggest_risk


def _gate(status: str) -> str:
    return (
        f"{{status: {status}, approved_by: null, approved_at: null, "
        "requested_at: null, case_revision: null, comment: null}"
    )


def _yaml(*, hd: str = "not_started", slices: tuple[tuple[str, dict], ...] = ()) -> str:
    lines = [
        "version: 2",
        'updated: "2026-12-13"',
        "waves:",
        "  - id: W1",
        '    title: "fala"',
        "    slices: [{}]".format(", ".join(slice_id for slice_id, _ in slices)),
        f"    hd: {_gate(hd)}",
        "release_gate:",
        f"  hp: {_gate('not_started')}",
        "slices:",
    ]
    for slice_id, options in slices:
        lines += [
            f"  - id: {slice_id}",
            f'    title: "{options.get("title", "slice")}"',
            "    wave: W1",
            f"    risk: {options.get('risk', 'R1')}",
            f"    state: {options.get('state', 'not_started')}",
            "    uc: [UC-01]",
            "    fn: [FN-01]",
            "    gates:",
            f"      hr: {_gate(options.get('hr', 'not_started'))}",
            "    budget:",
            "      screens: null",
            "      screens_max: 3",
            f"      endpoints: {options.get('endpoints', 'null')}",
            "      endpoints_max: 6",
            f"      migrations: {options.get('migrations', 'null')}",
            "      migrations_max: 2",
            "    tests: []",
            f"    blockers: {options.get('blockers', '[]')}",
            "    deployed_sha: null",
            "    started_at: null",
            "    done_at: null",
        ]
    return "\n".join(lines) + "\n"


def _write(tmp_path, text: str):
    path = tmp_path / "slices.yaml"
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def _load(path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


# --- risk hints ---------------------------------------------------------------------------

def test_suggest_risk_maps_keywords_to_r2_and_r3():
    assert suggest_risk({"title": "Auth login screen"}) == "R3"
    assert suggest_risk({"title": "Stripe payment capture"}) == "R3"
    assert suggest_risk({"title": "Hatchet llm worker"}) == "R2"
    assert suggest_risk({"title": "SSE stream for items"}) == "R2"
    assert suggest_risk({"title": "Items list", "uc": ["UC-01"]}) == "R1"


# --- start: Definition of Ready -----------------------------------------------------------

def test_start_requires_hd_approved(tmp_path):
    path = _write(tmp_path, _yaml(slices=(("SL-01", {}),)))

    assert lifecycle_main(["start", "--slices", str(path), "--slice", "SL-01"]) == 1
    assert _load(path)["slices"][0]["state"] == "not_started"


def test_start_sets_state_and_started_at(tmp_path):
    path = _write(tmp_path, _yaml(hd="approved", slices=(("SL-01", {}),)))

    assert lifecycle_main(["start", "--slices", str(path), "--slice", "SL-01"]) == 0
    slice_doc = _load(path)["slices"][0]
    assert slice_doc["state"] == "in_progress"
    assert slice_doc["started_at"]


def test_start_blocks_on_open_blockers_unless_deferred(tmp_path):
    slices = (("SL-01", {"blockers": "[OPEN-01]"}),)

    blocked = _write(tmp_path, _yaml(hd="approved", slices=slices))
    assert lifecycle_main(["start", "--slices", str(blocked), "--slice", "SL-01"]) == 1
    assert _load(blocked)["slices"][0]["state"] == "not_started"

    deferred = _write(tmp_path, _yaml(hd="approved", slices=slices))
    code = lifecycle_main(
        ["start", "--slices", str(deferred), "--slice", "SL-01", "--allow-deferred"]
    )
    assert code == 0
    assert _load(deferred)["slices"][0]["state"] == "in_progress"


def test_start_blocks_on_budget_overrun(tmp_path):
    path = _write(tmp_path, _yaml(hd="approved", slices=(("SL-01", {"endpoints": "9"}),)))

    assert lifecycle_main(["start", "--slices", str(path), "--slice", "SL-01"]) == 1


def test_start_enforces_wip_limit(tmp_path):
    slices = (
        ("SL-01", {"state": "in_progress"}),
        ("SL-02", {"state": "in_progress"}),
        ("SL-03", {}),
    )
    path = _write(tmp_path, _yaml(hd="approved", slices=slices))

    assert lifecycle_main(["start", "--slices", str(path), "--slice", "SL-03"]) == 1
    assert _load(path)["slices"][2]["state"] == "not_started"


def test_start_warns_when_declared_risk_is_lower_than_suggested(tmp_path, capsys):
    path = _write(
        tmp_path,
        _yaml(hd="approved", slices=(("SL-01", {"title": "Auth login", "risk": "R1"}),)),
    )

    assert lifecycle_main(["start", "--slices", str(path), "--slice", "SL-01"]) == 0
    captured = capsys.readouterr()
    assert "hints at R3" in captured.err
    assert _load(path)["slices"][0]["state"] == "in_progress"


# --- done: release gates -----------------------------------------------------------------

def test_done_requires_hr_for_r2(tmp_path):
    slices = (("SL-01", {"risk": "R2", "state": "implemented"}),)
    path = _write(tmp_path, _yaml(hd="approved", slices=slices))

    code = lifecycle_main(["done", "--slices", str(path), "--slice", "SL-01", "--sha", "abc1234"])
    assert code == 1
    assert _load(path)["slices"][0]["state"] == "implemented"


def test_done_sets_state_sha_and_done_at(tmp_path):
    path = _write(
        tmp_path,
        _yaml(hd="approved", slices=(("SL-01", {"state": "in_progress"}),)),
    )

    code = lifecycle_main(["done", "--slices", str(path), "--slice", "SL-01", "--sha", "abc1234"])
    slice_doc = _load(path)["slices"][0]
    assert code == 0
    assert slice_doc["state"] == "done"
    assert slice_doc["deployed_sha"] == "abc1234"
    assert slice_doc["done_at"]


def test_done_requires_hd_approved_for_r1(tmp_path):
    path = _write(tmp_path, _yaml(slices=(("SL-01", {"state": "in_progress"}),)))

    code = lifecycle_main(["done", "--slices", str(path), "--slice", "SL-01", "--sha", "abc1234"])
    assert code == 1
    assert _load(path)["slices"][0]["state"] == "in_progress"


def test_unknown_slice_returns_input_error(tmp_path):
    path = _write(tmp_path, _yaml(hd="approved", slices=(("SL-01", {}),)))

    assert lifecycle_main(["start", "--slices", str(path), "--slice", "SL-99"]) == 2


def test_start_rejects_non_not_started_states(tmp_path):
    for state in ("done", "out_of_scope", "in_progress", "implemented", "dev_ready"):
        path = _write(tmp_path, _yaml(hd="approved", slices=(("SL-01", {"state": state}),)))

        code = lifecycle_main(["start", "--slices", str(path), "--slice", "SL-01"])
        assert code == 1, f"start should reject state {state}"
        assert _load(path)["slices"][0]["state"] == state


def test_done_rejects_not_started_and_terminal_states(tmp_path):
    for state in ("not_started", "out_of_scope", "done"):
        path = _write(
            tmp_path,
            _yaml(hd="approved", slices=(("SL-01", {"state": state, "hr": "approved"}),)),
        )

        code = lifecycle_main(["done", "--slices", str(path), "--slice", "SL-01", "--sha", "abc1234"])
        assert code == 1, f"done should reject state {state}"
        assert _load(path)["slices"][0]["state"] == state
