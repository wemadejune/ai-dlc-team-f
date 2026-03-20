# 컴포넌트 정의

## 시스템 구성

```
+------------------+     +------------------+
|  Customer App    |     |   Admin App      |
|  (Next.js)       |     |   (Next.js)      |
+--------+---------+     +--------+---------+
         |                         |
         +----------+--------------+
                    |
            +-------v--------+
            |  Backend API   |
            |  (FastAPI)     |
            +-------+--------+
                    |
            +-------v--------+
            |  PostgreSQL    |
            +----------------+
```

---

## Backend Components

### BC-1: AuthService
- **목적**: 매장 인증 및 테이블 태블릿 인증 처리
- **책임**:
  - 관리자 로그인/로그아웃 (JWT 발급, 16시간 세션)
  - 테이블 태블릿 인증 (매장ID + 테이블번호 + 비밀번호)
  - 비밀번호 bcrypt 해싱/검증
  - 로그인 시도 제한
  - JWT 토큰 검증 미들웨어
  - 매장 기본 정보 조회

### BC-2: TableService
- **목적**: 테이블 및 세션 관리
- **책임**:
  - 테이블 초기 설정 (번호, 비밀번호)
  - 테이블 세션 시작/종료
  - 테이블 이동 (세션 이전)
  - 테이블 상태 조회

### BC-3: MenuService
- **목적**: 메뉴 정보 관리
- **책임**:
  - 카테고리 CRUD (등록, 조회, 수정, 삭제)
  - 메뉴 CRUD (등록, 조회, 수정, 삭제)
  - 카테고리별 메뉴 조회
  - 추천 메뉴 설정/순서 조정
  - 메뉴 노출 순서 조정
  - 품절(솔드아웃) 처리/해제
  - 메뉴 이미지 파일 저장/조회

### BC-4: OrderService
- **목적**: 주문 처리 및 관리
- **책임**:
  - 주문 생성 (품절 재검증 포함)
  - 주문 삭제
  - 주문 조회 (현재 세션, 과거 이력)
  - 주문 항목별 상태 변경 (대기중/준비중/완료)
  - 주문 전체 상태 자동 완료 처리
  - 세션 종료 시 주문 이력 이동

### BC-5: CallService
- **목적**: 직원 호출 관리
- **책임**:
  - 직원 호출 생성
  - 호출 확인 처리
  - 중복 호출 방지
  - 호출 대기 목록 조회
  - 호출 이력 조회 (응대 소요 시간 포함)

### BC-6: SSEService
- **목적**: Server-Sent Events 실시간 통신
- **책임**:
  - SSE 연결 관리 (관리자 대시보드)
  - 신규 주문 이벤트 전송
  - 주문 상태 변경 이벤트 전송
  - 직원 호출 이벤트 전송
  - 호출 확인 이벤트 전송 (고객 화면)

---

## Customer Frontend Components

### FC-1: AuthModule
- **목적**: 태블릿 자동 인증
- **책임**: 로컬 저장된 인증 정보로 자동 로그인, 세션 유지

### FC-2: MenuModule
- **목적**: 메뉴 조회 및 탐색
- **책임**: 추천 메뉴 우선 표시, 카테고리별 탐색, 솔드아웃 표시, 이미지 중심 레이아웃

### FC-3: CartModule
- **목적**: 장바구니 관리
- **책임**: 메뉴 추가/삭제/수량 조절, 장바구니 비우기, 로컬 저장, 총 금액 계산

### FC-4: OrderModule
- **목적**: 주문 생성 및 내역 조회
- **책임**: 주문 확정 (품절 재검증), 에러 모달, 주문 내역 조회 (무한 스크롤), 항목별 상태 표시

### FC-5: CallModule
- **목적**: 직원 호출
- **책임**: 호출 버튼, 호출 상태 표시, 중복 호출 방지

---

## Admin Frontend Components

### FA-1: AuthModule
- **목적**: 관리자 로그인
- **책임**: 매장 식별자/사용자명/비밀번호 로그인, JWT 세션 관리, 16시간 자동 로그아웃

### FA-2: DashboardModule
- **목적**: 실시간 주문 모니터링
- **책임**: 테이블별 그리드 카드, SSE 실시간 업데이트, 주문 상세 보기, 항목별 상태 변경, 테이블 필터링, 신규 주문 강조

### FA-3: CallPanelModule
- **목적**: 직원 호출 대기 패널
- **책임**: 호출 대기 목록 (시간순), 개별 확인 처리, 호출 이력 조회 (응대 시간)

### FA-4: TableManageModule
- **목적**: 테이블 관리
- **책임**: 테이블 설정, 주문 삭제, 이용 완료, 테이블 이동, 과거 내역 조회 (세션별 그룹화)

### FA-5: MenuManageModule
- **목적**: 메뉴 관리
- **책임**: 메뉴 CRUD, 추천 설정/순서, 노출 순서, 품절 처리, 이미지 업로드

---

## Database Components

### DB-1: stores
- 매장 정보 (id, name, address 등)

### DB-2: admin_users
- 관리자 계정 (id, store_id, username, password_hash)

### DB-3: tables
- 테이블 정보 (id, store_id, table_number, password_hash, current_session_id)

### DB-4: table_sessions
- 테이블 세션 (id, table_id, started_at, ended_at, status)

### DB-5: categories
- 메뉴 카테고리 (id, store_id, name, display_order)

### DB-6: menus
- 메뉴 (id, store_id, category_id, name, price, description, image_path, is_recommended, recommended_order, display_order, is_sold_out)

### DB-7: orders
- 주문 (id, store_id, table_id, session_id, status, total_amount, created_at)

### DB-8: order_items
- 주문 항목 (id, order_id, menu_id, menu_name, quantity, unit_price, status)

### DB-9: order_history
- 과거 주문 이력 (세션 종료 시 orders/order_items에서 이동)

### DB-10: staff_calls
- 직원 호출 (id, store_id, table_id, session_id, status, called_at, confirmed_at)
