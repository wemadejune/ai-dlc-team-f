from typing import AsyncGenerator
from uuid import UUID

from fastapi import Depends, Header
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.exceptions import AppException


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    from app.database import async_session, init_db
    init_db()
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def _decode_token(authorization: str) -> dict:
    if not authorization.startswith("Bearer "):
        raise AppException(401, "INVALID_TOKEN", "Invalid token format")
    token = authorization[7:]
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError as e:
        if "expired" in str(e).lower():
            raise AppException(401, "TOKEN_EXPIRED", "Token has expired")
        raise AppException(401, "INVALID_TOKEN", "Invalid token")


async def get_current_admin(authorization: str = Header(...)) -> dict:
    payload = _decode_token(authorization)
    if "admin_user_id" not in payload:
        raise AppException(401, "INVALID_TOKEN", "Not an admin token")
    return {"store_id": UUID(payload["store_id"]), "admin_user_id": UUID(payload["admin_user_id"])}


async def get_current_table(authorization: str = Header(...)) -> dict:
    payload = _decode_token(authorization)
    if "table_id" not in payload:
        raise AppException(401, "INVALID_TOKEN", "Not a table token")
    return {"store_id": UUID(payload["store_id"]), "table_id": UUID(payload["table_id"]), "table_number": payload["table_number"]}
