from uuid import UUID

from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_admin, get_db
from app.schemas import (CategoryCreateRequest, CategoryResponse, CategoryUpdateRequest, MenuCreateRequest,
                          MenuDisplayOrderRequest, MenuRecommendRequest, MenuResponse, MenuSoldOutRequest,
                          MenuUpdateRequest)
from app.services.menu_service import MenuService

router = APIRouter(tags=["menu"])


@router.get("/api/stores/{store_id}/categories", response_model=list[CategoryResponse])
async def get_categories(store_id: UUID, db: AsyncSession = Depends(get_db)):
    return await MenuService(db).get_categories(store_id)


@router.post("/api/stores/{store_id}/categories", response_model=CategoryResponse, status_code=201)
async def create_category(store_id: UUID, req: CategoryCreateRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    return await MenuService(db).create_category(store_id, req.name, req.display_order)


@router.put("/api/categories/{category_id}", response_model=CategoryResponse)
async def update_category(category_id: UUID, req: CategoryUpdateRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    return await MenuService(db).update_category(category_id, req.name, req.display_order)


@router.delete("/api/categories/{category_id}", status_code=204)
async def delete_category(category_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await MenuService(db).delete_category(category_id)


@router.get("/api/stores/{store_id}/menus", response_model=list[MenuResponse])
async def get_menus(store_id: UUID, category_id: UUID | None = None, db: AsyncSession = Depends(get_db)):
    return await MenuService(db).get_menus(store_id, category_id)


@router.get("/api/stores/{store_id}/menus/recommended", response_model=list[MenuResponse])
async def get_recommended_menus(store_id: UUID, db: AsyncSession = Depends(get_db)):
    return await MenuService(db).get_recommended_menus(store_id)


@router.post("/api/stores/{store_id}/menus", response_model=MenuResponse, status_code=201)
async def create_menu(store_id: UUID, req: MenuCreateRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    return await MenuService(db).create_menu(store_id, req.model_dump())


@router.put("/api/menus/{menu_id}", response_model=MenuResponse)
async def update_menu(menu_id: UUID, req: MenuUpdateRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    return await MenuService(db).update_menu(menu_id, req.model_dump(exclude_unset=True))


@router.delete("/api/menus/{menu_id}", status_code=204)
async def delete_menu(menu_id: UUID, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await MenuService(db).delete_menu(menu_id)


@router.patch("/api/menus/{menu_id}/recommended")
async def set_recommended(menu_id: UUID, req: MenuRecommendRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await MenuService(db).set_recommended(menu_id, req.is_recommended, req.order)
    return {"message": "Updated"}


@router.patch("/api/menus/{menu_id}/display-order")
async def update_display_order(menu_id: UUID, req: MenuDisplayOrderRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await MenuService(db).update_display_order(menu_id, req.display_order)
    return {"message": "Updated"}


@router.patch("/api/menus/{menu_id}/sold-out")
async def set_sold_out(menu_id: UUID, req: MenuSoldOutRequest, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await MenuService(db).set_sold_out(menu_id, req.is_sold_out)
    return {"message": "Updated"}


@router.post("/api/menus/{menu_id}/image")
async def upload_image(menu_id: UUID, file: UploadFile = File(...), db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    path = await MenuService(db).upload_image(menu_id, file)
    return {"image_path": path}
