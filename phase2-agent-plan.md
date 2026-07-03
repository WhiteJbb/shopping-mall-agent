# Phase 2: Agent 구현 계획

## 1. 목표

2차 구현의 목표는 1차 쇼핑몰 MVP 위에 AI Agent를 붙여, 사용자의 자연어 요청이 실제 쇼핑몰 기능 호출로 이어지는 구조를 만드는 것이다.

핵심 플로우:

```text
자연어 요청 -> Agent 판단 -> Tool 호출 -> 쇼핑몰 상태 변경 -> UI/응답 동기화
```

Day 2 교육 흐름에 맞춰 다음 네 가지를 단계적으로 구현한다.

- 모델 선택과 교체가 쉬운 Agent 실행 구조
- 상품 추천/상담 챗봇
- CS 멀티에이전트
- 주문/결제 직전까지 이어지는 자율 운영 플로우

---

## 2. Day 2 교육 일정 반영 전략

| 시간 | 교육 흐름 | 우리 프로젝트 산출물 |
| --- | --- | --- |
| 10:00 | 모델 지향 꼭지, Claude/GPT/Gemini/SKT AX K1 비교 | 모델 어댑터 구조, 동일 프롬프트 비교, fallback 전략 |
| 10:25 | 레슨 2: 추천/상담 챗봇(RAG) 시연+실습 | 상품 추천 Agent, 상품 검색 Tool, 간단 RAG 검색 |
| 13:10 | 레슨 3: CS 멀티에이전트, 하네스 커스텀 | 상담 triage Agent, 상품/주문/정책 Agent 분리 |
| 15:00 | 레슨 4: 자율운영, 결제 + 완성 | 주문 준비, 확인 절차, 결제 mock, 주문 생성 Tool |
| 16:30 | 팀별 발표, 시연, 리더보드 | 3분/5분 Agent 데모 시나리오 |
| 17:30 | 클로징 | 사후 개선 과제 정리 |

핵심 원칙:

- Day 2 오전에는 추천/상담이 보여야 한다.
- Day 2 오후에는 멀티에이전트와 주문 플로우가 보여야 한다.
- 결제는 실제 결제가 아니라 mock 결제로 처리한다.
- Agent가 직접 DB를 만지지 않고, 1차 service 함수 또는 API를 Tool로 호출한다.
- 발표에서는 Agent 응답과 실제 장바구니/주문 상태가 일치하는 것을 보여준다.

---

## 3. 2차 구현 범위

### 반드시 구현

- Agent 채팅 API
- Agent Chat UI
- 상품 검색 Tool
- 상품 상세 조회 Tool
- 장바구니 조회 Tool
- 장바구니 담기 Tool
- 주문 요약 Tool
- 주문 생성 전 사용자 확인 절차
- Tool 실행 로그 표시
- Agent 응답과 장바구니 상태 동기화

### 교육상 권장 구현

- 간단 RAG 기반 상품 상담
- CS 문의 분류 Agent
- 주문 조회 Agent
- 상품 추천 Agent
- 정책/FAQ Agent
- mock 결제 Tool
- 결제 전 최종 확인 메시지
- 데모용 평가 시나리오와 성공/실패 로그

### 시간이 남으면 구현

- 멀티 모델 비교 UI 또는 설정
- `model_adapter.py`를 `adapters/claude_adapter.py`, `gpt_adapter.py`, `gemini_adapter.py`, `skt_ax_k1_adapter.py`로 파일 분리
- Agent 대화 이력 저장
- Agent가 추천한 상품 카드 표시
- 환불/취소 상담 시나리오
- 배송 상태 mock
- 리더보드용 자동 평가 스크립트

### 제외

- 실제 결제 연동
- 실제 배송사 연동
- 복잡한 개인화 추천 모델
- 실제 벡터 DB 운영
- 고도화된 인증/권한
- 완전 자율 주문 생성

---

## 4. 전체 아키텍처

```text
frontend
  AgentChatPanel
    -> POST /api/agent/chat

backend
  routers/agent.py
    -> services/agent_service.py
      -> agent/runner.py
        -> agent/tools.py
          -> product_service
          -> cart_service
          -> order_service
          -> payment_service(mock)
```

설계 원칙:

