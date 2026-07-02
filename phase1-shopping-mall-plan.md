# Phase 1: 쇼핑몰 MVP 구현 계획

## 1. 목표

1차 구현의 목표는 AI Agent 없이도 완결되는 미니 쇼핑몰을 만드는 것이다.

사용자는 다음 흐름을 끝까지 수행할 수 있어야 한다.

```text
상품 목록 조회 -> 상품 상세 확인 -> 장바구니 담기 -> 장바구니 수정 -> 체크아웃 -> 주문 완료
```

Agent는 2차에서 붙인다. 다만 2차 확장을 쉽게 하기 위해 백엔드는 라우터와 서비스 계층을 분리해서 구현한다.

---

## 2. 교육 일정 반영 전략

교육은 7/2(목) Day 1, 7/3(금) Day 2로 진행된다. 1차 쇼핑몰 구현은 Day 1 안에 데모 가능한 상태까지 만드는 것을 목표로 한다.

핵심 방향:

- Day 1 오전에는 쇼핑몰의 뼈대를 빠르게 세운다.
- Day 1 오후에는 코드리뷰, 테스트, 배포 가능한 형태로 정리한다.
- Day 1 Lesson 1의 상품등록 자동화(MCP) 실습을 위해 최소 상품 등록 API를 선택 구현으로 준비한다.
- Day 2의 RAG, 멀티에이전트, 결제/자율운영 수업은 2차 Agent 확장 범위로 넘긴다.
- 발표용으로는 기능 개수보다 끊기지 않는 한 가지 쇼핑몰 플로우를 우선한다.

### 2.1 Day 1 시간대별 목표

| 시간 | 교육 흐름 | 우리 프로젝트 산출물 |
| --- | --- | --- |
| 10:00 | 개론: AI 에이전트 큰 그림, 코스 안내 | 프로젝트 목적과 1차/2차 범위 확정 |
| 10:40 | 기초 1: 바이브코딩 + 쇼핑몰 띄우기 | 백엔드/프론트 기본 실행, 상품 목록 화면 |
| 11:40 | 기초 2: 회사처럼 만들기 | 설계 문서, 작업 규칙, Git 기준, 서비스 계층 구조 |
| 14:00 | 기초 3: 코드리뷰, 테스트, 배포 | API smoke test, 핵심 수동 테스트, 로컬 실행 문서 |
| 15:10 | 레슨 1: 상품등록 자동화(MCP) | 최소 상품 등록 API 또는 seed 추가 자동화 접점 |
| 17:30 | 체크포인트 | 상품 탐색 -> 장바구니 -> 주문 완료 데모 |

### 2.2 Day 2 연결 방식

Day 2는 Agent와 자동화 중심이므로, 1차 쇼핑몰은 다음 역할을 한다.

- RAG/추천 챗봇의 조회 대상 상품 DB가 된다.
- CS 멀티에이전트의 주문/장바구니 상태 저장소가 된다.
- 결제/자율운영 실습의 주문 생성 API 기반이 된다.
- 팀 발표에서는 "Agent가 붙기 전 실제 서비스 기능"으로 설명한다.

---

## 3. 1차 구현 범위

### 반드시 구현

- 상품 목록 조회
- 상품 검색
- 카테고리 필터
- 가격 정렬
- 상품 상세 조회
- 장바구니 조회
- 장바구니 담기
- 동일 상품 재담기 시 수량 증가
- 장바구니 수량 변경
- 장바구니 상품 삭제
- 체크아웃 배송 정보 입력
- 주문 생성
- 주문 완료 상세 조회
- 주문 생성 후 장바구니 비우기
- 최소 12개 seed 상품 데이터

### 가능하면 구현

- 주문 내역 목록 조회
- 장바구니 전체 비우기
- 가격 범위 필터
- 재고 부족 또는 품절 UI
- 로딩/에러 상태 정리
- 상품 등록 API
- seed 상품 추가 스크립트
- 상품 등록 자동화 실습용 JSON 샘플

### 1차에서 제외

- Agent Chat Panel
- `/api/agent/chat`
- Agent Tool Calling
- LLM API 연동
- AgentMessage 모델
- 로그인/회원가입
- 실제 결제
- 배송 추적
- 쿠폰/포인트
- 리뷰/평점
- 관리자 상품 등록 화면
- 관리자 통계
- 복잡한 재고 동시성 처리

