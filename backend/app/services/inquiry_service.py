from sqlalchemy.orm import Session

from backend.app.models.inquiry import Inquiry
from backend.app.schemas.inquiry import InquiryCreate
from backend.app.services.product_service import get_product


def list_inquiries(db: Session, product_id: int) -> list[Inquiry]:
    get_product(db, product_id)
    return (
        db.query(Inquiry)
        .filter(Inquiry.product_id == product_id)
        .order_by(Inquiry.created_at.desc(), Inquiry.id.desc())
        .all()
    )


def create_inquiry(db: Session, product_id: int, payload: InquiryCreate) -> Inquiry:
    get_product(db, product_id)
    inquiry = Inquiry(
        product_id=product_id,
        author_name=payload.author_name,
        question=payload.question,
    )
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)
    return inquiry
