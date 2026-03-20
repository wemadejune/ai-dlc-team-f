# Functional Design Questions - Backend API

Backend API의 상세 비즈니스 로직 설계를 위해 아래 질문에 답변해 주세요.
각 질문의 [Answer]: 태그 뒤에 선택한 옵션의 알파벳을 입력해 주세요.

---

## Question 1
주문 생성 시 품절 메뉴가 발견되면 어떻게 처리하시겠습니까?

A) 품절 메뉴만 제외하고 나머지 메뉴로 주문 진행 (부분 주문 허용)
B) 주문 전체를 차단하고 품절 메뉴 목록을 반환 (전체 차단)
C) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 2
로그인 시도 제한 정책은 어떻게 설정하시겠습니까?

A) 5회 실패 시 15분 잠금
B) 10회 실패 시 30분 잠금
C) 3회 실패 시 5분 잠금
D) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 3
테이블 태블릿 인증 토큰의 유효 기간은 어떻게 설정하시겠습니까?

A) 관리자 세션과 동일하게 16시간
B) 24시간 (하루 영업 기준)
C) 무제한 (관리자가 수동으로 리셋할 때까지)
D) Other (please describe after [Answer]: tag below)

[Answer]: C

## Question 4
주문 삭제 시 관련 데이터 처리 방식은 어떻게 하시겠습니까?

A) Hard Delete - 주문 및 주문 항목을 DB에서 완전 삭제
B) Soft Delete - 삭제 플래그만 설정하고 데이터는 보존
C) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 5
세션 종료(이용 완료) 시 주문 이력 보관 방식은 어떻게 하시겠습니까?

A) 별도 order_history 테이블로 데이터 이동 (원본 삭제)
B) 기존 orders 테이블에 유지하되 세션 상태로 필터링
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 6
SSE 연결이 끊어졌을 때 재연결 전략은 어떻게 하시겠습니까?

A) 클라이언트 자동 재연결 (3초 간격, 최대 10회)
B) 클라이언트 자동 재연결 (5초 간격, 무제한)
C) 수동 새로고침으로만 재연결
D) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 7
카테고리 삭제 시 해당 카테고리에 속한 메뉴는 어떻게 처리하시겠습니까?

A) 카테고리에 메뉴가 있으면 삭제 차단 (메뉴 먼저 이동/삭제 필요)
B) 카테고리 삭제 시 소속 메뉴도 함께 삭제
C) 카테고리 삭제 시 소속 메뉴를 "미분류" 카테고리로 이동
D) Other (please describe after [Answer]: tag below)

[Answer]: C

## Question 8
테이블 이동 시 대상 테이블에 이미 활성 세션이 있으면 어떻게 처리하시겠습니까?

A) 이동 차단 (대상 테이블의 세션을 먼저 종료해야 함)
B) 대상 테이블의 기존 세션을 자동 종료 후 이동
C) 두 테이블의 세션을 병합
D) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 9
주문 항목(메뉴) 상태 변경 순서에 제약을 두시겠습니까?

A) 순서 강제: 대기중 → 준비중 → 완료 (역방향 불가)
B) 자유 변경: 어떤 상태에서든 다른 상태로 변경 가능
C) 부분 제약: 완료 → 대기중만 불가, 나머지는 자유
D) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 10
매장(Store) 데이터는 어떻게 초기 설정하시겠습니까?

A) 시드 데이터로 사전 등록 (DB 마이그레이션 시 기본 매장 1개 생성)
B) 관리자 회원가입 API를 통해 매장과 관리자 계정 동시 생성
C) 별도 슈퍼 관리자 화면에서 매장 등록
D) Other (please describe after [Answer]: tag below)

[Answer]: B
