from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_admin, get_current_table, get_db
from app.schemas import CallCreateRequest, CallResponse
from app.services.call_service import CallService
from app.services.sse_service import sse_manager

router = APIRouter(tags=["call"])


@router.post("/api/calls", response_model=CallResponse, status_code=201)
async def create_call(req: CallCreateRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_table)):
    return await CallService(db, sse_manager).create_call(req.store_id, req.table_id, req.session_id)


@router.patch("/api/calls/{call_id}/confirm")
async def confirm_call(call_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await CallService(db, sse_manager).confirm_call(call_id)
    return {"message": "Confirmed"}


@router.get("/api/stores/{store_id}/calls/pending", response_model=list[CallResponse])
async def get_pending_calls(store_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    return await CallService(db).get_pending_calls(store_id)


@router.get("/api/stores/{store_id}/calls/history", response_model=list[CallResponse])
async def get_call_history(store_id: UUID, date_filter: date | None = Query(None), db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    return await CallService(db).get_call_history(store_id, date_filter)
