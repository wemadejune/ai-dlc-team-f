from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_admin, get_db
from app.schemas import TableMoveRequest, TableResponse, TableSetupRequest
from app.services.order_service import OrderService
from app.services.table_service import TableService
from app.services.sse_service import sse_manager

router = APIRouter(tags=["table"])


@router.get("/api/stores/{store_id}/tables", response_model=list[TableResponse])
async def get_tables(store_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    return await TableService(db).get_tables(store_id)


@router.post("/api/stores/{store_id}/tables", response_model=TableResponse, status_code=201)
async def setup_table(store_id: UUID, req: TableSetupRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    return await TableService(db).setup_table(store_id, req.table_number, req.password)


@router.post("/api/tables/{table_id}/end-session")
async def end_session(table_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    table_svc = TableService(db)
    table = await table_svc._get_table(table_id)
    await OrderService(db).archive_session_orders(table.current_session_id)
    await table_svc.end_session(table_id)
    return {"message": "Session ended"}


@router.post("/api/tables/{table_id}/move")
async def move_table(table_id: UUID, req: TableMoveRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await TableService(db).move_table(table_id, req.to_table_id)
    return {"message": "Table moved"}
