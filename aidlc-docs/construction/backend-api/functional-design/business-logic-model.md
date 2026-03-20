# Business Logic Model - Backend API (table-order-api)

---

## AuthService

### admin_login(store_id, username, password) → JWT token
1. store_id + username으로 AdminUser 조회 (없으면 401)
2. locked_until 확인 → 현재 시각보다 미래이면 423 Locked 반환 (잠금 남은 시간 포함)
3. bcrypt.verify(password, password_hash)
4. 실패 시: failed_login_attempts += 1, 5회 도달 시 locked_until = now + 15분, 401 반환
5. 성공 시: failed_login_attempts = 0, locked_until = NULL
6. JWT 생성 (payload: store_id, admin_user_id, exp=16시간)
7. JWT 반환

### admin_logout(token) → void
- 클라이언트 측 토큰 삭제 (서버 측 블랙리스트 미구현 - MVP)

### table_auth(store_id, table_number, password) → auth token
1. store_id + table_number로 Table 조회 (없으면 401)
2. bcrypt.verify(password, password_hash) (실패 시 401)
3. JWT 생성 (payload: store_id, table_id, table_number, exp=없음/무제한)
4. 토큰 반환

### verify_token(token) → user_info
1. JWT 디코딩 및 서명 검증
2. 만료 확인 (테이블 토큰은 만료 없음)
3. payload에서 사용자 정보 추출 반환

### get_store(store_id) → Store
- store_id로 Store 조회 (없으면 404)

### signup(store_name, username, password) → Store + AdminUser
1. Store 생성 (name=store_name)
2. 해당 매장에 "미분류" 기본 카테고리 생성 (is_default=TRUE)
3. AdminUser 생성 (store_id, username, bcrypt.hash(password))
4. Store + AdminUser 반환

---

## TableService

### setup_table(store_id, table_number, password) → Table
1. store_id + table_number 중복 확인 (중복 시 409)
2. Table 생성 (password_hash=bcrypt.hash(password))
3. Table 반환

### get_tables(store_id) → Table[]
- store_id로 전체 테이블 조회 (table_number 순 정렬)
- 각 테이블에 current_session 정보 포함

### start_session(table_id) → Session
1. 테이블의 current_session_id 확인
2. 이미 활성 세션이 있으면 해당 세션 반환 (중복 생성 방지)
3. 없으면 TableSession 생성 (status=active)
4. Table.current_session_id 업데이트
5. 세션 반환

### end_session(table_id) → void
1. Table 조회, current_session_id 확인 (없으면 400)
2. TableSession.status = 'ended', ended_at = now
3. Table.current_session_id = NULL

### move_table(from_table_id, to_table_id) → void
1. 대상 테이블(to)의 current_session_id 확인
2. 활성 세션이 있으면 400 반환 ("대상 테이블에 활성 세션이 있습니다")
3. 원본 테이블(from)의 current_session_id 확인 (없으면 400)
4. 세션의 table_id를 to_table_id로 변경
5. 해당 세션의 orders.table_id를 to_table_id로 변경
6. 해당 세션의 staff_calls.table_id를 to_table_id로 변경
7. to_table.current_session_id = 세션 ID
8. from_table.current_session_id = NULL

---

## MenuService

### get_categories(store_id) → Category[]
- store_id로 카테고리 조회 (display_order 순)

### create_category(store_id, name, display_order) → Category
1. 필수 필드 검증 (name)
2. Category 생성
3. Category 반환

### update_category(category_id, name?, display_order?) → Category
1. Category 조회 (없으면 404)
2. is_default=TRUE이면 이름 변경 차단 (400)
3. 제공된 필드만 업데이트
4. Category 반환

### delete_category(category_id) → void
1. Category 조회 (없으면 404)
2. is_default=TRUE이면 삭제 차단 (400 "기본 카테고리는 삭제할 수 없습니다")
3. 해당 카테고리의 메뉴를 같은 매장의 is_default=TRUE 카테고리로 이동
4. Category 삭제

### get_menus(store_id, category_id?) → Menu[]
- category_id 있으면 해당 카테고리 메뉴만, 없으면 전체
- display_order 순 정렬

### get_recommended_menus(store_id) → Menu[]
- is_recommended=TRUE, recommended_order 순 정렬

### create_menu(store_id, menu_data) → Menu
1. 필수 필드 검증 (name, price, category_id)
2. 가격 검증 (price >= 0)
3. category_id 존재 확인
4. Menu 생성
5. Menu 반환

### update_menu(menu_id, menu_data) → Menu
1. Menu 조회 (없으면 404)
2. 제공된 필드만 업데이트 (가격 검증 포함)
3. updated_at 갱신
4. Menu 반환

### delete_menu(menu_id) → void
- Menu 조회 (없으면 404), 삭제

### set_recommended(menu_id, is_recommended, order?) → void
1. Menu 조회 (없으면 404)
2. is_recommended 업데이트
3. order 제공 시 recommended_order 업데이트

### update_display_order(menu_id, order) → void
- Menu 조회 (없으면 404), display_order 업데이트

