"""Unit tests for the semantic Why/What gate (U-07).

The old heuristic only looked for the words "Dlaczego"/"Co" plus a table separator, so
``Dlaczego: x. Co: y.`` passed. These tests pin the replacement rules: length, label-only
filler, table data rows and empty cells.
"""

import json
from pathlib import Path

from check_case_docs import (
    diff_openapi,
    parse_why_what,
    table_rows,
    validate_node_description,
    validate_why_what_table,
)
from check_case_docs import main as check_docs_main

GOOD_WHY = "Skraca czas wyszukiwania ofert z godzin do kilku minut dziennie."
GOOD_WHAT = "Moduł pobiera i normalizuje ogłoszenia z siedmiu portali."


def test_node_description_without_labels_fails() -> None:
    errors = validate_node_description("Moduł pobiera oferty.", "Moduł", 40)
    assert errors == ["must follow 'Dlaczego: ... Co: ...' (or 'Why: ... What: ...')"]


def test_node_description_too_short_fails() -> None:
    errors = validate_node_description("Dlaczego: x. Co: y.", "Moduł", 40)
    assert len(errors) == 2
    assert all("shorter than 40 chars" in error for error in errors)


def test_node_description_repeating_label_fails() -> None:
    errors = validate_node_description(
        "Dlaczego: Moduł. Co: Moduł.", "Moduł", 1
    )
    assert sorted(errors) == [
        "Co/What part repeats the label only",
        "Dlaczego/Why part repeats the label only",
    ]


def test_node_description_valid_passes() -> None:
    description = f"Dlaczego: {GOOD_WHY} Co: {GOOD_WHAT}"
    assert validate_node_description(description, "Moduł", 40) == []


def test_english_labels_are_accepted() -> None:
    description = f"Why: {GOOD_WHY} What: {GOOD_WHAT}"
    assert validate_node_description(description, "Module", 40) == []
    assert parse_why_what(description) == (GOOD_WHY, GOOD_WHAT)


def test_table_without_data_rows_fails() -> None:
    table = "| Dlaczego | Co |\n|---|---|\n"
    errors = validate_why_what_table(table, min_desc_len=10)
    assert errors == ["Why/What table must contain at least one data row"]


def test_table_with_empty_cell_fails() -> None:
    table = (
        "| Dlaczego | Co |\n"
        "|---|---|\n"
        f"| {GOOD_WHY} |  |\n"
    )
    errors = validate_why_what_table(table, min_desc_len=10)
    assert errors == ["Why/What row 1 column 2 is empty"]


def test_table_with_short_cell_fails() -> None:
    table = "| Dlaczego | Co |\n|---|---|\n| krótko | " + GOOD_WHAT + " |\n"
    errors = validate_why_what_table(table, min_desc_len=40)
    assert errors == ["Why/What row 1 column 1 is shorter than 40 chars"]


def test_identifier_column_is_not_length_checked() -> None:
    table = (
        "| Element | Dlaczego | Co |\n"
        "|---|---|---|\n"
        f"| `c4-api` | {GOOD_WHY} | {GOOD_WHAT} |\n"
    )
    assert validate_why_what_table(table, min_desc_len=40) == []


def test_header_without_why_what_fails() -> None:
    table = "| A | B |\n|---|---|\n" f"| {GOOD_WHY} | {GOOD_WHAT} |\n"
    errors = validate_why_what_table(table, min_desc_len=40)
    assert errors == ["Why/What table header must name a 'Dlaczego' and a 'Co' column"]


def test_table_rows_skips_alignment_separator() -> None:
    table = "| A | B |\n|:--|--:|\n| 1 | 2 |\n"
    assert table_rows(table) == [["A", "B"], ["1", "2"]]


def test_coverage_requires_one_row_per_node() -> None:
    table = "| Dlaczego | Co |\n|---|---|\n" f"| {GOOD_WHY} | {GOOD_WHAT} |\n"
    assert validate_why_what_table(table, min_desc_len=40) == []
    errors = validate_why_what_table(
        table, min_desc_len=40, require_coverage=True, non_technical_nodes=3
    )
    assert errors == [
        "Why/What table has 1 row(s) but page documents 3 non-technical node(s) (required >= 3)"
    ]


