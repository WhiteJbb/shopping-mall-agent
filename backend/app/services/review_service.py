from sqlalchemy.orm import Session

from backend.app.models.review import Review
from backend.app.services.product_service import get_product


def list_reviews(db: Session, product_id: int) -> list[Review]:
    get_product(db, product_id)
    return (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.created_at.desc(), Review.id.desc())
        .all()
    )


def get_rating_summary(db: Session, product_id: int) -> tuple[float, int]:
    reviews = list_reviews(db, product_id)
    if not reviews:
        return 0.0, 0
    average = sum(review.rating for review in reviews) / len(reviews)
    return round(average, 2), len(reviews)