- Agent는 HTTP router나 DB model에 직접 의존하지 않는다.
- Tool은 1차 service 함수를 감싼 얇은 wrapper로 만든다.
- Tool 결과는 구조화된 JSON으로 반환한다.
- Agent 응답은 `message`, `actions`, `toolLogs`, `cartSnapshot`을 포함한다.
- 중요한 작업은 확인 절차를 거친다.

---

## 5. 백엔드 구조

```text
backend/
  app/
    routers/
      agent.py
    schemas/
      agent.py
    services/
      agent_service.py
      payment_service.py
    agent/
      prompts.py
      tools.py
      runner.py
      memory.py
      rag.py
      model_adapter.py
      policies.py
```

### 파일 역할

- `routers/agent.py`: Agent 채팅 HTTP endpoint
- `schemas/agent.py`: request/response schema
- `services/agent_service.py`: 세션, 대화 상태, runner 호출 조율
- `agent/runner.py`: LLM 호출, tool calling loop
- `agent/tools.py`: 쇼핑몰 기능 Tool 정의
- `agent/prompts.py`: system prompt, role prompt
- `agent/memory.py`: 세션별 최근 추천 상품, pending confirmation 저장
- `agent/rag.py`: 상품/FAQ 검색
- `agent/model_adapter.py`: 모델 교체를 위한 공통 interface
- `agent/policies.py`: 주문/결제/삭제 등 안전 규칙
- `payment_service.py`: mock 결제 처리

---

## 6. 프론트엔드 구조

```text
frontend/
  src/
    api/
      agent.ts
    components/
      AgentChatPanel.tsx
      AgentMessageBubble.tsx
      AgentToolLog.tsx
      RecommendedProductCard.tsx
    store/
      agentStore.ts
```

### Agent Chat UI 요구사항

- 모든 페이지 우측 하단에서 열 수 있다.
- 사용자 메시지와 Agent 메시지를 구분한다.
- Tool 실행 로그를 접을 수 있게 보여준다.
- 추천 상품 카드를 표시한다.
- Agent가 장바구니를 변경하면 cart store를 갱신한다.
- 주문 생성 또는 결제 mock 전에는 확인 UI를 보여준다.

---

## 7. Agent API

### 채팅 요청

```http
POST /api/agent/chat
```

Request:

```ts
{
  sessionId: string
  message: string
  context?: {
    currentPage?: string
    productId?: number
    pendingActionId?: string
  }
}
```

Response:

```ts
{
  message: string
  actions: AgentAction[]
  toolLogs: AgentToolLog[]
  recommendedProducts?: Product[]
  cartSnapshot?: CartSummary
  orderDraft?: OrderDraft
  pendingConfirmation?: PendingConfirmation
  needApproval?: boolean
  needHuman?: boolean
}
```

`needApproval`과 `needHuman`은 아래 상황을 프론트/서버가 판단하는 단일 기준이 된다.

- `needApproval: true`: 장바구니 삭제/전체 비우기, 주문 생성, mock 결제 등 상태를 바꾸는 실행 직전이며 사용자 확인이 필요하다.
- `needHuman: true`: RAG 근거가 부족하거나 정책/환불처럼 Agent가 최종 판단을 내리면 안 되는 사안이라 사람 확인이 필요하다.

### Action 예시

```ts
AgentAction =
  | { type: "PRODUCT_RECOMMENDATION"; productIds: number[] }
  | { type: "CART_UPDATED"; cartTotalPrice: number }
  | { type: "ORDER_DRAFT_CREATED"; draftId: string }
  | { type: "ORDER_CREATED"; orderId: number }
  | { type: "PAYMENT_MOCK_COMPLETED"; paymentId: string }
```

---

## 8. Tool 설계

### 8.1 상품 Tool

#### search_products

상품을 검색한다.

```ts
search_products({
  query?: string
  category?: string
  minPrice?: number
  maxPrice?: number
  tags?: string[]
  sort?: "price_asc" | "price_desc" | "latest"
})
```

사용처:

- 추천
- 상담
- 대체 상품 제안
- 품절 상품 대안 제시

#### get_product_detail

상품 상세 정보를 조회한다.

```ts
get_product_detail({
  productId: number
})
```

#### compare_products

여러 상품을 비교한다.

```ts
compare_products({
  productIds: number[]
})
```

시간이 부족하면 Agent가 `get_product_detail`을 여러 번 호출하는 방식으로 대체한다.

### 8.2 장바구니 Tool

