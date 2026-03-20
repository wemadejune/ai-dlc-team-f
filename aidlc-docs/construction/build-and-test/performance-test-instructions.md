# Performance Test Instructions - table-order-api

## Performance Requirements (NFR)
- **응답 시간**: 95th percentile < 500ms
- **동시 접속**: 50 테이블 동시 주문 처리
- **처리량**: 100 req/s 이상

## Setup

```bash
# 서비스 실행
docker-compose up -d

# k6 설치 (macOS)
brew install k6
```

## Load Test Script

`load-test.js` 파일 생성:

```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 20 },
    { duration: '1m', target: 50 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function () {
  const res = http.get('http://localhost:8000/health');
  check(res, { 'status 200': (r) => r.status === 200 });
  sleep(1);
}
```

## Run

```bash
k6 run load-test.js
```

## Analyze Results
- p95 응답 시간 < 500ms 확인
- 에러율 < 1% 확인
- 병목 발생 시 DB 쿼리 최적화 또는 커넥션 풀 조정
