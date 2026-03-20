# Unit Test Instructions - table-order-frontend

## 현재 상태
- **Code Generation 방식**: Standard (TDD 미사용)
- **테스트 프레임워크**: 미설치 (Standard 방식으로 생성됨)

## 테스트 환경 구성

### 1. 테스트 의존성 설치
```bash
cd table-order-frontend
npm install -D vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event jsdom
```

### 2. Vitest 설정
`vite.config.ts`에 test 설정 추가:
```typescript
/// <reference types="vitest" />
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/test/setup.ts',
  },
})
```

### 3. Setup 파일 생성
`src/test/setup.ts`:
```typescript
import '@testing-library/jest-dom'
```

## 권장 테스트 케이스

### Redux Slices (우선순위: 높음)
| 테스트 | 설명 |
|--------|------|
| authSlice | 로그인/로그아웃 상태 변경, 토큰 저장 |
| cartSlice | 메뉴 추가/삭제, 수량 변경, 비우기, 총액 계산 |
| menuSlice | 메뉴 목록 로드, 카테고리 필터링 |
| orderSlice | 주문 생성, 주문 목록 로드, 상태 업데이트 |

### 컴포넌트 (우선순위: 중간)
| 테스트 | 설명 |
|--------|------|
| MenuPage | 메뉴 카드 렌더링, 품절 표시, 추천 메뉴 우선 표시 |
| CartPage | 장바구니 항목 표시, 수량 조절, 비우기 |
| DashboardPage | 테이블 그리드 렌더링, 주문 상태 표시 |

### API Client (우선순위: 중간)
| 테스트 | 설명 |
|--------|------|
| api/client | 요청 인터셉터 (토큰 첨부), 에러 핸들링 |

## 테스트 실행
```bash
# 전체 테스트
npx vitest run

# Watch 모드
npx vitest

# 커버리지
npx vitest run --coverage
```

## 현재 빌드 검증 결과
- **TypeScript 컴파일**: ✅ 에러 0건
- **Vite 빌드**: ✅ 성공
- **Unit Tests**: 📋 테스트 작성 필요 (Standard 방식)