### 교육 대응용 최소 상품 등록 범위

Day 1 15:10의 상품등록 자동화(MCP) 실습을 고려해, 전체 관리자 기능은 제외하되 아래 중 하나는 준비한다.

권장안:

- `POST /api/products` 상품 등록 API
- `ProductCreate` schema
- 상품명, 가격, 카테고리, 설명, 재고, 태그 validation
- 등록 후 상품 목록에 즉시 반영

대체안:

- `seed.products.json` 파일에 상품 추가
- seed 재실행 또는 dev 전용 reload 명령으로 상품 반영

권장안이 더 좋다. MCP나 자동화 도구가 "상품 등록 요청 -> API 호출 -> 쇼핑몰 화면 반영" 흐름을 바로 보여줄 수 있기 때문이다.

---

## 4. 핵심 사용자 플로우

### 4.1 상품 탐색

1. 사용자가 `/`에 접속한다.
2. 상품 목록을 확인한다.
3. 검색어를 입력한다.
4. 카테고리 필터 또는 가격 정렬을 적용한다.
5. 상품 카드를 클릭해 상세 페이지로 이동한다.

완료 기준:

- 상품 목록이 표시된다.
- 검색어에 맞는 상품만 표시된다.
- 카테고리 필터가 적용된다.
- 정렬 조건이 적용된다.
- 상품 상세 페이지에서 이름, 가격, 설명, 카테고리, 재고, 태그를 확인할 수 있다.

### 4.2 장바구니 사용

1. 사용자가 상품 목록 또는 상세 페이지에서 장바구니 담기를 누른다.
2. 장바구니 페이지로 이동한다.
3. 수량을 변경한다.
4. 상품을 삭제한다.
5. 총 금액을 확인한다.

완료 기준:

- 상품을 장바구니에 담을 수 있다.
- 같은 상품을 다시 담으면 수량이 증가한다.
- 수량 변경 시 상품별 합계와 전체 합계가 갱신된다.
- 상품 삭제가 가능하다.
- 장바구니가 비었을 때 빈 상태 UI가 표시된다.

### 4.3 주문 생성

1. 사용자가 장바구니 페이지에서 주문하기를 누른다.
2. 체크아웃 페이지에서 배송 정보를 입력한다.
3. 주문 상품과 총액을 확인한다.
4. 주문을 생성한다.
5. 주문 완료 페이지로 이동한다.

완료 기준:

- 장바구니가 비어 있으면 주문할 수 없다.
- 배송 정보가 비어 있으면 주문할 수 없다.
- 주문 생성 시 주문 번호가 발급된다.
- 주문 완료 페이지에서 주문 번호, 상품 목록, 총액, 배송 정보를 볼 수 있다.
- 주문 생성 후 장바구니가 비워진다.

### 4.4 상품 등록 자동화

1. 자동화 도구 또는 API client가 상품 등록 요청을 보낸다.
2. 백엔드가 상품 데이터를 검증한다.
3. 상품이 DB에 저장된다.
4. 상품 목록 화면에서 새 상품이 보인다.

완료 기준:

- 잘못된 가격, 빈 상품명, 음수 재고는 실패한다.
- 등록된 상품이 `/api/products`에 포함된다.
- 등록된 상품을 장바구니에 담을 수 있다.

---

## 5. 페이지 구성

### 5.1 상품 목록 페이지

URL: `/`

기능:

- 상품 카드 그리드
- 검색 입력
- 카테고리 필터
- 가격 정렬
- 장바구니 담기 버튼
- 상품 상세 이동

상품 카드 표시 정보:

- 상품 이미지
- 상품명
- 가격
- 카테고리
- 짧은 설명
- 태그
- 장바구니 담기 버튼

### 5.2 상품 상세 페이지

URL: `/products/:productId`

기능:

- 상품 상세 정보 표시
- 수량 선택
- 장바구니 담기
- 목록으로 돌아가기

표시 정보:

- 상품명
- 가격
- 설명
- 카테고리
- 재고
- 태그
- 이미지

### 5.3 장바구니 페이지

URL: `/cart`

기능:

- 장바구니 상품 목록
- 수량 증가/감소
- 직접 수량 변경
- 상품 삭제
- 상품별 합계
- 전체 합계
- 주문하기 버튼

### 5.4 체크아웃 페이지

URL: `/checkout`

기능:

- 배송 정보 입력
- 주문 상품 요약
- 최종 금액 확인
- 주문 생성

입력 정보:

- 받는 사람 이름
- 주소
- 연락처

### 5.5 주문 완료 페이지

URL: `/orders/:orderId`

기능:

- 주문 완료 정보 표시
- 주문 번호 표시
- 주문 상품 목록 표시
- 총 금액 표시
- 배송 정보 표시

### 5.6 주문 내역 목록 페이지

URL: `/orders`

1차에서는 선택 구현이다.

기능:

- 주문 목록 표시
- 주문 번호
- 주문일
- 주문 상태
- 총 금액
- 주문 상세 이동

### 5.7 상품 등록 화면

1차에서는 화면 구현 대상이 아니다.

상품 등록 자동화 실습은 API 또는 seed 파일 기반으로 진행한다. 시간이 남으면 dev 전용 간단 폼을 만들 수 있지만, 발표 핵심 플로우에서는 제외한다.

---

## 6. 데이터 모델

### 6.1 Product

```ts
Product {
  id: number
  name: string
  description: string
  category: string
  price: number
  stock: number
  imageUrl: string
  tags: string[]
  createdAt: string
}
```

### 6.2 ProductCreate

상품 등록 자동화 실습을 위한 입력 모델이다.

```ts
ProductCreate {
  name: string
  description: string
  category: string
  price: number
  stock: number
  imageUrl?: string
  tags: string[]
}
```

validation:

- name은 비어 있으면 안 된다.
- price는 0보다 커야 한다.
- stock은 0 이상이어야 한다.
- category는 허용된 카테고리 중 하나여야 한다.
- tags는 빈 배열이어도 되지만 문자열 배열이어야 한다.

### 6.3 CartItem

```ts
CartItem {
  id: number
  sessionId: string
  productId: number
  quantity: number
  product: Product
  createdAt: string
  updatedAt: string
}
```

개선 사항:

- 로그인 없이도 사용자별 장바구니를 분리하기 위해 `sessionId`를 둔다.
- 프론트엔드는 최초 접속 시 `localStorage`에 session id를 만들고 API 요청에 `X-Session-Id` 헤더로 전달한다.

### 6.4 Order

```ts
Order {
  id: number
  orderNumber: string
  sessionId: string
  items: OrderItem[]
  totalPrice: number
  receiverName: string
  address: string
  phone: string
  status: "CREATED" | "CANCELLED"
  createdAt: string
}
```

1차에서는 실제 결제가 없으므로 `PAID` 상태는 사용하지 않는다.

### 6.5 OrderItem

```ts
OrderItem {
  id: number
  orderId: number
  productId: number
  productName: string
  price: number
  quantity: number
}
```

개선 사항:

- 주문 생성 시점의 상품명과 가격을 스냅샷으로 저장한다.
- 이후 상품 가격이나 이름이 바뀌어도 과거 주문 내역은 유지된다.

---

## 7. API 명세

### 7.1 Product API

#### 상품 목록 조회

```http
GET /api/products
```

Query Parameters:

```ts
q?: string
category?: string
minPrice?: number
maxPrice?: number
sort?: "price_asc" | "price_desc" | "latest"
```

Response:

```ts
Product[]
```

#### 상품 상세 조회

```http
GET /api/products/{productId}
```

Response:

```ts
Product
```

#### 상품 등록

```http
POST /api/products
```

선택 구현이지만 교육 흐름상 권장한다.

Request:

```json
{
  "name": "저소음 무선 마우스 S1",
  "description": "사무실에서 쓰기 좋은 저소음 무선 마우스입니다.",
  "category": "mouse",
  "price": 24000,
  "stock": 20,
  "imageUrl": "/images/mouse-s1.png",
  "tags": ["무선", "저소음", "사무용"]
}
```

Response:

```ts
Product
```

규칙:

- 1차에서는 인증 없는 dev API로 둔다.
- 운영 배포를 가정하지 않는다.
- 추후 관리자 인증이 붙으면 이 API를 관리자 전용으로 전환한다.