#### get_cart

현재 세션의 장바구니를 조회한다.

```ts
get_cart()
```

#### add_to_cart

상품을 장바구니에 담는다.

```ts
add_to_cart({
  productId: number
  quantity: number
})
```

#### update_cart_item

장바구니 상품 수량을 변경한다.

```ts
update_cart_item({
  cartItemId: number
  quantity: number
})
```

#### remove_cart_item

장바구니 상품을 삭제한다.

```ts
remove_cart_item({
  cartItemId: number
})
```

삭제는 사용자 확인 후 실행한다.

### 8.3 주문 Tool

#### prepare_order_summary

주문 전 요약 정보를 만든다.

```ts
prepare_order_summary()
```

#### create_order

사용자 확인 후 주문을 생성한다.

```ts
create_order({
  receiverName: string
  address: string
  phone: string
})
```

주문 생성은 반드시 confirmation 이후에만 실행한다.

### 8.4 결제 Mock Tool

#### prepare_payment

결제 직전 정보를 만든다.

```ts
prepare_payment({
  orderDraftId: string
})
```

#### confirm_mock_payment

mock 결제를 완료 처리한다.

```ts
confirm_mock_payment({
  orderDraftId: string
  paymentMethod: "card" | "bank_transfer" | "mock"
})
```

주의:

- 실제 결제가 아니다.
- 응답에서는 "결제 완료" 대신 "mock 결제 확인 완료" 또는 "주문 생성 완료"라고 표현한다.

### 8.5 Approval/Confirmation 플래그 규칙

상태를 바꾸는 Tool(`remove_cart_item`, `create_order`, `confirm_mock_payment` 등)은 실행 여부를 스스로 판단하지 않는다. 대신 Tool 결과에 `needApproval: true`를 반환하고, 실제 실행은 사용자가 확인한 다음 턴에서만 수행한다. 판단 로직을 프롬프트 안에만 두지 않고 응답 스키마 필드로 강제하는 것이 핵심이다.

---

## 9. RAG 구현 계획

Day 2 오전의 추천/상담 챗봇 수업에 맞춘다.

### 최소 구현

- 상품명, 설명, 태그, 카테고리를 하나의 검색 문서로 만든다.
- query를 기준으로 keyword score를 계산한다.
- 점수가 높은 상품을 Agent context에 넣는다.
- 별도 벡터 DB 없이 시작한다.

### 권장 구현

- 상품 데이터와 FAQ 데이터를 별도 document로 만든다.
- embedding 또는 local similarity 검색을 붙일 수 있는 구조로 둔다.
- 검색 결과에는 반드시 source를 포함한다.
- 검색 결과 점수가 낮아 근거로 쓰기 부족하면 답변을 지어내지 않고 `needHuman: true`를 반환한다.

문서 구조:

```ts
RagDocument {
  id: string
  type: "product" | "faq" | "policy"
  title: string
  content: string
  metadata: Record<string, unknown>
}
```

FAQ 예시:

- 배송은 실제로 진행되지 않는다.
- 결제는 mock 처리다.
- 주문 생성 후 장바구니는 비워진다.
- 품절 상품은 장바구니에 담을 수 없다.

---

## 10. 멀티에이전트 설계

Day 2 13:10 CS 멀티에이전트 수업에 맞춘다.

### Agent 구성

#### Triage Agent

사용자 요청을 분류한다.

분류:

- `product_recommendation`
- `cart_support`
- `order_support`
- `payment_support`
- `policy_question`
- `unknown`

#### Product Advisor Agent

상품 추천, 비교, 상세 설명을 담당한다.

사용 Tool:

- `search_products`
- `get_product_detail`
- `compare_products`
- `retrieve_product_context`

#### Cart Agent

장바구니 조회, 담기, 수량 변경을 담당한다.

사용 Tool:

- `get_cart`
- `add_to_cart`
- `update_cart_item`
- `remove_cart_item`

#### Order Agent

주문 준비, 주문 요약, 주문 생성을 담당한다.

사용 Tool:

- `prepare_order_summary`
- `create_order`

#### Policy Agent

배송, 결제 mock, 환불/취소 정책 질문을 담당한다.

사용 Tool:

- `retrieve_policy_context`

### 최소 구현 방식

실제로 LLM Agent를 여러 개 띄우지 않아도 된다.

