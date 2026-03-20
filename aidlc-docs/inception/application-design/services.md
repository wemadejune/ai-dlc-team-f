# 서비스 정의

---

## API 엔드포인트 구조

### 인증 API
| Method | Path | Service | 설명 |
|--------|------|---------|------|
| POST | /api/auth/admin/login | AuthService | 관리자 로그인 |
| POST | /api/auth/admin/logout | AuthService | 관리자 로그아웃 |
| POST | /api/auth/table | AuthService | 테이블 태블릿 인증 |

### 메뉴 API
| Method | Path | Service | 설명 |
|--------|------|---------|------|
| GET | /api/stores/{store_id}/categories | MenuService | 카테고리 목록 조회 |
| POST | /api/stores/{store_id}/categories | MenuService | 카테고리 등록 |
| PUT | /api/categories/{category_id} | MenuService | 카테고리 수정 |
| DELETE | /api/categories/{category_id} | MenuService | 카테고리 삭제 |
| GET | /api/stores/{store_id}/menus | MenuService | 메뉴 조회 |
| GET | /api/stores/{store_id}/menus/recommended | MenuService | 추천 메뉴 조회 |
| POST | /api/stores/{store_id}/menus | MenuService | 메뉴 등록 |
| PUT | /api/menus/{menu_id} | MenuService | 메뉴 수정 |
| DELETE | /api/menus/{menu_id} | MenuService | 메뉴 삭제 |
| PATCH | /api/menus/{menu_id}/recommended | MenuService | 추천 설정 |
| PATCH | /api/menus/{menu_id}/display-order | MenuService | 노출 순서 |
| PATCH | /api/menus/{menu_id}/sold-out | MenuService | 품절 처리 |
| POST | /api/menus/{menu_id}/image | MenuService | 이미지 업로드 |

### 주문 API
| Method | Path | Service | 설명 |
|--------|------|---------|------|
| POST | /api/orders | OrderService | 주문 생성 |
| DELETE | /api/orders/{order_id} | OrderService | 주문 삭제 |
| GET | /api/sessions/{session_id}/orders | OrderService | 현재 세션 주문 조회 |
| GET | /api/tables/{table_id}/order-history | OrderService | 과거 주문 이력 |
| PATCH | /api/order-items/{item_id}/status | OrderService | 항목 상태 변경 |

### 테이블 API
| Method | Path | Service | 설명 |
|--------|------|---------|------|
| GET | /api/stores/{store_id}/tables | TableService | 테이블 목록 |
| POST | /api/stores/{store_id}/tables | TableService | 테이블 설정 |
| POST | /api/tables/{table_id}/end-session | TableService | 이용 완료 |
| POST | /api/tables/{table_id}/move | TableService | 테이블 이동 |

### 직원 호출 API
| Method | Path | Service | 설명 |
|--------|------|---------|------|
| POST | /api/calls | CallService | 직원 호출 |
| PATCH | /api/calls/{call_id}/confirm | CallService | 호출 확인 |
| GET | /api/stores/{store_id}/calls/pending | CallService | 대기 호출 목록 |
| GET | /api/stores/{store_id}/calls/history | CallService | 호출 이력 |

### SSE API
| Method | Path | Service | 설명 |
|--------|------|---------|------|
| GET | /api/sse/admin/{store_id} | SSEService | 관리자 SSE 연결 |
| GET | /api/sse/table/{table_id} | SSEService | 테이블 SSE 연결 |

---

## 서비스 오케스트레이션 패턴

### 주문 생성 플로우
```
Customer App → POST /api/orders
  → OrderService.create_order()
    → MenuService.check_sold_out() (품절 재검증)
    → [품절 있으면] 에러 반환 (품절 메뉴 목록)
    → [품절 없으면] 주문 저장
    → TableService.start_session() (첫 주문이면 세션 시작)
    → SSEService.emit_new_order() (관리자에게 실시간 알림)
  → 주문 번호 반환
```

### 테이블 이용 완료 플로우
```
Admin App → POST /api/tables/{id}/end-session
  → API Router 오케스트레이션:
    → OrderService.archive_session_orders() (주문 이력 이동)
    → TableService.end_session() (테이블 리셋)
```

### 직원 호출 플로우
```
Customer App → POST /api/calls
  → CallService.create_call()
    → CallService.check_duplicate() (중복 확인)
    → 호출 저장
    → SSEService.emit_staff_call() (관리자에게 알림)

Admin App → PATCH /api/calls/{id}/confirm
  → CallService.confirm_call()
    → 확인 시각 기록
    → SSEService.emit_call_confirmed() (고객에게 알림)
```

### 테이블 이동 플로우
```
Admin App → POST /api/tables/{id}/move
  → TableService.move_table()
    → 세션/주문 데이터를 새 테이블로 이전
    → 기존 테이블 리셋
```
