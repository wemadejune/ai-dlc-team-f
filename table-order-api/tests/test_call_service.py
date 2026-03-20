import pytest

from app.exceptions import AppException
from app.services.auth_service import AuthService
from app.services.call_service import CallService
from app.services.table_service import TableService


async def _setup(db_session):
    auth = AuthService(db_session)
    store, _ = await auth.signup("매장", "admin", "pass123")
    table_svc = TableService(db_session)
    table = await table_svc.setup_table(store.id, 1, "pass")
    await db_session.flush()
    session = await table_svc.start_session(table.id)
    await db_session.flush()
    return store, table, session


class TestCallServiceCreate:
    """TC-CALL-001, TC-CALL-002"""

    async def test_create_call_success(self, db_session):
        store, table, session = await _setup(db_session)
        svc = CallService(db_session)
        call = await svc.create_call(store.id, table.id, session.id)

        assert call.id is not None
        assert call.status == "pending"

    async def test_create_call_duplicate(self, db_session):
        store, table, session = await _setup(db_session)
        svc = CallService(db_session)
        await svc.create_call(store.id, table.id, session.id)
        await db_session.flush()

        with pytest.raises(AppException) as exc_info:
            await svc.create_call(store.id, table.id, session.id)
        assert exc_info.value.status_code == 400


class TestCallServiceConfirm:
    """TC-CALL-003, TC-CALL-004"""

    async def test_confirm_call(self, db_session):
        store, table, session = await _setup(db_session)
        svc = CallService(db_session)
        call = await svc.create_call(store.id, table.id, session.id)
        await db_session.flush()

        await svc.confirm_call(call.id)
        await db_session.refresh(call)

        assert call.status == "confirmed"
        assert call.confirmed_at is not None

    async def test_confirm_call_already_confirmed(self, db_session):
        store, table, session = await _setup(db_session)
        svc = CallService(db_session)
        call = await svc.create_call(store.id, table.id, session.id)
        await db_session.flush()

        await svc.confirm_call(call.id)
        await db_session.flush()

        with pytest.raises(AppException) as exc_info:
            await svc.confirm_call(call.id)
        assert exc_info.value.status_code == 400


class TestCallServiceQuery:
    async def test_get_pending_calls(self, db_session):
        store, table, session = await _setup(db_session)
        svc = CallService(db_session)
        await svc.create_call(store.id, table.id, session.id)
        await db_session.flush()

        pending = await svc.get_pending_calls(store.id)
        assert len(pending) == 1
