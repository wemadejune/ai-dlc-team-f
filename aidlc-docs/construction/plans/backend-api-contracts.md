# Contract/Interface Definition - Backend API (table-order-api)

## Unit Context
- **Stories**: US-C01, US-C02, US-C03(백엔드 없음), US-C04, US-C05, US-C06, US-A01~US-A09
- **Dependencies**: PostgreSQL, 파일 시스템 (이미지 저장)
- **Database Entities**: Store, AdminUser, Table, TableSession, Category, Menu, Order, OrderItem, OrderHistoryGroup, OrderHistoryItem, StaffCall

---

## Business Logic Layer

### AuthService
- `signup(store_name: str, username: str, password: str) -> tuple[Store, AdminUser]`
  - Args: 매장명, 사용자명, 비밀번호
  - Returns: 생성된 Store + AdminUser
  - Raises: -
- `admin_login(store_id: UUID, username: str, password: str) -> str`
  - Args: 매장ID, 사용자명, 비밀번호
  - Returns: JWT 토큰
  - Raises: AppException(401 INVALID_CREDENTIALS), AppException(423 ACCOUNT_LOCKED)
- `table_auth(store_id: UUID, table_number: int, password: str) -> str`
  - Args: 매장ID, 테이블번호, 비밀번호
  - Returns: JWT 토큰 (만료 없음)
  - Raises: AppException(401 INVALID_CREDENTIALS)
- `verify_token(token: str) -> dict`
  - Args: JWT 토큰
  - Returns: payload (store_id, user_id/table_id 등)
  - Raises: AppException(401 INVALID_TOKEN), AppException(401 TOKEN_EXPIRED)

### TableService
- `setup_table(store_id: UUID, table_number: int, password: str) -> Table`
  - Returns: 생성된 Table
  - Raises: AppException(409 DUPLICATE_TABLE)
- `get_tables(store_id: UUID) -> list[Table]`
  - Returns: 테이블 목록 (table_number 순)
- `start_session(table_id: UUID) -> TableSession`
  - Returns: 활성 세션 (기존 또는 신규)
- `end_session(table_id: UUID) -> None`
  - Raises: AppException(400 NO_ACTIVE_SESSION)
- `move_table(from_table_id: UUID, to_table_id: UUID) -> None`
  - Raises: AppException(400 ACTIVE_SESSION_EXISTS), AppException(400 NO_ACTIVE_SESSION)

### MenuService
- `get_categories(store_id: UUID) -> list[Category]`
- `create_category(store_id: UUID, name: str, display_order: int) -> Category`
- `update_category(category_id: UUID, name: str | None, display_order: int | None) -> Category`
  - Raises: AppException(404 NOT_FOUND), AppException(400 DEFAULT_CATEGORY)
- `delete_category(category_id: UUID) -> None`
  - Raises: AppException(404 NOT_FOUND), AppException(400 DEFAULT_CATEGORY)
- `get_menus(store_id: UUID, category_id: UUID | None) -> list[Menu]`
- `get_recommended_menus(store_id: UUID) -> list[Menu]`
- `create_menu(store_id: UUID, menu_data: dict) -> Menu`
- `update_menu(menu_id: UUID, menu_data: dict) -> Menu`
  - Raises: AppException(404 NOT_FOUND)
- `delete_menu(menu_id: UUID) -> None`
  - Raises: AppException(404 NOT_FOUND)
- `set_recommended(menu_id: UUID, is_recommended: bool, order: int | None) -> None`
- `update_display_order(menu_id: UUID, order: int) -> None`
- `set_sold_out(menu_id: UUID, is_sold_out: bool) -> None`
- `upload_image(menu_id: UUID, file: UploadFile) -> str`
- `check_sold_out(menu_ids: list[UUID]) -> list[dict]`

### OrderService
- `create_order(store_id: UUID, table_id: UUID, session_id: UUID | None, items: list[dict]) -> Order`
  - Raises: AppException(400 SOLD_OUT_ITEMS)