### 7.2 Cart API

모든 Cart API는 `X-Session-Id` 헤더를 사용한다.

#### 장바구니 조회

```http
GET /api/cart
```

Response:

```ts
{
  items: CartItem[]
  totalQuantity: number
  totalPrice: number
}
```

#### 장바구니 담기

```http
POST /api/cart/items
```

Request:

```json
{
  "productId": 1,
  "quantity": 1
}
```

#### 장바구니 수량 변경

```http
PATCH /api/cart/items/{cartItemId}
```

Request:

```json
{
  "quantity": 2
}
```

규칙:

- quantity는 1 이상이어야 한다.
- quantity가 재고보다 크면 실패한다.

#### 장바구니 상품 삭제

```http
DELETE /api/cart/items/{cartItemId}
```

#### 장바구니 전체 비우기

```http
DELETE /api/cart
```

선택 구현이다. 주문 생성 후 내부적으로는 반드시 장바구니를 비운다.

### 7.3 Order API

모든 Order API는 `X-Session-Id` 헤더를 사용한다.

#### 주문 생성

```http
POST /api/orders
```

Request:

```json
{
  "receiverName": "임동건",
  "address": "대전광역시 유성구",
  "phone": "010-0000-0000"
}
```

Response:

```ts
{
  id: number
  orderNumber: string
  totalPrice: number
  status: "CREATED"
}
```

규칙:

- 장바구니가 비어 있으면 주문 생성에 실패한다.
- 배송 정보가 비어 있으면 주문 생성에 실패한다.
- 재고가 부족하면 주문 생성에 실패한다.
- 주문 생성 시 `OrderItem`을 스냅샷으로 저장한다.
- 주문 생성 후 해당 session의 장바구니를 비운다.

#### 주문 상세 조회

```http
GET /api/orders/{orderId}
```

Response:

```ts
Order
```

#### 주문 목록 조회

```http
GET /api/orders
```

선택 구현이다.

---

## 8. 백엔드 구조

```text
backend/
  app/
    main.py
    database.py
    models/
      product.py
      cart.py
      order.py
    schemas/
      product.py
      cart.py
      order.py
    routers/
      products.py
      cart.py
      orders.py
    services/
      product_service.py
      cart_service.py
      order_service.py
    seed.py
```

### 설계 원칙

- 라우터는 HTTP 요청/응답 처리만 담당한다.
- 비즈니스 로직은 service에 둔다.
- 2차 Agent는 service 함수를 Tool로 감싸서 사용한다.
- DB 모델과 API schema를 분리한다.
- 주문 생성은 트랜잭션으로 처리한다.
- 상품 등록 API는 `product_service.create_product`를 통해 구현한다.
- Day 2 Agent Tool도 같은 service 함수를 재사용한다.

---

## 9. 프론트엔드 구조

```text
frontend/
  src/
    api/
      client.ts
      products.ts
      cart.ts
      orders.ts
    components/
      Layout.tsx
      ProductCard.tsx
      CartItemRow.tsx
      EmptyState.tsx
    pages/
      ProductListPage.tsx
      ProductDetailPage.tsx
      CartPage.tsx
      CheckoutPage.tsx
      OrderCompletePage.tsx
      OrderListPage.tsx
    store/
      cartStore.ts
      session.ts
    types/
      product.ts
      cart.ts
      order.ts
```

### 설계 원칙

- API 호출은 `src/api`에 모은다.
- 장바구니 수량과 총액은 서버 응답을 기준으로 표시한다.
- session id는 `localStorage`에 저장한다.
- 주문 생성 후 장바구니 store를 갱신한다.
- 페이지마다 로딩/에러/빈 상태를 가진다.
- 상품 등록 자동화 실습은 프론트 화면이 없어도 API 반영 결과를 상품 목록에서 확인할 수 있게 한다.

---

## 10. Seed 상품 데이터 기준

최소 12개 상품을 넣는다.

카테고리:

- keyboard
- mouse
- monitor
- earphone
- charger
- laptop_accessory

태그:

- 가성비
- 사무용
- 개발자용
- 휴대용
- 선물용
- 저소음
- 고성능
- 무선

권장 구성:

