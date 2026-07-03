from datetime import datetime, timezone

from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.app.agent import inquiry_pipeline
from backend.app.models.agent_trace import AgentTraceStep
from backend.app.models.customer_inquiry import CustomerInquiry
from backend.app.schemas.customer_inquiry import CustomerInquiryCreate
from backend.app.services import agent_settings_service, order_service
from backend.app.services.errors import ConflictError, NotFoundError, ServiceError


def create_inquiry(
    db: Session,
    payload: CustomerInquiryCreate,
    session_id: str,
    user_id: int | None = None,
) -> CustomerInquiry:
    # 실제 고객에게 어떤 모드(혼합/SK전용)로 응답할지는 고객이 아니라 관리자 설정이 결정한다.
    mode = agent_settings_service.get_settings(db).active_mode

    inquiry = CustomerInquiry(
        session_id=session_id,
        user_id=user_id,
        order_id=payload.order_id,
        name=payload.name,
        contact=payload.contact,
        content=payload.content,
        mode=mode,
        status="PENDING",
    )
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)

    try:
        result = inquiry_pipeline.run_inquiry_pipeline(db, payload.content, mode, payload.order_id)
    except Exception:
        # 파이프라인이 예상치 못하게 실패해도 문의가 PENDING 상태로 방치되지 않도록,
        # 사람 확인이 필요한 상태로 명확히 마무리한다.
        inquiry.category = None
        inquiry.answer = "시스템 오류로 자동 응답을 생성하지 못했습니다. 상담원이 확인 후 안내드리겠습니다."
        inquiry.needs_human = True
        inquiry.status = "ESCALATED"
        inquiry.resolved_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(inquiry)
        return inquiry

    inquiry.category = result["category"]
    inquiry.answer = result["answer"]
    inquiry.needs_human = result["needs_human"]
    inquiry.status = "ESCALATED" if result["needs_human"] else "ANSWERED"
    inquiry.resolved_at = datetime.now(timezone.utc)
    if result["order_id"] is not None:
        inquiry.order_id = result["order_id"]
    if result["proposed_action"]:
        inquiry.proposed_action = result["proposed_action"]
        inquiry.action_status = "PENDING"

    for step in result["steps"]:
        db.add(AgentTraceStep(inquiry_id=inquiry.id, **step))

    db.commit()
    db.refresh(inquiry)
    return inquiry


def get_inquiry(db: Session, inquiry_id: int) -> CustomerInquiry:
    inquiry = db.query(CustomerInquiry).filter(CustomerInquiry.id == inquiry_id).one_or_none()
    if not inquiry:
        raise NotFoundError("Inquiry not found")
    return inquiry


def list_inquiries(db: Session) -> list[CustomerInquiry]:
    return db.query(CustomerInquiry).order_by(CustomerInquiry.created_at.desc()).all()


def list_my_inquiries(db: Session, session_id: str, user_id: int | None = None) -> list[CustomerInquiry]:
    query = db.query(CustomerInquiry)
    if user_id is not None:
        query = query.filter(or_(CustomerInquiry.session_id == session_id, CustomerInquiry.user_id == user_id))
    else:
        query = query.filter(CustomerInquiry.session_id == session_id)
    return query.order_by(CustomerInquiry.created_at.desc()).all()


def approve_action(db: Session, inquiry_id: int) -> CustomerInquiry:
    inquiry = get_inquiry(db, inquiry_id)
    if inquiry.action_status != "PENDING":
        raise ConflictError(f"승인 대기 상태가 아닙니다: {inquiry.action_status}")
    if not inquiry.order_id or inquiry.proposed_action != "cancel_order":
        raise ConflictError("실행할 수 있는 조치가 없습니다.")

    try:
        order_service.cancel_order(db, inquiry.order_id, reason=f"1:1 문의 #{inquiry.id} 승인 처리")
    except ServiceError:
        inquiry.action_status = "FAILED"
        db.commit()
        raise

    inquiry.action_status = "EXECUTED"
    db.commit()
    db.refresh(inquiry)
    return inquiry


def reject_action(db: Session, inquiry_id: int) -> CustomerInquiry:
    inquiry = get_inquiry(db, inquiry_id)
    if inquiry.action_status != "PENDING":
        raise ConflictError(f"승인 대기 상태가 아닙니다: {inquiry.action_status}")

    inquiry.action_status = "REJECTED"
    db.commit()
    db.refresh(inquiry)
    return inquiry
