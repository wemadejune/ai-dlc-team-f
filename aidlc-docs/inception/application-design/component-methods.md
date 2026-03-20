# 컴포넌트 메서드 정의

> 상세 비즈니스 로직은 Functional Design (CONSTRUCTION) 단계에서 정의

---

## BC-1: AuthService

| 메서드 | 입력 | 출력 | 목적 |
|--------|------|------|------|
| admin_login | store_id, username, password | JWT token | 관리자 로그인 |
| admin_logout | token | void | 관리자 로그아웃 |
| table_auth | store_id, table_number, password | auth token | 테이블 태블릿 인증 |
| verify_token | token | user_info | JWT 토큰 검증 |
| check_login_attempts | store_id, username | is_blocked | 로그인 시도 제한 확인 |
| get_store | store_id | Store | 매장 정보 조회 |

## BC-2: TableService

| 메서드 | 입력 | 출력 | 목적 |
|--------|------|------|------|
| setup_table | store_id, table_number, password | Table | 테이블 초기 설정 |
| get_tables | store_id | Table[] | 매장 테이블 목록 조회 |
| start_session | table_id | Session | 세션 시작 (첫 주문 시) |
| end_session | table_id | void | 세션 종료 (이용 완료) |
| move_table | from_table_id, to_table_id | void | 테이블 이동 |

## BC-3: MenuService

| 메서드 | 입력 | 출력 | 목적 |
|--------|------|------|------|
| get_menus | store_id, category_id? | Menu[] | 메뉴 조회 (카테고리별) |
| get_categories | store_id | Category[] | 카테고리 목록 조회 |
| create_category | store_id, name, display_order | Category | 카테고리 등록 |
| update_category | category_id, name, display_order | Category | 카테고리 수정 |
| delete_category | category_id | void | 카테고리 삭제 |
| get_recommended_menus | store_id | Menu[] | 추천 메뉴 조회 |
| create_menu | store_id, menu_data | Menu | 메뉴 등록 |
| update_menu | menu_id, menu_data | Menu | 메뉴 수정 |
| delete_menu | menu_id | void | 메뉴 삭제 |
| set_recommended | menu_id, is_recommended, order? | void | 추천 설정 |
| update_display_order | menu_id, order | void | 노출 순서 변경 |
| set_sold_out | menu_id, is_sold_out | void | 품절 처리/해제 |
| upload_image | menu_id, file | image_path | 이미지 업로드 |
| check_sold_out | menu_ids | SoldOutResult[] | 품절 여부 일괄 확인 |

## BC-4: OrderService

| 메서드 | 입력 | 출력 | 목적 |
|--------|------|------|------|
| create_order | store_id, table_id, session_id, items | Order | 주문 생성 (품절 재검증) |
| delete_order | order_id | void | 주문 삭제 |
| get_session_orders | session_id | Order[] | 현재 세션 주문 조회 |
| get_order_history | table_id, date_filter? | OrderHistory[] | 과거 주문 이력 조회 |
| update_item_status | order_item_id, status | void | 주문 항목 상태 변경 |
| archive_session_orders | session_id | void | 세션 주문 이력 이동 |

## BC-5: CallService

| 메서드 | 입력 | 출력 | 목적 |
|--------|------|------|------|
| create_call | store_id, table_id, session_id | Call | 직원 호출 생성 |
| confirm_call | call_id | void | 호출 확인 처리 |
| get_pending_calls | store_id | Call[] | 대기 중 호출 목록 |
| get_call_history | store_id, date_filter? | Call[] | 호출 이력 조회 |
| check_duplicate | table_id | bool | 중복 호출 확인 |

## BC-6: SSEService

| 메서드 | 입력 | 출력 | 목적 |
|--------|------|------|------|
| connect_admin | store_id | SSE stream | 관리자 SSE 연결 |
| connect_table | table_id | SSE stream | 테이블 SSE 연결 (호출 상태) |
| emit_new_order | store_id, order | void | 신규 주문 이벤트 |
| emit_order_status | store_id, order_item_id, status | void | 주문 상태 변경 이벤트 |
| emit_staff_call | store_id, call | void | 직원 호출 이벤트 |
| emit_call_confirmed | table_id, call_id | void | 호출 확인 이벤트 |