def test_valid_table_passes() -> None:
    table = (
        "| Dlaczego | Co |\n"
        "|---|---|\n"
        f"| {GOOD_WHY} | {GOOD_WHAT} |\n"
    )
    assert validate_why_what_table(table, min_desc_len=40) == []


# --- --diff-openapi (read-only code <-> model diff) --------------------------------------

def _write_model(path: Path, attributes: dict) -> Path:
    path.write_text(
        json.dumps(
            {
                "activePageId": "page-0",
                "pages": [
                    {
                        "id": "page-0",
                        "name": "P0",
                        "description": "",
                        "nodes": [
                            {
                                "id": "c4-items",
                                "type": "service",
                                "label": "Items",
                                "attributes": attributes,
                            }
                        ],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    return path


def _write_openapi(path: Path, endpoints: dict[str, dict[str, str]]) -> Path:
    path.write_text(
        json.dumps(
            {
                "openapi": "3.1.0",
                "paths": {
                    route: {method: {"operationId": operation} for method, operation in ops.items()}
                    for route, ops in endpoints.items()
                },
            }
        ),
        encoding="utf-8",
    )
    return path


def test_diff_openapi_flags_endpoints_without_a_model_reference(tmp_path: Path) -> None:
    model = _write_model(tmp_path / "app.case.json", {"endpoint": "GET /items"})
    contract = _write_openapi(
        tmp_path / "openapi.json",
        {"/items": {"get": "items_list"}, "/files": {"post": "files_create"}},
    )

    diffs = diff_openapi(contract, model)

    assert diffs == ["[DIFF] endpoint not referenced in model: POST /files"]


def test_diff_openapi_accepts_an_operation_id_reference(tmp_path: Path) -> None:
    model = _write_model(tmp_path / "app.case.json", {"operationId": "items_list"})
    contract = _write_openapi(tmp_path / "openapi.json", {"/items": {"get": "items_list"}})

    assert diff_openapi(contract, model) == []


def test_main_diff_openapi_missing_model_exits_cleanly(tmp_path: Path) -> None:
    contract = _write_openapi(tmp_path / "openapi.json", {"/items": {"get": "items_list"}})
    missing_model = tmp_path / "missing.case.json"

    code = check_docs_main(
        [
            str(missing_model),
            "--repo-root",
            str(tmp_path),
            "--skip-mermaid-docs",
            "--diff-openapi",
            str(contract),
        ]
    )

    assert code == 1


def test_main_diff_openapi_invalid_openapi_json_returns_2(tmp_path: Path) -> None:
    model = _write_model(tmp_path / "app.case.json", {"operationId": "items_list"})
    # Make model valid for check_case_file (Why/What on node attributes + page-guide note + table)
    payload = json.loads(model.read_text(encoding="utf-8"))
    payload["pages"][0]["description"] = f"| Dlaczego | Co |\n|---|---|\n| {GOOD_WHY} | {GOOD_WHAT} |\n"
    payload["pages"][0]["nodes"][0]["attributes"]["description"] = (
        f"Dlaczego: {GOOD_WHY} Co: {GOOD_WHAT}"
    )
    payload["pages"][0]["nodes"].append(
        {
            "id": "note-guide",
            "type": "note",
            "label": "Guide",
            "attributes": {"role": "page-guide", "description": f"Dlaczego: {GOOD_WHY} Co: {GOOD_WHAT}"},
        }
    )
    model.write_text(json.dumps(payload), encoding="utf-8")

    bad_contract = tmp_path / "openapi.json"
    bad_contract.write_text("{not valid json", encoding="utf-8")

    code = check_docs_main(
        [
            str(model),
            "--repo-root",
            str(tmp_path),
            "--skip-mermaid-docs",
            "--diff-openapi",
            str(bad_contract),
        ]
    )

    assert code == 2
