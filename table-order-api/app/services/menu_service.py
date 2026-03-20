from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import AppException
from app.models import Category, Menu


class MenuService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_categories(self, store_id: UUID):
        result = await self.db.execute(
            select(Category).where(Category.store_id == store_id).order_by(Category.display_order)
        )
        return list(result.scalars().all())

    async def create_category(self, store_id: UUID, name: str, display_order: int = 0):
        cat = Category(store_id=store_id, name=name, display_order=display_order)
        self.db.add(cat)
        await self.db.flush()
        return cat

    async def update_category(self, category_id: UUID, name: str | None = None, display_order: int | None = None):
        cat = await self._get_category(category_id)
        if cat.is_default:
            raise AppException(400, "DEFAULT_CATEGORY", "Cannot modify default category")
        if name is not None:
            cat.name = name
        if display_order is not None:
            cat.display_order = display_order
        await self.db.flush()
        return cat

    async def delete_category(self, category_id: UUID):
        cat = await self._get_category(category_id)
        if cat.is_default:
            raise AppException(400, "DEFAULT_CATEGORY", "Cannot delete default category")

        result = await self.db.execute(
            select(Category).where(Category.store_id == cat.store_id, Category.is_default == True)
        )
        default_cat = result.scalar_one()

        result = await self.db.execute(select(Menu).where(Menu.category_id == category_id))
        for menu in result.scalars().all():
            menu.category_id = default_cat.id
        await self.db.flush()

        await self.db.delete(cat)
        await self.db.flush()

    async def get_menus(self, store_id: UUID, category_id: UUID | None = None):
        q = select(Menu).where(Menu.store_id == store_id)
        if category_id:
            q = q.where(Menu.category_id == category_id)
        q = q.order_by(Menu.display_order)
        result = await self.db.execute(q)
        return list(result.scalars().all())

    async def get_recommended_menus(self, store_id: UUID):
        result = await self.db.execute(
            select(Menu).where(Menu.store_id == store_id, Menu.is_recommended == True)
            .order_by(Menu.recommended_order)
        )
        return list(result.scalars().all())

    async def create_menu(self, store_id: UUID, menu_data: dict):
        menu = Menu(store_id=store_id, **menu_data)
        self.db.add(menu)
        await self.db.flush()
        return menu

    async def update_menu(self, menu_id: UUID, menu_data: dict):
        menu = await self._get_menu(menu_id)
        for k, v in menu_data.items():
            setattr(menu, k, v)
        await self.db.flush()
        return menu

    async def delete_menu(self, menu_id: UUID):
        menu = await self._get_menu(menu_id)
        await self.db.delete(menu)
        await self.db.flush()

    async def set_recommended(self, menu_id: UUID, is_recommended: bool, order: int | None = None):
        menu = await self._get_menu(menu_id)
        menu.is_recommended = is_recommended
        menu.recommended_order = order
        await self.db.flush()

    async def update_display_order(self, menu_id: UUID, order: int):
        menu = await self._get_menu(menu_id)
        menu.display_order = order
        await self.db.flush()

    async def set_sold_out(self, menu_id: UUID, is_sold_out: bool):
        menu = await self._get_menu(menu_id)
        menu.is_sold_out = is_sold_out
        await self.db.flush()

    async def upload_image(self, menu_id: UUID, file):
        import os
        menu = await self._get_menu(menu_id)
        os.makedirs("uploads", exist_ok=True)
        path = f"uploads/{menu_id}_{file.filename}"
        content = await file.read()
        with open(path, "wb") as f:
            f.write(content)
        menu.image_path = path
        await self.db.flush()
        return path

    async def check_sold_out(self, menu_ids: list[UUID]):
        result = await self.db.execute(
            select(Menu).where(Menu.id.in_(menu_ids), Menu.is_sold_out == True)
        )
        return [{"id": m.id, "name": m.name} for m in result.scalars().all()]

    async def _get_category(self, category_id: UUID):
        result = await self.db.execute(select(Category).where(Category.id == category_id))
        cat = result.scalar_one_or_none()
        if not cat:
            raise AppException(404, "NOT_FOUND", "Category not found")
        return cat

    async def _get_menu(self, menu_id: UUID):
        result = await self.db.execute(select(Menu).where(Menu.id == menu_id))
        menu = result.scalar_one_or_none()
        if not menu:
            raise AppException(404, "NOT_FOUND", "Menu not found")
        return menu