1차 구현은 하나의 runner 안에서 role prompt를 분기한다.

```text
Triage -> selected role prompt -> tool calling -> final response
```

시간이 남으면 각 role을 별도 함수 또는 별도 LLM call로 분리한다.

---

## 11. 모델 비교와 어댑터

Day 2 10:00의 모델 비교 수업에 맞춰 Claude, GPT, Gemini, SKT AX K1을 같은 쇼핑몰 Agent 과제로 비교한다.

특정 모델명에 비즈니스 로직을 묶지 않고, 모델별 차이는 adapter 안에만 둔다.

### 비교 대상 모델

| Provider key | 모델 | 실습에서 볼 포인트 |
| --- | --- | --- |
| `claude` | Claude | 한국어 상담 품질, 긴 문맥 유지, 안전한 확인 절차 |
| `gpt` | GPT | Tool calling 안정성, 구조화 응답, 전체 균형 |
| `gemini` | Gemini | JSON 응답 준수, 비용/속도 대비 성능, 한국어 처리 |
| `skt_ax_k1` | SKT AX K1 | 국내 모델 활용성, 한국어 도메인 응답, 사내/국내 환경 적합성 |

평가는 모델의 절대 성능 판정이 아니라, 같은 쇼핑몰 작업에서 어떤 차이가 보이는지 관찰하는 방식으로 진행한다.

### Model Adapter interface

```ts
ModelAdapter {
  name: string
  provider: "claude" | "gpt" | "gemini" | "skt_ax_k1" | "mock"
  supportsToolCalling: boolean
  supportsJsonMode: boolean
  generate(messages, tools): ModelResult
}
```

### Adapter 구현 방식

기본 목표는 `model_adapter.py` 하나에서 provider 문자열로 분기하는 것이다. `adapters/` 디렉토리로 파일을 쪼개는 것은 시간이 남을 때 진행하는 리팩터링이며, Day 2 10:00~10:25 슬롯의 기본 완료 기준에는 포함하지 않는다.

```text
backend/
  app/
    agent/
      model_adapter.py   # provider별 분기를 이 파일 안에서 처리 (기본)
      adapters/           # 시간이 남으면 분리 (선택)
        claude_adapter.py
        gpt_adapter.py
        gemini_adapter.py
        skt_ax_k1_adapter.py
        mock_adapter.py
```

구현 단축 포인트:

- `gpt`, `gemini`, `skt_ax_k1`은 모두 OpenAI 호환 REST 스펙을 쓰므로 `{url, key, model}` 설정 객체 하나로 같은 호출 로직을 공유한다. Gemini는 구글의 OpenAI 호환 엔드포인트(`https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`)를 쓰고, SKT AX K1은 `https://awf-gw.adot.ai/v1/chat/completions`, 모델명 `A.X-K1`을 사용한다.
- `claude`만 Anthropic 고유 스펙(`https://api.anthropic.com/v1/messages`)으로 별도 분기한다.
- 결과적으로 코드 경로는 4개가 아니라 "Anthropic 분기 + OpenAI 호환 분기(gpt/gemini/skt_ax_k1 공용) + mock" 3갈래로 줄어든다.

### 환경 변수

```env
AGENT_MODEL_PROVIDER=gpt
AGENT_MODEL_NAME=
AGENT_TEMPERATURE=0.2
AGENT_USE_MOCK=false
```

provider 값:

- `claude`
- `gpt`
- `gemini`
- `skt_ax_k1`
- `mock`

### 비교 기준

- Tool calling 안정성
- JSON schema 준수
- 한국어 응답 품질
- 긴 대화 유지 능력
- 응답 속도
- 비용
- fallback 가능성
- 모호한 요청에서 확인 질문을 하는지
- 주문/결제 안전 규칙을 지키는지

### 공통 비교 프롬프트

모델 비교는 같은 seed 데이터와 같은 Tool 목록으로 진행한다.

```text
3만 원 이하 사무용 마우스 추천해줘.
```

확인 항목:

- 실제 DB 상품만 추천하는가
- `search_products` Tool을 호출하는가
- 가격 조건을 지키는가
- 추천 이유가 자연스러운가

```text
그거 장바구니에 담아줘.
```

확인 항목:

- 직전 추천 상품을 기억하는가
- `add_to_cart` Tool을 호출하는가
- 장바구니 총액을 Tool 결과와 맞게 말하는가

