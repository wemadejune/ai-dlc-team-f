# 컴포넌트 의존성

---

## 의존성 매트릭스

### 백엔드 서비스 간 의존성

| 컴포넌트 | 의존 대상 | 관계 |
|----------|-----------|------|
| OrderService | MenuService | 주문 생성 시 품절 재검증 |
| OrderService | TableService | 첫 주문 시 세션 시작 |

- SSEService는 이벤트 전송 유틸리티로, 각 서비스가 호출하지만 비즈니스 의존성 아님
- TableService ↔ OrderService 순환 의존 제거: 세션 종료 플로우는 API 라우터에서 TableService.end_session() → OrderService.archive_session_orders() 순서로 오케스트레이션

### 프론트엔드 → 백엔드 API 의존성

| 프론트엔드 | 사용 API |
|------------|----------|
| Customer App | Auth(테이블), Menu(조회), Order(생성/조회), Call(호출), SSE(호출 상태) |
| Admin App | Auth(관리자), Menu(관리), Order(모니터링/삭제/상태변경), Table(관리), Call(확인/이력), SSE(실시간) |

---

## 통신 패턴

```
+----------------+          +----------------+
|  Customer App  |---REST-->|                |
|  (Next.js)     |<--SSE---|                |
+----------------+          |                |
                            |  Backend API   |
+----------------+          |  (FastAPI)     |
|  Admin App     |---REST-->|                |
|  (Next.js)     |<--SSE---|                |
+----------------+          +-------+--------+
                                    |
                            +-------v--------+
                            |  PostgreSQL    |
                            +----------------+
```

- **REST**: 모든 CRUD 및 액션 요청 (HTTP)
- **SSE**: 실시간 이벤트 전송 (단방향, 서버→클라이언트)
  - 관리자: 신규 주문, 주문 상태 변경, 직원 호출
  - 고객: 호출 확인 상태

---

## 데이터 흐름

### 고객 주문 흐름
```
고객 태블릿 → [REST] 주문 생성 → Backend
  → 품절 재검증 → DB 저장
  → [SSE] 관리자 대시보드에 실시간 표시
```

### 주문 상태 변경 흐름
```
관리자 대시보드 → [REST] 항목 상태 변경 → Backend
  → DB 업데이트 → 전체 완료 자동 체크
  → [SSE] 고객 주문 내역에 반영 (선택사항)
```

### 직원 호출 흐름
```
고객 태블릿 → [REST] 호출 생성 → Backend
  → 중복 확인 → DB 저장
  → [SSE] 관리자 호출 대기 패널에 표시

관리자 대시보드 → [REST] 호출 확인 → Backend
  → 확인 시각 기록
  → [SSE] 고객 화면에 "확인됨" 표시
```
