"""Request correlation: one ``trace_id`` across API logs, workflows, LLM and SSE (U-14).

The middleware accepts an inbound ``X-Trace-Id`` (any UUID) or generates one, stores it in a
context variable so synchronous code (logging filter, SSE envelope builders) can read it
without plumbing, and echoes it back in the response header.
"""

from __future__ import annotations

import logging
from contextvars import ContextVar
from uuid import UUID, uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

TRACE_HEADER = "X-Trace-Id"
_trace_id: ContextVar[UUID | None] = ContextVar("trace_id", default=None)


def current_trace_id() -> UUID | None:
    """Return the trace id of the request being handled, if any."""
    return _trace_id.get()


def set_trace_id(value: UUID | None) -> None:
    _trace_id.set(value)


def parse_trace_id(raw: str | None) -> UUID | None:
    if not raw:
        return None
    try:
        return UUID(str(raw).strip())
    except (ValueError, AttributeError, TypeError):
        return None


class TraceIdMiddleware(BaseHTTPMiddleware):
    """Attach a trace id to the request state, the context variable and the response."""

    async def dispatch(self, request: Request, call_next):  # type: ignore[no-untyped-def]
        trace_id = parse_trace_id(request.headers.get(TRACE_HEADER)) or uuid4()
        request.state.trace_id = trace_id
        token = _trace_id.set(trace_id)
        try:
            response = await call_next(request)
        finally:
            _trace_id.reset(token)
        response.headers[TRACE_HEADER] = str(trace_id)
        return response


class TraceIdLogFilter(logging.Filter):
    """Add ``trace_id`` to every record so logs can be correlated with SSE frames."""

    def filter(self, record: logging.LogRecord) -> bool:
        trace_id = current_trace_id()
        record.trace_id = str(trace_id) if trace_id else "-"
        return True


def configure_logging() -> None:
    """Install the trace filter on the root handler once (idempotent)."""
    root = logging.getLogger()
    for handler in root.handlers or [logging.StreamHandler()]:
        if not any(isinstance(existing, TraceIdLogFilter) for existing in handler.filters):
            handler.addFilter(TraceIdLogFilter())
