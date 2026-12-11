"""N5 — cross-tenant isolation enforced by PostgreSQL RLS (SL-01 F4a)."""

import asyncio
import os
from uuid import uuid4

import pytest

pytest.importorskip("sqlalchemy")
pytest.importorskip("asyncpg")

from sqlalchemy import delete, select, text

from real_estate_agent.db.models import User, Workspace, WorkspaceMember
from real_estate_agent.db.session import get_sessionmaker, workspace_session

pytestmark = pytest.mark.nfr("N5")


def _db_available() -> bool:
    if not os.environ.get("DATABASE_URL"):
        return False
    try:
        from sqlalchemy.ext.asyncio import create_async_engine

        async def check() -> None:
            engine = create_async_engine(os.environ["DATABASE_URL"])
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            await engine.dispose()

        asyncio.run(check())
        return True
    except Exception:  # noqa: BLE001
        return False


requires_db = pytest.mark.skipif(not _db_available(), reason="PostgreSQL not available")


@requires_db
def test_n5_cross_tenant_isolation() -> None:
    asyncio.run(_n5_scenario())


async def _n5_scenario() -> None:
    ws_a, ws_b = uuid4(), uuid4()
    user_a, user_b = uuid4(), uuid4()

    async with get_sessionmaker()() as session:
        session.add_all(
            [
                Workspace(id=ws_a, slug=f"ws-a-{ws_a.hex[:8]}", name="A", kind="personal"),
                Workspace(id=ws_b, slug=f"ws-b-{ws_b.hex[:8]}", name="B", kind="personal"),
                User(
                    id=user_a,
                    email=f"a-{user_a.hex[:8]}@example.com",
                    password_hash="x",
                    display_name="A",
                ),
                User(
                    id=user_b,
                    email=f"b-{user_b.hex[:8]}@example.com",
                    password_hash="x",
                    display_name="B",
                ),
            ]
        )
        await session.commit()

    async with get_sessionmaker()() as session:
        await session.execute(
            text(
                """
                DO $$
                BEGIN
                    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_rls') THEN
                        CREATE ROLE app_rls NOLOGIN;
                    END IF;
                END
                $$;
                """
            )
        )
        await session.execute(text("GRANT USAGE ON SCHEMA public TO app_rls"))
        await session.execute(
            text("GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_rls")
        )
        await session.commit()

    async with workspace_session(ws_a, role="app_rls") as session:
        session.add(WorkspaceMember(workspace_id=ws_a, user_id=user_a, role="OWNER"))
        await session.commit()
    async with workspace_session(ws_b, role="app_rls") as session:
        session.add(WorkspaceMember(workspace_id=ws_b, user_id=user_b, role="OWNER"))
        await session.commit()

    async with workspace_session(ws_a, role="app_rls") as session:
        rows = (await session.execute(select(WorkspaceMember))).scalars().all()
        assert len(rows) == 1
        assert rows[0].workspace_id == ws_a

    async with workspace_session(ws_b, role="app_rls") as session:
        rows = (await session.execute(select(WorkspaceMember))).scalars().all()
        assert len(rows) == 1
        assert rows[0].workspace_id == ws_b

    async with workspace_session(ws_a, role="app_rls") as session:
        await session.execute(delete(WorkspaceMember).where(WorkspaceMember.workspace_id == ws_a))
        await session.commit()
    async with workspace_session(ws_b, role="app_rls") as session:
        await session.execute(delete(WorkspaceMember).where(WorkspaceMember.workspace_id == ws_b))
        await session.commit()
    async with get_sessionmaker()() as session:
        await session.execute(delete(Workspace).where(Workspace.id.in_([ws_a, ws_b])))
        await session.execute(delete(User).where(User.id.in_([user_a, user_b])))
        await session.commit()
