# Unit of Work - Story 매핑

## Unit 1: Backend API (table-order-api)

모든 스토리의 백엔드 로직을 담당 (API, 비즈니스 로직, DB)

| 스토리 | 관련 서비스 |
|--------|-------------|
| US-C01 | AuthService |
| US-C02 | MenuService |
| US-C03 | - (클라이언트 전용) |
| US-C04 | OrderService, MenuService |
| US-C05 | OrderService |
| US-C06 | CallService, SSEService |
| US-A01 | AuthService |
| US-A02 | OrderService, SSEService |
| US-A03 | CallService, SSEService |
| US-A04 | TableService |
| US-A05 | OrderService |
| US-A06 | TableService, OrderService |
| US-A07 | OrderService |
| US-A08 | TableService |
| US-A09 | MenuService |

## Unit 2: Customer Frontend (table-order-customer)

| 스토리 | 관련 모듈 |
|--------|-----------|
| US-C01 | AuthModule |
| US-C02 | MenuModule |
| US-C03 | CartModule |
| US-C04 | OrderModule, CartModule |
| US-C05 | OrderModule |
| US-C06 | CallModule |

## Unit 3: Admin Frontend (table-order-admin)

| 스토리 | 관련 모듈 |
|--------|-----------|
| US-A01 | AuthModule |
| US-A02 | DashboardModule |
| US-A03 | CallPanelModule |
| US-A04 | TableManageModule |
| US-A05 | TableManageModule, DashboardModule |
| US-A06 | TableManageModule |
| US-A07 | TableManageModule |
| US-A08 | TableManageModule |
| US-A09 | MenuManageModule |

## 검증

- ✅ 모든 15개 스토리가 최소 1개 유닛에 할당됨
- ✅ US-C03 (장바구니)은 클라이언트 전용으로 Backend API에 별도 엔드포인트 불필요
- ✅ 유닛 간 스토리 중복은 프론트-백 연동 관계 (정상)
