# Domain Entities - Backend API (table-order-api)

## Entity Relationship Overview

```
stores 1──N admin_users
stores 1──N tables
stores 1──N categories
stores 1──N menus
stores 1──N staff_calls

tables 1──N table_sessions
table_sessions 1──N orders
table_sessions 1──N staff_calls

categories 1──N menus

orders 1──N order_items
order_items N──1 menus

order_history_groups 1──N order_history_items
```

---

## Entity: Store (매장)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 매장 고유 ID |
| name | VARCHAR(100) | NOT NULL | 매장명 |
| address | VARCHAR(255) | NULLABLE | 매장 주소 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 생성 시각 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 수정 시각 |

---

## Entity: AdminUser (관리자)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 관리자 고유 ID |
| store_id | UUID | FK(stores), NOT NULL | 소속 매장 |
| username | VARCHAR(50) | NOT NULL, UNIQUE(store_id, username) | 사용자명 |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt 해시 비밀번호 |
| failed_login_attempts | INTEGER | NOT NULL, DEFAULT 0 | 연속 로그인 실패 횟수 |
| locked_until | TIMESTAMP | NULLABLE | 잠금 해제 시각 (NULL이면 잠금 아님) |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 생성 시각 |

---

## Entity: Table (테이블)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 테이블 고유 ID |
| store_id | UUID | FK(stores), NOT NULL | 소속 매장 |
| table_number | INTEGER | NOT NULL, UNIQUE(store_id, table_number) | 테이블 번호 |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt 해시 비밀번호 |
| current_session_id | UUID | FK(table_sessions), NULLABLE | 현재 활성 세션 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 생성 시각 |

---

## Entity: TableSession (테이블 세션)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 세션 고유 ID |
| table_id | UUID | FK(tables), NOT NULL | 테이블 |
| store_id | UUID | FK(stores), NOT NULL | 매장 (조회 편의) |
| status | ENUM | NOT NULL, DEFAULT 'active' | active / ended |
| started_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 세션 시작 시각 |
| ended_at | TIMESTAMP | NULLABLE | 세션 종료 시각 |

---

## Entity: Category (메뉴 카테고리)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 카테고리 고유 ID |
| store_id | UUID | FK(stores), NOT NULL | 소속 매장 |
| name | VARCHAR(50) | NOT NULL | 카테고리명 |
| display_order | INTEGER | NOT NULL, DEFAULT 0 | 노출 순서 |
| is_default | BOOLEAN | NOT NULL, DEFAULT FALSE | 미분류 카테고리 여부 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 생성 시각 |

**비즈니스 규칙**: 매장당 `is_default=TRUE`인 카테고리는 최대 1개. 카테고리 삭제 시 소속 메뉴가 이 카테고리로 이동.

---

## Entity: Menu (메뉴)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 메뉴 고유 ID |
| store_id | UUID | FK(stores), NOT NULL | 소속 매장 |
| category_id | UUID | FK(categories), NOT NULL | 소속 카테고리 |
| name | VARCHAR(100) | NOT NULL | 메뉴명 |
| price | INTEGER | NOT NULL, >= 0 | 가격 (원) |
| description | TEXT | NULLABLE | 메뉴 설명 |
| image_path | VARCHAR(500) | NULLABLE | 이미지 파일 경로 |
| is_recommended | BOOLEAN | NOT NULL, DEFAULT FALSE | 추천 메뉴 여부 |
| recommended_order | INTEGER | NULLABLE | 추천 메뉴 내 순서 |
| display_order | INTEGER | NOT NULL, DEFAULT 0 | 카테고리 내 노출 순서 |
| is_sold_out | BOOLEAN | NOT NULL, DEFAULT FALSE | 품절 여부 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 생성 시각 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 수정 시각 |

---

