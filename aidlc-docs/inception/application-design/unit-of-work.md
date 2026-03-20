# Unit of Work 정의

## 유닛 분해 전략
- 별도 저장소 분리 (사용자 결정사항)
- 각 유닛은 독립적으로 개발/배포 가능
- Docker Compose로 통합 실행

---

## Unit 1: Backend API (table-order-api)

**기술 스택**: Python (FastAPI) + PostgreSQL
**저장소**: 별도 저장소

**포함 서비스**:
- AuthService (인증, 매장 정보)
- TableService (테이블/세션 관리)
- MenuService (메뉴/카테고리 관리)
- OrderService (주문 처리)
- CallService (직원 호출)
- SSEService (실시간 이벤트)

**책임**:
- REST API 제공 (31개 엔드포인트)
- SSE 실시간 이벤트 스트림
- 데이터베이스 스키마 관리 (마이그레이션)
- 메뉴 이미지 파일 저장
- JWT 인증/인가 미들웨어

**코드 구조**:
```
table-order-api/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/          # SQLAlchemy 모델
│   ├── schemas/         # Pydantic 스키마
│   ├── routers/         # API 라우터
│   ├── services/        # 비즈니스 로직
│   └── middleware/       # 인증 미들웨어
├── migrations/          # Alembic 마이그레이션
├── uploads/             # 메뉴 이미지
├── Dockerfile
└── requirements.txt
```

---

## Unit 2: Customer Frontend (table-order-customer)

**기술 스택**: React (Next.js)
**저장소**: 별도 저장소

**포함 모듈**:
- AuthModule (자동 인증)
- MenuModule (메뉴 조회)
- CartModule (장바구니)
- OrderModule (주문 생성/조회)
- CallModule (직원 호출)

**책임**:
- 고객용 주문 UI
- 장바구니 로컬 저장 (localStorage)
- SSE 수신 (호출 확인 상태)
- 터치 친화적 반응형 UI

**코드 구조**:
```
table-order-customer/
├── src/
│   ├── app/             # Next.js App Router
│   ├── components/      # UI 컴포넌트
│   ├── hooks/           # 커스텀 훅
│   ├── lib/             # API 클라이언트, 유틸
│   └── stores/          # 상태 관리
├── public/
├── Dockerfile
└── package.json
```

---

## Unit 3: Admin Frontend (table-order-admin)

**기술 스택**: React (Next.js)
**저장소**: 별도 저장소

**포함 모듈**:
- AuthModule (관리자 로그인)
- DashboardModule (실시간 모니터링)
- CallPanelModule (호출 대기 패널)
- TableManageModule (테이블 관리)
- MenuManageModule (메뉴 관리)

**책임**:
- 관리자용 대시보드 UI
- SSE 수신 (주문, 호출 실시간)
- 주문 상태 관리
- 메뉴/카테고리 관리
- 테이블 세션 관리

**코드 구조**:
```
table-order-admin/
├── src/
│   ├── app/             # Next.js App Router
│   ├── components/      # UI 컴포넌트
│   ├── hooks/           # 커스텀 훅
│   ├── lib/             # API 클라이언트, 유틸
│   └── stores/          # 상태 관리
├── public/
├── Dockerfile
└── package.json
```

---

## 개발 순서

1. **Unit 1 (Backend API)** - 먼저 개발 (프론트엔드가 의존)
2. **Unit 2 (Customer Frontend)** - Backend API 완성 후 병렬 가능
3. **Unit 3 (Admin Frontend)** - Backend API 완성 후 병렬 가능

Unit 2와 Unit 3은 Backend API가 준비되면 병렬 개발 가능.
