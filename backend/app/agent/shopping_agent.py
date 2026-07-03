import json
import re

from sqlalchemy.orm import Session

from backend.app.agent import model_adapter, prompts, rag


def parse_shopping_intent(provider: str, message: str) -> dict:
    messages = [{"role": "user", "content": message}]
    raw = model_adapter.generate(provider, prompts.SHOPPING_INTENT_PROMPT, messages)
    parsed = _parse_json(raw) or {}

    keywords = parsed.get("keywords")
    if not isinstance(keywords, str) or not keywords.strip():
        keywords = message

    max_price = parsed.get("max_price")
    if not isinstance(max_price, (int, float)):
        max_price = None

    quantity = parsed.get("quantity")
    if not isinstance(quantity, (int, float)) or quantity <= 0:
        quantity = None
    else:
        quantity = int(quantity)

    return {"keywords": keywords, "max_price": max_price, "quantity": quantity}


def search_candidates(db: Session, message: str, provider: str = "claude", top_k: int = 3) -> dict:
    intent = parse_shopping_intent(provider, message)
    candidates = rag.find_best_rated(db, intent["keywords"], intent["max_price"], top_k=top_k)
    return {**intent, "candidates": candidates}


def _parse_json(text: str | None) -> dict | None:
    if not text:
        return None
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
