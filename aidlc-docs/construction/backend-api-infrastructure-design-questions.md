# Infrastructure Design Questions - Backend API

로컬 Docker Compose 배포 환경의 세부 설정을 위해 아래 질문에 답변해 주세요.
각 질문의 [Answer]: 태그 뒤에 선택한 옵션의 알파벳을 입력해 주세요.

---

## Question 1
Docker Compose에서 Backend API의 포트 매핑은 어떻게 하시겠습니까?

A) 8000:8000 (호스트:컨테이너 동일)
B) 3000:8000 (호스트 3000 → 컨테이너 8000)
C) Other (please describe after [Answer]: tag below)

[Answer]: A

## Question 2
PostgreSQL 초기 데이터(시드 데이터)는 어떻게 투입하시겠습니까?

A) Alembic 마이그레이션 후 별도 시드 스크립트 실행
B) docker-compose 실행 시 init SQL 자동 실행
C) 회원가입 API로 수동 생성 (시드 불필요)
D) Other (please describe after [Answer]: tag below)

[Answer]: C

## Question 3
개발 시 코드 변경 반영 방식은 어떻게 하시겠습니까?

A) Docker Volume 마운트 + uvicorn --reload (핫 리로드)
B) 코드 변경 시 docker-compose rebuild
C) Other (please describe after [Answer]: tag below)

[Answer]: B
