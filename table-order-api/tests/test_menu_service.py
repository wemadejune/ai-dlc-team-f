import pytest
from app.services.auth_service import AuthService
from app.services.menu_service import MenuService
from app.exceptions import AppException
from sqlalchemy import select
from app.models import Category, Menu


class TestMenuServiceCategory:
    """TC-MENU-001~003: create_category, delete_category"""

    async def test_create_category(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        await db_session.flush()

        svc = MenuService(db_session)
        cat = await svc.create_category(store.id, "음료", 1)

        assert cat.id is not None
        assert cat.name == "음료"

    async def test_delete_default_category_blocked(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        await db_session.flush()

        result = await db_session.execute(
            select(Category).where(Category.store_id == store.id, Category.is_default == True)
        )
        default_cat = result.scalar_one()

        svc = MenuService(db_session)
        with pytest.raises(AppException) as exc_info:
            await svc.delete_category(default_cat.id)
        assert exc_info.value.status_code == 400

    async def test_delete_category_moves_menus(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        await db_session.flush()

        svc = MenuService(db_session)
        cat = await svc.create_category(store.id, "삭제될카테고리")
        await db_session.flush()

        menu = await svc.create_menu(store.id, {"name": "아메리카노", "price": 4500, "category_id": cat.id})
        await db_session.flush()

        await svc.delete_category(cat.id)
        await db_session.refresh(menu)

        result = await db_session.execute(
            select(Category).where(Category.store_id == store.id, Category.is_default == True)
        )
        default_cat = result.scalar_one()
        assert menu.category_id == default_cat.id


class TestMenuServiceMenu:
    """TC-MENU-004~006: create_menu, set_sold_out, check_sold_out"""

    async def test_create_menu(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        await db_session.flush()

        result = await db_session.execute(
            select(Category).where(Category.store_id == store.id, Category.is_default == True)
        )
        default_cat = result.scalar_one()

        svc = MenuService(db_session)
        menu = await svc.create_menu(store.id, {"name": "라떼", "price": 5000, "category_id": default_cat.id})

        assert menu.id is not None
        assert menu.name == "라떼"
        assert menu.price == 5000

    async def test_set_sold_out(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        await db_session.flush()

        result = await db_session.execute(
            select(Category).where(Category.store_id == store.id, Category.is_default == True)
        )
        default_cat = result.scalar_one()

        svc = MenuService(db_session)
        menu = await svc.create_menu(store.id, {"name": "라떼", "price": 5000, "category_id": default_cat.id})
        await db_session.flush()

        await svc.set_sold_out(menu.id, True)
        await db_session.refresh(menu)
        assert menu.is_sold_out is True

    async def test_check_sold_out(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        await db_session.flush()

        result = await db_session.execute(
            select(Category).where(Category.store_id == store.id, Category.is_default == True)
        )
        default_cat = result.scalar_one()

        svc = MenuService(db_session)
        m1 = await svc.create_menu(store.id, {"name": "라떼", "price": 5000, "category_id": default_cat.id})
        m2 = await svc.create_menu(store.id, {"name": "모카", "price": 5500, "category_id": default_cat.id})
        await db_session.flush()

        await svc.set_sold_out(m1.id, True)
        await db_session.flush()

        sold = await svc.check_sold_out([m1.id, m2.id])
        assert len(sold) == 1
        assert sold[0]["name"] == "라떼"
