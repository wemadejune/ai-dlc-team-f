import pytest
from app.services.auth_service import AuthService
from app.services.table_service import TableService
from app.exceptions import AppException


class TestTableServiceSetup:
    """TC-TABLE-001, TC-TABLE-002: setup_table"""

    async def test_setup_table_success(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        await db_session.flush()

        svc = TableService(db_session)
        table = await svc.setup_table(store.id, 1, "tablepass")

        assert table.id is not None
        assert table.table_number == 1
        assert table.store_id == store.id
        assert table.password_hash != "tablepass"

    async def test_setup_table_duplicate(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        await db_session.flush()

        svc = TableService(db_session)
        await svc.setup_table(store.id, 1, "tablepass")
        await db_session.flush()

        with pytest.raises(AppException) as exc_info:
            await svc.setup_table(store.id, 1, "tablepass2")
        assert exc_info.value.status_code == 409


class TestTableServiceSession:
    """TC-TABLE-003~006: start_session, end_session"""

    async def test_start_session_new(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        svc = TableService(db_session)
        table = await svc.setup_table(store.id, 1, "pass")
        await db_session.flush()

        session = await svc.start_session(table.id)

        assert session.id is not None
        assert session.status == "active"
        assert session.table_id == table.id

    async def test_start_session_existing_returns_same(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        svc = TableService(db_session)
        table = await svc.setup_table(store.id, 1, "pass")
        await db_session.flush()

        session1 = await svc.start_session(table.id)
        await db_session.flush()
        session2 = await svc.start_session(table.id)

        assert session1.id == session2.id

    async def test_end_session_success(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        svc = TableService(db_session)
        table = await svc.setup_table(store.id, 1, "pass")
        await db_session.flush()

        await svc.start_session(table.id)
        await db_session.flush()
        await svc.end_session(table.id)

        await db_session.refresh(table)
        assert table.current_session_id is None

    async def test_end_session_no_active(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        svc = TableService(db_session)
        table = await svc.setup_table(store.id, 1, "pass")
        await db_session.flush()

        with pytest.raises(AppException) as exc_info:
            await svc.end_session(table.id)
        assert exc_info.value.status_code == 400


class TestTableServiceMove:
    """TC-TABLE-007, TC-TABLE-008: move_table"""

    async def test_move_table_success(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        svc = TableService(db_session)
        t1 = await svc.setup_table(store.id, 1, "pass")
        t2 = await svc.setup_table(store.id, 2, "pass")
        await db_session.flush()

        await svc.start_session(t1.id)
        await db_session.flush()
        await svc.move_table(t1.id, t2.id)

        await db_session.refresh(t1)
        await db_session.refresh(t2)
        assert t1.current_session_id is None
        assert t2.current_session_id is not None

    async def test_move_table_target_has_session(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        svc = TableService(db_session)
        t1 = await svc.setup_table(store.id, 1, "pass")
        t2 = await svc.setup_table(store.id, 2, "pass")
        await db_session.flush()

        await svc.start_session(t1.id)
        await svc.start_session(t2.id)
        await db_session.flush()

        with pytest.raises(AppException) as exc_info:
            await svc.move_table(t1.id, t2.id)
        assert exc_info.value.status_code == 400

    async def test_get_tables_ordered(self, db_session):
        auth = AuthService(db_session)
        store, _ = await auth.signup("매장", "admin", "pass123")
        svc = TableService(db_session)
        await svc.setup_table(store.id, 3, "pass")
        await svc.setup_table(store.id, 1, "pass")
        await svc.setup_table(store.id, 2, "pass")
        await db_session.flush()

        tables = await svc.get_tables(store.id)
        assert len(tables) == 3
        assert [t.table_number for t in tables] == [1, 2, 3]
