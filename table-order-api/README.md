# Table Order API

테이블 주문 시스템 Backend API - FastAPI + PostgreSQL

## 기술 스택
- Python 3.11+ / FastAPI
- PostgreSQL 15 + SQLAlchemy (async)
- JWT 인증 (python-jose + bcrypt)
- SSE (Server-Sent Events) 실시간 알림
- Docker Compose

## 빠른 시작

```bash
# Docker Compose로 실행
docker-compose up --build

# API 접속: http://localhost:8000
# API 문서: http://localhost:8000/docs
# 헬스체크: http://localhost:8000/health
```

## 로컬 개발

```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# 환경변수 설정
cp .env.example .env
# .env 파일에서 DATABASE_URL 등 수정

# 서버 실행
uvicorn app.main:app --reload --port 8000
```

## 테스트

```bash
source venv/bin/activate
python -m pytest -v
```

## API 엔드포인트

### Auth
- `POST /api/auth/signup` - 매장 회원가입
- `POST /api/auth/admin/login` - 관리자 로그인
- `POST /api/auth/admin/logout` - 관리자 로그아웃
- `POST /api/auth/table` - 테이블 인증

### Table
- `GET /api/stores/{store_id}/tables` - 테이블 목록
- `POST /api/stores/{store_id}/tables` - 테이블 등록
- `POST /api/tables/{table_id}/end-session` - 이용 완료
- `POST /api/tables/{table_id}/move` - 테이블 이동

### Menu
- `GET /api/stores/{store_id}/categories` - 카테고리 목록
- `POST /api/stores/{store_id}/categories` - 카테고리 생성
- `PUT /api/categories/{id}` - 카테고리 수정
- `DELETE /api/categories/{id}` - 카테고리 삭제
- `GET /api/stores/{store_id}/menus` - 메뉴 목록
- `POST /api/stores/{store_id}/menus` - 메뉴 생성
- `PUT /api/menus/{id}` - 메뉴 수정
- `DELETE /api/menus/{id}` - 메뉴 삭제
- `PATCH /api/menus/{id}/sold-out` - 품절 처리
- `PATCH /api/menus/{id}/recommended` - 추천 설정
- `POST /api/menus/{id}/image` - 이미지 업로드

### Order
- `POST /api/orders` - 주문 생성
- `DELETE /api/orders/{id}` - 주문 삭제
- `GET /api/sessions/{id}/orders` - 세션 주문 조회
- `GET /api/tables/{id}/order-history` - 주문 이력
- `PATCH /api/order-items/{id}/status` - 항목 상태 변경

### Call
- `POST /api/calls` - 직원 호출
- `PATCH /api/calls/{id}/confirm` - 호출 확인
- `GET /api/stores/{id}/calls/pending` - 대기 호출
- `GET /api/stores/{id}/calls/history` - 호출 이력

### SSE
- `GET /api/sse/admin/{store_id}` - 관리자 실시간 알림
- `GET /api/sse/table/{table_id}` - 테이블 실시간 알림

## 환경변수

| 변수 | 설명 | 기본값 |
|------|------|--------|
| DATABASE_URL | PostgreSQL 연결 URL | postgresql+asyncpg://postgres:postgres@db:5432/tableorder |
| JWT_SECRET_KEY | JWT 서명 키 | dev-secret-key-change-in-production |
| UPLOAD_DIR | 이미지 업로드 경로 | ./uploads |
| CORS_ORIGINS | CORS 허용 도메인 | * |