- `delete_order(order_id: UUID) -> None`
  - Raises: AppException(404 NOT_FOUND), AppException(400 ALREADY_DELETED)
- `get_session_orders(session_id: UUID) -> list[Order]`
- `get_order_history(table_id: UUID, date_filter: date | None) -> list[OrderHistoryGroup]`
- `update_item_status(order_item_id: UUID, status: str) -> None`
  - Raises: AppException(404 NOT_FOUND)
- `archive_session_orders(session_id: UUID) -> None`

### CallService
- `create_call(store_id: UUID, table_id: UUID, session_id: UUID) -> StaffCall`
  - Raises: AppException(400 DUPLICATE_CALL)
- `confirm_call(call_id: UUID) -> None`
  - Raises: AppException(404 NOT_FOUND), AppException(400 ALREADY_CONFIRMED)
- `get_pending_calls(store_id: UUID) -> list[StaffCall]`
- `get_call_history(store_id: UUID, date_filter: date | None) -> list[StaffCall]`

### SSEManager
- `connect_admin(store_id: UUID) -> AsyncGenerator`
- `connect_table(table_id: UUID) -> AsyncGenerator`
- `emit_new_order(store_id: UUID, order: dict) -> None`
- `emit_order_status(store_id: UUID, order_item_id: UUID, status: str) -> None`
- `emit_staff_call(store_id: UUID, call: dict) -> None`
- `emit_call_confirmed(table_id: UUID, call_id: UUID) -> None`

---

## API Layer

### Auth Router
- `POST /api/auth/signup` → AuthService.signup
- `POST /api/auth/admin/login` → AuthService.admin_login
- `POST /api/auth/admin/logout` → 클라이언트 토큰 삭제
- `POST /api/auth/table` → AuthService.table_auth

### Menu Router
- `GET /api/stores/{store_id}/categories` → MenuService.get_categories
- `POST /api/stores/{store_id}/categories` → MenuService.create_category
- `PUT /api/categories/{category_id}` → MenuService.update_category
- `DELETE /api/categories/{category_id}` → MenuService.delete_category
- `GET /api/stores/{store_id}/menus` → MenuService.get_menus
- `GET /api/stores/{store_id}/menus/recommended` → MenuService.get_recommended_menus
- `POST /api/stores/{store_id}/menus` → MenuService.create_menu
- `PUT /api/menus/{menu_id}` → MenuService.update_menu
- `DELETE /api/menus/{menu_id}` → MenuService.delete_menu
- `PATCH /api/menus/{menu_id}/recommended` → MenuService.set_recommended
- `PATCH /api/menus/{menu_id}/display-order` → MenuService.update_display_order
- `PATCH /api/menus/{menu_id}/sold-out` → MenuService.set_sold_out
- `POST /api/menus/{menu_id}/image` → MenuService.upload_image

### Order Router
- `POST /api/orders` → OrderService.create_order
- `DELETE /api/orders/{order_id}` → OrderService.delete_order
- `GET /api/sessions/{session_id}/orders` → OrderService.get_session_orders
- `GET /api/tables/{table_id}/order-history` → OrderService.get_order_history
- `PATCH /api/order-items/{item_id}/status` → OrderService.update_item_status

### Table Router
- `GET /api/stores/{store_id}/tables` → TableService.get_tables
- `POST /api/stores/{store_id}/tables` → TableService.setup_table
- `POST /api/tables/{table_id}/end-session` → OrderService.archive + TableService.end_session
- `POST /api/tables/{table_id}/move` → TableService.move_table

### Call Router
- `POST /api/calls` → CallService.create_call
- `PATCH /api/calls/{call_id}/confirm` → CallService.confirm_call
- `GET /api/stores/{store_id}/calls/pending` → CallService.get_pending_calls
- `GET /api/stores/{store_id}/calls/history` → CallService.get_call_history

### SSE Router
- `GET /api/sse/admin/{store_id}` → SSEManager.connect_admin
- `GET /api/sse/table/{table_id}` → SSEManager.connect_table
