# Unit Test Execution - table-order-api

## TDD Status
TDD 방식으로 코드 생성 완료. 모든 unit test는 Code Generation 단계에서 실행 및 통과됨.

## Run Unit Tests

```bash
cd table-order-api
source venv/bin/activate
python -m pytest -v
```

## Expected Results
- **Total**: 47 tests
- **Passed**: 47
- **Failed**: 0

## Test Files

| 파일 | 테스트 수 | 대상 |
|------|-----------|------|
| test_auth_service.py | 8 | AuthService (signup, login, lockout, table_auth) |
| test_table_service.py | 9 | TableService (setup, session, move, get_tables) |
| test_menu_service.py | 6 | MenuService (category CRUD, menu CRUD, sold_out) |
| test_order_service.py | 8 | OrderService (create, delete, query, status, archive) |
| test_call_service.py | 5 | CallService (create, confirm, pending) |
| test_sse_service.py | 3 | SSEManager (emit events) |
| test_api.py | 8 | API Layer (auth, order, call, middleware) |

## Test Coverage by Service

- **AuthService**: TC-AUTH-001~007 (회원가입, 로그인, 잠금, 테이블 인증)
- **TableService**: TC-TABLE-001~008 (테이블 생성, 세션, 이동)
- **MenuService**: TC-MENU-001~006 (카테고리, 메뉴, 품절)
- **OrderService**: TC-ORDER-001~008 (주문 생성/삭제/조회/상태/이력)
- **CallService**: TC-CALL-001~004 (호출 생성/확인/중복)
- **SSEManager**: TC-SSE-001~002 (이벤트 전송)
- **API Layer**: TC-API-001~011 (엔드포인트 + 인증 미들웨어)

## Fix Failing Tests
테스트 실패 시:
1. `python -m pytest -v --tb=long` 으로 상세 에러 확인
2. 실패 테스트만 재실행: `python -m pytest tests/test_xxx.py::TestClass::test_method -v`
3. 코드 수정 후 전체 재실행
