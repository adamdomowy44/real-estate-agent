"""Async engine, session factory and RLS-aware workspace session (SL-01 F4a)."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from real_estate_agent.config import settings

_engine: AsyncEngine | None = None
_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        _engine = create_async_engine(settings.database_url, pool_pre_ping=True)
    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    global _sessionmaker
    if _sessionmaker is None:
        _sessionmaker = async_sessionmaker(get_engine(), expire_on_commit=False)
    return _sessionmaker


async def dispose_engine() -> None:
    global _engine, _sessionmaker
    if _engine is not None:
        await _engine.dispose()
    _engine = None
    _sessionmaker = None


@asynccontextmanager
async def workspace_session(
    workspace_id: UUID, *, role: str | None = None
) -> AsyncIterator[AsyncSession]:
    """Session with transaction-local ``app.current_workspace_id`` for RLS policies."""
    async with get_sessionmaker()() as session:
        await session.execute(
            text("SELECT set_config('app.current_workspace_id', :ws, true)"),
            {"ws": str(workspace_id)},
        )
        if role:
            if not role.replace("_", "").isalnum():
                raise ValueError(f"Invalid role name: {role!r}")
            await session.execute(text(f"SET ROLE {role}"))
        yield session


def make_sqlalchemy_repository_dependency(model: type[Any]) -> Callable[..., Any]:
    """FastAPI dependency yielding an AsyncSQLAlchemyRepository bound to a request session."""
    from real_estate_agent.repositories.sqlalchemy_repo import AsyncSQLAlchemyRepository

    async def dependency() -> AsyncIterator[AsyncSQLAlchemyRepository]:
        async with get_sessionmaker()() as session:
            yield AsyncSQLAlchemyRepository(session, model)

    return dependency
