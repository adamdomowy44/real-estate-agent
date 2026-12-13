"""Deterministic mock payload factory built directly from Pydantic v2 models (L-01).

``ScenarioMiddleware`` needs contract-valid sample data for prototype screens. Hand-written
JSON fixtures rot silently, so every payload here is derived from the model itself and then
round-tripped through ``model_validate`` / ``model_dump(mode="json")``: if the mock validates,
the response can never drift from the OpenAPI schema.

Determinism: every value is a pure function of ``(model, field, index)`` — two calls with the
same index always produce byte-identical JSON, which makes visual regression and screenshot
tests stable. No new runtime dependency: pure Python + Pydantic.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from enum import Enum
from types import UnionType
from typing import Any, Literal, Union, get_args, get_origin
from uuid import NAMESPACE_DNS, UUID, uuid5

from pydantic import BaseModel, EmailStr
from pydantic.fields import FieldInfo
from pydantic_core import PydanticUndefined

FIXED_TIMESTAMP: datetime = datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC)
"""Reference instant so ``created_at``/``done_at`` style fields stay reproducible."""

_UNION_ORIGINS: tuple[Any, ...] = (Union, UnionType)


def _bound(field: FieldInfo, constraint: str, attribute: str) -> Any | None:
    """Read one ``annotated-types`` constraint (``Ge(ge=0)``, ``MinLen(min_length=2)``, …)."""
    for item in field.metadata:
        if type(item).__name__ == constraint:
            return getattr(item, attribute, None)
    return None


def _unwrap_optional(annotation: Any) -> Any:
    """Collapse ``T | None`` / ``Optional[T]`` to ``T`` so mocks never emit empty objects."""
    if get_origin(annotation) in _UNION_ORIGINS:
        members = [arg for arg in get_args(annotation) if arg is not type(None)]
        if len(members) == 1:
            return members[0]
        if members:
            return members[0]
        return type(None)
    return annotation


def _examples(field: FieldInfo) -> list[Any]:
    """Collect ``Field(examples=[...])`` and ``Field(json_schema_extra={"examples": [...]})``."""
    collected: list[Any] = []
    if field.examples:
        collected.extend(field.examples)
    extra = field.json_schema_extra
    if isinstance(extra, dict):
        raw = extra.get("examples")
        if isinstance(raw, list):
            collected.extend(raw)
    return collected


def _clamp_int(value: int, field: FieldInfo) -> int:
    ge, gt = _bound(field, "Ge", "ge"), _bound(field, "Gt", "gt")
    le, lt = _bound(field, "Le", "le"), _bound(field, "Lt", "lt")
    if gt is not None and value <= gt:
        value = gt + 1
    if ge is not None and value < ge:
        value = ge
    if lt is not None and value >= lt:
        value = lt - 1
    if le is not None and value > le:
        value = le
    return value


def _fit_str(value: str, field: FieldInfo) -> str:
    """Pad or truncate a generated string so ``min_length``/``max_length`` still hold."""
    min_length = _bound(field, "MinLen", "min_length")
    max_length = _bound(field, "MaxLen", "max_length")
    if isinstance(min_length, int) and len(value) < min_length:
        filler = "x" * (min_length - len(value))
        value = filler + value if value.startswith("-") else value + filler
    if isinstance(max_length, int) and len(value) > max_length:
        value = value[:max_length]
    return value


def _build_value(
    annotation: Any,
    *,
    model_name: str,
    field_name: str,
    field: FieldInfo,
    index: int,
) -> Any:
    """Return one deterministic value for ``annotation`` (single-field dispatch)."""
    resolved = _unwrap_optional(annotation)
    origin = get_origin(resolved)

    if resolved is type(None):
        return None
    if origin is Literal:
        values = list(get_args(resolved))
        return values[index % len(values)] if values else None
    if isinstance(resolved, type) and issubclass(resolved, Enum):
        values = list(resolved)
        return values[index % len(values)] if values else None
    if origin in (list, set, tuple, frozenset):
        item_types = get_args(resolved)
        item_type = item_types[0] if item_types else Any
        item = _build_value(
            item_type,
            model_name=model_name,
            field_name=field_name,
            field=field,
            index=index,
        )
        return [item]
    if isinstance(resolved, type) and issubclass(resolved, BaseModel):
        return build_mock_instance(resolved, index=index)
    if isinstance(resolved, type) and issubclass(resolved, bool):
        return index % 2 == 0
    if resolved is EmailStr:
        return f"user{index + 1}@example.test"
    if isinstance(resolved, type) and issubclass(resolved, str):
        if "slug" in field_name:
            return _fit_str(f"sample-item-{index + 1}", field)
        return _fit_str(f"{field_name}-{index + 1}", field)
    if isinstance(resolved, type) and issubclass(resolved, int):
        return _clamp_int(index + 1, field)
    if resolved is Decimal:
        return Decimal(f"{10 + index}.00")
    if isinstance(resolved, type) and issubclass(resolved, float):
        return float(10 + index)
    if resolved is UUID:
        return uuid5(NAMESPACE_DNS, f"{model_name}:{field_name}:{index}")
    if resolved is datetime:
        return FIXED_TIMESTAMP + timedelta(minutes=index)
    if resolved is date:
        return (FIXED_TIMESTAMP + timedelta(minutes=index)).date()
    if resolved is Any:
        return f"{field_name}-{index + 1}"
    return None


def _field_value(model_cls: type[BaseModel], name: str, field: FieldInfo, index: int) -> Any:
    """Resolve one field with the documented precedence: examples, default, generated value."""
    examples = _examples(field)
    if examples:
        return examples[index % len(examples)]
    if field.default is not PydanticUndefined:
        return field.default
    if field.default_factory is not None:
        return field.default_factory()
    return _build_value(
        field.annotation,
        model_name=model_cls.__name__,
        field_name=name,
        field=field,
        index=index,
    )


def build_mock_instance(model_cls: type[BaseModel], *, index: int = 0) -> dict[str, Any]:
    """Build, validate and JSON-dump one deterministic instance of ``model_cls``."""
    payload = {
        name: _field_value(model_cls, name, field, index)
        for name, field in model_cls.model_fields.items()
    }
    return model_cls.model_validate(payload).model_dump(mode="json")


def build_mock_list(model_cls: type[BaseModel], *, count: int = 3) -> list[dict[str, Any]]:
    """Build ``count`` deterministic, individually valid instances (index ``0..count-1``)."""
    return [build_mock_instance(model_cls, index=index) for index in range(max(count, 0))]
