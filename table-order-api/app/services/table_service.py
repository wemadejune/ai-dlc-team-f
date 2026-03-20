from uuid import UUID

import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.exceptions import AppException
from app.models import Order, StaffCall, Table, TableSession


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=settings.bcrypt_rounds)).decode()


class TableService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def setup_table(self, store_id: UUID, table_number: int, password: str):
        result = await self.db.execute(
            select(Table).where(Table.store_id == store_id, Table.table_number == table_number)
        )
        if result.scalar_one_or_none():
            raise AppException(409, "DUPLICATE_TABLE", f"Table {table_number} already exists")

        table = Table(store_id=store_id, table_number=table_number, password_hash=hash_password(password))
        self.db.add(table)
        await self.db.flush()
        return table

    async def get_tables(self, store_id: UUID):
        result = await self.db.execute(
            select(Table).where(Table.store_id == store_id).order_by(Table.table_number)
        )
        return list(result.scalars().all())

    async def start_session(self, table_id: UUID):
        table = await self._get_table(table_id)
        if table.current_session_id:
            result = await self.db.execute(select(TableSession).where(TableSession.id == table.current_session_id))
            session = result.scalar_one_or_none()
            if session and session.status == "active":
                return session

        session = TableSession(table_id=table_id, store_id=table.store_id)
        self.db.add(session)
        await self.db.flush()
        table.current_session_id = session.id
        await self.db.flush()
        return session

    async def end_session(self, table_id: UUID):
        table = await self._get_table(table_id)
        if not table.current_session_id:
            raise AppException(400, "NO_ACTIVE_SESSION", "No active session")

        result = await self.db.execute(select(TableSession).where(TableSession.id == table.current_session_id))
        session = result.scalar_one()
        session.status = "ended"
        from datetime import datetime, timezone
        session.ended_at = datetime.now(timezone.utc)
        table.current_session_id = None
        await self.db.flush()

    async def move_table(self, from_table_id: UUID, to_table_id: UUID):
        from_table = await self._get_table(from_table_id)
        to_table = await self._get_table(to_table_id)

        if to_table.current_session_id:
            raise AppException(400, "ACTIVE_SESSION_EXISTS", "Target table has an active session")
        if not from_table.current_session_id:
            raise AppException(400, "NO_ACTIVE_SESSION", "Source table has no active session")

        session_id = from_table.current_session_id
        result = await self.db.execute(select(TableSession).where(TableSession.id == session_id))
        session = result.scalar_one()
        session.table_id = to_table_id

        result = await self.db.execute(select(Order).where(Order.session_id == session_id))
        for order in result.scalars().all():
            order.table_id = to_table_id

        result = await self.db.execute(select(StaffCall).where(StaffCall.session_id == session_id))
        for call in result.scalars().all():
            call.table_id = to_table_id

        to_table.current_session_id = session_id
        from_table.current_session_id = None
        await self.db.flush()

    async def _get_table(self, table_id: UUID):
        result = await self.db.execute(select(Table).where(Table.id == table_id))
        table = result.scalar_one_or_none()
        if not table:
            raise AppException(404, "NOT_FOUND", "Table not found")
        return table
