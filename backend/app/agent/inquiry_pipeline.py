import json
import re
import time

from sqlalchemy.orm import Session

from backend.app.agent import model_adapter, prompts, rag
from backend.app.agent.model_adapter import ModelAdapterError
from backend.app.agent.prompts import INQUIRY_CATEGORIES
from backend.app.models.order import Order

# SK 전용 분기는 비교 기준선(baseline) 역할이라 관리자 설정과 무관하게 항상 고정한다.
_SK_ONLY_PROVIDERS = {"classifier": "skt_ax_k1", "handler": "skt_ax_k1", "reviewer": "skt_ax_k1"}

_ORDER_NUMBER_PATTERN = re.compile(r"ORD-\d{8}-[A-Z0-9]{8}")

_POLICY_TEXT = {
    "주문배송": (
        "배송 정책: 결제 완료 후 1~2영업일 내 출고되며, 출고 후 평균 2~3일 내 도착합니다. "
        "주문번호(ORD-로 시작)를 알려주시면 정확한 배송 상태를 조회할 수 있습니다."
    ),
    "결제환불": (
        "환불 정책: 상품 수령 후 7일 이내 미개봉 상태면 전액 환불이 가능합니다. "
        "단순 변심 반품은 왕복 배송비가 고객 부담입니다. "
        "정확한 처리를 위해 주문번호(ORD-로 시작)가 필요합니다."
    ),
    "기타": "DeskGear 고객센터 운영시간은 평일 10:00~18:00이며, 주말/공휴일은 휴무입니다.",
}


def resolve_providers(mode: str, db: Session) -> dict:
    if mode == "sk_only":
        return dict(_SK_ONLY_PROVIDERS)
    from backend.app.services import agent_settings_service

    return agent_settings_service.resolve_mixed_providers(db)


def run_inquiry_pipeline(db: Session, content: str, mode: str, order_id: int | None = None) -> dict:
    providers = resolve_providers(mode, db)
    return _execute(db, content, providers, order_id)


def run_inquiry_compare(db: Session, content: str, order_id: int | None = None) -> dict:
    return {
        "mixed": _execute(db, content, resolve_providers("mixed", db), order_id),
        "sk_only": _execute(db, content, resolve_providers("sk_only", db), order_id),
    }


# 이 액션은 사람이 승인해야만 실제로 실행된다 (backend/app/services/customer_inquiry_service.py의
# approve_action 참고). 분류 에이전트가 여기서 하는 일은 "돈이 오가는 액션이 필요해 보이는지" 표시하는
# 것뿐이고, 실행 여부의 최종 판단은 항상 관리자 페이지의 사람 몫이다.
_CANCELLABLE_STATUSES = ("CREATED", "PAYMENT_FAILED", "PAID")


def _execute(db: Session, content: str, providers: dict, order_id: int | None = None) -> dict:
    classify_result, classify_step = _run_classifier(providers["classifier"], content)
    category = classify_result.get("category") if classify_result else None
    if category not in INQUIRY_CATEGORIES:
        category = "기타"
    requested_action = classify_result.get("requested_action") if classify_result else None

    # 분류가 애매하게 나와도(예: "주문 취소"를 결제환불 대신 주문배송으로 분류) cancel_order 의도가
    # 잡혔으면 주문은 항상 조회한다 — 카테고리 라벨보다 requested_action 신호를 더 신뢰한다.
    needs_order_lookup = category in ("주문배송", "결제환불") or requested_action == "cancel_order"
    order = _resolve_order(db, content, order_id) if needs_order_lookup else None
    context_text, tool_used = _build_context(db, category, content, order)
    draft_answer, handler_step = _run_handler(providers["handler"], category, content, context_text, tool_used)
    review_result, reviewer_step = _run_reviewer(providers["reviewer"], content, draft_answer)

    needs_human = bool(classify_result and classify_result.get("needs_human"))
    if review_result and review_result.get("final_answer"):
        final_answer = review_result["final_answer"]
        needs_human = needs_human or bool(review_result.get("needs_human")) or not review_result.get("approved", True)
    else:
        final_answer = draft_answer or "죄송합니다, 답변 생성에 실패해 상담원 확인이 필요합니다."
        needs_human = True

    proposed_action = None
    resolved_order_id = order.id if order else None
    if (
        requested_action == "cancel_order"
        and order is not None
        and order.status in _CANCELLABLE_STATUSES
    ):
        proposed_action = "cancel_order"
        final_answer = (
            f"{final_answer}\n\n[처리 안내] 주문 취소/환불 신청이 접수되었습니다 (주문번호: {order.order_number}). "
            "담당자 확인 후 처리되며, 완료되면 별도로 안내드립니다."
        )

    return {
        "category": category,
        "answer": final_answer,
        "needs_human": needs_human,
        "steps": [classify_step, handler_step, reviewer_step],
        "proposed_action": proposed_action,
        "order_id": resolved_order_id,
    }


