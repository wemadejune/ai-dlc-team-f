# Deployment Architecture - Backend API (table-order-api)

---

## 배포 아키텍처 다이어그램

```
+--------------------------------------------------+
|              Docker Compose (localhost)            |
|                                                  |
|  +-----------------+     +-----------------+     |
|  |   api           |     |   db            |     |
|  |   (FastAPI)     |---->|   (PostgreSQL)  |     |
|  |   :8000         |     |   :5432         |     |
|  +--------+--------+     +--------+--------+     |
|           |                        |              |
|     +-----v-----+          +------v------+       |
|     | upload_data|          | postgres_data|      |
|     | (Volume)   |          | (Volume)     |      |
|     +-----------+          +-------------+       |
+--------------------------------------------------+
        |
        v
  localhost:8000 (API)
  localhost:5432 (DB)
```

---

## Docker Compose 설계

```yaml
# docker-compose.yml 구조 (설계)
version: "3.8"

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: tableorder
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@db:5432/tableorder
      JWT_SECRET_KEY: ${JWT_SECRET_KEY:-dev-secret-key-change-in-production}
      UPLOAD_DIR: /app/uploads
      CORS_ORIGINS: "*"
    volumes:
      - upload_data:/app/uploads
    depends_on:
      - db

volumes:
  postgres_data:
  upload_data:
```

---

## Dockerfile 설계

```dockerfile
# Dockerfile 구조 (설계)
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/uploads

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 실행 순서

1. `docker-compose up -d db` → PostgreSQL 시작
2. `docker-compose up -d api` → FastAPI 시작 (DB 연결 대기)
3. Alembic 마이그레이션 실행 (`docker-compose exec api alembic upgrade head`)
4. 회원가입 API로 매장/관리자 생성
5. 서비스 이용 시작

---

## 프론트엔드 연동 (향후)

| 서비스 | 포트 | 비고 |
|--------|------|------|
| Backend API | 8000 | 현재 유닛 |
| Customer Frontend | 3000 (예정) | Unit 2 |
| Admin Frontend | 3001 (예정) | Unit 3 |

- 프론트엔드는 각각 별도 docker-compose 또는 통합 compose로 구성 예정
- API 접근: `http://localhost:8000`
