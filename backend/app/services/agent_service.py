from sqlalchemy.orm import Session

from backend.app.agent import runner, shopping_agent
from backend.app.agent.model_adapter import ModelAdapterError
from backend.app.schemas.agent import ChatRequest, ChatResponse, CompareRequest, CompareResponse
from backend.app.schemas.shopping import ShoppingOrderRequest, ShoppingSearchRequest, ShoppingSearchResponse
from backend.app.schemas.order import OrderRead
from backend.app.services import order_service
from backend.app.services.errors import ProviderUnavailableError


def chat(db: Session, payload: ChatRequest) -> ChatResponse:
    history = [{"role": message.role, "content": message.content} for message in payload.history]
    try:
        result = runner.run_chat(db, payload.provider, payload.message, history, payload.product_id)
    except ModelAdapterError as error:
        raise ProviderUnavailableError(str(error)) from error

    return ChatResponse(
        message=result["message"],
        provider=result["provider"],
        sources=result["sources"],
    )


def compare(db: Session, payload: CompareRequest) -> CompareResponse:
    history = [{"role": message.role, "content": message.content} for message in payload.history]
    result = runner.run_compare(db, payload.message, history, payload.product_id)

    return CompareResponse(
        results=result["results"],
        sources=result["sources"],
    )


def shopping_search(db: Session, payload: ShoppingSearchRequest) -> ShoppingSearchResponse:
    try:
        result = shopping_agent.search_candidates(db, payload.message, payload.provider)
    except ModelAdapterError as error:
        raise ProviderUnavailableError(str(error)) from error
    return ShoppingSearchResponse(**result)


def shopping_order(
    db: Session,
    payload: ShoppingOrderRequest,
    session_id: str,
    user_id: int | None = None,
) -> OrderRead:
    return order_service.create_direct_order(
        db,
        session_id,
        payload.product_id,
        payload.quantity,
        payload.receiver_name,
        payload.address,
        payload.phone,
        user_id,
    )
