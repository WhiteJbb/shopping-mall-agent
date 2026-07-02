from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.routers.common import raise_http_error, require_session_id
from backend.app.schemas.cart import CartItemCreate, CartItemUpdate, CartRead
from backend.app.services import cart_service
from backend.app.services.errors import ServiceError


router = APIRouter(prefix="/api/cart", tags=["cart"])


@router.get("", response_model=CartRead)
def get_cart(
    session_id: str = Depends(require_session_id),
    db: Session = Depends(get_db),
):
    return cart_service.get_cart_summary(db, session_id)


@router.post("/items", response_model=CartRead, status_code=201)
def add_cart_item(
    payload: CartItemCreate,
    session_id: str = Depends(require_session_id),
    db: Session = Depends(get_db),
):
    try:
        return cart_service.add_item(db, session_id, payload)
    except ServiceError as error:
        raise_http_error(error)


@router.patch("/items/{cart_item_id}", response_model=CartRead)
def update_cart_item(
    cart_item_id: int,
    payload: CartItemUpdate,
    session_id: str = Depends(require_session_id),
    db: Session = Depends(get_db),
):
    try:
        return cart_service.update_item(db, session_id, cart_item_id, payload.quantity)
    except ServiceError as error:
        raise_http_error(error)


@router.delete("/items/{cart_item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_cart_item(
    cart_item_id: int,
    session_id: str = Depends(require_session_id),
    db: Session = Depends(get_db),
):
    try:
        cart_service.remove_item(db, session_id, cart_item_id)
    except ServiceError as error:
        raise_http_error(error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart(
    session_id: str = Depends(require_session_id),
    db: Session = Depends(get_db),
):
    cart_service.clear_cart(db, session_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
