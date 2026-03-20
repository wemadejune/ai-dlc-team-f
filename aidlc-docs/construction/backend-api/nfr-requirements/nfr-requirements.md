# NFR Requirements - Backend API (table-order-api)

---

## NFR-1: 성능 (Performance)

### NFR-1.1: API 응답 시간
| 구분 | 목표 | 비고 |
|------|------|------|
| 일반 API (CRUD) | 200ms 이내 | 단일 테이블 조회/생성/수정/삭제 |
| 복잡한 조회 API | 500ms 이내 | 주문 이력 조회, 대시보드 데이터 등 |
| SSE 이벤트 전달 | 2초 이내 | 주문 생성 → 관리자 대시보드 표시 |

### NFR-1.2: 동시 접속
| 항목 | 목표 |
|------|------|
| 동시 SSE 연결 | 최대 20개 (관리자 + 테이블 10개) |
| 동시 API 요청 | 소규모 (1매장, 10테이블 기준) |

### NFR-1.3: 데이터베이스 성능
- 인덱스 설계로 주요 조회 쿼리 최적화
- 비동기 DB 드라이버(asyncpg) 사용으로 I/O 블로킹 방지
- 커넥션 풀 설정 (min: 2, max: 10)

---

## NFR-2: 보안 (Security)

### NFR-2.1: 인증/인가
| 항목 | 방식 |
|------|------|
| 관리자 인증 | JWT (HS256, 16시간 만료) |
| 테이블 인증 | JWT (HS256, 만료 없음) |
| 비밀번호 저장 | bcrypt (cost factor: 12) |
| 로그인 제한 | 5회 실패 시 15분 잠금 |

### NFR-2.2: API 보안
- JWT 토큰 검증 미들웨어 (모든 보호 엔드포인트)
- CORS: 개발 환경 모든 origin 허용 (*)
- 입력 데이터 검증 (Pydantic 스키마)
- SQL Injection 방지 (SQLAlchemy ORM 사용)

### NFR-2.3: 파일 업로드 보안
- 최대 파일 크기: 5MB
- 허용 확장자: jpg, jpeg, png, gif, webp
- 파일명 UUID 변환 (원본 파일명 미사용)

---

## NFR-3: 가용성 (Availability)

### NFR-3.1: 서비스 가용성
- MVP 수준: 단일 인스턴스 운영
- Docker Compose 기반 로컬 배포
- 서비스 재시작 시 SSE 연결 자동 재연결 (클라이언트 측 3초 간격, 최대 10회)

### NFR-3.2: 데이터 영속성
- PostgreSQL 데이터 Docker Volume으로 영속화
- 이미지 파일 Docker Volume으로 영속화

---

## NFR-4: 확장성 (Scalability)

- MVP 단계에서는 수직 확장만 고려 (단일 인스턴스)
- 1개 매장, 테이블 10개 이하 규모
- SSE 연결 in-memory 관리 (단일 프로세스)

---

## NFR-5: 유지보수성 (Maintainability)

### NFR-5.1: 코드 구조
- 계층 분리: Router → Service → Model
- Pydantic 스키마로 입출력 타입 명시
- 서비스 간 의존성 최소화

### NFR-5.2: 로깅
- 상세 로깅: 모든 API 요청/응답, 비즈니스 이벤트
- 구조화된 로그 포맷 (timestamp, level, module, message)
- 로그 레벨: DEBUG, INFO, WARNING, ERROR

### NFR-5.3: API 문서화
- FastAPI 내장 Swagger UI 자동 생성 (/docs)
- ReDoc 자동 생성 (/redoc)
- Pydantic 스키마 기반 자동 문서화

### NFR-5.4: 데이터베이스 마이그레이션
- Alembic 사용
- 버전 관리된 마이그레이션 스크립트
- 자동 마이그레이션 생성 (autogenerate)
