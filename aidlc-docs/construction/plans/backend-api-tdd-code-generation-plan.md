# TDD Code Generation Plan - Backend API (table-order-api)

## Unit Context
- **Workspace Root**: /Users/wm-il000573/work/ai-dlc-team-f
- **Project Type**: Greenfield (multi-unit, 별도 저장소)
- **Code Location**: `table-order-api/` (workspace root 하위)
- **Stories**: US-C01, US-C02, US-C04, US-C05, US-C06, US-A01~US-A09

---

### Plan Step 0: Project Setup & Contract Skeleton Generation
- [x] 0.1: 프로젝트 디렉토리 구조 생성
- [x] 0.2: requirements.txt 생성
- [x] 0.3: .env.example 생성
- [x] 0.4: app/config.py (pydantic-settings)
- [x] 0.5: app/database.py (async engine, sessionmaker)
- [x] 0.6: app/exceptions.py (AppException)
- [x] 0.7: app/dependencies.py (get_db, get_current_admin, get_current_table)
- [x] 0.8: SQLAlchemy 모델 전체 생성 (models/)
- [x] 0.9: Pydantic 스키마 전체 생성 (schemas/)
- [x] 0.10: 서비스 스켈레톤 생성 (services/ - NotImplementedError)
- [x] 0.11: 라우터 스켈레톤 생성 (routers/)
- [x] 0.12: app/main.py (FastAPI 앱, 라우터 등록, exception handler)
- [x] 0.13: Dockerfile + docker-compose.yml
- [x] 0.14: Alembic 설정 (migrations/) - 추후 생성
- [x] 0.15: pytest 설정 (conftest.py, 테스트 DB 설정)

### Plan Step 1: Business Logic Layer - AuthService (TDD)
- [x] 1.1: AuthService.signup() - RED-GREEN-REFACTOR (TC-AUTH-001)
- [x] 1.2: AuthService.admin_login() 성공 - RED-GREEN-REFACTOR (TC-AUTH-002)
- [x] 1.3: AuthService.admin_login() 실패 - RED-GREEN-REFACTOR (TC-AUTH-003)
- [x] 1.4: AuthService.admin_login() 잠금 - RED-GREEN-REFACTOR (TC-AUTH-004, TC-AUTH-005)
- [x] 1.5: AuthService.table_auth() - RED-GREEN-REFACTOR (TC-AUTH-006, TC-AUTH-007)

### Plan Step 2: Business Logic Layer - TableService (TDD)
- [x] 2.1: TableService.setup_table() - RED-GREEN-REFACTOR (TC-TABLE-001, TC-TABLE-002)
- [x] 2.2: TableService.start_session() - RED-GREEN-REFACTOR (TC-TABLE-003, TC-TABLE-004)
- [x] 2.3: TableService.end_session() - RED-GREEN-REFACTOR (TC-TABLE-005, TC-TABLE-006)
- [x] 2.4: TableService.move_table() - RED-GREEN-REFACTOR (TC-TABLE-007, TC-TABLE-008)
- [x] 2.5: TableService.get_tables() - RED-GREEN-REFACTOR

### Plan Step 3: Business Logic Layer - MenuService (TDD)
- [x] 3.1: MenuService.create_category() / get_categories() - RED-GREEN-REFACTOR (TC-MENU-001)
- [x] 3.2: MenuService.delete_category() - RED-GREEN-REFACTOR (TC-MENU-002, TC-MENU-003)
- [x] 3.3: MenuService.create_menu() / get_menus() - RED-GREEN-REFACTOR (TC-MENU-004)
- [x] 3.4: MenuService.set_sold_out() / check_sold_out() - RED-GREEN-REFACTOR (TC-MENU-005, TC-MENU-006)
- [x] 3.5: MenuService 나머지 (update, delete, recommended, display_order, upload_image)

### Plan Step 4: Business Logic Layer - OrderService (TDD)
- [x] 4.1: OrderService.create_order() 성공 - RED-GREEN-REFACTOR (TC-ORDER-001)
- [x] 4.2: OrderService.create_order() 품절 차단 - RED-GREEN-REFACTOR (TC-ORDER-002)
- [x] 4.3: OrderService.create_order() 세션 자동 시작 - RED-GREEN-REFACTOR (TC-ORDER-003)
- [x] 4.4: OrderService.delete_order() - RED-GREEN-REFACTOR (TC-ORDER-004, TC-ORDER-005)
- [x] 4.5: OrderService.get_session_orders() - RED-GREEN-REFACTOR (TC-ORDER-006)
- [x] 4.6: OrderService.update_item_status() - RED-GREEN-REFACTOR (TC-ORDER-007)
- [x] 4.7: OrderService.archive_session_orders() - RED-GREEN-REFACTOR (TC-ORDER-008)

### Plan Step 5: Business Logic Layer - CallService (TDD)
- [x] 5.1: CallService.create_call() - RED-GREEN-REFACTOR (TC-CALL-001, TC-CALL-002)
- [x] 5.2: CallService.confirm_call() - RED-GREEN-REFACTOR (TC-CALL-003, TC-CALL-004)
- [x] 5.3: CallService.get_pending_calls() / get_call_history()

### Plan Step 6: SSEManager (TDD)
- [x] 6.1: SSEManager 연결/해제 - RED-GREEN-REFACTOR (TC-SSE-001)
- [x] 6.2: SSEManager 이벤트 전송 - RED-GREEN-REFACTOR (TC-SSE-002)

### Plan Step 7: API Layer - Routers (TDD)
- [x] 7.1: Auth Router - RED-GREEN-REFACTOR (TC-API-001~TC-API-004)
- [x] 7.2: Order Router - RED-GREEN-REFACTOR (TC-API-005~TC-API-008)
- [x] 7.3: Call Router - RED-GREEN-REFACTOR (TC-API-009)
- [x] 7.4: Table Router - RED-GREEN-REFACTOR (TC-API-010)
- [x] 7.5: Menu Router
- [x] 7.6: SSE Router
- [x] 7.7: 인증 미들웨어 테스트 (TC-API-011)

### Plan Step 8: Additional Artifacts
- [x] 8.1: Alembic 마이그레이션 스크립트 생성
- [x] 8.2: README.md (실행 방법, API 문서)