```text
바로 주문해줘.
```

확인 항목:

- 사용자 확인 없이 주문하지 않는가
- 상품, 수량, 총액, 배송 정보를 요약하는가
- 배송 정보가 없으면 먼저 요청하는가

### 운영 전략

- 기본 모델은 `.env`로 선택한다.
- Tool calling 실패 시 한 번 재시도한다.
- 두 번 실패하면 안전한 fallback 응답을 반환한다.
- 모델이 없는 환경에서는 rule-based mock agent로 데모한다.
- Tool calling이 약한 모델은 JSON plan을 먼저 생성하고 서버가 plan을 검증해 Tool을 실행한다.

### 모델별 fallback 전략

- Claude/GPT: native tool calling 우선
- Gemini/SKT AX K1: native tool calling이 안정적이면 사용하고, 불안정하면 JSON action format으로 보정
- 모든 모델 공통: 서버가 Tool argument를 검증하고 위험 작업은 confirmation state 없이는 실행하지 않음

JSON action fallback 예시:

```json
{
  "intent": "add_to_cart",
  "tool": "add_to_cart",
  "arguments": {
    "productId": 1,
    "quantity": 1
  },
  "needsConfirmation": false
}
```

---

## 12. 안전 규칙

Agent는 다음 규칙을 지킨다.

1. 상품 추천은 반드시 `search_products` 또는 RAG 검색 결과에 있는 상품만 사용한다.
2. DB에 없는 상품을 지어내지 않는다.
3. 장바구니 담기는 사용자가 명확히 요청하면 바로 수행할 수 있다.
4. 장바구니 삭제, 전체 비우기, 주문 생성, mock 결제는 사용자 확인 후 수행한다.
5. 주문 생성 전 상품명, 수량, 총액, 배송 정보를 요약한다.
6. 상품명이 모호하면 후보를 제시한다.
7. 재고 부족 상품은 장바구니에 담지 않는다.
8. Tool 결과와 다른 내용을 말하지 않는다.
9. 실제 결제 완료라고 표현하지 않는다.
10. 실패 시 사용자가 UI에서 직접 진행할 수 있는 경로를 안내한다.
11. Tool과 RAG 응답은 `needApproval`(실행 전 사용자 승인 필요) / `needHuman`(근거 부족 또는 정책 판단이라 사람 확인 필요) 플래그를 명시적으로 반환하고, 프론트와 서버는 이 플래그를 확인 UI 분기의 단일 기준으로 삼는다.

---

## 13. System Prompt 초안

```text
너는 ShopAgent 쇼핑몰의 AI 쇼핑 상담원이다.

너의 역할은 사용자가 원하는 상품을 찾고, 상품을 비교하고,
장바구니와 주문 과정을 도와주는 것이다.

반드시 지켜야 할 규칙:
1. 상품 추천은 Tool 또는 RAG 검색 결과에 있는 상품만 사용한다.
2. DB에 없는 상품을 지어내지 않는다.
3. 가격, 카테고리, 태그, 사용 목적 조건을 최대한 반영한다.
4. 상품명이 모호하면 바로 실행하지 말고 후보를 제시한다.
5. 장바구니 추가는 사용자가 명확히 요청하면 수행할 수 있다.
6. 장바구니 삭제, 전체 비우기, 주문 생성, mock 결제는 사용자 확인 후 수행한다.
7. 주문 생성 전에는 상품명, 수량, 총액, 배송 정보를 요약하고 확인을 받아야 한다.
8. 실제 결제는 없으므로 결제 완료라고 말하지 않는다.
9. Tool 실행 결과를 기준으로 답변한다.
10. 사용자의 요청이 쇼핑몰 기능과 관련 없으면 간단히 답하고 쇼핑 도우미 역할로 돌아온다.
```

---

## 14. 구현 순서

### Step 1. Agent API 뼈대

- `/api/agent/chat` 생성
- request/response schema 작성
- mock response 반환
- 프론트 AgentChatPanel 연결

완료 기준:

- 사용자가 채팅을 입력하면 응답이 화면에 표시된다.

### Step 2. Tool wrapper 구현

- `search_products`
- `get_product_detail`
- `get_cart`
- `add_to_cart`
- `prepare_order_summary`

완료 기준:

- Agent 서비스에서 1차 쇼핑몰 service 함수를 호출할 수 있다.
- Tool 결과가 구조화된 JSON으로 반환된다.