## Entity: Order (주문)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 주문 고유 ID |
| store_id | UUID | FK(stores), NOT NULL | 매장 |
| table_id | UUID | FK(tables), NOT NULL | 테이블 |
| session_id | UUID | FK(table_sessions), NOT NULL | 세션 |
| order_number | INTEGER | NOT NULL | 매장 내 주문 순번 (당일 기준) |
| status | ENUM | NOT NULL, DEFAULT 'pending' | pending / preparing / completed |
| total_amount | INTEGER | NOT NULL, >= 0 | 총 주문 금액 (원) |
| is_deleted | BOOLEAN | NOT NULL, DEFAULT FALSE | Soft Delete 플래그 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 주문 시각 |

---

## Entity: OrderItem (주문 항목)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 항목 고유 ID |
| order_id | UUID | FK(orders), NOT NULL | 소속 주문 |
| menu_id | UUID | FK(menus), NOT NULL | 메뉴 참조 |
| menu_name | VARCHAR(100) | NOT NULL | 주문 시점 메뉴명 (스냅샷) |
| quantity | INTEGER | NOT NULL, >= 1 | 수량 |
| unit_price | INTEGER | NOT NULL, >= 0 | 주문 시점 단가 (스냅샷) |
| status | ENUM | NOT NULL, DEFAULT 'pending' | pending / preparing / completed |

---

## Entity: OrderHistoryGroup (과거 주문 이력 그룹)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 이력 그룹 고유 ID |
| store_id | UUID | NOT NULL | 매장 |
| table_id | UUID | NOT NULL | 테이블 |
| session_id | UUID | NOT NULL | 원본 세션 ID |
| total_amount | INTEGER | NOT NULL | 세션 총 주문 금액 |
| session_started_at | TIMESTAMP | NOT NULL | 세션 시작 시각 |
| session_ended_at | TIMESTAMP | NOT NULL | 세션 종료(이용 완료) 시각 |

---

## Entity: OrderHistoryItem (과거 주문 이력 항목)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 이력 항목 고유 ID |
| history_group_id | UUID | FK(order_history_groups), NOT NULL | 소속 이력 그룹 |
| order_number | INTEGER | NOT NULL | 원본 주문 순번 |
| menu_name | VARCHAR(100) | NOT NULL | 메뉴명 |
| quantity | INTEGER | NOT NULL | 수량 |
| unit_price | INTEGER | NOT NULL | 단가 |
| order_total | INTEGER | NOT NULL | 주문 금액 |
| ordered_at | TIMESTAMP | NOT NULL | 주문 시각 |

---

## Entity: StaffCall (직원 호출)

| 필드 | 타입 | 제약 | 설명 |
|------|------|------|------|
| id | UUID | PK | 호출 고유 ID |
| store_id | UUID | FK(stores), NOT NULL | 매장 |
| table_id | UUID | FK(tables), NOT NULL | 테이블 |
| session_id | UUID | FK(table_sessions), NOT NULL | 세션 |
| status | ENUM | NOT NULL, DEFAULT 'pending' | pending / confirmed |
| called_at | TIMESTAMP | NOT NULL, DEFAULT NOW | 호출 시각 |
| confirmed_at | TIMESTAMP | NULLABLE | 확인 시각 |

---

## Index 설계

| 테이블 | 인덱스 | 용도 |
|--------|--------|------|
| admin_users | (store_id, username) UNIQUE | 로그인 조회 |
| tables | (store_id, table_number) UNIQUE | 테이블 인증 |
| orders | (session_id, is_deleted) | 세션별 주문 조회 |
| orders | (store_id, created_at) | 매장별 주문 조회 |
| order_items | (order_id) | 주문별 항목 조회 |
| menus | (store_id, category_id, display_order) | 카테고리별 메뉴 조회 |
| menus | (store_id, is_recommended, recommended_order) | 추천 메뉴 조회 |
| staff_calls | (store_id, status) | 대기 호출 조회 |
| order_history_groups | (table_id, session_ended_at) | 테이블별 이력 조회 |
