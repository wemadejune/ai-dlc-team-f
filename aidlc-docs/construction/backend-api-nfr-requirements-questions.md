# NFR Requirements Questions - Backend API

Backend API의 비기능 요구사항 및 기술 스택 결정을 위해 아래 질문에 답변해 주세요.
각 질문의 [Answer]: 태그 뒤에 선택한 옵션의 알파벳을 입력해 주세요.

---

## Question 1
API 응답 시간 목표는 어느 수준으로 설정하시겠습니까?

A) 일반 API 200ms 이내, 복잡한 조회 500ms 이내
B) 일반 API 500ms 이내, 복잡한 조회 1초 이내
C) 특별한 제약 없음 (MVP이므로 기능 우선)
D) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 2
데이터베이스 마이그레이션 도구로 무엇을 사용하시겠습니까?

A) Alembic (SQLAlchemy 기반, FastAPI와 자연스러운 통합)
B) 수동 SQL 스크립트 관리
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 3
API 문서화 방식은 어떻게 하시겠습니까?

A) FastAPI 내장 Swagger UI (자동 생성) 활용
B) 별도 API 문서 도구 (Postman, Stoplight 등) 사용
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 4
로깅 수준은 어떻게 설정하시겠습니까?

A) 기본 로깅 (에러, 주요 이벤트만)
B) 상세 로깅 (모든 API 요청/응답, 비즈니스 이벤트)
C) Other (please describe after [Answer]: tag below)

[Answer]: B

## Question 5
CORS(Cross-Origin Resource Sharing) 정책은 어떻게 설정하시겠습니까?

A) 개발 환경 전용 - 모든 origin 허용 (*)
B) 특정 origin만 허용 (프론트엔드 도메인 지정)
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 6
Python 버전은 어떤 것을 사용하시겠습니까?

A) Python 3.11
B) Python 3.12
C) Python 3.13
D) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 7
ORM으로 SQLAlchemy 사용 시 동기/비동기 방식은 어떻게 하시겠습니까?

A) 비동기 (asyncio + asyncpg) - SSE와 자연스러운 통합
B) 동기 (psycopg2) - 단순하고 안정적
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 8
이미지 업로드 파일 크기 제한은 어떻게 설정하시겠습니까?

A) 5MB
B) 10MB
C) 2MB
D) Other (please describe after [Answer]: tag below)

[Answer]: A