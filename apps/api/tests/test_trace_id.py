"""One ``trace_id`` across API logs, workflow inputs and the SSE envelope (U-14)."""

from __future__ import annotations

import logging
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from real_estate_agent.core.trace import (
    TRACE_HEADER,
    TraceIdLogFilter,
    current_trace_id,
    parse_trace_id,
    set_trace_id,
)
from real_estate_agent.main import create_app
from real_estate_agent.workflows.ingest_workflow import CityScanInput


def test_inbound_trace_id_is_echoed() -> None:
    trace_id = uuid4()
    with TestClient(create_app()) as client:
        response = client.get("/health", headers={TRACE_HEADER: str(trace_id)})
    assert response.status_code == 200
    assert response.headers[TRACE_HEADER] == str(trace_id)


def test_missing_trace_id_is_generated() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health")
    generated = UUID(response.headers[TRACE_HEADER])
    assert generated.version == 4


def test_garbage_trace_header_is_replaced() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health", headers={TRACE_HEADER: "not-a-uuid"})
    assert parse_trace_id(response.headers[TRACE_HEADER]) is not None


def test_sse_frame_carries_the_same_trace_id() -> None:
    trace_id = uuid4()
    with TestClient(create_app()) as client:
        stream = client.get(
            "/items/events", params={"_max_events": 1}, headers={TRACE_HEADER: str(trace_id)}
        )
    assert stream.status_code == 200
    data_line = next(line for line in stream.text.splitlines() if line.startswith("data: "))
    assert f'"trace_id": "{trace_id}"' in data_line


def test_log_records_get_the_trace_id() -> None:
    record = logging.LogRecord("test", logging.INFO, __file__, 1, "msg", None, None)
    set_trace_id(uuid4())
    try:
        TraceIdLogFilter().filter(record)
        assert record.trace_id == str(current_trace_id())
        assert record.trace_id != "-"
    finally:
        set_trace_id(None)


def test_workflow_input_keeps_the_trace_id() -> None:
    trace_id = uuid4()
    payload = CityScanInput(city_slug="krakow", property_type="mieszkania", trace_id=trace_id)
    assert payload.trace_id == trace_id
