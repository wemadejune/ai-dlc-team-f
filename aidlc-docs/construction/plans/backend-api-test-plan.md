# Test Plan - Backend API (table-order-api)

## Unit Overview
- **Unit**: Backend API (table-order-api)
- **Stories**: US-C01, US-C02, US-C04, US-C05, US-C06, US-A01~US-A09
- **Requirements**: FR-1.1~FR-1.6, FR-2.1~FR-2.4

---

## Business Logic Layer Tests

### AuthService

- **TC-AUTH-001**: signup - 매장과 관리자 계정 동시 생성
  - Given: 유효한 store_name, username, password
  - When: signup() 호출
  - Then: Store + AdminUser 생성, 기본 카테고리 생성
  - Story: US-A01
  - Status: ⬜ Not Started

- **TC-AUTH-002**: admin_login - 유효한 자격증명으로 로그인 성공
  - Given: 등록된 관리자 계정
  - When: 올바른 store_id, username, password로 admin_login() 호출
  - Then: JWT 토큰 반환, failed_login_attempts 초기화
  - Story: US-A01
  - Status: ⬜ Not Started

- **TC-AUTH-003**: admin_login - 잘못된 비밀번호로 실패
  - Given: 등록된 관리자 계정
  - When: 잘못된 password로 admin_login() 호출
  - Then: 401 INVALID_CREDENTIALS, failed_login_attempts 증가
  - Story: US-A01
  - Status: ⬜ Not Started

- **TC-AUTH-004**: admin_login - 5회 실패 후 15분 잠금
  - Given: failed_login_attempts=4인 관리자 계정
  - When: 잘못된 password로 admin_login() 호출
  - Then: 423 ACCOUNT_LOCKED, locked_until 설정
  - Story: US-A01
  - Status: ⬜ Not Started

- **TC-AUTH-005**: admin_login - 잠금 상태에서 로그인 시도
  - Given: locked_until이 미래인 관리자 계정
  - When: admin_login() 호출
  - Then: 423 ACCOUNT_LOCKED (남은 시간 포함)
  - Story: US-A01
  - Status: ⬜ Not Started

- **TC-AUTH-006**: table_auth - 유효한 자격증명으로 인증 성공
  - Given: 등록된 테이블
  - When: 올바른 store_id, table_number, password로 table_auth() 호출
  - Then: JWT 토큰 반환 (만료 없음)
  - Story: US-C01
  - Status: ⬜ Not Started

- **TC-AUTH-007**: table_auth - 잘못된 자격증명으로 실패
  - Given: 등록된 테이블
  - When: 잘못된 password로 table_auth() 호출
  - Then: 401 INVALID_CREDENTIALS
  - Story: US-C01
  - Status: ⬜ Not Started

### TableService

- **TC-TABLE-001**: setup_table - 테이블 생성 성공
  - Given: 유효한 store_id, table_number, password
  - When: setup_table() 호출
  - Then: Table 생성 (password bcrypt 해시)
  - Story: US-A04
  - Status: ⬜ Not Started

- **TC-TABLE-002**: setup_table - 중복 테이블 번호
  - Given: 이미 존재하는 store_id + table_number
  - When: setup_table() 호출
  - Then: 409 DUPLICATE_TABLE
  - Story: US-A04
  - Status: ⬜ Not Started

- **TC-TABLE-003**: start_session - 새 세션 시작
  - Given: 활성 세션이 없는 테이블
  - When: start_session() 호출
  - Then: TableSession 생성 (status=active), Table.current_session_id 업데이트
  - Story: US-A06
  - Status: ⬜ Not Started

- **TC-TABLE-004**: start_session - 기존 활성 세션 반환
  - Given: 활성 세션이 있는 테이블
  - When: start_session() 호출
  - Then: 기존 세션 반환 (중복 생성 방지)
  - Story: US-A06
  - Status: ⬜ Not Started

- **TC-TABLE-005**: end_session - 세션 종료 성공
  - Given: 활성 세션이 있는 테이블
  - When: end_session() 호출
  - Then: session.status=ended, session.ended_at 설정, table.current_session_id=NULL
  - Story: US-A06
  - Status: ⬜ Not Started

- **TC-TABLE-006**: end_session - 활성 세션 없음
  - Given: 활성 세션이 없는 테이블
  - When: end_session() 호출
  - Then: 400 NO_ACTIVE_SESSION
  - Story: US-A06
  - Status: ⬜ Not Started