def _run_classifier(provider: str, content: str) -> tuple[dict | None, dict]:
    started = time.perf_counter()
    messages = [{"role": "user", "content": content}]
    try:
        raw = model_adapter.generate(provider, prompts.CLASSIFIER_SYSTEM_PROMPT, messages)
        parsed = _parse_json(raw)
        return parsed, _build_step(1, "classifier", provider, content, raw, parsed, started, None, None)
    except ModelAdapterError as error:
        return None, _build_step(1, "classifier", provider, content, None, None, started, None, str(error))


def _run_handler(
    provider: str, category: str, content: str, context_text: str, tool_used: str | None
) -> tuple[str | None, dict]:
    started = time.perf_counter()
    system_prompt = prompts.build_handler_prompt(category, context_text)
    messages = [{"role": "user", "content": content}]
    try:
        raw = model_adapter.generate(provider, system_prompt, messages)
        return raw, _build_step(2, "handler", provider, content, raw, None, started, tool_used, None)
    except ModelAdapterError as error:
        return None, _build_step(2, "handler", provider, content, None, None, started, tool_used, str(error))


def _run_reviewer(provider: str, content: str, draft_answer: str | None) -> tuple[dict | None, dict]:
    started = time.perf_counter()
    review_input = f"[고객 문의]\n{content}\n\n[상담원 초안]\n{draft_answer or '(초안 생성 실패)'}"
    messages = [{"role": "user", "content": review_input}]
    try:
        raw = model_adapter.generate(provider, prompts.REVIEWER_SYSTEM_PROMPT, messages)
        parsed = _parse_json(raw)
        return parsed, _build_step(3, "reviewer", provider, review_input, raw, parsed, started, None, None)
    except ModelAdapterError as error:
        return None, _build_step(3, "reviewer", provider, review_input, None, None, started, None, str(error))


def _build_context(db: Session, category: str, content: str, order: Order | None) -> tuple[str, str | None]:
    if category == "상품문의":
        docs = rag.search(db, content, top_k=3)
        if not docs:
            return "(관련 상품 정보를 찾지 못했습니다.)", "product_rag"
        return "\n\n".join(doc["context"] for doc in docs), "product_rag"

    if category in ("주문배송", "결제환불"):
        if order:
            lines = [
                f"[주문] {order.order_number}",
                f"상태: {order.status} / 총액: {order.total_price:,}원",
                f"수령인: {order.receiver_name} / 배송지: {order.address}",
                "상품: " + ", ".join(f"{item.product_name} x{item.quantity}" for item in order.items),
            ]
            return "\n".join(lines), "order_lookup"
        return _POLICY_TEXT[category], "policy_faq"

    return _POLICY_TEXT["기타"], "policy_faq"


def _resolve_order(db: Session, content: str, order_id: int | None) -> Order | None:
    """문의에 첨부된 주문을 찾는다. 프론트에서 명시적으로 고른 order_id를 우선하고,
    없으면 기존처럼 문의 본문에서 주문번호(ORD-...)를 정규식으로 찾는다."""
    if order_id is not None:
        order = db.query(Order).filter(Order.id == order_id).one_or_none()
        if order:
            return order
    return _find_order_from_text(db, content)


def _find_order_from_text(db: Session, content: str) -> Order | None:
    match = _ORDER_NUMBER_PATTERN.search(content.upper())
    if not match:
        return None
    return db.query(Order).filter(Order.order_number == match.group(0)).one_or_none()


def _parse_json(text: str | None) -> dict | None:
    if not text:
        return None
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _build_step(
    step_order: int,
    role: str,
    provider: str,
    input_text: str,
    output_text: str | None,
    parsed: dict | None,
    started: float,
    tool_used: str | None,
    error: str | None,
) -> dict:
    return {
        "step_order": step_order,
        "agent_role": role,
        "provider": provider,
        "model_name": model_adapter.resolve_model(provider),
        "tool_used": tool_used,
        "input_text": input_text,
        "output_text": output_text,
        "decision_json": json.dumps(parsed, ensure_ascii=False) if parsed is not None else None,
        "latency_ms": int((time.perf_counter() - started) * 1000),
        "error": error,
    }