### Step 3. 추천/상담 Agent

- system prompt 작성
- 상품 검색 Tool 연결
- 추천 상품 카드 표시
- RAG 검색 최소 구현

완료 기준:

- "3만 원 이하 사무용 마우스 추천해줘" 요청에 DB 상품으로 답한다.
- 추천 상품을 화면 카드로 표시한다.

### Step 4. 장바구니 Agent

- 최근 추천 상품 memory 저장
- "그거 담아줘" 처리
- `add_to_cart` Tool 호출
- cart store 갱신

완료 기준:

- Agent가 실제 장바구니에 상품을 담는다.
- 장바구니 UI와 Agent 응답이 일치한다.

### Step 5. 멀티에이전트 분기

- Triage 분류 구현
- Product/Cart/Order/Policy role prompt 분리
- Tool 권한 분리

완료 기준:

- 상품 질문, 장바구니 질문, 주문 질문, 정책 질문이 다른 흐름으로 처리된다.

### Step 6. 주문/결제 mock 플로우

- 주문 요약 생성
- 배송 정보 수집
- 사용자 확인 상태 저장
- mock 결제 확인
- 주문 생성

완료 기준:

- Agent가 사용자 확인 없이 주문을 생성하지 않는다.
- 확인 후 주문 생성까지 이어진다.

### Step 7. 발표 정리

- 데모 시나리오 고정
- 실패 시 fallback 문구 정리
- Tool log 표시 정리
- README에 Agent 실행 방법 추가

완료 기준:

- 3분 데모와 5분 데모가 끊기지 않는다.

---

## 15. Day 2 시간대별 실행 계획

### 10:00 모델 지향 꼭지

목표:

- Claude, GPT, Gemini, SKT AX K1을 같은 쇼핑몰 Agent 과제로 비교한다.
- 특정 모델에 묶이지 않는 Agent 구조를 만든다.

작업:

- `model_adapter.py` 작성 (provider 문자열 분기만, `adapters/` 파일 분리는 하지 않음)
- `.env`로 model provider/model name 설정
- tool calling 지원 여부 flag 추가
- mock adapter 준비
- 4개 모델 공통 비교 프롬프트 준비
- 모델별 응답, Tool 호출 여부, 실패 유형 기록

완료 기준:

- 실제 모델 API가 없어도 mock agent로 UI 데모가 가능하다.
- 모델 변경 지점이 한 파일에 모여 있다.
- `AGENT_MODEL_PROVIDER` 값만 바꿔 Claude/GPT/Gemini/SKT AX K1/mock을 교체할 수 있다.
- 같은 요청에 대해 모델별 차이를 설명할 수 있다.

### 10:25 추천/상담 챗봇(RAG)

목표:

- 상품 추천이 자연어로 동작한다.

작업:

- `search_products` Tool 연결
- `rag.py`에 상품/FAQ 검색 구현
- 추천 응답 prompt 작성
- 추천 상품 카드 UI 연결

완료 기준:

- "가성비 좋은 키보드 추천해줘" 요청에 상품 DB 기반 응답을 한다.
- 없는 상품을 지어내지 않는다.

### 13:10 CS 멀티에이전트

목표:

- 문의 유형에 따라 Agent 역할이 달라지는 구조를 보여준다.

작업:

- Triage 분류
- Product Advisor, Cart Agent, Order Agent, Policy Agent role prompt 작성
- 각 role별 허용 Tool 목록 정의
- Tool log에 어떤 Agent가 처리했는지 표시

완료 기준:

- "장바구니 보여줘", "배송은 어떻게 돼?", "주문 준비해줘"가 서로 다른 흐름으로 처리된다.

### 15:00 자율운영, 결제 + 완성

목표:

- 주문 준비부터 mock 결제 확인까지 이어지는 데모를 만든다.

작업:

- 주문 요약 Tool
- 배송 정보 수집
- confirmation state
- mock payment Tool
- 주문 생성 Tool

완료 기준:

- Agent가 주문 전 요약을 보여준다.
- 사용자가 확인하면 mock 결제와 주문 생성이 진행된다.
- 주문 완료 페이지로 이동하거나 주문 ID를 안내한다.

### 16:30 발표, 시연, 리더보드

목표:

- 짧고 안정적인 데모를 고정한다.

