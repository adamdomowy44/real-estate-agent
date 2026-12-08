"""OpenAPI 3.1 property-based contract verification powered by Schemathesis.

Run in CI (``pytest tests/test_contract.py``) to ensure prototype and production
implementations strictly obey the published OpenAPI 3.1 contract, including
bounded SSE (text/event-stream) endpoints via ``_max_events=1``.
"""

import pytest

schemathesis = pytest.importorskip("schemathesis")

from schemathesis import GenerationMode
from schemathesis.checks import (
    content_type_conformance,
    not_a_server_error,
    response_headers_conformance,
    response_schema_conformance,
    status_code_conformance,
)

from real_estate_agent.main import app

schema = schemathesis.openapi.from_asgi("/openapi.json", app=app)
schema.config.generation.modes = [GenerationMode.POSITIVE]

CORE_CHECKS = [
    not_a_server_error,
    status_code_conformance,
    content_type_conformance,
    response_headers_conformance,
    response_schema_conformance,
]

SSE_CHECKS = [
    not_a_server_error,
    status_code_conformance,
    content_type_conformance,
    response_headers_conformance,
]


@schemathesis.hook
def before_call(context, case, **kwargs) -> None:
    if case.path.endswith("/events"):
        case.query = dict(case.query or {})
        case.query["_max_events"] = "1"


@schema.parametrize()
def test_openapi_31_contract_conformance(case) -> None:
    response = case.call()
    checks = SSE_CHECKS if case.path.endswith("/events") else CORE_CHECKS
    case.validate_response(response, checks=checks)