- **TC-TABLE-007**: move_table - 이동 성공
  - Given: from에 활성 세션, to에 활성 세션 없음
  - When: move_table() 호출
  - Then: 세션/주문/호출 table_id 변경, from 리셋
  - Story: US-A08
  - Status: ⬜ Not Started

- **TC-TABLE-008**: move_table - 대상 테이블에 활성 세션
  - Given: to에 활성 세션 있음
  - When: move_table() 호출
  - Then: 400 ACTIVE_SESSION_EXISTS
  - Story: US-A08
  - Status: ⬜ Not Started

### MenuService

- **TC-MENU-001**: create_category - 카테고리 생성
  - Given: 유효한 store_id, name
  - When: create_category() 호출
  - Then: Category 생성
  - Story: US-A09
  - Status: ⬜ Not Started

- **TC-MENU-002**: delete_category - 기본 카테고리 삭제 차단
  - Given: is_default=TRUE인 카테고리
  - When: delete_category() 호출
  - Then: 400 DEFAULT_CATEGORY
  - Story: US-A09
  - Status: ⬜ Not Started

- **TC-MENU-003**: delete_category - 소속 메뉴 미분류로 이동
  - Given: 메뉴가 있는 카테고리
  - When: delete_category() 호출
  - Then: 소속 메뉴의 category_id가 기본 카테고리로 변경, 카테고리 삭제
  - Story: US-A09
  - Status: ⬜ Not Started

- **TC-MENU-004**: create_menu - 메뉴 생성
  - Given: 유효한 menu_data (name, price, category_id)
  - When: create_menu() 호출
  - Then: Menu 생성
  - Story: US-A09
  - Status: ⬜ Not Started

- **TC-MENU-005**: set_sold_out - 품절 처리
  - Given: 존재하는 메뉴
  - When: set_sold_out(is_sold_out=True) 호출
  - Then: menu.is_sold_out=True
  - Story: US-A09
  - Status: ⬜ Not Started

- **TC-MENU-006**: check_sold_out - 품절 메뉴 확인
  - Given: 일부 품절 메뉴 포함된 menu_ids
  - When: check_sold_out() 호출
  - Then: 품절 메뉴 ID/이름 목록 반환
  - Story: US-C04
  - Status: ⬜ Not Started

### OrderService

- **TC-ORDER-001**: create_order - 주문 생성 성공
  - Given: 품절 없는 메뉴 items, 활성 세션
  - When: create_order() 호출
  - Then: Order + OrderItems 생성, total_amount 계산, SSE 이벤트 발생
  - Story: US-C04
  - Status: ⬜ Not Started

- **TC-ORDER-002**: create_order - 품절 메뉴 포함 시 차단
  - Given: 품절 메뉴가 포함된 items
  - When: create_order() 호출
  - Then: 400 SOLD_OUT_ITEMS (품절 메뉴 목록 포함)
  - Story: US-C04
  - Status: ⬜ Not Started

- **TC-ORDER-003**: create_order - 첫 주문 시 세션 자동 시작
  - Given: 활성 세션이 없는 테이블, session_id=None
  - When: create_order() 호출
  - Then: 세션 자동 생성 후 주문 생성
  - Story: US-C04
  - Status: ⬜ Not Started

- **TC-ORDER-004**: delete_order - Soft Delete
  - Given: 존재하는 주문
  - When: delete_order() 호출
  - Then: order.is_deleted=True
  - Story: US-A05
  - Status: ⬜ Not Started

- **TC-ORDER-005**: delete_order - 이미 삭제된 주문
  - Given: is_deleted=True인 주문
  - When: delete_order() 호출
  - Then: 400 ALREADY_DELETED
  - Story: US-A05
  - Status: ⬜ Not Started

- **TC-ORDER-006**: get_session_orders - 현재 세션 주문 조회
  - Given: 세션에 주문 3개 (1개 삭제됨)
  - When: get_session_orders() 호출
  - Then: 삭제되지 않은 주문 2개 반환 (created_at 순)
  - Story: US-C05
  - Status: ⬜ Not Started

- **TC-ORDER-007**: update_item_status - 항목 상태 변경 및 자동 완료
  - Given: 주문에 항목 2개, 1개 이미 completed
  - When: 나머지 항목을 completed로 변경
  - Then: 항목 상태 변경, Order.status 자동 completed
  - Story: US-A02
  - Status: ⬜ Not Started

