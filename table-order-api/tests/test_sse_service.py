import asyncio
import json
import uuid

from app.services.sse_service import SSEManager


class TestSSEManager:
    """TC-SSE-001, TC-SSE-002: SSEManager 연결/이벤트 전송"""

    async def test_admin_emit_new_order(self):
        mgr = SSEManager()
        store_id = uuid.uuid4()

        # 직접 큐를 등록하여 테스트
        queue = asyncio.Queue()
        key = str(store_id)
        mgr.admin_connections.setdefault(key, []).append(queue)

        await mgr.emit_new_order(store_id, {"order_id": "test123"})

        data = queue.get_nowait()
        assert data["event"] == "new_order"
        assert "test123" in data["data"]

    async def test_admin_emit_staff_call(self):
        mgr = SSEManager()
        store_id = uuid.uuid4()

        queue = asyncio.Queue()
        mgr.admin_connections.setdefault(str(store_id), []).append(queue)

        await mgr.emit_staff_call(store_id, {"call_id": "c1"})

        data = queue.get_nowait()
        assert data["event"] == "staff_call"

    async def test_table_emit_call_confirmed(self):
        mgr = SSEManager()
        table_id = uuid.uuid4()
        call_id = uuid.uuid4()

        queue = asyncio.Queue()
        mgr.table_connections.setdefault(str(table_id), []).append(queue)

        await mgr.emit_call_confirmed(table_id, call_id)

        data = queue.get_nowait()
        assert data["event"] == "call_confirmed"
        assert str(call_id) in data["data"]