### set_sold_out(menu_id, is_sold_out) → void
- Menu 조회 (없으면 404), is_sold_out 업데이트

### upload_image(menu_id, file) → image_path
1. Menu 조회 (없으면 404)
2. 파일 저장 (uploads/{store_id}/{uuid}.{ext})
3. Menu.image_path 업데이트
4. image_path 반환

### check_sold_out(menu_ids) → SoldOutResult[]
- menu_ids 목록에서 is_sold_out=TRUE인 메뉴 ID 목록 반환

---

## OrderService

### create_order(store_id, table_id, session_id, items) → Order
1. 세션 유효성 확인 (active 상태인지)
2. items의 menu_id 목록으로 check_sold_out 호출
3. 품절 메뉴가 1개라도 있으면 → 400 반환 (sold_out_menus: [...] 포함)
4. 세션이 없으면 TableService.start_session() 호출 (첫 주문 시 세션 자동 시작)
5. 각 item에 대해 Menu 조회 → menu_name, unit_price 스냅샷 저장
6. total_amount 계산 (sum of quantity * unit_price)
7. order_number 생성 (매장 내 당일 최대 order_number + 1)
8. Order 생성 + OrderItem 일괄 생성
9. SSEService.emit_new_order() 호출
10. Order 반환

### delete_order(order_id) → void
1. Order 조회 (없으면 404, 이미 삭제면 400)
2. Order.is_deleted = TRUE (Soft Delete)
3. 테이블 총 주문액 재계산은 조회 시 동적 계산

### get_session_orders(session_id) → Order[]
- session_id로 주문 조회 (is_deleted=FALSE)
- created_at 순 정렬
- 각 주문에 order_items 포함

### get_order_history(table_id, date_filter?) → OrderHistoryGroup[]
- table_id로 OrderHistoryGroup 조회
- date_filter 있으면 session_ended_at 기준 필터
- session_ended_at 역순 정렬
- 각 그룹에 OrderHistoryItem 포함

### update_item_status(order_item_id, status) → void
1. OrderItem 조회 (없으면 404)
2. status 업데이트 (자유 변경 허용)
3. 해당 Order의 모든 항목이 completed인지 확인
4. 모두 completed이면 Order.status = 'completed' 자동 처리
5. 하나라도 preparing이면 Order.status = 'preparing'
6. SSEService.emit_order_status() 호출

### archive_session_orders(session_id) → void
1. session_id로 주문 조회 (is_deleted=FALSE만)
2. OrderHistoryGroup 생성 (세션 정보, 총 금액 합산)
3. 각 주문의 항목을 OrderHistoryItem으로 변환 저장
4. 원본 OrderItem 삭제
5. 원본 Order 삭제 (Hard Delete - 이력으로 이동 완료)

---

## CallService

### create_call(store_id, table_id, session_id) → Call
1. check_duplicate(table_id) → 중복이면 400 ("이전 호출이 아직 확인되지 않았습니다")
2. StaffCall 생성 (status=pending)
3. SSEService.emit_staff_call() 호출
4. StaffCall 반환

### confirm_call(call_id) → void
1. StaffCall 조회 (없으면 404)
2. 이미 confirmed이면 400
3. status = 'confirmed', confirmed_at = now
4. SSEService.emit_call_confirmed() 호출

### get_pending_calls(store_id) → Call[]
- store_id + status='pending' 조회
- called_at 순 정렬

### get_call_history(store_id, date_filter?) → Call[]
- store_id로 전체 호출 조회
- date_filter 있으면 called_at 기준 필터
- called_at 역순 정렬
- 응대 소요 시간 = confirmed_at - called_at (계산 필드)

### check_duplicate(table_id) → bool
- table_id + status='pending' 조회
- 1건 이상이면 TRUE (중복)

---

## SSEService

### connect_admin(store_id) → SSE stream
1. 매장별 SSE 연결 관리 (in-memory 딕셔너리)
2. 연결 유지 (heartbeat 30초 간격)
3. 이벤트 타입: new_order, order_status, staff_call, call_confirmed

### connect_table(table_id) → SSE stream
1. 테이블별 SSE 연결 관리
2. 연결 유지 (heartbeat 30초 간격)
3. 이벤트 타입: call_confirmed

### emit_new_order(store_id, order) → void
- store_id의 관리자 SSE 연결에 new_order 이벤트 전송

### emit_order_status(store_id, order_item_id, status) → void
- store_id의 관리자 SSE 연결에 order_status 이벤트 전송

### emit_staff_call(store_id, call) → void
- store_id의 관리자 SSE 연결에 staff_call 이벤트 전송

### emit_call_confirmed(table_id, call_id) → void
- table_id의 테이블 SSE 연결에 call_confirmed 이벤트 전송

---

## API Router 오케스트레이션

### POST /api/tables/{table_id}/end-session (이용 완료)
1. OrderService.archive_session_orders(session_id)
2. TableService.end_session(table_id)
- 트랜잭션으로 묶어 원자성 보장

### POST /api/tables/{table_id}/move (테이블 이동)
1. TableService.move_table(from_table_id, to_table_id)
- 트랜잭션으로 묶어 원자성 보장
