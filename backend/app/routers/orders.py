from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.routers.common import optional_user_id, raise_http_error, require_session_id
from backend.app.schemas.order import OrderCreate, OrderCreatedRead, OrderRead, PaymentConfirmRequest
from backend.app.services import order_service
from backend.app.services.errors import ServiceError


router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("", response_model=list[OrderRead])
def list_orders(
    session_id: str = Depends(require_session_id),
    user_id: int | None = Depends(optional_user_id),
    db: Session = Depends(get_db),
):
    return order_service.list_orders(db, session_id, user_id)


@router.post("", response_model=OrderCreatedRead, status_code=201)
def create_order(
    payload: OrderCreate,
    session_id: str = Depends(require_session_id),
    user_id: int | None = Depends(optional_user_id),
    db: Session = Depends(get_db),
):
    try:
        return order_service.create_order(db, session_id, payload, user_id)
    except ServiceError as error:
        raise_http_error(error)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: int,
    session_id: str = Depends(require_session_id),
    user_id: int | None = Depends(optional_user_id),
    db: Session = Depends(get_db),
):
    try:
        return order_service.get_order(db, session_id, order_id, user_id)
    except ServiceError as error:
        raise_http_error(error)


@router.post("/{order_id}/confirm-payment", response_model=OrderRead)
def confirm_payment(
    order_id: int,
    payload: PaymentConfirmRequest,
    session_id: str = Depends(require_session_id),
    user_id: int | None = Depends(optional_user_id),
    db: Session = Depends(get_db),
):
    try:
        return order_service.confirm_payment(db, session_id, order_id, payload, user_id)
    except ServiceError as error:
        raise_http_error(error)
