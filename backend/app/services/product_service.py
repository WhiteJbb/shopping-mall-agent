from sqlalchemy.orm import Session

from backend.app.models.product import Product
from backend.app.schemas.product import ProductCreate, SortOption
from backend.app.services.errors import NotFoundError, ServiceValidationError


ALLOWED_CATEGORIES = (
    "keyboard",
    "mouse",
    "monitor",
    "earphone",
    "charger",
    "laptop_accessory",
)

CATEGORY_IMAGE_URLS = {
    "keyboard": "/assets/product-images/keyboard-1.png",
    "mouse": "/assets/product-images/mouse-1.png",
    "monitor": "/assets/product-images/monitor-1.png",
    "earphone": "/assets/product-images/earphone-1.jpg",
    "charger": "/assets/product-images/charger-1.png",
    "laptop_accessory": "/assets/product-images/laptop-accessory-1.jpg",
}


def list_products(
    db: Session,
    q: str | None = None,
    category: str | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    sort: SortOption | None = None,
) -> list[Product]:
    products = list(db.query(Product).all())

    if q:
        term = q.strip().lower()
        products = [
            product
            for product in products
            if term in product.name.lower()
            or term in product.description.lower()
            or term in product.category.lower()
            or any(term in tag.lower() for tag in product.tags)
        ]

    if category:
        products = [product for product in products if product.category == category]

    if min_price is not None:
        products = [product for product in products if product.price >= min_price]

    if max_price is not None:
        products = [product for product in products if product.price <= max_price]

    if sort == "price_asc":
        products.sort(key=lambda product: (product.price, product.id))
    elif sort == "price_desc":
        products.sort(key=lambda product: (-product.price, product.id))
    else:
        products.sort(key=lambda product: (product.created_at, product.id), reverse=True)

    return products


def get_product(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if not product:
        raise NotFoundError("Product not found")
    return product


def create_product(db: Session, payload: ProductCreate) -> Product:
    if payload.category not in ALLOWED_CATEGORIES:
        raise ServiceValidationError("Unsupported category")

    product = Product(
        name=payload.name,
        description=payload.description,
        category=payload.category,
        price=payload.price,
        stock=payload.stock,
        image_url=payload.image_url or CATEGORY_IMAGE_URLS[payload.category],
        tags=payload.tags,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
