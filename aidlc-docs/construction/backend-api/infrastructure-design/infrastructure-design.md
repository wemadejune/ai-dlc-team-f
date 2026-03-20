# Infrastructure Design - Backend API (table-order-api)

---

## 배포 환경

| 항목 | 값 |
|------|-----|
| 환경 | 로컬 Docker Compose |
| 용도 | 개발/데모 |
| 규모 | 1매장, 10테이블 이하 |

---

## 컨테이너 구성

| 서비스 | 이미지 | 포트 | 역할 |
|--------|--------|------|------|
| api | python:3.11-slim (커스텀) | 8000:8000 | FastAPI 백엔드 |
| db | postgres:15 | 5432:5432 | PostgreSQL 데이터베이스 |

---

## 인프라 매핑

| 논리 컴포넌트 | 인프라 서비스 | 설정 |
|---------------|-------------|------|
| FastAPI Application | api 컨테이너 | uvicorn, 포트 8000 |
| PostgreSQL | db 컨테이너 | 포트 5432 |
| 파일 저장소 (이미지) | Docker Volume (upload_data) | /app/uploads 마운트 |
| DB 데이터 영속화 | Docker Volume (postgres_data) | /var/lib/postgresql/data 마운트 |

---

## 네트워크

- Docker Compose 기본 네트워크 사용
- api → db: 서비스명으로 접근 (`db:5432`)
- 외부 접근: 호스트 `localhost:8000` (API), `localhost:5432` (DB)

---

## 환경 변수

| 변수 | 기본값 | 설명 |
|------|--------|------|
| DATABASE_URL | postgresql+asyncpg://postgres:postgres@db:5432/tableorder | DB 연결 문자열 |
| JWT_SECRET_KEY | (필수 설정) | JWT 서명 키 |
| UPLOAD_DIR | ./uploads | 이미지 저장 경로 |
| CORS_ORIGINS | * | 허용 Origin |
| POSTGRES_DB | tableorder | DB 이름 |
| POSTGRES_USER | postgres | DB 사용자 |
| POSTGRES_PASSWORD | postgres | DB 비밀번호 |

---

## 초기 데이터

- 시드 데이터 없음
- 회원가입 API (`POST /api/auth/signup`)로 매장 + 관리자 계정 생성
- 회원가입 시 기본 "미분류" 카테고리 자동 생성

---

## 코드 변경 반영

- `docker-compose build && docker-compose up` 으로 rebuild
- 핫 리로드 미사용
