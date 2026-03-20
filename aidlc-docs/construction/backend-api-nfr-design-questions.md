# NFR Design Questions - Backend API

Backend API의 NFR 설계 패턴 결정을 위해 아래 질문에 답변해 주세요.
각 질문의 [Answer]: 태그 뒤에 선택한 옵션의 알파벳을 입력해 주세요.

---

## Question 1
에러 응답 형식은 어떤 구조를 사용하시겠습니까?

A) 통일된 JSON 형식 ({"error_code": "...", "message": "...", "detail": {...}})
B) HTTP 상태 코드만 사용하고 본문은 자유 형식
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 2
API 요청/응답 로깅에 미들웨어 패턴을 사용하시겠습니까?

A) 글로벌 미들웨어로 모든 요청/응답 자동 로깅
B) 각 라우터에서 필요한 곳만 수동 로깅
C) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 3
의존성 주입(Dependency Injection) 패턴은 어떻게 적용하시겠습니까?

A) FastAPI의 Depends()를 활용한 DI (DB 세션, 인증 정보 등)
B) 서비스 클래스를 직접 인스턴스화
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 4
DB 트랜잭션 관리 패턴은 어떻게 적용하시겠습니까?

A) 요청 단위 트랜잭션 (미들웨어에서 자동 commit/rollback)
B) 서비스 메서드 단위 트랜잭션 (명시적 commit/rollback)
C) Other (please describe after [Answer]: tag below)

[Answer]: A
