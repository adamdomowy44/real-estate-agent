import asyncio
from urllib.parse import parse_qsl, urlencode

from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

PROTO_ALLOW_HEADERS: tuple[str, ...] = (
    "X-Proto-Scenario",
    "X-Proto-Delay",
    "X-Proto-Force-Status",
    "X-Proto-Empty",
    "X-Proto-Error-Field",
)

PROTO_EXPOSE_HEADERS: tuple[str, ...] = (
    "X-Total-Count",
    "X-Proto-Active-Scenario",
)

DEFAULT_EXCLUDED_PATHS: frozenset[str] = frozenset(
    {
        "/openapi.json",
        "/docs",
        "/docs/oauth2-redirect",
        "/redoc",
        "/health",
    }
)

_PROTO_QUERY_KEYS: frozenset[str] = frozenset(
    {
        "_proto_scenario",
        "_proto_delay",
        "_proto_status",
        "_proto_empty",
        "_proto_error_field",
    }
)

_SUPPORTED_FORCED_STATUSES: dict[int, str] = {
    401: "Authentication required (prototype scenario).",
    403: "Insufficient permissions for this resource (prototype scenario).",
    404: "Requested resource not found (prototype scenario).",
    409: "Resource conflict or duplicate unique field (prototype scenario).",
    422: "Validation failed (prototype scenario).",
    500: "Simulated internal server error (prototype scenario).",
}

_TRUTHY_VALUES: frozenset[str] = frozenset({"1", "true", "yes", "on"})


def _parse_int(raw: str | None) -> int | None:
    if raw is None or not raw.strip():
        return None
    try:
        return int(raw.strip())
    except ValueError:
        return None


class ScenarioMiddleware:
    """Pure ASGI middleware enabling live UX state simulation during prototype development.

    Register BEFORE ``CORSMiddleware`` (Starlette wraps middlewares LIFO) so simulated
    responses retain CORS headers. Mount only when ``APP_ENV == "prototype"``.
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        enabled: bool = True,
        max_delay_ms: int = 10_000,
        default_slow_ms: int = 1_200,
        excluded_paths: frozenset[str] = DEFAULT_EXCLUDED_PATHS,
    ) -> None:
        self.app = app
        self.enabled = enabled
        self.max_delay_ms = max_delay_ms
        self.default_slow_ms = default_slow_ms
        self.excluded_paths = excluded_paths

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if not self.enabled or scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method = scope.get("method", "GET").upper()
        path = scope.get("path", "")
        if method == "OPTIONS" or path in self.excluded_paths:
            await self.app(scope, receive, send)
            return

        headers = {k.decode("latin1").lower(): v.decode("latin1") for k, v in scope.get("headers", [])}
        cleaned_scope, proto_query = self._extract_proto_query(scope)

        scenario = (headers.get("x-proto-scenario") or proto_query.get("_proto_scenario") or "").strip().lower()
        delay_ms = _parse_int(headers.get("x-proto-delay") or proto_query.get("_proto_delay"))
        force_status = _parse_int(headers.get("x-proto-force-status") or proto_query.get("_proto_status"))
        raw_empty = (headers.get("x-proto-empty") or proto_query.get("_proto_empty") or "").strip().lower()
        force_empty = raw_empty in _TRUTHY_VALUES
        error_field = (
            headers.get("x-proto-error-field") or proto_query.get("_proto_error_field") or "title"
        ).strip()

        active_tags: list[str] = []

        if scenario and scenario != "normal":
            active_tags.append(scenario)
            if scenario == "slow" and delay_ms is None:
                delay_ms = self.default_slow_ms
            elif scenario == "empty":
                force_empty = True
            elif scenario.isdigit() and force_status is None:
                force_status = int(scenario)

        if delay_ms is not None and delay_ms > 0:
            bounded_ms = min(delay_ms, self.max_delay_ms)
            if "slow" not in active_tags:
                active_tags.append(f"delay:{bounded_ms}ms")
            await asyncio.sleep(bounded_ms / 1000.0)

        if force_status in _SUPPORTED_FORCED_STATUSES:
            active_label = ",".join(active_tags) or str(force_status)
            response = self._build_error_response(force_status, error_field, active_label)
            await response(cleaned_scope, receive, send)
            return

        is_sse_request = (
            "text/event-stream" in headers.get("accept", "").lower()
            or path.rstrip("/").endswith("/events")
        )

        if force_empty and method == "GET" and not is_sse_request:
            active_label = ",".join(active_tags) or "empty"
            response = JSONResponse(
                content=[],
                status_code=200,
                headers={
                    "X-Total-Count": "0",
                    "X-Proto-Active-Scenario": active_label,
                },
            )
            await response(cleaned_scope, receive, send)
            return

        if not active_tags:
            await self.app(cleaned_scope, receive, send)
            return

        active_header_val = ",".join(active_tags).encode("latin1")

        async def send_with_scenario_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                raw_headers = list(message.get("headers", []))
                raw_headers.append((b"x-proto-active-scenario", active_header_val))
                message = {**message, "headers": raw_headers}
            await send(message)

        await self.app(cleaned_scope, receive, send_with_scenario_header)

    @staticmethod
    def _extract_proto_query(scope: Scope) -> tuple[Scope, dict[str, str]]:
        raw_qs = scope.get("query_string", b"")
        if not raw_qs:
            return scope, {}

        pairs = parse_qsl(raw_qs.decode("latin1"), keep_blank_values=True)
        proto_params: dict[str, str] = {}
        remaining: list[tuple[str, str]] = []

        for key, value in pairs:
            if key in _PROTO_QUERY_KEYS:
                proto_params[key] = value
            else:
                remaining.append((key, value))

        if not proto_params:
            return scope, {}

        cleaned_qs = urlencode(remaining, doseq=True).encode("latin1")
        return {**scope, "query_string": cleaned_qs}, proto_params

    @staticmethod
    def _build_error_response(
        status_code: int,
        error_field: str,
        active_label: str,
    ) -> JSONResponse:
        if status_code == 422:
            payload: dict[str, object] = {
                "detail": [
                    {
                        "type": "value_error",
                        "loc": ["body", error_field],
                        "msg": _SUPPORTED_FORCED_STATUSES[422],
                        "input": None,
                    }
                ]
            }
        else:
            payload = {"detail": _SUPPORTED_FORCED_STATUSES[status_code]}

        return JSONResponse(
            content=payload,
            status_code=status_code,
            headers={"X-Proto-Active-Scenario": active_label},
        )
