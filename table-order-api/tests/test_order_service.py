import pytest
from sqlalchemy import select

from app.exceptions import AppException
from app.models import Category, OrderHistoryGroup
from app.services.auth_service import AuthService
from app.services.menu_service import MenuService
from app.services.order_service import OrderService
from app.services.table_service import TableService


async def _setup_store_table_menu(db_session):
    """공통 셋업: 매장 + 테이블 + 메뉴 생성"""
    auth = AuthService(db_session)
    store, _ = await auth.signup("매장", "admin", "pass123")
    await db_session.flush()

    table_svc = TableService(db_session)
    table = await table_svc.setup_table(store.id, 1, "pass")
    await db_session.flush()

    result = await db_session.execute(
        select(Category).where(Category.store_id == store.id, Category.is_default == True)
    )
    default_cat = result.scalar_one()

    menu_svc = MenuService(db_session)
    menu = await menu_svc.create_menu(store.id, {"name": "라떼", "price": 5000, "category_id": default_cat.id})
    await db_session.flush()

    return store, table, menu


class TestOrderServiceCreate:
    """TC-ORDER-001~003"""

    async def test_create_order_success(self, db_session):
        store, table, menu = await _setup_store_table_menu(db_session)
        table_svc = TableService(db_session)
        session = await table_svc.start_session(table.id)
        await db_session.flush()

        svc = OrderService(db_session)
        order = await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 2}])

        assert order.id is not None
        assert order.total_amount == 10000
        assert len(order.items) == 1

    async def test_create_order_sold_out_blocked(self, db_session):
        store, table, menu = await _setup_store_table_menu(db_session)
        table_svc = TableService(db_session)
        session = await table_svc.start_session(table.id)
        await db_session.flush()

        menu_svc = MenuService(db_session)
        await menu_svc.set_sold_out(menu.id, True)
        await db_session.flush()

        svc = OrderService(db_session)
        with pytest.raises(AppException) as exc_info:
            await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 1}])
        assert exc_info.value.status_code == 400

    async def test_create_order_auto_start_session(self, db_session):
        store, table, menu = await _setup_store_table_menu(db_session)

        svc = OrderService(db_session)
        order = await svc.create_order(store.id, table.id, None, [{"menu_id": menu.id, "quantity": 1}])

        assert order.session_id is not None
        assert order.total_amount == 5000


class TestOrderServiceDelete:
    """TC-ORDER-004~005"""

    async def test_delete_order_soft(self, db_session):
        store, table, menu = await _setup_store_table_menu(db_session)
        table_svc = TableService(db_session)
        session = await table_svc.start_session(table.id)
        await db_session.flush()

        svc = OrderService(db_session)
        order = await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 1}])
        await db_session.flush()

        await svc.delete_order(order.id)
        await db_session.refresh(order)
        assert order.is_deleted is True

    async def test_delete_order_already_deleted(self, db_session):
        store, table, menu = await _setup_store_table_menu(db_session)
        table_svc = TableService(db_session)
        session = await table_svc.start_session(table.id)
        await db_session.flush()

        svc = OrderService(db_session)
        order = await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 1}])
        await db_session.flush()

        await svc.delete_order(order.id)
        await db_session.flush()

        with pytest.raises(AppException) as exc_info:
            await svc.delete_order(order.id)
        assert exc_info.value.status_code == 400


class TestOrderServiceQuery:
    """TC-ORDER-006"""

    async def test_get_session_orders_excludes_deleted(self, db_session):
        store, table, menu = await _setup_store_table_menu(db_session)
        table_svc = TableService(db_session)
        session = await table_svc.start_session(table.id)
        await db_session.flush()

        svc = OrderService(db_session)
        o1 = await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 1}])
        await db_session.flush()
        o2 = await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 2}])
        await db_session.flush()
        o3 = await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 3}])
        await db_session.flush()

        await svc.delete_order(o2.id)
        await db_session.flush()

        orders = await svc.get_session_orders(session.id)
        assert len(orders) == 2


class TestOrderServiceStatus:
    """TC-ORDER-007"""

    async def test_update_item_status_auto_complete(self, db_session):
        store, table, menu = await _setup_store_table_menu(db_session)

        menu_svc = MenuService(db_session)
        result = await db_session.execute(
            select(Category).where(Category.store_id == store.id, Category.is_default == True)
        )
        default_cat = result.scalar_one()
        menu2 = await menu_svc.create_menu(store.id, {"name": "모카", "price": 5500, "category_id": default_cat.id})
        await db_session.flush()

        table_svc = TableService(db_session)
        session = await table_svc.start_session(table.id)
        await db_session.flush()

        svc = OrderService(db_session)
        order = await svc.create_order(store.id, table.id, session.id, [
            {"menu_id": menu.id, "quantity": 1},
            {"menu_id": menu2.id, "quantity": 1},
        ])
        await db_session.flush()

        for item in order.items:
            await svc.update_item_status(item.id, "completed")
            await db_session.flush()

        await db_session.refresh(order)
        assert order.status == "completed"


class TestOrderServiceArchive:
    """TC-ORDER-008"""

    async def test_archive_session_orders(self, db_session):
        store, table, menu = await _setup_store_table_menu(db_session)
        table_svc = TableService(db_session)
        session = await table_svc.start_session(table.id)
        await db_session.flush()

        svc = OrderService(db_session)
        await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 1}])
        await svc.create_order(store.id, table.id, session.id, [{"menu_id": menu.id, "quantity": 2}])
        await db_session.flush()

        await svc.archive_session_orders(session.id)
        await db_session.flush()

        # 원본 주문 삭제 확인
        orders = await svc.get_session_orders(session.id)
        assert len(orders) == 0

        # 이력 생성 확인
        result = await db_session.execute(
            select(OrderHistoryGroup).where(OrderHistoryGroup.session_id == session.id)
        )
        group = result.scalar_one()
        assert group.total_amount == 15000
