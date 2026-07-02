# Shopping Mall Agent

Phase 1은 Agent 없이도 끝까지 동작하는 미니 쇼핑몰 MVP입니다.

## 실행

Git Bash 또는 WSL:

```bash
bash scripts/dev.sh
```

`scripts/dev.sh`는 다음 작업을 자동으로 처리합니다.

- `.venv`가 없으면 생성
- `.venv`에 `requirements.txt` 설치
- 백엔드 API 서버 실행: `http://127.0.0.1:8000`
- 프론트 정적 서버 실행: `http://127.0.0.1:5173`

브라우저에서는 아래 둘 중 하나를 열면 됩니다.

- `http://localhost:8000`
- `http://localhost:5173`

사용할 Python을 지정하려면:

```bash
PYTHON_BIN=python3 bash scripts/dev.sh
```

## PowerShell 수동 실행

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --port 8000
```

## Supabase(Postgres) 연결

기본값은 로컬 SQLite 파일(`backend/shopping_mall.db`)입니다. `DATABASE_URL` 환경 변수를 설정하면 코드 변경 없이 Supabase가 제공하는 Postgres에 연결됩니다.

1. Supabase 프로젝트 대시보드 **상단의 "Connect" 버튼**을 클릭한다 (예전 문서에 나오는 Project Settings → Database 안이 아니라 상단 바에 있다).
2. 뜨는 모달에서 탭이 3개 보인다: **Direct connection / Session pooler / Transaction pooler**.
   - **Session pooler**(포트 5432, `aws-<region>.pooler.supabase.com`)를 쓴다. Render처럼 계속 떠있는 일반 서버 + 보통의 IPv4 네트워크 조합에는 이게 맞다.
   - Direct connection(`db.<project-ref>.supabase.co:5432`)은 이제 IPv6 전용이라, IPv4 add-on을 별도로 구매하지 않으면 대부분 환경에서 연결이 안 된다. Transaction pooler(6543)는 서버리스/edge function처럼 짧은 연결을 많이 여는 환경용이라 지금 구조(Render 상시 서버)엔 안 맞는다.
3. 복사한 문자열은 `postgres://postgres.<project-ref>:<PASSWORD>@aws-<region>.pooler.supabase.com:5432/postgres` 형태다. SQLAlchemy가 `psycopg2` 드라이버를 쓰도록 `postgresql+psycopg2://...`로 스킴만 바꾸고, 끝에 `?sslmode=require`를 붙인다.
4. 환경 변수로 설정한 뒤 서버를 실행한다.

```powershell
$env:DATABASE_URL = "postgresql+psycopg2://postgres.<project-ref>:<PASSWORD>@aws-<region>.pooler.supabase.com:5432/postgres?sslmode=require"
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --port 8000
```

```bash
DATABASE_URL="postgresql+psycopg2://postgres.<project-ref>:<PASSWORD>@aws-<region>.pooler.supabase.com:5432/postgres?sslmode=require" \
  bash scripts/dev.sh
```

서버가 시작될 때 `Base.metadata.create_all()`이 Supabase Postgres에 테이블(products/cart_items/orders/order_items/users/addresses)을 그대로 생성하고, 이후 `seed_products()`가 상품 데이터를 채워준다. 라우터/서비스 코드는 SQLite와 Postgres를 구분하지 않으므로 별도 수정이 필요 없다.

참고:

- 로컬에서 `psycopg2-binary` 드라이버 로드와 `DATABASE_URL` dialect 전환은 확인했지만, 실제 Supabase 프로젝트에 대한 연결(비밀번호/네트워크/SSL)은 이 환경에서 테스트하지 못했다. 최초 연결 시 인증/방화벽 오류가 나면 비밀번호와 `sslmode`, Supabase 프로젝트의 IP 허용 설정을 먼저 확인한다.
- 기존 SQLite dev DB에 있던 데이터(seed 상품 외 주문/장바구니 등)는 Supabase로 자동 이전되지 않는다. 필요하면 별도 데이터 마이그레이션이 필요하다.
- Render처럼 계속 떠있는 서버(서버리스 아님)라면 Session pooler(5432)로 충분하다. 서버리스/edge function처럼 매 요청마다 새 연결을 여는 환경에만 Transaction pooler(6543)를 쓴다.