- **TC-ORDER-008**: archive_session_orders - 이력 이동
  - Given: 세션에 주문 2개 (각 항목 포함)
  - When: archive_session_orders() 호출
  - Then: OrderHistoryGroup + Items 생성, 원본 삭제
  - Story: US-A06
  - Status: ⬜ Not Started

### CallService

- **TC-CALL-001**: create_call - 호출 생성 성공
  - Given: 해당 테이블에 pending 호출 없음
  - When: create_call() 호출
  - Then: StaffCall 생성 (status=pending), SSE 이벤트 발생
  - Story: US-C06
  - Status: ⬜ Not Started

- **TC-CALL-002**: create_call - 중복 호출 차단
  - Given: 해당 테이블에 pending 호출 있음
  - When: create_call() 호출
  - Then: 400 DUPLICATE_CALL
  - Story: US-C06
  - Status: ⬜ Not Started

- **TC-CALL-003**: confirm_call - 호출 확인
  - Given: pending 상태 호출
  - When: confirm_call() 호출
  - Then: status=confirmed, confirmed_at 설정, SSE 이벤트 발생
  - Story: US-A03
  - Status: ⬜ Not Started

- **TC-CALL-004**: confirm_call - 이미 확인된 호출
  - Given: confirmed 상태 호출
  - When: confirm_call() 호출
  - Then: 400 ALREADY_CONFIRMED
  - Story: US-A03
  - Status: ⬜ Not Started

### SSEManager

- **TC-SSE-001**: connect_admin - 관리자 SSE 연결
  - Given: 유효한 store_id
  - When: connect_admin() 호출
  - Then: SSE 스트림 반환, 연결 등록
  - Story: US-A02
  - Status: ⬜ Not Started

- **TC-SSE-002**: emit_new_order - 주문 이벤트 전송
  - Given: 관리자 SSE 연결 활성
  - When: emit_new_order() 호출
  - Then: 연결된 관리자에게 new_order 이벤트 전송
  - Story: US-A02
  - Status: ⬜ Not Started

---

## API Layer Tests

- **TC-API-001**: POST /api/auth/signup - 회원가입 성공 (201)
- **TC-API-002**: POST /api/auth/admin/login - 로그인 성공 (200)
- **TC-API-003**: POST /api/auth/admin/login - 인증 실패 (401)
- **TC-API-004**: POST /api/auth/table - 테이블 인증 성공 (200)
- **TC-API-005**: POST /api/orders - 주문 생성 성공 (201)
- **TC-API-006**: POST /api/orders - 품절 차단 (400)
- **TC-API-007**: GET /api/sessions/{id}/orders - 주문 조회 (200)
- **TC-API-008**: PATCH /api/order-items/{id}/status - 상태 변경 (200)
- **TC-API-009**: POST /api/calls - 호출 생성 (201)
- **TC-API-010**: POST /api/tables/{id}/end-session - 이용 완료 (200)
- **TC-API-011**: 인증 없이 보호 API 접근 (401)

Status: All ⬜ Not Started

---

## Requirements Coverage

| Requirement | Test Cases | Status |
|-------------|------------|--------|
| FR-1.1 (자동 로그인) | TC-AUTH-006, TC-AUTH-007 | ⬜ Pending |
| FR-1.2 (메뉴 조회) | TC-MENU-004, TC-MENU-005, TC-MENU-006 | ⬜ Pending |
| FR-1.4 (주문 생성) | TC-ORDER-001, TC-ORDER-002, TC-ORDER-003 | ⬜ Pending |
| FR-1.5 (주문 조회) | TC-ORDER-006 | ⬜ Pending |
| FR-1.6 (직원 호출) | TC-CALL-001, TC-CALL-002 | ⬜ Pending |
| FR-2.1 (매장 인증) | TC-AUTH-001~TC-AUTH-005 | ⬜ Pending |
| FR-2.2 (주문 모니터링) | TC-ORDER-007, TC-SSE-001, TC-SSE-002 | ⬜ Pending |
| FR-2.3 (테이블 관리) | TC-TABLE-001~TC-TABLE-008, TC-ORDER-004, TC-ORDER-005, TC-ORDER-008 | ⬜ Pending |
| FR-2.4 (메뉴 관리) | TC-MENU-001~TC-MENU-006 | ⬜ Pending |