- mouse 2개
- keyboard 2개
- monitor 2개
- earphone 2개
- charger 2개
- laptop_accessory 2개

### 자동화 실습용 상품 샘플

상품 등록 자동화 실습에서는 다음 형태의 JSON을 사용한다.

```json
[
  {
    "name": "입문자용 기계식 키보드 K1",
    "description": "개발자 입문자가 쓰기 좋은 텐키리스 기계식 키보드입니다.",
    "category": "keyboard",
    "price": 59000,
    "stock": 15,
    "imageUrl": "/images/keyboard-k1.png",
    "tags": ["개발자용", "가성비"]
  },
  {
    "name": "휴대용 65W GaN 충전기",
    "description": "노트북과 스마트폰을 함께 충전하기 좋은 소형 충전기입니다.",
    "category": "charger",
    "price": 39000,
    "stock": 25,
    "imageUrl": "/images/charger-65w.png",
    "tags": ["휴대용", "고성능"]
  }
]
```

---

## 11. 구현 순서

### Step 1. 프로젝트 세팅

- backend 프로젝트 생성
- frontend 프로젝트 생성
- CORS 설정
- 환경 변수 정리
- 로컬 실행 스크립트 정리
- 작업 규칙 문서 작성

완료 기준:

- backend 서버가 실행된다.
- frontend 서버가 실행된다.
- frontend에서 backend API를 호출할 수 있다.
- 새로 참여한 사람이 문서만 보고 실행할 수 있다.

### Step 2. 상품 도메인 구현

- Product 모델 작성
- Product schema 작성
- Seed 데이터 작성
- 상품 목록 API 구현
- 상품 상세 API 구현
- 상품 등록 API 구현
- 상품 목록 페이지 구현
- 상품 상세 페이지 구현

완료 기준:

- `/api/products`가 상품 목록을 반환한다.
- `/api/products/{id}`가 상품 상세를 반환한다.
- `POST /api/products`로 등록한 상품이 목록에 나타난다.
- 화면에서 상품 목록과 상세를 볼 수 있다.

### Step 3. 장바구니 구현

- CartItem 모델 작성
- Cart schema 작성
- session id 처리
- 장바구니 조회 API 구현
- 장바구니 담기 API 구현
- 장바구니 수량 변경 API 구현
- 장바구니 삭제 API 구현
- 장바구니 페이지 구현

완료 기준:

- 상품을 장바구니에 담을 수 있다.
- 같은 상품을 다시 담으면 수량이 증가한다.
- 장바구니에서 수량 변경과 삭제가 가능하다.
- 총 수량과 총액이 정확하다.

### Step 4. 주문 구현

- Order 모델 작성
- OrderItem 모델 작성
- Order schema 작성
- 주문 생성 API 구현
- 주문 상세 API 구현
- 체크아웃 페이지 구현
- 주문 완료 페이지 구현

완료 기준:

- 장바구니 상품으로 주문을 생성할 수 있다.
- 주문 생성 후 장바구니가 비워진다.
- 주문 완료 페이지에서 주문 상세를 볼 수 있다.

### Step 5. 마감 정리

- 에러 메시지 정리
- 로딩 상태 정리
- 빈 상태 UI 정리
- README 실행 방법 작성
- 수동 테스트 시나리오 확인

완료 기준:

- 처음 실행한 개발자가 README만 보고 로컬에서 실행할 수 있다.
- 핵심 쇼핑몰 플로우가 끊기지 않는다.

---

## 12. 교육 시간표 기반 실행 계획

### Day 1 오전: 쇼핑몰 띄우기

목표:

- 실행 가능한 앱을 빠르게 만든다.
- 상품 목록과 상세를 먼저 완성한다.

우선순위:

1. 프로젝트 세팅
2. Product 모델과 seed
3. 상품 목록 API
4. 상품 목록 화면
5. 상품 상세 API와 화면

중간 체크:

- 11:40 전까지 `/api/products`와 상품 목록 화면이 보여야 한다.
- 안 되면 DB 모델링을 줄이고 인메모리 상품 데이터로 먼저 화면을 띄운다.

### Day 1 점심 이후: 회사처럼 정리하기

목표:

- "돌아가는 코드"를 "협업 가능한 코드"로 정리한다.

작업:

