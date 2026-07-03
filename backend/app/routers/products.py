from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.inquiry import InquiryCreate, InquiryRead
from backend.app.schemas.product import ProductCreate, ProductRead, SortOption
from backend.app.schemas.review import ReviewRead, ReviewSummary
from backend.app.services import inquiry_service, product_service, review_service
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


@router.get("/{product_id}/reviews", response_model=list[ReviewRead])
def list_product_reviews(product_id: int, db: Session = Depends(get_db)):
    try:
        return review_service.list_reviews(db, product_id)
    except ServiceError as error:
        raise_http_error(error)


@router.get("/{product_id}/reviews/summary", response_model=ReviewSummary)
def get_product_review_summary(product_id: int, db: Session = Depends(get_db)):
    try:
        average, count = review_service.get_rating_summary(db, product_id)
        return ReviewSummary(average_rating=average, review_count=count)
    except ServiceError as error:
        raise_http_error(error)


@router.get("/{product_id}/inquiries", response_model=list[InquiryRead])
def list_product_inquiries(product_id: int, db: Session = Depends(get_db)):
    try:
        return inquiry_service.list_inquiries(db, product_id)
    except ServiceError as error:
        raise_http_error(error)


@router.post("/{product_id}/inquiries", response_model=InquiryRead, status_code=201)
def create_product_inquiry(product_id: int, payload: InquiryCreate, db: Session = Depends(get_db)):
    try:
        return inquiry_service.create_inquiry(db, product_id, payload)
    except ServiceError as error:
        raise_http_error(error)
