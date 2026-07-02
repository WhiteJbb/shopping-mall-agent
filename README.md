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

1. Supabase 프로젝트의 Connection string을 복사한다 (Project Settings → Database → Connection string, "URI" 탭). `postgresql://...` 형태다.
2. SQLAlchemy가 `psycopg2` 드라이버를 쓰도록 `postgresql+psycopg2://...`로 바꾸고, 필요하면 끝에 `?sslmode=require`를 붙인다.
3. 환경 변수로 설정한 뒤 서버를 실행한다.

```powershell
$env:DATABASE_URL = "postgresql+psycopg2://postgres:<PASSWORD>@db.<project-ref>.supabase.co:5432/postgres?sslmode=require"
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --port 8000
```

```bash
DATABASE_URL="postgresql+psycopg2://postgres:<PASSWORD>@db.<project-ref>.supabase.co:5432/postgres?sslmode=require" \
  bash scripts/dev.sh
```

서버가 시작될 때 `Base.metadata.create_all()`이 Supabase Postgres에 테이블(products/cart_items/orders/order_items/users/addresses)을 그대로 생성하고, 이후 `seed_products()`가 상품 데이터를 채워준다. 라우터/서비스 코드는 SQLite와 Postgres를 구분하지 않으므로 별도 수정이 필요 없다.

참고:

- 로컬에서 `psycopg2-binary` 드라이버 로드와 `DATABASE_URL` dialect 전환은 확인했지만, 실제 Supabase 프로젝트에 대한 연결(비밀번호/네트워크/SSL)은 이 환경에서 테스트하지 못했다. 최초 연결 시 인증/방화벽 오류가 나면 비밀번호와 `sslmode`, Supabase 프로젝트의 IP 허용 설정을 먼저 확인한다.
- 기존 SQLite dev DB에 있던 데이터(seed 상품 외 주문/장바구니 등)는 Supabase로 자동 이전되지 않는다. 필요하면 별도 데이터 마이그레이션이 필요하다.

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