- 폴더 구조 정리
- service 계층 분리
- 타입/schema 정리
- 작업 규칙 문서 작성
- README 실행 방법 초안 작성

체크포인트:

- 라우터에 비즈니스 로직이 길게 들어가지 않는다.
- cart/order 구현 전에 product_service 구조가 잡혀 있다.

### Day 1 14:00: 코드리뷰, 테스트, 배포 대응

목표:

- 교육 중 리뷰와 배포 실습에 바로 대응할 수 있는 최소 품질선을 만든다.

작업:

- API smoke test 목록 작성
- 상품 목록/상세 수동 테스트
- 장바구니 API 단위 테스트 또는 서비스 테스트
- README 실행 명령 정리
- 로컬 배포 또는 데모 실행 명령 정리

최소 테스트:

```text
GET /api/products
GET /api/products/{id}
POST /api/cart/items
GET /api/cart
POST /api/orders
GET /api/orders/{id}
```

### Day 1 15:10: 상품등록 자동화(MCP) 대응

목표:

- 자동화 도구가 상품을 등록하고 화면에서 결과를 확인할 수 있게 한다.

권장 작업:

- `POST /api/products` 구현
- 상품 등록 validation
- 샘플 JSON 준비
- 등록 후 상품 목록에서 확인

시간이 부족할 때:

- 상품 등록 API는 생략하고 seed JSON 추가 방식으로 대체한다.
- 발표에서는 "자동화가 seed 데이터를 갱신하고 상품 목록에 반영된다"는 흐름으로 설명한다.

### Day 1 17:30: 체크포인트

최소 데모:

```text
상품 목록 -> 상품 상세 -> 장바구니 담기 -> 장바구니 수량 변경 -> 체크아웃 -> 주문 완료
```

권장 데모:

```text
상품 등록 자동화 -> 새 상품 목록 반영 -> 새 상품 장바구니 담기 -> 주문 완료
```

데모 실패 시 축소안:

- 주문 생성이 불안정하면 장바구니 총액 확인까지 데모한다.
- 장바구니가 불안정하면 상품 목록/검색/상품 등록 자동화까지만 데모한다.
- 프론트가 불안정하면 Swagger 또는 API client로 API 흐름을 데모한다.

---

## 13. 수동 테스트 시나리오

### 시나리오 1. 상품 탐색

1. `/` 접속
2. 상품 목록 확인
3. 검색어 `마우스` 입력
4. mouse 카테고리 선택
5. 가격 낮은 순 정렬
6. 상품 상세 페이지 이동

기대 결과:

- 조건에 맞는 상품만 보인다.
- 상세 페이지 정보가 정상 표시된다.

### 시나리오 2. 장바구니

1. 상품 목록에서 상품 1개 담기
2. 같은 상품 다시 담기
3. `/cart` 이동
4. 수량이 2개인지 확인
5. 수량을 3개로 변경
6. 상품 삭제

기대 결과:

- 동일 상품 담기 시 수량이 증가한다.
- 총액이 수량에 맞게 바뀐다.
- 삭제 후 빈 장바구니 UI가 표시된다.

### 시나리오 3. 상품 등록 자동화

1. `POST /api/products`로 새 상품 등록
2. `/` 접속
3. 새 상품이 목록에 표시되는지 확인
4. 새 상품 상세 페이지 이동
5. 새 상품 장바구니 담기

기대 결과:

- 새 상품이 DB에 저장된다.
- 상품 목록에 즉시 표시된다.
- 등록된 상품도 기존 상품과 동일하게 구매 플로우에 들어갈 수 있다.

### 시나리오 4. 주문

1. 상품 2개를 장바구니에 담기
2. `/cart`에서 주문하기 클릭
3. 배송 정보 입력
4. 주문 생성
5. 주문 완료 페이지 확인
6. `/cart` 재방문

기대 결과:

- 주문 번호가 생성된다.
- 주문 상품과 총액이 표시된다.
- 배송 정보가 표시된다.
- 장바구니가 비어 있다.

---

## 14. 2차 Agent 연결을 위한 준비

1차에서 Agent를 구현하지는 않지만, 다음 구조를 의식해서 만든다.

### 2차 Tool 후보

