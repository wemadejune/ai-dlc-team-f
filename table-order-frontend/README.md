# Table Order Frontend

테이블 주문 시스템 Frontend - React + TypeScript + Vite

## 기술 스택
- React 18 + TypeScript
- Vite (빌드 도구)
- Redux Toolkit (상태 관리)
- React Router v6 (라우팅)
- Axios (HTTP 클라이언트)
- CSS Modules (스타일링)

## 시작하기

```bash
cd table-order-frontend

# 의존성 설치
npm install

# 개발 서버 실행 (포트 3000)
npm run dev

# 빌드
npm run build
```

## 프로젝트 구조

```
src/
├── api/client.ts          # Axios 인스턴스 + 인터셉터
├── store/                 # Redux Toolkit
│   ├── index.ts           # Store 설정
│   ├── hooks.ts           # Typed hooks
│   ├── authSlice.ts       # 인증 (admin/table)
│   ├── menuSlice.ts       # 메뉴/카테고리
│   ├── cartSlice.ts       # 장바구니 (localStorage)
│   ├── orderSlice.ts      # 주문
│   ├── tableSlice.ts      # 테이블
│   └── callSlice.ts       # 직원 호출
├── types/index.ts         # TypeScript 타입 정의
├── pages/
│   ├── customer/          # 고객용 UI (/customer)
│   │   ├── CustomerLayout.tsx
│   │   ├── TableLoginPage.tsx
│   │   ├── MenuPage.tsx
│   │   ├── CartPage.tsx
│   │   ├── OrderConfirmPage.tsx
│   │   └── OrderHistoryPage.tsx
│   └── admin/             # 관리자용 UI (/admin)
│       ├── AdminLayout.tsx
│       ├── AdminLoginPage.tsx
│       ├── DashboardPage.tsx
│       ├── TableManagePage.tsx
│       └── MenuManagePage.tsx
├── App.tsx                # 라우터 설정
├── main.tsx               # 엔트리포인트
└── index.css              # 글로벌 스타일
```

## 라우팅

### 고객용 (/customer)
- `/customer/login` - 테이블 로그인
- `/customer/menu` - 메뉴 조회
- `/customer/cart` - 장바구니
- `/customer/order-confirm` - 주문 확정
- `/customer/orders` - 주문 내역

### 관리자용 (/admin)
- `/admin/login` - 관리자 로그인/회원가입
- `/admin/dashboard` - 실시간 주문 대시보드
- `/admin/tables` - 테이블 관리
- `/admin/menus` - 메뉴 관리

## API 프록시
개발 서버에서 `/api/*` 요청은 `http://localhost:8000`으로 프록시됩니다.
Backend API를 먼저 실행해주세요: `cd table-order-api && docker-compose up`