## Render 배포 (무료 백엔드 호스팅)

백엔드(FastAPI)는 Render에, 프론트는 원하는 곳(GitHub Pages 등)에 따로 올리는 구성이다. 레포에 `render.yaml`을 이미 추가해뒀다.

**Render 대시보드에서 해야 하는 것 (직접 해야 함):**

1. https://render.com 에서 계정 생성 후 GitHub 저장소 연결.
2. "New" → "Blueprint" 선택 → 이 저장소를 고르면 `render.yaml`을 자동으로 읽어서 서비스 설정을 만들어준다.
3. 배포 전에 환경 변수 2개를 채운다 (Render 대시보드 → 서비스 → Environment):
   - `DATABASE_URL`: 위 Supabase 연결 문자열 (`postgresql+psycopg2://...?sslmode=require`)
   - `CORS_ALLOWED_ORIGINS`: 프론트를 배포한 주소 (예: `https://<github-username>.github.io`). 여러 개면 쉼표로 구분.
4. Deploy 클릭. 완료되면 `https://<서비스이름>.onrender.com` 같은 주소가 발급된다. 이 주소를 아래 [Vercel 배포](#vercel-배포-프론트) 1번 단계에서 그대로 쓴다.
5. 프론트를 Vercel에 올린 뒤, 그 Vercel 주소를 여기 `CORS_ALLOWED_ORIGINS`에 추가하고 저장한다(Render는 env var 저장 시 자동 재배포된다).

**참고 / 제약:**

- 무료 인스턴스는 15분 정도 요청이 없으면 슬립되고, 다음 요청에서 30~60초 정도 깨어나는 지연이 있다. 개인 프로젝트/데모용으로는 괜찮지만 상시 서비스에는 부적합하다.
- Render 무료 티어 정책은 자주 바뀌므로 배포 직전에 Render 가격 페이지에서 최신 조건을 확인한다.
- `render.yaml`의 `DATABASE_URL`, `CORS_ALLOWED_ORIGINS`는 `sync: false`로 설정되어 있어 레포에 값이 저장되지 않는다. 값은 Render 대시보드에서만 직접 입력한다(비밀번호를 git에 커밋하지 않기 위함).
- 이 환경에서는 실제 Render 계정으로 배포까지 테스트하지 못했다. `render.yaml` 문법과 로컬에서의 `$PORT`/CORS 환경변수 동작까지만 확인했다.

## Vercel 배포 (프론트)

프론트(`frontend/`)는 순수 정적 파일(빌드 도구 없음)이라 Vercel에서 "Other" 프리셋으로 그대로 올리면 된다. DB는 Supabase, 백엔드는 Render라는 전제로 설명한다. **Render 배포를 먼저 끝내고 그 주소를 알고 있어야** 이 단계를 정확히 진행할 수 있다.

**1. 백엔드 주소를 코드에 반영한다 (직접 해야 함, 커밋 필요)**

`frontend/src/api/client.js`의 `PRODUCTION_API_BASE_URL`을 Render에서 발급받은 실제 주소로 바꾼다.

```js
const PRODUCTION_API_BASE_URL = "https://<render에서-발급된-주소>.onrender.com";
```

이 값은 브라우저의 `hostname`이 `localhost`/`127.0.0.1`이 아닐 때만 쓰인다. 로컬 개발(`bash scripts/dev.sh`)은 계속 로컬 백엔드를 바라보므로 실수로 배포된 Supabase DB를 건드릴 걱정은 없다. 바꾼 뒤 git에 커밋 & 푸시한다.

**2. Vercel 대시보드에서 해야 하는 것 (직접 해야 함)**

1. https://vercel.com 에서 계정 생성 후 GitHub 저장소 연결(Import Project).
2. 프로젝트 설정에서:
   - **Root Directory**: `frontend`
   - **Framework Preset**: `Other`
   - **Build Command**: 비워둔다 (빌드 단계 없음)
   - **Output Directory**: 비워두거나 `.` (Root Directory 자체가 배포 대상)
3. Deploy 클릭. 완료되면 `https://<프로젝트명>.vercel.app` 주소가 발급된다.
4. 이 주소를 Render 대시보드의 `CORS_ALLOWED_ORIGINS` 환경 변수에 추가한다(콤마로 여러 개 구분 가능). 저장하면 Render가 자동 재배포된다.

레포에 이미 추가해 둔 `frontend/vercel.json`이 `/cart`, `/mypage`, `/products/123` 같은 클라이언트 라우팅 경로를 새로고침해도 `index.html`로 정상 연결되도록 rewrite 처리를 해준다(SPA 404 방지).

**커스텀 도메인을 쓰거나 이 값을 배포 환경마다 다르게 주고 싶다면**, 빌드 없이도 `window.SHOPPING_MALL_API_BASE_URL`을 먼저 설정해두면 `PRODUCTION_API_BASE_URL`보다 우선한다 (`client.js` 참고).

**참고:**

- 이 환경에는 실제 Vercel 계정이 없어서 대시보드 클릭까지는 테스트하지 못했다. `frontend/vercel.json`의 rewrite 문법과, `client.js`의 로컬/배포 자동 분기 로직(로컬 8000/5173, 임의의 배포 도메인, 수동 오버라이드 4가지 케이스)은 로컬에서 시뮬레이션해 확인했다.
- Supabase → Render → Vercel 순서로 배포하는 걸 권장한다. Render가 있어야 `PRODUCTION_API_BASE_URL`을 채울 수 있고, Vercel 주소가 있어야 Render의 `CORS_ALLOWED_ORIGINS`를 채울 수 있어서 서로 맞물려 있다.

## 주요 API

- `GET /api/products`
- `GET /api/products/{productId}`
- `POST /api/products`
- `GET /api/cart`
- `POST /api/cart/items`
- `PATCH /api/cart/items/{cartItemId}`
- `DELETE /api/cart/items/{cartItemId}`
- `POST /api/orders`
- `GET /api/orders/{orderId}`
- `GET /api/orders`
- `POST /api/auth/signup`
- `POST /api/auth/login`
- `GET /api/users/me`
- `PATCH /api/users/me`
- `GET /api/addresses`
- `POST /api/addresses`
- `PATCH /api/addresses/{addressId}`
- `DELETE /api/addresses/{addressId}`
- `PATCH /api/addresses/{addressId}/default`

Cart와 Order API는 `X-Session-Id` 헤더를 사용합니다.

## 회원/마이페이지

`/login`에서 아이디+비밀번호로 로그인하거나, 화면 내 "회원가입" 버튼으로 아이디/비밀번호/이름/연락처를 입력해 가입할 수 있습니다.
비밀번호는 서버에서 PBKDF2-SHA256으로 해싱해 저장하며 평문으로 저장하거나 응답에 내려주지 않습니다.

로그인 이후 API 인증은 발급된 사용자 id를 `X-User-Id` 헤더로 전달하는 방식입니다(기존 `X-Session-Id`와 동일한 헤더 기반 패턴).
즉 아이디/비밀번호 검증 자체는 실제로 이루어지지만, 로그인 이후 요청은 서명된 토큰이 아니라 클라이언트가 보내는 `X-User-Id` 값을 그대로 신뢰합니다.
교육/데모 목적의 구조이며, 운영 배포 시에는 JWT 등 서버가 검증 가능한 토큰 기반 인증으로 교체해야 합니다.

- `/login`: 로그인 / 회원가입(같은 페이지에서 전환)
- `/mypage`: 프로필 수정, 배송지 관리(추가/삭제/기본 배송지 설정), 최근 주문 내역
- 로그인한 상태로 체크아웃하면 저장된 배송지를 선택해 배송 정보를 채울 수 있습니다.
- `Users`/`Addresses` API는 `X-User-Id` 헤더가 필요합니다. `Orders` API는 로그인 시 `X-User-Id`를 함께 보내면 세션과 무관하게 회원 기준 주문 내역도 함께 조회됩니다.

## Smoke Test

서버 실행 후:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_test.py
```

테스트는 상품 목록, 상품 등록, 장바구니 담기, 주문 생성, 주문 상세 조회를 확인합니다.

## 상품 등록 샘플

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://localhost:8000/api/products `
  -ContentType application/json `
  -Body (Get-Content samples/product-create.json -Raw)
```

등록 후 `http://localhost:8000`의 상품 목록에서 바로 확인할 수 있습니다.
