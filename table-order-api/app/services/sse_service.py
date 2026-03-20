import asyncio
import json
from uuid import UUID

from sse_starlette.sse import EventSourceResponse


class SSEManager:
    def __init__(self):
        self.admin_connections: dict[str, list[asyncio.Queue]] = {}
        self.table_connections: dict[str, list[asyncio.Queue]] = {}

    async def connect_admin(self, store_id: UUID):
        queue = asyncio.Queue()
        key = str(store_id)
        self.admin_connections.setdefault(key, []).append(queue)
        try:
            while True:
                data = await queue.get()
                yield data
        finally:
            self.admin_connections[key].remove(queue)
            if not self.admin_connections[key]:
                del self.admin_connections[key]

    async def connect_table(self, table_id: UUID):
        queue = asyncio.Queue()
        key = str(table_id)
        self.table_connections.setdefault(key, []).append(queue)
        try:
            while True:
                data = await queue.get()
                yield data
        finally:
            self.table_connections[key].remove(queue)
            if not self.table_connections[key]:
                del self.table_connections[key]

    async def emit_new_order(self, store_id: UUID, order: dict):
        await self._emit_to_admin(store_id, "new_order", order)

    async def emit_order_status(self, store_id: UUID, table_id: UUID, order_item_id: UUID, status: str):
        data = {"order_item_id": str(order_item_id), "status": status}
        await self._emit_to_admin(store_id, "order_status", data)
        key = str(table_id)
        for queue in self.table_connections.get(key, []):
            await queue.put({"event": "order_status", "data": json.dumps(data)})

    async def emit_staff_call(self, store_id: UUID, call: dict):
        await self._emit_to_admin(store_id, "staff_call", call)

    async def emit_call_confirmed(self, table_id: UUID, call_id: UUID):
        key = str(table_id)
        for queue in self.table_connections.get(key, []):
            await queue.put({"event": "call_confirmed", "data": json.dumps({"call_id": str(call_id)})})

    async def _emit_to_admin(self, store_id: UUID, event: str, data: dict):
        key = str(store_id)
        for queue in self.admin_connections.get(key, []):
            await queue.put({"event": event, "data": json.dumps(data, default=str)})


sse_manager = SSEManager()
