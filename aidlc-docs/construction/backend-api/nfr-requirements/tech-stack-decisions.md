# Tech Stack Decisions - Backend API (table-order-api)

---

## 핵심 기술 스택

| 영역 | 기술 | 버전 | 선택 근거 |
|------|------|------|-----------|
| 언어 | Python | 3.11 | 안정성, FastAPI 호환성 |
| 프레임워크 | FastAPI | latest | 비동기 지원, 자동 문서화, Pydantic 통합 |
| ORM | SQLAlchemy | 2.x | 비동기 지원, 타입 힌트, Alembic 통합 |
| DB 드라이버 | asyncpg | latest | 비동기 PostgreSQL 드라이버 |
| DB | PostgreSQL | 15+ | 관계형 데이터, JSON 지원, 안정성 |
| 마이그레이션 | Alembic | latest | SQLAlchemy 네이티브 통합 |

---

## 주요 라이브러리

| 라이브러리 | 용도 |
|-----------|------|
| uvicorn | ASGI 서버 |
| pydantic | 데이터 검증, 스키마 정의 |
| python-jose | JWT 토큰 생성/검증 |
| passlib[bcrypt] | 비밀번호 bcrypt 해싱 |
| python-multipart | 파일 업로드 처리 |
| sse-starlette | SSE 스트림 지원 |
| httpx | 비동기 HTTP 클라이언트 (테스트용) |

---

## 비동기 아키텍처 결정

**방식**: 전체 비동기 (asyncio)

**근거**:
- SSE 연결 관리에 비동기 필수
- asyncpg로 DB I/O 논블로킹 처리
- FastAPI의 비동기 라우터와 자연스러운 통합
- 단일 프로세스에서 다수 SSE 연결 효율적 처리

**구조**:
```
uvicorn (ASGI)
  └── FastAPI (async)
        ├── async Router → async Service → async SQLAlchemy (asyncpg)
        └── SSE Stream (sse-starlette)
```

---

## 설정 관리

| 항목 | 방식 |
|------|------|
| 환경 변수 | pydantic-settings (BaseSettings) |
| DB URL | DATABASE_URL 환경 변수 |
| JWT Secret | JWT_SECRET_KEY 환경 변수 |
| 파일 업로드 경로 | UPLOAD_DIR 환경 변수 (기본: ./uploads) |
| CORS Origin | CORS_ORIGINS 환경 변수 (기본: *) |

---

## Docker 구성

| 컨테이너 | 이미지 | 포트 |
|----------|--------|------|
| api | python:3.11-slim + FastAPI | 8000 |
| db | postgres:15 | 5432 |

**Volume**:
- `postgres_data`: PostgreSQL 데이터 영속화
- `upload_data`: 메뉴 이미지 파일 영속화
