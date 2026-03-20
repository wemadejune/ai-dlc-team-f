from datetime import datetime, timedelta, timezone
from uuid import UUID

import bcrypt
from jose import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.exceptions import AppException
from app.models import AdminUser, Category, Store, Table


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=settings.bcrypt_rounds)).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def signup(self, store_name: str, username: str, password: str):
        store = Store(name=store_name)
        self.db.add(store)
        await self.db.flush()

        admin = AdminUser(
            store_id=store.id,
            username=username,
            password_hash=hash_password(password),
        )
        self.db.add(admin)

        default_category = Category(store_id=store.id, name="미분류", is_default=True)
        self.db.add(default_category)
        await self.db.flush()

        return store, admin

    async def admin_login(self, store_name: str, password: str) -> tuple[str, str]:
        result = await self.db.execute(select(Store).where(Store.name == store_name))
        store = result.scalar_one_or_none()
        if not store:
            raise AppException(401, "INVALID_CREDENTIALS", "Invalid credentials")

        result = await self.db.execute(select(AdminUser).where(AdminUser.store_id == store.id))
        admin = result.scalar_one_or_none()
        if not admin:
            raise AppException(401, "INVALID_CREDENTIALS", "Invalid credentials")

        now = datetime.now(timezone.utc)
        if admin.locked_until and admin.locked_until.replace(tzinfo=timezone.utc) > now:
            remaining = int((admin.locked_until.replace(tzinfo=timezone.utc) - now).total_seconds())
            raise AppException(423, "ACCOUNT_LOCKED", "Account is locked", {"remaining_seconds": remaining})

        if not verify_password(password, admin.password_hash):
            admin.failed_login_attempts += 1
            if admin.failed_login_attempts >= settings.max_login_attempts:
                admin.locked_until = now + timedelta(minutes=settings.lockout_minutes)
            await self.db.flush()
            raise AppException(401, "INVALID_CREDENTIALS", "Invalid credentials")

        admin.failed_login_attempts = 0
        admin.locked_until = None
        await self.db.flush()

        payload = {
            "store_id": str(store.id),
            "admin_user_id": str(admin.id),
            "exp": now + timedelta(hours=settings.admin_token_expire_hours),
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm), str(store.id)

    async def table_auth(self, store_id: UUID, table_number: int, password: str) -> str:
        result = await self.db.execute(
            select(Table).where(Table.store_id == store_id, Table.table_number == table_number)
        )
        table = result.scalar_one_or_none()
        if not table:
            raise AppException(401, "INVALID_CREDENTIALS", "Invalid credentials")

        if not verify_password(password, table.password_hash):
            raise AppException(401, "INVALID_CREDENTIALS", "Invalid credentials")

        payload = {
            "store_id": str(store_id),
            "table_id": str(table.id),
            "table_number": table_number,
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm), str(table.id)
