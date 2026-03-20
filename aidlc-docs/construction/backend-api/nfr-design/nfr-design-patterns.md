# NFR Design Patterns - Backend API (table-order-api)

---

## DP-1: 통일 에러 응답 패턴 (Unified Error Response)

모든 에러 응답은 동일한 JSON 구조를 사용합니다.

**응답 구조**:
```json
{
  "error_code": "SOLD_OUT_ITEMS",
  "message": "품절된 메뉴가 포함되어 있습니다",
  "detail": {
    "sold_out_menus": [{"id": "...", "name": "..."}]
  }
}
```

**구현**: 커스텀 Exception 클래스 + FastAPI exception_handler로 통일 처리
- `AppException(status_code, error_code, message, detail)` 기본 예외 클래스
- 각 비즈니스 에러는 AppException을 상속하거나 인스턴스화
- 글로벌 exception_handler에서 통일 JSON 변환

---

## DP-2: 의존성 주입 패턴 (Dependency Injection)

FastAPI의 `Depends()`를 활용한 DI 패턴을 적용합니다.

**주입 대상**:
| 의존성 | 함수 | 용도 |
|--------|------|------|
| DB Session | `get_db()` | 비동기 DB 세션 (요청 단위) |
| Admin Auth | `get_current_admin()` | JWT → admin_user_id, store_id 추출 |
| Table Auth | `get_current_table()` | JWT → table_id, store_id 추출 |

**패턴**:
```
Router(Depends(get_db), Depends(get_current_admin))
  → Service(db_session)
    → SQLAlchemy Query
```

---

## DP-3: 요청 단위 트랜잭션 패턴 (Request-scoped Transaction)

DB 세션을 요청 단위로 관리하여 자동 commit/rollback을 수행합니다.

**구현**:
- `get_db()` 의존성에서 async session 생성
- 요청 정상 완료 시 자동 commit
- 예외 발생 시 자동 rollback
- 요청 종료 시 세션 close

**적용 범위**:
- 단일 서비스 호출: 자동 트랜잭션
- 오케스트레이션 (이용 완료, 테이블 이동): 동일 세션 내 다중 서비스 호출 → 원자성 보장

---

## DP-4: 계층 분리 패턴 (Layered Architecture)

```
Router Layer (라우팅, 입출력 스키마)
    ↓ Depends()
Service Layer (비즈니스 로직)
    ↓
Model Layer (SQLAlchemy ORM, DB 접근)
```

| 계층 | 책임 | 위치 |
|------|------|------|
| Router | HTTP 요청/응답, Pydantic 스키마 변환, 오케스트레이션 | `app/routers/` |
| Service | 비즈니스 로직, 검증, 서비스 간 호출 | `app/services/` |
| Model | DB 엔티티 정의, 쿼리 | `app/models/` |
| Schema | 입출력 데이터 검증 | `app/schemas/` |

---

## DP-5: SSE 연결 관리 패턴

**구현 방식**: in-memory 딕셔너리 + asyncio.Queue

```
SSEManager:
  admin_connections: Dict[store_id, List[Queue]]
  table_connections: Dict[table_id, List[Queue]]
```

- 연결 시: Queue 생성 → 딕셔너리에 등록
- 이벤트 발생 시: 해당 store_id/table_id의 모든 Queue에 이벤트 push
- 연결 해제 시: 딕셔너리에서 제거
- Heartbeat: 30초 간격 ping 이벤트

---

## DP-6: 인증 미들웨어 패턴

JWT 토큰 검증을 Depends()로 구현합니다.

**엔드포인트별 인증 적용**:
| 엔드포인트 그룹 | 인증 | Depends |
|----------------|------|---------|
| POST /api/auth/* | 없음 (공개) | - |
| GET /api/stores/{id}/menus* | 테이블 또는 관리자 | `get_current_user()` |
| POST /api/orders, /api/calls | 테이블 | `get_current_table()` |
| 관리자 전용 API | 관리자 | `get_current_admin()` |
| SSE /api/sse/admin/* | 관리자 | query param token 검증 |
| SSE /api/sse/table/* | 테이블 | query param token 검증 |

---

## DP-7: 로깅 패턴

라우터 단위 수동 로깅을 적용합니다.

**로깅 위치**:
- 서비스 레이어: 비즈니스 이벤트 (주문 생성, 세션 종료, 호출 등)
- 에러 핸들러: 모든 에러 응답
- 인증: 로그인 성공/실패, 토큰 검증 실패

**로그 포맷**:
```
[2026-03-20T14:00:00+09:00] [INFO] [OrderService] 주문 생성 - store_id=xxx, table_id=xxx, order_id=xxx
```
