from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.app.models.cart import CartItem
from backend.app.models.order import Order, OrderItem
from backend.app.models.product import Product
from backend.app.schemas.order import OrderCreate, PaymentConfirmRequest
from backend.app.services import toss_client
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


def create_direct_order(
    db: Session,
    session_id: str,
    product_id: int,
    quantity: int,
    receiver_name: str,
    address: str,
    phone: str,
    user_id: int | None = None,
) -> Order:
    """장바구니를 거치지 않고 상품 하나로 바로 주문을 만든다.

    쇼핑 에이전트(챗봇 주문 대행)가 쓰는 경로다. 장바구니를 통해 만들면 사용자가
    브라우징 중 담아둔 다른 상품까지 같이 주문에 묶여버릴 수 있어 별도로 둔다.
    """
    product = db.query(Product).filter(Product.id == product_id).one_or_none()
    if not product:
        raise NotFoundError("Product not found")
    if quantity < 1:
        raise ServiceValidationError("Quantity must be at least 1")
    if quantity > product.stock:
        raise ConflictError(f"재고가 부족합니다: {product.name} (재고 {product.stock}개)")

    order = Order(
        order_number=_create_order_number(),
        session_id=session_id,
        user_id=user_id,
        total_price=product.price * quantity,
        receiver_name=receiver_name,
        address=address,
        phone=phone,
        status="CREATED",
    )
    product.stock -= quantity
    order.items.append(
        OrderItem(
            product_id=product.id,
            product_name=product.name,
            price=product.price,
            quantity=quantity,
        )
    )

    db.add(order)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(order)
    return order


def confirm_payment(
    db: Session,
    session_id: str,
    order_id: int,
    payload: PaymentConfirmRequest,
    user_id: int | None = None,
) -> Order:
    order = get_order(db, session_id, order_id, user_id)

    if order.status == "PAID":
        raise ConflictError("Order is already paid")
    if order.status != "CREATED":
        raise ConflictError(f"Order is not payable in status {order.status}")
    if payload.order_id != order.order_number:
        raise ServiceValidationError("orderId does not match the order")
    if payload.amount != order.total_price:
        raise ServiceValidationError("amount does not match the order total")

    try:
        result = toss_client.confirm_payment(payload.payment_key, payload.order_id, payload.amount)
    except toss_client.TossPaymentError as error:
        order.status = "PAYMENT_FAILED"
        db.commit()
        raise ConflictError(str(error)) from error

    order.status = "PAID"
    order.payment_key = result.get("paymentKey", payload.payment_key)
    order.paid_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(order)
    return order


def get_order(db: Session, session_id: str, order_id: int, user_id: int | None = None) -> Order:
    query = db.query(Order).filter(Order.id == order_id)
    query = query.filter(_owner_filter(session_id, user_id))
    order = query.one_or_none()
    if not order:
        raise NotFoundError("Order not found")
    return order


def get_order_by_id(db: Session, order_id: int) -> Order:
    """소유자 필터 없이 주문을 조회한다. 관리자 승인 후 취소/환불을 실행할 때만 쓴다."""
    order = db.query(Order).filter(Order.id == order_id).one_or_none()
    if not order:
        raise NotFoundError("Order not found")
    return order


def cancel_order(db: Session, order_id: int, reason: str = "고객 요청") -> Order:
    order = get_order_by_id(db, order_id)

    if order.status == "CANCELLED":
        raise ConflictError("이미 취소된 주문입니다.")
    if order.status not in ("CREATED", "PAYMENT_FAILED", "PAID"):
        raise ConflictError(f"취소할 수 없는 주문 상태입니다: {order.status}")

    if order.status == "PAID" and order.payment_key:
        try:
            toss_client.cancel_payment(order.payment_key, reason)
        except toss_client.TossPaymentError as error:
            raise ConflictError(str(error)) from error

    for item in order.items:
        product = db.query(Product).filter(Product.id == item.product_id).one_or_none()
        if product:
            product.stock += item.quantity

    order.status = "CANCELLED"
    db.commit()
    db.refresh(order)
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
