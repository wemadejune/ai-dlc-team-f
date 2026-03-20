# Logical Components - Backend API (table-order-api)

---

## 시스템 논리 구조

```
+----------------------------------------------------------+
|                    FastAPI Application                     |
|                                                          |
|  +------------------+  +-----------------------------+   |
|  | Middleware        |  | Exception Handler           |   |
|  | - CORS            |  | - AppException → JSON       |   |
|  +------------------+  +-----------------------------+   |
|                                                          |
|  +--------------------------------------------------+   |
|  | Routers                                           |   |
|  | auth | menu | order | table | call | sse          |   |
|  +--------------------------------------------------+   |
|           |  Depends()                                   |
|  +--------------------------------------------------+   |
|  | Dependencies                                      |   |
|  | get_db | get_current_admin | get_current_table    |   |
|  +--------------------------------------------------+   |
|           |                                              |
|  +--------------------------------------------------+   |
|  | Services                                          |   |
|  | AuthService | TableService | MenuService          |   |
|  | OrderService | CallService | SSEManager           |   |
|  +--------------------------------------------------+   |
|           |                                              |
|  +--------------------------------------------------+   |
|  | Models (SQLAlchemy ORM)                           |   |
|  | Store | AdminUser | Table | TableSession          |   |
|  | Category | Menu | Order | OrderItem               |   |
|  | OrderHistoryGroup | OrderHistoryItem | StaffCall   |   |
|  +--------------------------------------------------+   |
|           |                                              |
+----------------------------------------------------------+
            |
    +-------v--------+       +------------------+
    |  PostgreSQL     |       |  File System     |
    |  (asyncpg)      |       |  (uploads/)      |
    +----------------+       +------------------+
```

---

## LC-1: Application Core

| 컴포넌트 | 파일 | 책임 |
|----------|------|------|
| main.py | `app/main.py` | FastAPI 앱 생성, 라우터 등록, 미들웨어 설정, exception handler 등록 |
| config.py | `app/config.py` | pydantic-settings 기반 환경 변수 로드 |
| database.py | `app/database.py` | async engine, async sessionmaker, get_db 의존성 |

---

## LC-2: Dependencies (의존성 주입)

| 컴포넌트 | 파일 | 책임 |
|----------|------|------|
| get_db | `app/dependencies.py` | 비동기 DB 세션 생성/해제 (요청 단위 트랜잭션) |
| get_current_admin | `app/dependencies.py` | JWT → 관리자 인증 정보 추출 |
| get_current_table | `app/dependencies.py` | JWT → 테이블 인증 정보 추출 |

---

## LC-3: Exception Handling

| 컴포넌트 | 파일 | 책임 |
|----------|------|------|
| AppException | `app/exceptions.py` | 커스텀 예외 클래스 (error_code, message, detail) |
| exception_handler | `app/main.py` | AppException → 통일 JSON 응답 변환 |

---

## LC-4: SSE Manager

| 컴포넌트 | 파일 | 책임 |
|----------|------|------|
| SSEManager | `app/services/sse_service.py` | in-memory 연결 관리, 이벤트 브로드캐스트 |

**내부 구조**:
- `admin_connections`: `Dict[str, List[asyncio.Queue]]` (store_id → Queue 목록)
- `table_connections`: `Dict[str, List[asyncio.Queue]]` (table_id → Queue 목록)
- `connect()`: Queue 생성 및 등록
- `disconnect()`: Queue 제거
- `emit()`: 대상 Queue들에 이벤트 push

---

## LC-5: File Storage

| 컴포넌트 | 파일 | 책임 |
|----------|------|------|
| 이미지 저장 | `app/services/menu_service.py` | 파일 저장 (uploads/{store_id}/{uuid}.{ext}) |
| 정적 파일 서빙 | `app/main.py` | StaticFiles 마운트 (/uploads) |

---

## 최종 디렉토리 구조

```
table-order-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 앱, 미들웨어, exception handler
│   ├── config.py             # 환경 변수 설정 (pydantic-settings)
│   ├── database.py           # async engine, sessionmaker
│   ├── dependencies.py       # get_db, get_current_admin, get_current_table
│   ├── exceptions.py         # AppException 커스텀 예외
│   ├── models/
│   │   ├── __init__.py
│   │   ├── store.py
│   │   ├── admin_user.py
│   │   ├── table.py
│   │   ├── table_session.py
│   │   ├── category.py
│   │   ├── menu.py
│   │   ├── order.py
│   │   ├── order_item.py
│   │   ├── order_history.py
│   │   └── staff_call.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── table.py
│   │   ├── menu.py
│   │   ├── order.py
│   │   ├── call.py
│   │   └── common.py         # ErrorResponse 등 공통 스키마
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── menu.py
│   │   ├── order.py
│   │   ├── table.py
│   │   ├── call.py
│   │   └── sse.py
│   └── services/
│       ├── __init__.py
│       ├── auth_service.py
│       ├── table_service.py
│       ├── menu_service.py
│       ├── order_service.py
│       ├── call_service.py
│       └── sse_service.py    # SSEManager
├── migrations/
│   ├── env.py
│   ├── versions/
│   └── alembic.ini
├── uploads/                   # 메뉴 이미지 저장
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```
