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

Cart와 Order API는 `X-Session-Id` 헤더를 사용합니다.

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
