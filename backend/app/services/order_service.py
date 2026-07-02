from datetime import datetime
from uuid import uuid4

from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.app.models.cart import CartItem
from backend.app.models.order import Order, OrderItem
from backend.app.schemas.order import OrderCreate
from backend.app.services.errors import ConflictError, NotFoundError, ServiceValidationError


def create_order(
    db: Session,
    session_id: str,
    payload: OrderCreate,
    user_id: int | None = None,
) -> Order:
    items = (
        db.query(CartItem)
        .filter(CartItem.session_id == session_id)
        .join(CartItem.product)
        .order_by(CartItem.created_at.asc(), CartItem.id.asc())
        .all()
    )
    if not items:
        raise ServiceValidationError("Cart is empty")

    for item in items:
        if item.quantity > item.product.stock:
            raise ConflictError(f"Not enough stock for {item.product.name}")

    total_price = sum(item.quantity * item.product.price for item in items)
    order = Order(
        order_number=_create_order_number(),
        session_id=session_id,
        user_id=user_id,
        total_price=total_price,
        receiver_name=payload.receiver_name,
        address=payload.address,
        phone=payload.phone,
        status="CREATED",
    )

    for item in items:
        item.product.stock -= item.quantity
        order.items.append(
            OrderItem(
                product_id=item.product_id,
                product_name=item.product.name,
                price=item.product.price,
                quantity=item.quantity,
            )
        )
        db.delete(item)

    db.add(order)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(order)
    return order


def get_order(db: Session, session_id: str, order_id: int, user_id: int | None = None) -> Order:
    query = db.query(Order).filter(Order.id == order_id)
    query = query.filter(_owner_filter(session_id, user_id))
    order = query.one_or_none()
    if not order:
        raise NotFoundError("Order not found")
    return order


def list_orders(db: Session, session_id: str, user_id: int | None = None) -> list[Order]:
    return (
        db.query(Order)
        .filter(_owner_filter(session_id, user_id))
        .order_by(Order.created_at.desc(), Order.id.desc())
        .all()
    )


def _owner_filter(session_id: str, user_id: int | None):
    if user_id is not None:
        return or_(Order.session_id == session_id, Order.user_id == user_id)
    return Order.session_id == session_id


def _create_order_number() -> str:
    today = datetime.now().strftime("%Y%m%d")
    suffix = uuid4().hex[:8].upper()
    return f"ORD-{today}-{suffix}"
