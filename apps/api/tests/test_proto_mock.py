"""Contract tests for deterministic Pydantic mocks in ``ScenarioMiddleware`` (L-01).

Every mock payload must validate against the very schema the OpenAPI document is generated
from, must be byte-identical across calls, and must never reach the repository layer.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from real_estate_agent.core.proto_factory import build_mock_instance, build_mock_list
from real_estate_agent.core.proto_middleware import ScenarioMiddleware
from real_estate_agent.main import create_app
from real_estate_agent.schemas.items import ItemResponse


def _mock_client() -> TestClient:
    """The starter app wires ``mock_routes`` itself, so tests never need the database."""
    return TestClient(create_app())


def test_build_mock_instance_is_valid_and_deterministic() -> None:
    first = build_mock_instance(ItemResponse)
    second = build_mock_instance(ItemResponse)

    assert first == second
    assert ItemResponse.model_validate(first).model_dump(mode="json") == first


def test_build_mock_list_returns_distinct_deterministic_rows() -> None:
    rows = build_mock_list(ItemResponse, count=3)

    assert len(rows) == 3
    assert len({row["id"] for row in rows}) == 3
    assert rows == build_mock_list(ItemResponse, count=3)


def test_mock_header_returns_three_valid_rows_with_total_count() -> None:
    response = _mock_client().get("/items", headers={"X-Proto-Mock": "1"})

    assert response.status_code == 200
    assert len(response.json()) == 3
    assert response.headers["X-Total-Count"] == "3"
    assert response.headers["X-Proto-Active-Scenario"] == "mock"
    for row in response.json():
        ItemResponse.model_validate(row)


def test_empty_scenario_takes_precedence_over_mock() -> None:
    response = _mock_client().get(
        "/items",
        headers={"X-Proto-Mock": "1", "X-Proto-Scenario": "empty"},
    )

    assert response.status_code == 200
    assert response.json() == []
    assert response.headers["X-Total-Count"] == "0"


def test_forced_422_takes_precedence_over_mock() -> None:
    response = _mock_client().get(
        "/items",
        headers={"X-Proto-Mock": "1", "X-Proto-Scenario": "422"},
    )

    assert response.status_code == 422


def test_create_app_registers_mock_route_for_items() -> None:
    response = _mock_client().get("/items", headers={"X-Proto-Mock": "1"})

    assert response.status_code == 200
    assert len(response.json()) == 3
    assert response.headers["X-Total-Count"] == "3"
    assert response.headers["X-Proto-Active-Scenario"] == "mock"


def test_middleware_without_mock_routes_keeps_backward_compatibility() -> None:
    middleware = ScenarioMiddleware(create_app(), enabled=True)

    assert middleware.mock_routes == {}
    assert middleware.enabled is True
