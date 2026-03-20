from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.exceptions import AppException
from app.models import (
    Menu, Order, OrderHistoryGroup, OrderHistoryItem, OrderItem, Table, TableSession,
)
from app.services.table_service import TableService


class OrderService:
    def __init__(self, db: AsyncSession, sse_manager=None):
        self.db = db
        self.sse_manager = sse_manager

    async def create_order(self, store_id: UUID, table_id: UUID, session_id: UUID | None, items: list[dict]):
        # 품절 체크
        menu_ids = [i["menu_id"] for i in items]
        result = await self.db.execute(
            select(Menu).where(Menu.id.in_(menu_ids), Menu.is_sold_out == True)
        )
        sold_out = list(result.scalars().all())
        if sold_out:
            raise AppException(400, "SOLD_OUT_ITEMS", "Some items are sold out",
                               {"items": [{"id": str(m.id), "name": m.name} for m in sold_out]})

        # 세션 자동 시작
        if not session_id:
            table_svc = TableService(self.db)
            session = await table_svc.start_session(table_id)
            session_id = session.id

        # 주문번호 생성
        result = await self.db.execute(
            select(func.count()).select_from(Order).where(Order.session_id == session_id)
        )
        order_number = result.scalar() + 1

        # 메뉴 가격 조회
        result = await self.db.execute(select(Menu).where(Menu.id.in_(menu_ids)))
        menu_map = {m.id: m for m in result.scalars().all()}

        total = 0
        order_items = []
        for item in items:
            menu = menu_map[item["menu_id"]]
            qty = item["quantity"]
            oi = OrderItem(
                menu_id=menu.id, menu_name=menu.name,
                quantity=qty, unit_price=menu.price,
            )
            order_items.append(oi)
            total += menu.price * qty

        order = Order(
            store_id=store_id, table_id=table_id, session_id=session_id,
            order_number=order_number, total_amount=total, items=order_items,
        )
        self.db.add(order)
        await self.db.flush()

        if self.sse_manager:
            await self.sse_manager.emit_new_order(store_id, {
                "order_id": str(order.id), "table_id": str(table_id), "order_number": order_number,
            })

        return order

    async def delete_order(self, order_id: UUID):
        order = await self._get_order(order_id)
        if order.is_deleted:
            raise AppException(400, "ALREADY_DELETED", "Order already deleted")
        order.is_deleted = True
        await self.db.flush()

    async def get_session_orders(self, session_id: UUID):
        result = await self.db.execute(
            select(Order).options(selectinload(Order.items))
            .where(Order.session_id == session_id, Order.is_deleted == False)
            .order_by(Order.created_at)
        )
        return list(result.scalars().all())

    async def get_order_history(self, table_id: UUID, date_filter: date | None = None):
        q = select(OrderHistoryGroup).options(selectinload(OrderHistoryGroup.items)).where(
            OrderHistoryGroup.table_id == table_id
        )
        if date_filter:
            q = q.where(func.date(OrderHistoryGroup.session_ended_at) == date_filter)
        q = q.order_by(OrderHistoryGroup.session_ended_at.desc())
        result = await self.db.execute(q)
        return list(result.scalars().all())

    async def update_item_status(self, order_item_id: UUID, status: str):
        result = await self.db.execute(select(OrderItem).where(OrderItem.id == order_item_id))
        item = result.scalar_one_or_none()
        if not item:
            raise AppException(404, "NOT_FOUND", "Order item not found")
        item.status = status
        await self.db.flush()

        # 모든 항목 completed면 주문도 completed
        result = await self.db.execute(
            select(Order).options(selectinload(Order.items)).where(Order.id == item.order_id)
        )
        order = result.scalar_one()
        if all(i.status == "completed" for i in order.items):
            order.status = "completed"
            await self.db.flush()

        if self.sse_manager:
            await self.sse_manager.emit_order_status(order.store_id, order.table_id, order_item_id, status)

    async def archive_session_orders(self, session_id: UUID):
        result = await self.db.execute(
            select(TableSession).where(TableSession.id == session_id)
        )
        session = result.scalar_one()

        result = await self.db.execute(
            select(Order).options(selectinload(Order.items))
            .where(Order.session_id == session_id, Order.is_deleted == False)
        )
        orders = list(result.scalars().all())
        if not orders:
            return

        now = datetime.now(timezone.utc)
        total = sum(o.total_amount for o in orders)
        group = OrderHistoryGroup(
            store_id=session.store_id, table_id=session.table_id,
            session_id=session_id, total_amount=total,
            session_started_at=session.started_at, session_ended_at=now,
        )
        self.db.add(group)
        await self.db.flush()

        for order in orders:
            for item in order.items:
                hi = OrderHistoryItem(
                    history_group_id=group.id, order_number=order.order_number,
                    menu_name=item.menu_name, quantity=item.quantity,
                    unit_price=item.unit_price, order_total=order.total_amount,
                    ordered_at=order.created_at,
                )
                self.db.add(hi)
            await self.db.delete(order)
        await self.db.flush()

    async def _get_order(self, order_id: UUID):
        result = await self.db.execute(select(Order).where(Order.id == order_id))
        order = result.scalar_one_or_none()
        if not order:
            raise AppException(404, "NOT_FOUND", "Order not found")
        return order
