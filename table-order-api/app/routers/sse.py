from uuid import UUID

from fastapi import APIRouter, Query
from sse_starlette.sse import EventSourceResponse

from app.services.sse_service import sse_manager

router = APIRouter(prefix="/api/sse", tags=["sse"])


@router.get("/admin/{store_id}")
async def sse_admin(store_id: UUID, token: str = Query(...)):
    return EventSourceResponse(sse_manager.connect_admin(store_id))


@router.get("/table/{table_id}")
async def sse_table(table_id: UUID, token: str = Query(...)):
    return EventSourceResponse(sse_manager.connect_table(table_id))
