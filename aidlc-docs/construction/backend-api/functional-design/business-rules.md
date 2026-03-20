# Business Rules - Backend API (table-order-api)

---

## BR-1: 인증 규칙

### BR-1.1: 관리자 로그인 시도 제한
- 동일 계정 5회 연속 실패 시 15분 잠금
- 잠금 중 로그인 시도 시 423 Locked + 남은 잠금 시간 반환
- 로그인 성공 시 실패 횟수 초기화

### BR-1.2: JWT 토큰 정책
- 관리자 토큰: 유효 기간 16시간
- 테이블 토큰: 유효 기간 없음 (무제한, 관리자가 테이블 재설정 시 무효화)
- 서명 알고리즘: HS256
- 토큰 블랙리스트: MVP에서 미구현

### BR-1.3: 비밀번호 정책
- bcrypt 해싱 (cost factor: 12)
- 평문 비밀번호 저장 금지

---

## BR-2: 주문 규칙

### BR-2.1: 품절 검증
- 주문 생성 시 모든 메뉴의 품절 여부 재검증 필수
- 1개라도 품절이면 주문 전체 차단
- 응답에 품절 메뉴 ID/이름 목록 포함

### BR-2.2: 주문 번호 생성
- 매장 내 당일 기준 순차 번호 (1부터 시작)
- 날짜 변경 시 리셋

### BR-2.3: 주문 삭제
- Soft Delete (is_deleted=TRUE)
- 삭제된 주문은 조회에서 제외
- 총 주문액 계산 시 삭제된 주문 제외

### BR-2.4: 주문 상태 관리
- 주문 항목(OrderItem) 상태: pending → preparing → completed (자유 변경 허용)
- 주문(Order) 전체 상태 자동 계산:
  - 모든 항목 completed → Order.status = 'completed'
  - 1개 이상 preparing, 나머지 pending/completed → Order.status = 'preparing'
  - 모든 항목 pending → Order.status = 'pending'

### BR-2.5: 주문 금액 계산
- total_amount = SUM(quantity × unit_price) for all items
- 단가/메뉴명은 주문 시점 스냅샷 (메뉴 가격 변경 영향 없음)

---

## BR-3: 세션 규칙

### BR-3.1: 세션 생명주기
- 시작: 테이블의 첫 주문 생성 시 자동 시작
- 종료: 관리자가 "이용 완료" 처리 시
- 테이블당 활성 세션은 최대 1개

### BR-3.2: 세션 종료 처리
1. 해당 세션의 주문(is_deleted=FALSE)을 OrderHistoryGroup/Item으로 이동
2. 원본 Order/OrderItem 삭제 (Hard Delete)
3. TableSession.status = 'ended'
4. Table.current_session_id = NULL

### BR-3.3: 세션 데이터 격리
- 고객은 현재 활성 세션의 주문만 조회 가능
- 이전 세션/종료된 세션의 주문은 고객에게 노출 안 됨

---

## BR-4: 테이블 규칙

### BR-4.1: 테이블 이동
- 대상 테이블에 활성 세션이 있으면 이동 차단 (400)
- 이동 시 세션, 주문, 호출 데이터의 table_id 일괄 변경
- 원본 테이블 리셋 (current_session_id = NULL)

### BR-4.2: 테이블 고유성
- 매장 내 테이블 번호 유니크 (store_id + table_number)

---

## BR-5: 메뉴 규칙

### BR-5.1: 카테고리 삭제
- 기본 카테고리(is_default=TRUE) 삭제 불가
- 삭제 시 소속 메뉴를 기본 카테고리("미분류")로 자동 이동

### BR-5.2: 메뉴 검증
- 필수 필드: name, price, category_id
- 가격: 0 이상 정수
- category_id: 존재하는 카테고리여야 함

### BR-5.3: 이미지 업로드
- 저장 경로: uploads/{store_id}/{uuid}.{ext}
- 허용 확장자: jpg, jpeg, png, gif, webp
- 최대 파일 크기: 5MB

### BR-5.4: 추천 메뉴
- is_recommended=TRUE인 메뉴만 추천 목록에 표시
- recommended_order로 추천 메뉴 내 순서 결정

---

## BR-6: 직원 호출 규칙

### BR-6.1: 중복 호출 방지
- 동일 테이블에서 pending 상태 호출이 있으면 신규 호출 차단

### BR-6.2: 호출 확인
- 확인 시 confirmed_at 기록
- 이미 확인된 호출 재확인 차단

### BR-6.3: 응대 소요 시간
- confirmed_at - called_at으로 계산 (조회 시 동적 계산)

---

## BR-7: SSE 규칙

### BR-7.1: 연결 관리
- in-memory 딕셔너리로 연결 관리
- heartbeat: 30초 간격
- 클라이언트 재연결: 3초 간격, 최대 10회

### BR-7.2: 이벤트 타입
| 이벤트 | 대상 | 트리거 |
|--------|------|--------|
| new_order | 관리자 | 주문 생성 |
| order_status | 관리자 | 항목 상태 변경 |
| staff_call | 관리자 | 직원 호출 생성 |
| call_confirmed | 고객(테이블) | 호출 확인 |

---

## BR-8: 에러 코드 정의

| HTTP Status | 코드 | 설명 |
|-------------|------|------|
| 400 | SOLD_OUT_ITEMS | 품절 메뉴 포함 (sold_out_menus 목록) |
| 400 | DUPLICATE_CALL | 이전 호출 미확인 상태에서 중복 호출 |
| 400 | ACTIVE_SESSION_EXISTS | 대상 테이블에 활성 세션 존재 (이동 불가) |
| 400 | NO_ACTIVE_SESSION | 활성 세션 없음 |
| 400 | DEFAULT_CATEGORY | 기본 카테고리 삭제/이름변경 불가 |
| 400 | ALREADY_DELETED | 이미 삭제된 주문 |
| 400 | ALREADY_CONFIRMED | 이미 확인된 호출 |
| 401 | INVALID_CREDENTIALS | 인증 실패 |
| 401 | TOKEN_EXPIRED | 토큰 만료 |
| 401 | INVALID_TOKEN | 유효하지 않은 토큰 |
| 404 | NOT_FOUND | 리소스 없음 |
| 409 | DUPLICATE_TABLE | 테이블 번호 중복 |
| 423 | ACCOUNT_LOCKED | 계정 잠금 (remaining_seconds 포함) |