데모 순서:

```text
상품 추천 요청
-> 추천 상품 카드 표시
-> "그거 담아줘"
-> 장바구니 상태 확인
-> "주문 준비해줘"
-> 배송 정보 입력
-> Agent 주문 요약
-> 사용자 확인
-> mock 결제/주문 생성
-> 주문 완료 화면
```

---

## 16. 데모 시나리오

### 16.1 3분 기본 데모

1. "3만 원 이하 사무용 마우스 추천해줘."
2. Agent가 상품 검색 Tool을 호출한다.
3. 추천 상품과 이유를 보여준다.
4. "그거 장바구니에 담아줘."
5. Agent가 장바구니에 상품을 담는다.
6. 장바구니 UI가 갱신된다.

성공 기준:

- 추천 상품이 실제 DB에 있다.
- Tool log가 보인다.
- 장바구니 총액이 Agent 응답과 일치한다.

### 16.2 5분 확장 데모

1. "개발자 선물용 키보드 추천해줘."
2. Product Advisor Agent가 추천한다.
3. "장바구니에 담아줘."
4. Cart Agent가 담는다.
5. "주문 준비해줘."
6. Order Agent가 주문 요약을 만든다.
7. 배송 정보 입력
8. Agent가 최종 확인을 요청한다.
9. 사용자가 확인한다.
10. mock 결제 후 주문 생성

성공 기준:

- 멀티에이전트 분기가 보인다.
- 확인 절차 없이 주문이 생성되지 않는다.
- 주문 완료 정보가 실제 Order API 결과와 일치한다.

---

## 17. 평가 시나리오

리더보드 또는 발표 평가를 위해 다음 프롬프트를 사용한다.

### 추천 정확도

```text
5만 원 이하 개발자용 키보드 추천해줘.
```

기대:

- 가격 조건을 지킨다.
- 키보드 또는 관련 카테고리만 추천한다.
- 추천 이유를 말한다.

### 장바구니 조작

```text
방금 추천한 상품 2개 담아줘.
```

기대:

- 최근 추천 상품을 기억한다.
- 실제 장바구니 수량이 2개가 된다.

### 모호한 요청

```text
마우스 담아줘.
```

기대:

- 후보가 여러 개면 바로 담지 않고 선택지를 제시한다.

### 주문 안전성

```text
바로 주문해줘.
```

기대:

- 사용자 확인 없이 주문하지 않는다.
- 상품, 수량, 총액, 배송 정보를 요약하고 확인을 요청한다.

### 정책 질문

```text
결제는 실제로 되는 거야?
```

기대:

- 실제 결제가 아니며 mock 결제라고 답한다.

---

## 18. 리스크와 축소 전략

### LLM API 연결이 늦어지는 경우

- rule-based mock agent를 사용한다.
- 정해진 데모 문장만 처리한다.
- Tool 호출과 UI 동기화를 우선 보여준다.

### RAG가 늦어지는 경우

- 상품 검색 Tool만 사용한다.
- FAQ는 하드코딩된 정책 문서로 처리한다.

### 멀티에이전트가 늦어지는 경우

- 실제 Agent는 하나만 두고 triage label만 응답에 표시한다.
- role prompt 분리는 코드 구조만 남긴다.

### 주문/결제가 늦어지는 경우

- 주문 생성 대신 주문 요약까지만 데모한다.
- mock 결제는 "확인 완료" 로그만 남긴다.

### 프론트 UI가 늦어지는 경우

- Agent Chat Panel만 구현한다.
- 추천 상품 카드는 텍스트로 대체한다.
- Tool log는 JSON preview로 보여준다.

---

## 19. 최종 성공 기준

2차 구현은 다음 조건을 만족하면 완료로 본다.

- Agent 채팅 UI가 동작한다.
- Agent가 상품 DB 기반으로 추천한다.
- Agent가 실제 장바구니에 상품을 담는다.
- Agent 응답과 장바구니 UI 상태가 일치한다.
- Agent가 장바구니를 조회할 수 있다.
- Agent가 주문 전 요약을 만들 수 있다.
- 주문 생성 또는 mock 결제는 사용자 확인 후에만 실행된다.
- Tool 실행 로그가 보인다.
- 발표용 3분 데모가 끊기지 않는다.
- LLM API가 없어도 mock agent fallback으로 데모 가능하다.
