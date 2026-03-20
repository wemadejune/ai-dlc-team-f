import pytest
from app.services.auth_service import AuthService
from app.models import Store, AdminUser, Category


class TestAuthServiceSignup:
    """TC-AUTH-001: signup - 매장과 관리자 계정 동시 생성"""

    async def test_signup_creates_store_and_admin(self, db_session):
        svc = AuthService(db_session)
        store, admin = await svc.signup("테스트매장", "admin", "password123")

        assert store.id is not None
        assert store.name == "테스트매장"
        assert admin.id is not None
        assert admin.username == "admin"
        assert admin.password_hash != "password123"  # bcrypt hashed

    async def test_signup_creates_default_category(self, db_session):
        svc = AuthService(db_session)
        store, _ = await svc.signup("테스트매장", "admin", "password123")
        await db_session.flush()

        from sqlalchemy import select
        result = await db_session.execute(select(Category).where(Category.store_id == store.id, Category.is_default == True))
        default_cat = result.scalar_one_or_none()
        assert default_cat is not None
        assert default_cat.name == "미분류"


class TestAuthServiceAdminLogin:
    """TC-AUTH-002~005: admin_login"""

    async def test_admin_login_success(self, db_session):
        svc = AuthService(db_session)
        store, _ = await svc.signup("매장", "admin", "pass123")
        await db_session.flush()

        token = await svc.admin_login(store.id, "admin", "pass123")
        assert token is not None
        assert isinstance(token, str)

    async def test_admin_login_wrong_password(self, db_session):
        from app.exceptions import AppException
        svc = AuthService(db_session)
        store, _ = await svc.signup("매장", "admin", "pass123")
        await db_session.flush()

        with pytest.raises(AppException) as exc_info:
            await svc.admin_login(store.id, "admin", "wrongpass")
        assert exc_info.value.status_code == 401

    async def test_admin_login_lockout_after_5_failures(self, db_session):
        from app.exceptions import AppException
        svc = AuthService(db_session)
        store, _ = await svc.signup("매장", "admin", "pass123")
        await db_session.flush()

        for _ in range(5):
            with pytest.raises(AppException):
                await svc.admin_login(store.id, "admin", "wrong")

        with pytest.raises(AppException) as exc_info:
            await svc.admin_login(store.id, "admin", "pass123")
        assert exc_info.value.status_code == 423

    async def test_admin_login_resets_attempts_on_success(self, db_session):
        from app.exceptions import AppException
        svc = AuthService(db_session)
        store, _ = await svc.signup("매장", "admin", "pass123")
        await db_session.flush()

        for _ in range(3):
            with pytest.raises(AppException):
                await svc.admin_login(store.id, "admin", "wrong")

        token = await svc.admin_login(store.id, "admin", "pass123")
        assert token is not None


class TestAuthServiceTableAuth:
    """TC-AUTH-006~007: table_auth"""

    async def test_table_auth_success(self, db_session):
        from app.services.table_service import TableService
        svc = AuthService(db_session)
        store, _ = await svc.signup("매장", "admin", "pass123")
        await db_session.flush()

        table_svc = TableService(db_session)
        await table_svc.setup_table(store.id, 1, "tablepass")
        await db_session.flush()

        token = await svc.table_auth(store.id, 1, "tablepass")
        assert token is not None

    async def test_table_auth_wrong_password(self, db_session):
        from app.exceptions import AppException
        from app.services.table_service import TableService
        svc = AuthService(db_session)
        store, _ = await svc.signup("매장", "admin", "pass123")
        await db_session.flush()

        table_svc = TableService(db_session)
        await table_svc.setup_table(store.id, 1, "tablepass")
        await db_session.flush()

        with pytest.raises(AppException) as exc_info:
            await svc.table_auth(store.id, 1, "wrongpass")
        assert exc_info.value.status_code == 401
