# Frontend Requirements - table-order-frontend

## Intent Analysis
- **User Request**: Backend API 완료 후 Frontend 개발 시작
- **Request Type**: New Project (Frontend)
- **Scope**: 고객용 + 관리자용 UI 동시 개발
- **Complexity**: Moderate (API 이미 존재, UI 구현에 집중)

## Technology Decisions
- **Framework**: React + TypeScript
- **Project Structure**: 단일 프로젝트, 라우팅 분리 (/customer, /admin)
- **Styling**: CSS Modules
- **State Management**: Redux Toolkit
- **Build Tool**: Vite
- **HTTP Client**: Axios
- **SSE**: EventSource API

## Functional Requirements

### FR-FE-1: 고객용 UI (Customer)

#### FR-FE-1.1: 테이블 자동 로그인
- 초기 설정 화면: 매장ID, 테이블번호, 비밀번호 입력
- 로그인 성공 시 localStorage에 토큰 저장
- 이후 접속 시 자동 로그인 (저장된 토큰 사용)
- 관련 API: `POST /api/auth/table`
- 관련 Story: US-C01

#### FR-FE-1.2: 메뉴 조회
- 기본 화면으로 메뉴 목록 표시
- 카테고리 탭으로 필터링
- 추천 메뉴 상단 표시
- 품절 메뉴 시각적 표시 (주문 불가)
- 카드 형태 레이아웃 (이미지, 메뉴명, 가격, 설명)
- 터치 영역 최소 44x44px
- 관련 API: `GET /api/stores/{id}/menus`, `GET /api/stores/{id}/categories`
- 관련 Story: US-C02

#### FR-FE-1.3: 장바구니
- 메뉴 추가/삭제, 수량 조절
- 총 금액 실시간 계산
- 장바구니 비우기
- localStorage 저장 (새로고침 유지)
- 서버 전송 없음 (클라이언트 전용)
- 관련 Story: US-C03

#### FR-FE-1.4: 주문 생성
- 장바구니 → 주문 확정
- 주문 성공: 주문번호 표시 → 5초 후 메뉴 화면 리다이렉트
- 주문 실패: 에러 메시지 표시, 장바구니 유지
- 품절 메뉴 포함 시 차단
- 관련 API: `POST /api/orders`
- 관련 Story: US-C04

#### FR-FE-1.5: 주문 내역 조회
- 현재 세션 주문만 표시
- 주문번호, 시각, 메뉴, 수량, 금액, 상태
- 주문 상태 실시간 업데이트 (SSE)
- 관련 API: `GET /api/sessions/{id}/orders`, `GET /api/sse/table/{id}`
- 관련 Story: US-C05

#### FR-FE-1.6: 직원 호출
- 호출 버튼 (세션당 1회, 확인 전 중복 차단)
- 호출 확인 시 SSE로 알림 수신
- 관련 API: `POST /api/calls`, `GET /api/sse/table/{id}`
- 관련 Story: US-C06

### FR-FE-2: 관리자용 UI (Admin)

#### FR-FE-2.1: 매장 인증
- 회원가입: 매장명, 사용자명, 비밀번호
- 로그인: 매장ID, 사용자명, 비밀번호
- JWT 토큰 localStorage 저장 (16시간 유효)
- 자동 로그아웃 (토큰 만료 시)
- 관련 API: `POST /api/auth/signup`, `POST /api/auth/admin/login`
- 관련 Story: US-A01

#### FR-FE-2.2: 실시간 주문 모니터링 (대시보드)
- 테이블별 그리드/카드 레이아웃
- 각 카드: 테이블번호, 총 주문액, 최신 주문 미리보기
- 카드 클릭 시 전체 주문 상세 보기
- 주문 상태 변경 (대기중 → 준비중 → 완료)
- SSE로 신규 주문 실시간 수신 (2초 이내)
- 신규 주문 시각적 강조
- 관련 API: `GET /api/stores/{id}/tables`, `GET /api/sessions/{id}/orders`, `PATCH /api/order-items/{id}/status`, `GET /api/sse/admin/{id}`
- 관련 Story: US-A02

#### FR-FE-2.3: 직원 호출 관리
- 대기 호출 목록 표시
- 호출 확인 버튼
- SSE로 신규 호출 실시간 수신
- 관련 API: `GET /api/stores/{id}/calls/pending`, `PATCH /api/calls/{id}/confirm`
- 관련 Story: US-A03

#### FR-FE-2.4: 테이블 관리
- 테이블 등록 (번호, 비밀번호)
- 주문 삭제 (확인 팝업)
- 이용 완료 (세션 종료, 확인 팝업)
- 테이블 이동
- 과거 주문 이력 조회 (날짜 필터)
- 관련 API: Table Router, Order Router
- 관련 Story: US-A04~A08

#### FR-FE-2.5: 메뉴 관리
- 카테고리 CRUD
- 메뉴 CRUD (이름, 가격, 설명, 카테고리, 이미지)
- 품절 처리
- 추천 메뉴 설정
- 노출 순서 조정
- 관련 API: Menu Router
- 관련 Story: US-A09

## Non-Functional Requirements

- **NFR-FE-1**: 반응형 디자인 (태블릿 최적화, 최소 768px)
- **NFR-FE-2**: 터치 친화적 UI (최소 44x44px 터치 영역)
- **NFR-FE-3**: 초기 로딩 3초 이내
- **NFR-FE-4**: SSE 이벤트 2초 이내 반영
- **NFR-FE-5**: 접근성 (WCAG 2.1 AA 수준)
- **NFR-FE-6**: 한국어 UI
