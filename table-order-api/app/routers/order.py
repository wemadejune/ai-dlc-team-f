from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_admin, get_current_table, get_db
from app.schemas import OrderCreateRequest, OrderHistoryGroupResponse, OrderItemStatusRequest, OrderResponse
from app.services.order_service import OrderService
from app.services.sse_service import sse_manager

router = APIRouter(tags=["order"])


@router.post("/api/orders", response_model=OrderResponse, status_code=201)
async def create_order(req: OrderCreateRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_table)):
    svc = OrderService(db, sse_manager)
    items = [{"menu_id": i.menu_id, "quantity": i.quantity} for i in req.items]
    return await svc.create_order(req.store_id, req.table_id, req.session_id, items)


@router.delete("/api/orders/{order_id}", status_code=204)
async def delete_order(order_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await OrderService(db).delete_order(order_id)


@router.get("/api/sessions/{session_id}/orders", response_model=list[OrderResponse])
async def get_session_orders(session_id: UUID, db: AsyncSession = Depends(get_db)):
    return await OrderService(db).get_session_orders(session_id)


@router.get("/api/tables/{table_id}/order-history", response_model=list[OrderHistoryGroupResponse])
async def get_order_history(table_id: UUID, date_filter: date | None = Query(None), db: AsyncSession = Depends(get_db)):
    return await OrderService(db).get_order_history(table_id, date_filter)


@router.patch("/api/order-items/{item_id}/status")
async def update_item_status(item_id: UUID, req: OrderItemStatusRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await OrderService(db, sse_manager).update_item_status(item_id, req.status)
    return {"message": "Updated"}
