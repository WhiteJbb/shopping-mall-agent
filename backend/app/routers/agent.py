from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.agent.model_adapter import PROVIDER_LABELS, PROVIDERS
from backend.app.database import get_db
from backend.app.routers.common import optional_user_id, raise_http_error, require_session_id
from backend.app.schemas.agent import ChatRequest, ChatResponse, CompareRequest, CompareResponse
from backend.app.schemas.order import OrderRead
from backend.app.schemas.shopping import ShoppingOrderRequest, ShoppingSearchRequest, ShoppingSearchResponse
from backend.app.services import agent_service
from backend.app.services.errors import ServiceError


router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.get("/providers")
def list_providers():
    return [{"value": provider, "label": PROVIDER_LABELS[provider]} for provider in PROVIDERS]


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    try:
        return agent_service.chat(db, payload)
    except ServiceError as error:
        raise_http_error(error)


@router.post("/compare", response_model=CompareResponse)
def compare(payload: CompareRequest, db: Session = Depends(get_db)):
    try:
        return agent_service.compare(db, payload)
    except ServiceError as error:
        raise_http_error(error)


@router.post("/shopping/search", response_model=ShoppingSearchResponse)
def shopping_search(payload: ShoppingSearchRequest, db: Session = Depends(get_db)):
    try:
        return agent_service.shopping_search(db, payload)
    except ServiceError as error:
        raise_http_error(error)


@router.post("/shopping/order", response_model=OrderRead, status_code=201)
def shopping_order(
    payload: ShoppingOrderRequest,
    db: Session = Depends(get_db),
    session_id: str = Depends(require_session_id),
    user_id: int | None = Depends(optional_user_id),
):
    try:
        return agent_service.shopping_order(db, payload, session_id, user_id)
    except ServiceError as error:
        raise_http_error(error)
