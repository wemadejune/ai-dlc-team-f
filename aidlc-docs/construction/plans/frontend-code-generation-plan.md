# Code Generation Plan - Frontend (table-order-frontend)

## Unit Context
- **Workspace Root**: /Users/wm-il000573/work/ai-dlc-team-f
- **Project Type**: Greenfield (Frontend), Brownfield (Backend API 존재)
- **Code Location**: `table-order-frontend/` (workspace root 하위)
- **Tech Stack**: React + TypeScript, Vite, Redux Toolkit, CSS Modules, Axios
- **Stories**: US-C01~C06 (고객), US-A01~A09 (관리자)
- **Backend API**: `table-order-api/` (32 endpoints, contracts.md 참조)

---

### Plan Step 0: Project Setup
- [x] 0.1~0.9: 프로젝트 생성, 의존성, 디렉토리, Vite proxy, 타입, API client, Redux store, Router, 공통 스타일

### Plan Step 1: Redux Slices & API Hooks
- [x] 1.1~1.7: authSlice, menuSlice, cartSlice, orderSlice, tableSlice, callSlice

### Plan Step 2: Customer UI - 메뉴 & 장바구니 (US-C01~C03)
- [x] 2.1~2.5: CustomerLayout, TableLoginPage, MenuPage, CartPage

### Plan Step 3: Customer UI - 주문 & 호출 (US-C04~C06)
- [x] 3.1~3.4: OrderConfirmPage, OrderHistoryPage

### Plan Step 4: Admin UI - 인증 & 대시보드 (US-A01~A03)
- [x] 4.1~4.7: AdminLayout, AdminLoginPage, DashboardPage (SSE 연동 포함)

### Plan Step 5: Admin UI - 테이블 & 메뉴 관리 (US-A04~A09)
- [x] 5.1~5.5: TableManagePage, MenuManagePage (CRUD, 품절, 추천)

### Plan Step 6: CSS Modules & 반응형
- [x] 6.1~6.4: 글로벌 스타일, 각 컴포넌트 CSS Module, 44px 터치 영역

### Plan Step 7: Additional Artifacts
- [x] 7.1~7.3: README.md, .env.example
