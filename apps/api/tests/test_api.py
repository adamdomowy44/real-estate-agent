from pathlib import Path
from threading import Lock

import pytest
from fastapi.testclient import TestClient
from tinydb import TinyDB
from tinydb.storages import MemoryStorage

from real_estate_agent.config import settings
from real_estate_agent.main import create_app
from real_estate_agent.repositories.tinydb_repo import TinyDBRepository


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(settings, "db_path", str(tmp_path / "test_db.json"))
    app = create_app()
    mem_db = TinyDB(storage=MemoryStorage)
    repo = TinyDBRepository(table=mem_db.table("items"), lock=Lock())

    # Override the items repository dependency with an isolated in-memory TinyDB table
    for route in app.routes:
        dependant = getattr(route, "dependant", None)
        if not dependant:
            continue
        for dep in dependant.dependencies:
            if dep.call and dep.call.__name__ == "get_items_repository":
                app.dependency_overrides[dep.call] = lambda: repo

    with TestClient(app) as test_client:
        yield test_client
    mem_db.close()


def test_health_endpoint(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_items_crud_and_filtering(client: TestClient) -> None:
    created = client.post(
        "/items",
        json={
            "slug": "alpha-kit",
            "title": "Alpha Kit",
            "summary": "Starter item",
            "price": "50.00",
            "status": "published",
            "featured": True,
        },
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    # Unique slug conflict -> 409
    dup = client.post(
        "/items",
        json={"slug": "alpha-kit", "title": "Duplicate", "price": "10.00"},
    )
    assert dup.status_code == 409

    # Dynamic filtering & X-Total-Count
    listed = client.get("/items", params={"title_like": "alpha", "_sort": "price", "_order": "desc"})
    assert listed.status_code == 200
    assert listed.headers["X-Total-Count"] == "1"
    assert listed.json()[0]["id"] == item_id

    # Partial update
    patched = client.patch(f"/items/{item_id}", json={"price": "75.00"})
    assert patched.status_code == 200
    assert patched.json()["price"] == "75.00"

    # Delete
    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404


def test_scenario_middleware_and_openapi_contract(client: TestClient) -> None:
    spec = client.get("/openapi.json").json()
    assert spec["openapi"].startswith("3.1.")
    assert "X-Total-Count" in spec["paths"]["/items"]["get"]["responses"]["200"]["headers"]

    empty_res = client.get("/items", headers={"X-Proto-Scenario": "empty"})
    assert empty_res.status_code == 200
    assert empty_res.json() == []
    assert empty_res.headers["X-Total-Count"] == "0"

    err_422 = client.post(
        "/items",
        json={"slug": "valid-slug", "title": "Valid", "price": "10.00"},
        headers={"X-Proto-Scenario": "422", "X-Proto-Error-Field": "slug"},
    )
    assert err_422.status_code == 422
    assert err_422.json()["detail"][0]["loc"] == ["body", "slug"]


def test_items_sse_stream_and_openapi_31(client: TestClient) -> None:
    import json

    spec = client.get("/openapi.json").json()
    sse_op = spec["paths"]["/items/events"]["get"]
    assert sse_op["operationId"] == "items_stream_events"
    assert sse_op["responses"]["200"]["content"]["text/event-stream"]["schema"]["$ref"] == (
        "#/components/schemas/ItemEvent"
    )
    assert "ItemEvent" in spec["components"]["schemas"]

    # Emit initial heartbeat frame and verify SSE headers
    stream = client.get("/items/events", params={"_max_events": 1})
    assert stream.status_code == 200
    assert stream.headers["content-type"].startswith("text/event-stream")
    assert stream.headers["x-accel-buffering"] == "no"
    data_line = next(line for line in stream.text.splitlines() if line.startswith("data: "))
    payload = json.loads(data_line.removeprefix("data: "))
    assert payload["event"] == "heartbeat"
    assert payload["resource"] == "items"

