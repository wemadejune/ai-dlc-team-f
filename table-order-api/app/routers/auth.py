from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.schemas import (AdminLoginRequest, AdminLoginResponse, SignupRequest, SignupResponse, TableAuthRequest, TableAuthResponse)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=SignupResponse, status_code=201)
async def signup(req: SignupRequest, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    store, admin = await svc.signup(req.store_name, req.username, req.password)
    return SignupResponse(store_id=store.id, store_name=store.name, admin_user_id=admin.id, username=admin.username)


@router.post("/admin/login", response_model=AdminLoginResponse)
async def admin_login(req: AdminLoginRequest, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    token, store_id = await svc.admin_login(req.store_name, req.password)
    return AdminLoginResponse(access_token=token, store_id=store_id)


@router.post("/admin/logout")
async def admin_logout():
    return {"message": "Logged out"}


@router.post("/table", response_model=TableAuthResponse)
async def table_auth(req: TableAuthRequest, db: AsyncSession = Depends(get_db)):
    svc = AuthService(db)
    token, table_id = await svc.table_auth(req.store_id, req.table_number, req.password)
    return TableAuthResponse(access_token=token, table_id=table_id)
