# Unit of Work 의존성

## 의존성 매트릭스

| 유닛 | 의존 대상 | 관계 |
|------|-----------|------|
| Customer Frontend | Backend API | REST API 호출, SSE 수신 |
| Admin Frontend | Backend API | REST API 호출, SSE 수신 |
| Backend API | PostgreSQL | 데이터 저장/조회 |

## 의존성 방향

```
+---------------------+     +---------------------+
| Customer Frontend   |---->|                     |
| (table-order-       |     |                     |
|  customer)          |     |   Backend API       |
+---------------------+     |   (table-order-api) |----> PostgreSQL
                             |                     |
+---------------------+     |                     |
| Admin Frontend      |---->|                     |
| (table-order-admin) |     +---------------------+
+---------------------+
```

- 모든 의존성 단방향
- 프론트엔드 간 직접 의존성 없음
- Backend API가 유일한 데이터 접근 계층

## 개발 의존성

| 순서 | 유닛 | 선행 조건 | 병렬 가능 |
|------|------|-----------|-----------|
| 1 | Backend API | 없음 | - |
| 2 | Customer Frontend | Backend API | Unit 3과 병렬 |
| 3 | Admin Frontend | Backend API | Unit 2와 병렬 |
