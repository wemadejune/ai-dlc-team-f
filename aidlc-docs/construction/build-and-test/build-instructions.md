# Build Instructions - table-order-api

## Prerequisites
- **Runtime**: Python 3.11+
- **Database**: PostgreSQL 15
- **Container**: Docker & Docker Compose
- **Dependencies**: requirements.txt 참조

## Option 1: Docker Compose (권장)

```bash
cd table-order-api

# 빌드 및 실행
docker-compose up --build

# 백그라운드 실행
docker-compose up --build -d
```

- API: http://localhost:8000
- API 문서: http://localhost:8000/docs
- 헬스체크: http://localhost:8000/health

## Option 2: 로컬 개발

```bash
cd table-order-api

# 가상환경 생성
python -m venv venv
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# 환경변수 설정
cp .env.example .env
# .env에서 DATABASE_URL을 로컬 PostgreSQL로 수정

# DB 마이그레이션 (PostgreSQL 실행 필요)
alembic upgrade head

# 서버 실행
uvicorn app.main:app --reload --port 8000
```

## 환경변수

| 변수 | 설명 | 기본값 |
|------|------|--------|
| DATABASE_URL | PostgreSQL 연결 | postgresql+asyncpg://postgres:postgres@db:5432/tableorder |
| JWT_SECRET_KEY | JWT 서명 키 | dev-secret-key-change-in-production |
| UPLOAD_DIR | 이미지 업로드 경로 | ./uploads |
| CORS_ORIGINS | CORS 허용 도메인 | * |

## Verify Build Success
- `GET /health` → `{"status": "ok"}` 응답 확인
- `GET /docs` → Swagger UI 접근 확인

## Troubleshooting

### asyncpg 설치 실패
- macOS: `brew install postgresql` 후 재시도
- Linux: `apt-get install libpq-dev` 후 재시도

### DB 연결 실패
- PostgreSQL 실행 여부 확인
- DATABASE_URL 환경변수 확인
- Docker Compose 사용 시 `docker-compose up db` 먼저 실행
