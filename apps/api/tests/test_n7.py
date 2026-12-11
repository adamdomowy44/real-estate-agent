"""N7 (partial) — no public self-registration route (SL-01 F4a)."""

import pytest
from fastapi.testclient import TestClient

from real_estate_agent.main import create_app

pytestmark = pytest.mark.nfr("N7")


def test_n7_no_public_register_route() -> None:
    with TestClient(create_app()) as client:
        response = client.post("/auth/register", json={})
    assert response.status_code == 404
