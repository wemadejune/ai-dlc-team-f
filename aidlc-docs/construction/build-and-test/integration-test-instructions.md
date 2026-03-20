# Integration Test Instructions - table-order-api

## Purpose
서비스 간 상호작용과 전체 비즈니스 플로우가 정상 동작하는지 검증합니다.

## Setup

```bash
cd table-order-api
docker-compose up -d db   # PostgreSQL 시작
source venv/bin/activate
```

## Test Scenarios

### Scenario 1: 매장 등록 → 테이블 설정 → 주문 플로우
1. `POST /api/auth/signup` - 매장 회원가입
2. `POST /api/auth/admin/login` - 관리자 로그인
3. `POST /api/stores/{id}/tables` - 테이블 등록
4. `POST /api/stores/{id}/categories` - 카테고리 생성
5. `POST /api/stores/{id}/menus` - 메뉴 등록
6. `POST /api/auth/table` - 테이블 인증
7. `POST /api/orders` - 주문 생성 (세션 자동 시작)
8. `GET /api/sessions/{id}/orders` - 주문 조회
9. `PATCH /api/order-items/{id}/status` - 항목 상태 변경
10. `POST /api/tables/{id}/end-session` - 이용 완료 (이력 이동)

**Expected**: 각 단계 정상 응답, 이용 완료 시 주문 이력 생성

### Scenario 2: 직원 호출 플로우
1. 테이블 인증 + 세션 시작 (Scenario 1의 1~7)
2. `POST /api/calls` - 직원 호출
3. `GET /api/stores/{id}/calls/pending` - 대기 호출 확인
4. `PATCH /api/calls/{id}/confirm` - 호출 확인
5. `POST /api/calls` - 중복 호출 시도 (확인 후이므로 성공)

**Expected**: 호출 생성/확인 정상, 중복 호출 차단

### Scenario 3: 테이블 이동 플로우
1. 테이블 2개 등록 + 테이블1에서 주문
2. `POST /api/tables/{t1}/move` - 테이블1 → 테이블2 이동
3. 테이블2에서 주문 조회 확인

**Expected**: 세션/주문/호출이 대상 테이블로 이동

### Scenario 4: 품절 처리 플로우
1. 메뉴 등록 + 주문 성공
2. `PATCH /api/menus/{id}/sold-out` - 품절 처리
3. 동일 메뉴 주문 시도

**Expected**: 품절 처리 후 주문 차단 (400 SOLD_OUT_ITEMS)

## Run Integration Tests

```bash
# API 서버 실행 (별도 터미널)
uvicorn app.main:app --port 8000

# curl 또는 httpie로 시나리오 수동 실행
# 또는 Swagger UI (http://localhost:8000/docs) 에서 테스트
```

## Cleanup

```bash
docker-compose down -v   # DB 데이터 포함 삭제
```
