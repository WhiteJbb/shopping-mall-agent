from sqlalchemy.orm import Session

from backend.app.models.cart import CartItem
from backend.app.models.product import Product
from backend.app.schemas.cart import CartItemCreate
from backend.app.services.errors import ConflictError, NotFoundError, ServiceValidationError


def get_cart_summary(db: Session, session_id: str) -> dict:
    items = (
        db.query(CartItem)
        .filter(CartItem.session_id == session_id)
        .join(CartItem.product)
        .order_by(CartItem.created_at.asc(), CartItem.id.asc())
        .all()
    )
    total_quantity = sum(item.quantity for item in items)
    total_price = sum(item.quantity * item.product.price for item in items)
    return {
        "items": items,
        "total_quantity": total_quantity,
        "total_price": total_price,
    }


def add_item(db: Session, session_id: str, payload: CartItemCreate) -> dict:
    product = db.get(Product, payload.product_id)
    if not product:
        raise NotFoundError("Product not found")
    if product.stock <= 0:
        raise ConflictError("Product is out of stock")

    existing = (
        db.query(CartItem)
        .filter(CartItem.session_id == session_id, CartItem.product_id == payload.product_id)
        .one_or_none()
    )
    next_quantity = payload.quantity + (existing.quantity if existing else 0)
    if next_quantity > product.stock:
        raise ConflictError("Requested quantity exceeds available stock")

    if existing:
        existing.quantity = next_quantity
    else:
        db.add(
            CartItem(
                session_id=session_id,
                product_id=payload.product_id,
                quantity=payload.quantity,
            )
        )

    db.commit()
    return get_cart_summary(db, session_id)


def update_item(db: Session, session_id: str, cart_item_id: int, quantity: int) -> dict:
    item = _get_cart_item(db, session_id, cart_item_id)
    if quantity < 1:
        raise ServiceValidationError("Quantity must be at least 1")
    if quantity > item.product.stock:
        raise ConflictError("Requested quantity exceeds available stock")

    item.quantity = quantity
    db.commit()
    return get_cart_summary(db, session_id)


def remove_item(db: Session, session_id: str, cart_item_id: int) -> None:
    item = _get_cart_item(db, session_id, cart_item_id)
    db.delete(item)
    db.commit()


def clear_cart(db: Session, session_id: str) -> None:
    db.query(CartItem).filter(CartItem.session_id == session_id).delete()
    db.commit()


def _get_cart_item(db: Session, session_id: str, cart_item_id: int) -> CartItem:
    item = (
        db.query(CartItem)
        .filter(CartItem.id == cart_item_id, CartItem.session_id == session_id)
        .one_or_none()
    )
    if not item:
        raise NotFoundError("Cart item not found")
    return item
