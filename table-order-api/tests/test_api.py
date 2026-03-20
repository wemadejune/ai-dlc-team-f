import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import async_session
from app.dependencies import get_db
from app.main import app
from app.models import Base

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def client():
    engine = create_async_engine(TEST_DB_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


async def _signup_and_login(client: AsyncClient):
    """회원가입 + 로그인 → (store_id, token)"""
    r = await client.post("/api/auth/signup", json={"store_name": "매장", "username": "admin", "password": "pass123"})
    store_id = r.json()["store_id"]
    r = await client.post("/api/auth/admin/login", json={"store_id": store_id, "username": "admin", "password": "pass123"})
    token = r.json()["access_token"]
    return store_id, token


class TestAuthRouter:
    """TC-API-001~004"""

    async def test_signup_success(self, client):
        r = await client.post("/api/auth/signup", json={"store_name": "매장", "username": "admin", "password": "pass123"})
        assert r.status_code == 201
        assert "store_id" in r.json()

    async def test_admin_login_success(self, client):
        r = await client.post("/api/auth/signup", json={"store_name": "매장", "username": "admin", "password": "pass123"})
        store_id = r.json()["store_id"]
        r = await client.post("/api/auth/admin/login", json={"store_id": store_id, "username": "admin", "password": "pass123"})
        assert r.status_code == 200
        assert "access_token" in r.json()

    async def test_admin_login_fail(self, client):
        r = await client.post("/api/auth/signup", json={"store_name": "매장", "username": "admin", "password": "pass123"})
        store_id = r.json()["store_id"]
        r = await client.post("/api/auth/admin/login", json={"store_id": store_id, "username": "admin", "password": "wrong"})
        assert r.status_code == 401

    async def test_table_auth_success(self, client):
        store_id, token = await _signup_and_login(client)
        await client.post(f"/api/stores/{store_id}/tables", json={"table_number": 1, "password": "tpass"}, headers={"Authorization": f"Bearer {token}"})
        r = await client.post("/api/auth/table", json={"store_id": store_id, "table_number": 1, "password": "tpass"})
        assert r.status_code == 200
        assert "access_token" in r.json()


class TestOrderRouter:
    """TC-API-005~008"""

    async def test_create_order_success(self, client):
        store_id, token = await _signup_and_login(client)
        # 테이블 생성 + 인증
        await client.post(f"/api/stores/{store_id}/tables", json={"table_number": 1, "password": "tp"}, headers={"Authorization": f"Bearer {token}"})
        tr = await client.post("/api/auth/table", json={"store_id": store_id, "table_number": 1, "password": "tp"})
        table_token = tr.json()["access_token"]
        # 카테고리/메뉴 조회
        cr = await client.get(f"/api/stores/{store_id}/categories")
        cat_id = cr.json()[0]["id"]
        mr = await client.post(f"/api/stores/{store_id}/menus", json={"category_id": cat_id, "name": "라떼", "price": 5000}, headers={"Authorization": f"Bearer {token}"})
        menu_id = mr.json()["id"]
        # 테이블 ID 조회
        tables_r = await client.get(f"/api/stores/{store_id}/tables", headers={"Authorization": f"Bearer {token}"})
        table_id = tables_r.json()[0]["id"]
        # 주문
        r = await client.post("/api/orders", json={"store_id": store_id, "table_id": table_id, "items": [{"menu_id": menu_id, "quantity": 2}]}, headers={"Authorization": f"Bearer {table_token}"})
        assert r.status_code == 201
        assert r.json()["total_amount"] == 10000

    async def test_create_order_sold_out(self, client):
        store_id, token = await _signup_and_login(client)
        await client.post(f"/api/stores/{store_id}/tables", json={"table_number": 1, "password": "tp"}, headers={"Authorization": f"Bearer {token}"})
        tr = await client.post("/api/auth/table", json={"store_id": store_id, "table_number": 1, "password": "tp"})
        table_token = tr.json()["access_token"]
        cr = await client.get(f"/api/stores/{store_id}/categories")
        cat_id = cr.json()[0]["id"]
        mr = await client.post(f"/api/stores/{store_id}/menus", json={"category_id": cat_id, "name": "라떼", "price": 5000}, headers={"Authorization": f"Bearer {token}"})
        menu_id = mr.json()["id"]
        # 품절 처리
        await client.patch(f"/api/menus/{menu_id}/sold-out", json={"is_sold_out": True}, headers={"Authorization": f"Bearer {token}"})
        tables_r = await client.get(f"/api/stores/{store_id}/tables", headers={"Authorization": f"Bearer {token}"})
        table_id = tables_r.json()[0]["id"]
        r = await client.post("/api/orders", json={"store_id": store_id, "table_id": table_id, "items": [{"menu_id": menu_id, "quantity": 1}]}, headers={"Authorization": f"Bearer {table_token}"})
        assert r.status_code == 400


class TestCallRouter:
    """TC-API-009"""

    async def test_create_call(self, client):
        store_id, token = await _signup_and_login(client)
        await client.post(f"/api/stores/{store_id}/tables", json={"table_number": 1, "password": "tp"}, headers={"Authorization": f"Bearer {token}"})
        tr = await client.post("/api/auth/table", json={"store_id": store_id, "table_number": 1, "password": "tp"})
        table_token = tr.json()["access_token"]
        # 세션 시작을 위해 주문 생성
        cr = await client.get(f"/api/stores/{store_id}/categories")
        cat_id = cr.json()[0]["id"]
        mr = await client.post(f"/api/stores/{store_id}/menus", json={"category_id": cat_id, "name": "라떼", "price": 5000}, headers={"Authorization": f"Bearer {token}"})
        menu_id = mr.json()["id"]
        tables_r = await client.get(f"/api/stores/{store_id}/tables", headers={"Authorization": f"Bearer {token}"})
        table_id = tables_r.json()[0]["id"]
        order_r = await client.post("/api/orders", json={"store_id": store_id, "table_id": table_id, "items": [{"menu_id": menu_id, "quantity": 1}]}, headers={"Authorization": f"Bearer {table_token}"})
        session_id = order_r.json()["session_id"]
        # 호출
        r = await client.post("/api/calls", json={"store_id": store_id, "table_id": table_id, "session_id": session_id}, headers={"Authorization": f"Bearer {table_token}"})
        assert r.status_code == 201


class TestAuthMiddleware:
    """TC-API-011: 인증 없이 보호 API 접근"""

    async def test_protected_api_without_token(self, client):
        r = await client.get("/api/stores/00000000-0000-0000-0000-000000000000/tables")
        assert r.status_code == 422 or r.status_code == 401
