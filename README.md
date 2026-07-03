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
   - `CORS_ALLOWED_ORIGINS`: `https://deskgear.whitejbb.cloud` (커스텀 도메인 사용 중). 여러 개면 쉼표로 구분. 커스텀 도메인 DNS/HTTPS가 아직 준비 안 됐다면 `https://whitejbb.github.io`도 같이 넣어두면 그 사이엔 기본 주소로 접속해도 CORS가 막히지 않는다.
4. Deploy 클릭. 완료되면 `https://<서비스이름>.onrender.com` 같은 주소가 발급된다. 이 주소를 아래 [GitHub Pages 배포](#github-pages-배포-프론트) 1번 단계에서 그대로 쓴다.

**참고 / 제약:**

- 무료 인스턴스는 15분 정도 요청이 없으면 슬립되고, 다음 요청에서 30~60초 정도 깨어나는 지연이 있다. 개인 프로젝트/데모용으로는 괜찮지만 상시 서비스에는 부적합하다.
- Render 무료 티어 정책은 자주 바뀌므로 배포 직전에 Render 가격 페이지에서 최신 조건을 확인한다.
- `render.yaml`의 `DATABASE_URL`, `CORS_ALLOWED_ORIGINS`는 `sync: false`로 설정되어 있어 레포에 값이 저장되지 않는다. 값은 Render 대시보드에서만 직접 입력한다(비밀번호를 git에 커밋하지 않기 위함).
- 이 환경에서는 실제 Render 계정으로 배포까지 테스트하지 못했다. `render.yaml` 문법과 로컬에서의 `$PORT`/CORS 환경변수 동작까지만 확인했다.

## GitHub Pages 배포 (프론트)

프론트(`frontend/`)는 순수 정적 파일(빌드 도구 없음)이고, `.github/workflows/deploy-pages.yml`이 `main` 브랜치에서 `frontend/`가 바뀔 때마다 자동으로 GitHub Pages에 배포한다. DB는 Supabase, 백엔드는 Render라는 전제로 설명한다. **Render 배포를 먼저 끝내고 그 주소를 알고 있어야** 1번을 정확히 진행할 수 있다.

이 프로젝트는 커스텀 도메인 `https://deskgear.whitejbb.cloud`로 서빙한다(DNS에 `deskgear` CNAME → `whitejbb.github.io` 등록됨). 커스텀 도메인은 서브경로 없이 도메인 루트에서 서빙되므로 아래 서브경로 이슈는 해당하지 않는다.

(참고: GitHub Pages 기본 주소, 즉 커스텀 도메인 없이 쓰면 `https://whitejbb.github.io/shopping-mall-agent/`처럼 저장소 이름이 서브경로로 붙는다. 이 서브경로 때문에 정적 자산 경로, SPA 라우팅(`/cart`, `/mypage` 등)이 도메인 루트를 가정하면 깨지는데, 아래 항목이 이미 코드에서 이 경우까지 자동으로 처리한다. 커스텀 도메인이든 기본 주소든 코드 수정 없이 그대로 동작한다.)

- `frontend/index.html`의 인라인 스크립트가 `hostname`이 `*.github.io`면 `<base href="/shopping-mall-agent/">`를 주입하고, 아니면(커스텀 도메인, 로컬, Render 통합 서빙 모두 포함) `<base href="/">`를 쓴다. 그래서 `assets/styles.css`, `src/main.js` 같은 상대경로 참조가 모든 경우에 올바르게 풀린다.
- 상품 이미지 URL(`image_url`)도 절대경로(`/assets/...`)가 아니라 상대경로(`assets/...`)로 저장하도록 `seed.py`/`product_service.py`를 바꿔서 같은 `<base>` 메커니즘을 탄다.
- `frontend/src/basePath.js`의 `BASE_PATH`도 같은 `*.github.io` 여부로 분기해서 `main.js`의 라우팅(`navigate()`, 현재 경로 파싱)에 반영한다. 기본 주소는 `/shopping-mall-agent/cart`로 접속해도 내부적으로 `/cart`로 정상 매칭되고, 커스텀 도메인은 처음부터 `/cart`라 매칭할 게 없다.
- GitHub Actions가 배포 직전에 `frontend/index.html`을 `frontend/404.html`로도 복사한다. GitHub Pages는 존재하지 않는 경로 요청 시 `404.html`을 보여주되 주소창의 실제 URL은 그대로 유지하므로, SPA가 그 URL을 읽고 올바르게 라우팅한다(새로고침/딥링크 대응).

**1. 백엔드 주소를 코드에 반영한다 (직접 해야 함, 커밋 필요)**

`frontend/src/api/client.js`의 `PRODUCTION_API_BASE_URL`을 Render에서 발급받은 실제 주소로 바꾼다.

```js
const PRODUCTION_API_BASE_URL = "https://<render에서-발급된-주소>.onrender.com";
```

이 값은 브라우저의 `hostname`이 `localhost`/`127.0.0.1`이 아닐 때만 쓰인다. 로컬 개발(`bash scripts/dev.sh`)은 계속 로컬 백엔드를 바라보므로 실수로 배포된 Supabase DB를 건드릴 걱정은 없다.

**2. GitHub 저장소 설정 (직접 해야 함, 최초 1회)**

1. GitHub 저장소 → Settings → Pages → "Build and deployment" → Source를 **"GitHub Actions"**로 지정한다(브랜치 배포 방식이 아니다).
2. 같은 Pages 설정 화면의 **Custom domain**에 `deskgear.whitejbb.cloud`를 입력하고 저장한다. DNS 확인이 끝나면 **Enforce HTTPS**를 켠다. GitHub Actions로 배포하는 경우 레포에 `CNAME` 파일을 따로 커밋할 필요는 없다(있어도 무시된다) — 도메인은 이 설정 화면이 유일한 소스다.
3. 위 1번(백엔드 주소)에서 바꾼 `client.js`를 커밋하고 `main`에 푸시한다. `.github/workflows/deploy-pages.yml`이 자동으로 실행되어 배포한다. 진행 상황은 저장소의 "Actions" 탭에서 확인한다.
4. 완료되면 `https://deskgear.whitejbb.cloud`에서 접속할 수 있다.
5. 이 origin(`https://deskgear.whitejbb.cloud`)이 Render의 `CORS_ALLOWED_ORIGINS`에 들어있는지 확인한다(위 Render 섹션 3번).

**저장소 이름을 바꿀 경우**(커스텀 도메인과는 무관), `frontend/index.html`의 `<base>` 주입 스크립트와 `frontend/src/basePath.js`의 `BASE_PATH`에 하드코딩된 `/shopping-mall-agent` 문자열도 새 저장소 이름으로 바꿔야 한다. 이건 GitHub Pages 기본 주소(`*.github.io/<repo>/`)를 쓸 때만 해당하는 서브경로 문제라, 커스텀 도메인만 쓴다면 이 부분은 신경 쓰지 않아도 된다(호스트명이 `*.github.io`가 아니므로 코드가 자동으로 서브경로 없는 쪽으로 분기한다).

**참고:**

- 이 환경에는 실제 GitHub Actions 실행 결과(Pages 배포)를 확인할 방법이 없어서, `<base>` 주입/`BASE_PATH` 라우팅 분기 로직은 로컬에서 각 케이스(로컬, `*.github.io`, 커스텀 도메인)를 시뮬레이션해 확인했고, 워크플로우 YAML 문법도 확인했다. 실제 배포 후 Actions 탭에서 실패하면 로그를 가져오면 바로 봐드릴 수 있다.
- Custom domain 필드가 배포마다 초기화되는 문제가 GitHub 커뮤니티에 보고된 적이 있다. 배포 후 사이트가 갑자기 `whitejbb.github.io` 기본 주소로만 뜨고 커스텀 도메인이 빠져 있다면, Settings → Pages에서 Custom domain 값이 비어있는지 먼저 확인한다.
- Supabase → Render → GitHub Pages 순서로 배포하는 걸 권장한다. Render가 있어야 `PRODUCTION_API_BASE_URL`을 채울 수 있다.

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
- `POST /api/orders/{orderId}/confirm-payment`
- `GET /api/products/{productId}/reviews`
- `GET /api/products/{productId}/reviews/summary`
- `GET /api/products/{productId}/inquiries`
- `GET /api/agent/providers`
- `POST /api/agent/chat`
- `POST /api/agent/compare`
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

## 결제 (토스페이먼츠)

체크아웃에서 주문을 생성하면 바로 토스페이먼츠 결제창(v1 SDK, `requestPayment`)으로 이어집니다. 결제 성공/실패 시 각각 `/orders/{id}/payment/success`, `/orders/{id}/payment/fail`로 리다이렉트되고, 프론트가 백엔드의 `POST /api/orders/{id}/confirm-payment`를 호출해 토스 결제 승인 API로 최종 확인한 뒤 주문 상태를 `PAID` 또는 `PAYMENT_FAILED`로 반영합니다. 주문 상태가 `CREATED`(결제 대기)나 `PAYMENT_FAILED`이면 주문 완료 페이지에서 "결제하기" 버튼으로 재시도할 수 있습니다.

기본값은 토스페이먼츠 문서에 공개된 테스트 키 쌍입니다.

- 클라이언트 키(`frontend/src/tossConfig.js`): `test_ck_D5GePWvyJnrK0W0k6q8gLzN97Eoq`
- 시크릿 키(`TOSS_SECRET_KEY` 환경변수, 기본값은 `backend/app/services/toss_client.py`에 하드코딩): `test_sk_zXLkKEypNArWmo50nX3lmeaxYG5R`

이 키 쌍은 실제로 토스 결제 승인 API(`https://api.tosspayments.com/v1/payments/confirm`)와 통신해 정상 인증됨을 확인했습니다. 다만 토스가 정책을 바꿔 개인화된 키 발급을 강제할 수도 있으므로, `INVALID_API_KEY` 류 오류가 나면 [토스페이먼츠 개발자센터](https://developers.tosspayments.com)에서 본인 상점의 테스트 키를 발급받아 클라이언트 키는 `tossConfig.js`에, 시크릿 키는 `TOSS_SECRET_KEY` 환경변수(Render 배포 시 대시보드에서 설정)로 교체하세요.

실제 카드 승인까지는 확인하지 못했습니다(신한카드 등 카드사별 3D-secure/앱 인증 시뮬레이터는 은행사마다 별도 테스트 절차가 필요). 결제창이 정확한 상품명·금액으로 열리는 것과, 백엔드 confirm-payment API가 실제 토스 서버와 통신해 성공/실패를 올바르게 처리하는 것(가짜 paymentKey로 호출 시 정상적인 오류 응답과 `PAYMENT_FAILED` 상태 전환)은 확인했습니다.

## AI 상담 챗봇 (모델 비교 + RAG)

우측 하단 채팅 버튼을 누르면 상품 추천/상담 챗봇이 열립니다. 헤더의 드롭다운에서 모델을 바꿔가며 같은 질문에 대한 응답을 비교할 수 있습니다.

- `POST /api/agent/chat` — `{ message, provider, history }`를 받아 RAG 검색 결과를 참고 정보로 넣은 뒤 선택한 모델로 답변을 생성합니다.
- `POST /api/agent/compare` — `{ message, history }`를 받아 등록된 모든 provider(Claude/GPT/Gemini/SKT AX K1)를 동시에 호출하고, provider별 응답·응답 속도(ms)·근거 상품 언급 개수를 함께 반환합니다. `ThreadPoolExecutor`로 병렬 호출해 순차 호출보다 훨씬 빠릅니다.
- `GET /api/agent/providers` — 프론트 드롭다운에 쓰이는 모델 목록을 반환합니다.
- RAG(`backend/app/agent/rag.py`)는 별도 벡터 DB 없이, 상품명/설명/태그/리뷰/문의 텍스트에 대한 키워드 매칭 점수로 관련 상품을 찾아 컨텍스트로 사용합니다. 벡터 검색이 아니므로 질문에 상품명·카테고리·태그와 겹치는 단어가 있어야 검색됩니다.
- 상품 상세 페이지의 리뷰/문의 데이터가 그대로 RAG 컨텍스트로 쓰이므로, 챗봇 답변 품질은 `backend/app/seed.py`의 시드 데이터 품질에 좌우됩니다.
- "근거"(`groundedCount`)는 모델이 RAG로 찾은 상품명 토큰을 답변에서 실제로 언급했는지 겹치는 단어 수로 판단하는 휴리스틱입니다. 임베딩 기반 판정이 아니므로 참고용으로만 보세요.

### 전체 모델 비교

채팅 패널 헤더의 "전체 비교" 버튼을 누르면 이후 질문은 `/api/agent/compare`로 전송되어 모든 모델의 답변을 한 번에 카드 형태로 보여줍니다. 각 카드에는 응답 속도, 근거 상품 언급 개수(예: "3개 중 2개 언급"), 키가 없는 provider는 에러 메시지가 표시됩니다.

### 모델별 환경변수

4개 provider 모두 실제 API 키가 필요합니다(mock 대체 모델 없음). 키가 없거나 잘못된 provider를 호출하면 503과 함께 어떤 환경변수가 빠졌는지 알려주는 에러 메시지를 반환하며, 서버 전체가 죽지는 않습니다.

| provider | 필요한 환경변수 | 기본 모델 |
| --- | --- | --- |
| `claude` | `ANTHROPIC_API_KEY` (선택: `ANTHROPIC_MODEL`) | `claude-haiku-4-5-20251001` |
| `gpt` | `OPENAI_API_KEY` (선택: `OPENAI_MODEL`) | `gpt-4o-mini` |
| `gemini` | `GEMINI_API_KEY` (선택: `GEMINI_MODEL`) | `gemini-2.5-flash` |
| `skt_ax_k1` | `SKT_AX_API_KEY` (선택: `SKT_AX_MODEL`) | `A.X-K1` |

`gemini`, `gpt`, `skt_ax_k1`은 모두 OpenAI 호환 chat completions 스펙이라 `backend/app/agent/model_adapter.py`에서 같은 호출 로직을 공유하고, `claude`만 Anthropic 고유 스펙으로 따로 처리합니다.

키는 저장소 루트의 `.env` 파일(git에 커밋되지 않음, `.gitignore` 처리됨)에 넣으면 `backend/app/main.py`가 시작 시 `python-dotenv`로 자동 로드합니다.

```env
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-4o-mini
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-2.5-flash
SKT_AX_API_KEY=awf_...
SKT_AX_MODEL=A.X-K1
```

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
