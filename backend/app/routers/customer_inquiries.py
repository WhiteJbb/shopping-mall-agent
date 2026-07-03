from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.routers.common import optional_user_id, raise_http_error, require_session_id
from backend.app.schemas.customer_inquiry import CustomerInquiryCreate, CustomerInquiryDetailRead, CustomerInquiryRead
from backend.app.services import customer_inquiry_service
from backend.app.services.errors import ServiceError


router = APIRouter(prefix="/api/inquiries", tags=["customer-inquiries"])


@router.post("", response_model=CustomerInquiryDetailRead, status_code=201)
def create_inquiry(
    payload: CustomerInquiryCreate,
    db: Session = Depends(get_db),
    session_id: str = Depends(require_session_id),
    user_id: int | None = Depends(optional_user_id),
):
    try:
        return customer_inquiry_service.create_inquiry(db, payload, session_id, user_id)
    except ServiceError as error:
        raise_http_error(error)


@router.get("", response_model=list[CustomerInquiryRead])
def list_my_inquiries(
    db: Session = Depends(get_db),
    session_id: str = Depends(require_session_id),
    user_id: int | None = Depends(optional_user_id),
):
    return customer_inquiry_service.list_my_inquiries(db, session_id, user_id)


@router.get("/{inquiry_id}", response_model=CustomerInquiryDetailRead)
def get_inquiry(inquiry_id: int, db: Session = Depends(get_db)):
    try:
        return customer_inquiry_service.get_inquiry(db, inquiry_id)
    except ServiceError as error:
        raise_http_error(error)
