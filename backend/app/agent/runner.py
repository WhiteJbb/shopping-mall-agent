import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from sqlalchemy.orm import Session

from backend.app.agent import model_adapter, prompts, rag
from backend.app.agent.model_adapter import PROVIDER_LABELS, PROVIDERS, ModelAdapterError
from backend.app.models.product import Product


def run_chat(
    db: Session,
    provider: str,
    message: str,
    history: list[dict] | None = None,
    product_id: int | None = None,
) -> dict:
    context_docs, focus_name = _resolve_context(db, message, product_id)
    system_prompt = prompts.build_system_prompt(context_docs, focus_name)
    messages = [*(history or []), {"role": "user", "content": message}]

    reply = model_adapter.generate(provider, system_prompt, messages)

    return {
        "message": reply,
        "provider": provider,
        "sources": _serialize_sources(context_docs),
    }


def run_compare(
    db: Session,
    message: str,
    history: list[dict] | None = None,
    product_id: int | None = None,
) -> dict:
    context_docs, focus_name = _resolve_context(db, message, product_id)
    system_prompt = prompts.build_system_prompt(context_docs, focus_name)
    messages = [*(history or []), {"role": "user", "content": message}]

    def call_one(provider: str) -> dict:
        started = time.perf_counter()
        try:
            reply = model_adapter.generate(provider, system_prompt, messages)
            grounded_docs = rag.find_grounded(context_docs, reply)
            return {
                "provider": provider,
                "label": PROVIDER_LABELS.get(provider, provider),
                "message": reply,
                "error": None,
                "latency_ms": _elapsed_ms(started),
                "grounded_count": len(grounded_docs),
                "source_count": len(context_docs),
                "grounded_sources": _serialize_sources(grounded_docs),
            }
        except ModelAdapterError as error:
            return {
                "provider": provider,
                "label": PROVIDER_LABELS.get(provider, provider),
                "message": None,
                "error": str(error),
                "latency_ms": _elapsed_ms(started),
                "grounded_count": 0,
                "source_count": len(context_docs),
                "grounded_sources": [],
            }

    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=len(PROVIDERS)) as executor:
        futures = {executor.submit(call_one, provider): provider for provider in PROVIDERS}
        for future in as_completed(futures):
            results.append(future.result())

    order = {provider: index for index, provider in enumerate(PROVIDERS)}
    results.sort(key=lambda item: order[item["provider"]])

    return {
        "results": results,
        "sources": _serialize_sources(context_docs),
    }


def _resolve_context(db: Session, message: str, product_id: int | None, top_k: int = 4) -> tuple[list[dict], str | None]:
    docs = rag.search(db, message, top_k=top_k)
    if product_id is None:
        return docs, None

    product = db.query(Product).filter(Product.id == product_id).one_or_none()
    if not product:
        return docs, None

    if not any(doc["product_id"] == product_id for doc in docs):
        docs = [rag.get_context_doc(product), *docs][:top_k]

    return docs, product.name


def _elapsed_ms(started: float) -> int:
    return int((time.perf_counter() - started) * 1000)


def _serialize_sources(context_docs: list[dict]) -> list[dict]:
    return [
        {
            "product_id": doc["product_id"],
            "product_name": doc["product_name"],
            "price": doc["price"],
            "snippet": doc["snippet"],
        }
        for doc in context_docs
    ]
