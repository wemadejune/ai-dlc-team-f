from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import AppException
from app.models import StaffCall


class CallService:
    def __init__(self, db: AsyncSession, sse_manager=None):
        self.db = db
        self.sse_manager = sse_manager

    async def create_call(self, store_id: UUID, table_id: UUID, session_id: UUID):
        result = await self.db.execute(
            select(StaffCall).where(
                StaffCall.table_id == table_id, StaffCall.session_id == session_id,
                StaffCall.status == "pending",
            )
        )
        if result.scalar_one_or_none():
            raise AppException(400, "DUPLICATE_CALL", "Pending call already exists")

        call = StaffCall(store_id=store_id, table_id=table_id, session_id=session_id)
        self.db.add(call)
        await self.db.flush()

        if self.sse_manager:
            await self.sse_manager.emit_staff_call(store_id, {
                "call_id": str(call.id), "table_id": str(table_id),
            })

        return call

    async def confirm_call(self, call_id: UUID):
        result = await self.db.execute(select(StaffCall).where(StaffCall.id == call_id))
        call = result.scalar_one_or_none()
        if not call:
            raise AppException(404, "NOT_FOUND", "Call not found")
        if call.status == "confirmed":
            raise AppException(400, "ALREADY_CONFIRMED", "Call already confirmed")

        call.status = "confirmed"
        call.confirmed_at = datetime.now(timezone.utc)
        await self.db.flush()

        if self.sse_manager:
            await self.sse_manager.emit_call_confirmed(call.table_id, call.id)

    async def get_pending_calls(self, store_id: UUID):
        result = await self.db.execute(
            select(StaffCall).where(StaffCall.store_id == store_id, StaffCall.status == "pending")
            .order_by(StaffCall.called_at)
        )
        return list(result.scalars().all())

    async def get_call_history(self, store_id: UUID, date_filter: date | None = None):
        q = select(StaffCall).where(StaffCall.store_id == store_id)
        if date_filter:
            q = q.where(func.date(StaffCall.called_at) == date_filter)
        q = q.order_by(StaffCall.called_at.desc())
        result = await self.db.execute(q)
        return list(result.scalars().all())
