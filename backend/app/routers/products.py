from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.product import ProductCreate, ProductRead, SortOption
from backend.app.services import product_service
from backend.app.services.errors import ServiceError
from backend.app.routers.common import raise_http_error


router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=list[ProductRead])
def list_products(
    q: str | None = None,
    category: str | None = None,
    min_price: int | None = Query(default=None, alias="minPrice", ge=0),
    max_price: int | None = Query(default=None, alias="maxPrice", ge=0),
    sort: SortOption | None = None,
    db: Session = Depends(get_db),
):
    return product_service.list_products(
        db=db,
        q=q,
        category=category,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
    )


@router.post("", response_model=ProductRead, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    try:
        return product_service.create_product(db, payload)
    except ServiceError as error:
        raise_http_error(error)


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db)):
    try:
        return product_service.get_product(db, product_id)
    except ServiceError as error:
        raise_http_error(error)