- `search_products`
- `get_product_detail`
- `get_cart`
- `add_to_cart`
- `update_cart_item`
- `remove_cart_item`
- `prepare_order_summary`
- `create_order`

### 1차에서 준비할 것

- 각 기능을 service 함수로 분리한다.
- service 함수는 HTTP 라우터에 의존하지 않게 만든다.
- 상품 검색 조건은 service 레벨에서 재사용 가능하게 만든다.
- 장바구니와 주문은 `sessionId` 기준으로 동작하게 만든다.
- 주문 생성 전 요약에 필요한 데이터를 쉽게 만들 수 있게 `cart_service` 응답을 정리한다.

### 2차에서 추가할 것

```text
backend/
  app/
    routers/
      agent.py
    schemas/
      agent.py
    services/
      agent_service.py
    agent/
      tools.py
      prompts.py
      runner.py
```

```text
frontend/
  src/
    components/
      AgentChatPanel.tsx
    api/
      agent.ts
```

---

## 15. 발표와 시연 기준

교육 마지막에는 기능 전체 설명보다 하나의 완성된 이야기로 보여주는 것이 좋다.

### 15.1 1분 설명

```text
이 프로젝트는 Agent가 붙기 전의 실제 쇼핑몰 기능을 먼저 만든 것입니다.
상품, 장바구니, 주문을 service 계층으로 분리했기 때문에
Day 2에는 이 service들을 Tool로 감싸 Agent가 실제 쇼핑몰 상태를 바꾸게 만들 수 있습니다.
```

### 15.2 3분 데모

1. 상품 목록에서 검색/필터를 보여준다.
2. 상품 상세로 이동한다.
3. 장바구니에 담는다.
4. 장바구니에서 수량을 바꾼다.
5. 체크아웃에서 주문을 생성한다.
6. 주문 완료 페이지를 보여준다.

### 15.3 5분 확장 데모

1. 자동화로 새 상품을 등록한다.
2. 새 상품이 목록에 나타나는 것을 보여준다.
3. 새 상품을 장바구니에 담는다.
4. 주문 완료까지 진행한다.
5. "이 API들이 Day 2 Agent Tool이 된다"고 설명한다.

---

## 16. 리스크와 축소 전략

### 시간이 부족한 경우

우선순위:

1. 상품 목록/상세
2. 장바구니 담기/조회
3. 주문 생성
4. 상품 등록 API
5. 검색/필터/정렬 고도화
6. 주문 목록

### 백엔드가 늦어지는 경우

- SQLite 모델링을 단순화한다.
- Product는 seed 고정 데이터로 먼저 시작한다.
- Cart와 Order만 DB에 저장한다.

### 프론트가 늦어지는 경우

- 상품 목록, 장바구니, 주문 완료 페이지만 남긴다.
- 상품 상세 페이지는 모달 또는 목록 내 확장 영역으로 대체한다.
- 체크아웃은 간단한 폼 하나로 처리한다.

### 배포가 늦어지는 경우

- 로컬 실행 데모를 기준으로 한다.
- README에 실행 명령과 포트를 명확히 남긴다.
- API smoke test 결과를 캡처하거나 로그로 남긴다.

### 상품등록 자동화가 늦어지는 경우

- `POST /api/products` 대신 seed JSON 갱신으로 대체한다.
- 자동화 도구는 JSON 생성까지만 수행한다.
- 개발자는 seed 재실행 후 화면 반영을 보여준다.

---

## 17. 최종 성공 기준

1차 구현은 다음 조건을 만족하면 완료로 본다.

- 상품 목록을 볼 수 있다.
- 상품 상세를 볼 수 있다.
- 상품 검색, 필터, 정렬이 가능하다.
- 장바구니에 상품을 담을 수 있다.
- 같은 상품을 다시 담으면 수량이 증가한다.
- 장바구니 수량 변경과 삭제가 가능하다.
- 장바구니 총액이 정확하다.
- 체크아웃에서 배송 정보를 입력할 수 있다.
- 주문을 생성할 수 있다.
- 주문 완료 페이지에서 주문 상세를 볼 수 있다.
- 주문 생성 후 장바구니가 비워진다.
- 자동화 또는 API로 새 상품을 등록할 수 있다.
- README에 로컬 실행 방법이 정리되어 있다.
- 3분 데모가 끊기지 않는다.
