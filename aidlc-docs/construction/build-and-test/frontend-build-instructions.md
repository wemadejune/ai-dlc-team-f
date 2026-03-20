# Build Instructions - table-order-frontend

## Prerequisites
- **Runtime**: Node.js 18+
- **Package Manager**: npm
- **Build Tool**: Vite 5
- **Backend**: table-order-api 실행 중 (http://localhost:8000)

## Build Steps

### 1. Install Dependencies
```bash
cd table-order-frontend
npm install
```

### 2. Configure Environment
```bash
cp .env.example .env
# .env 파일에서 VITE_API_URL 확인 (기본: http://localhost:8000)
```

### 3. Development Server
```bash
npm run dev
# http://localhost:5173 에서 접근
# 고객용: http://localhost:5173/customer
# 관리자용: http://localhost:5173/admin
```

### 4. Production Build
```bash
npm run build
```
- 빌드 결과: `dist/` 디렉토리
- TypeScript 컴파일 + Vite 번들링

### 5. Preview Production Build
```bash
npm run preview
# http://localhost:4173 에서 접근
```

## Environment Variables

| 변수 | 설명 | 기본값 |
|------|------|--------|
| VITE_API_URL | Backend API URL | http://localhost:8000 |

## Verify Build Success
- `npm run build` 종료 코드 0
- `dist/` 디렉토리에 `index.html`, `assets/` 생성 확인
- TypeScript 에러 0건

## Troubleshooting

### npm install 실패
- Node.js 18+ 버전 확인: `node -v`
- npm 캐시 정리: `npm cache clean --force && rm -rf node_modules && npm install`

### TypeScript 컴파일 에러
- `npx tsc --noEmit`으로 에러 위치 확인
- `tsconfig.json`의 `strict: true` 설정 확인

### Vite proxy 연결 실패
- Backend API 실행 여부 확인: `curl http://localhost:8000/health`
- `vite.config.ts`의 proxy 설정 확인
