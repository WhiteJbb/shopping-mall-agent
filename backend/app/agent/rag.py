import re

from sqlalchemy.orm import Session

from backend.app.models.product import Product


_TOKEN_PATTERN = re.compile(r"[\s,./·!?~()\[\]\-]+")


def search(db: Session, query: str, top_k: int = 4) -> list[dict]:
    terms = _tokenize(query)
    if not terms:
        return []

    products = db.query(Product).all()
    scored: list[dict] = []
    for product in products:
        score = _score_product(product, terms)
        if score <= 0:
            continue
        scored.append(
            {
                "product_id": product.id,
                "product_name": product.name,
                "category": product.category,
                "price": product.price,
                "stock": product.stock,
                "score": score,
                "snippet": _truncate(product.description, 80),
                "context": _build_context_block(product),
            }
        )

    scored.sort(key=lambda doc: (doc["score"], doc["product_id"]), reverse=True)
    return scored[:top_k]


def _tokenize(text: str) -> list[str]:
    return [term for term in _TOKEN_PATTERN.split(text.lower()) if term]


def _score_product(product: Product, terms: list[str]) -> int:
    name = product.name.lower()
    description = product.description.lower()
    tags = " ".join(product.tags).lower()
    category = product.category.lower()
    review_text = " ".join(review.content for review in product.reviews).lower()
    inquiry_text = " ".join(f"{inquiry.question} {inquiry.answer or ''}" for inquiry in product.inquiries).lower()

    score = 0
    for term in terms:
        if term in name:
            score += 3
        if term in tags:
            score += 2
        if term in category:
            score += 2
        if term in description:
            score += 1
        if term in review_text:
            score += 1
        if term in inquiry_text:
            score += 1
    return score


def _build_context_block(product: Product) -> str:
    lines = [
        f"[상품] {product.name}",
        f"가격: {product.price:,}원 / 재고: {product.stock}개 / 카테고리: {product.category}",
        f"설명: {product.description}",
    ]

    top_reviews = sorted(product.reviews, key=lambda r: r.id)[:2]
    if top_reviews:
        lines.append("리뷰:")
        for review in top_reviews:
            lines.append(f"- ({review.rating}점) {review.content}")

    top_inquiries = [inquiry for inquiry in product.inquiries if inquiry.answer][:1]
    if top_inquiries:
        lines.append("문의:")
        for inquiry in top_inquiries:
            lines.append(f"- Q: {inquiry.question} / A: {inquiry.answer}")

    return "\n".join(lines)


def find_best_rated(db: Session, query: str, max_price: int | None, top_k: int = 3) -> list[dict]:
    """가격 상한 안에서 검색어와 관련 있는 상품을 찾아 평점 높은 순으로 정렬한다.

    쇼핑 에이전트(주문 대행)가 "N만원 이하로 평가 좋은 키보드" 같은 요청을 처리할 때 쓴다.
    """
    terms = _tokenize(query) if query else []
    products = db.query(Product).all()

    candidates = []
    for product in products:
        if max_price is not None and product.price > max_price:
            continue
        if product.stock <= 0:
            continue
        score = _score_product(product, terms) if terms else 1
        if terms and score <= 0:
            continue
        rating, review_count = _rating_summary(product)
        candidates.append(
            {
                "product_id": product.id,
                "product_name": product.name,
                "category": product.category,
                "price": product.price,
                "stock": product.stock,
                "rating": rating,
                "review_count": review_count,
                "score": score,
            }
        )

    candidates.sort(key=lambda c: (c["rating"], c["score"], c["review_count"]), reverse=True)
    return candidates[:top_k]


def _rating_summary(product: Product) -> tuple[float, int]:
    reviews = product.reviews
    if not reviews:
        return 0.0, 0
    average = sum(review.rating for review in reviews) / len(reviews)
    return round(average, 2), len(reviews)


def get_context_doc(product: Product) -> dict:
    """검색 점수 없이, 특정 상품 하나를 검색 결과와 동일한 형식으로 감싼다.

    사용자가 지금 보고 있는 상품 페이지를 컨텍스트로 고정(pin)할 때 쓴다.
    """
    return {
        "product_id": product.id,
        "product_name": product.name,
        "category": product.category,
        "price": product.price,
        "stock": product.stock,
        "score": 0,
        "snippet": _truncate(product.description, 80),
        "context": _build_context_block(product),
    }


def _truncate(text: str, length: int) -> str:
    text = text.strip()
    return text if len(text) <= length else text[: length - 1].rstrip() + "…"


def find_grounded(context_docs: list[dict], reply_text: str | None) -> list[dict]:
    """reply_text가 context_docs의 어떤 상품을 실제로 언급했는지 대략적으로 찾는다.

    임베딩 없이 토큰 겹침만 보는 휴리스틱이라 완벽하지 않지만,
    모델이 검색된 상품과 무관한 답을 지어냈는지 정도는 걸러낼 수 있다.
    """
    if not reply_text:
        return []

    reply_tokens = set(_tokenize(reply_text))
    grounded = []
    for doc in context_docs:
        name_tokens = {token for token in _tokenize(doc["product_name"]) if len(token) >= 2}
        if len(name_tokens & reply_tokens) >= 2:
            grounded.append(doc)
    return grounded
