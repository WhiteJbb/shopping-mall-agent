from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.routers.common import raise_http_error, require_user_id
from backend.app.schemas.user import UserRead, UserUpdate
from backend.app.services import user_service
from backend.app.services.errors import ServiceError


router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me", response_model=UserRead)
def get_me(
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    try:
        return user_service.get_user(db, user_id)
    except ServiceError as error:
        raise_http_error(error)


@router.patch("/me", response_model=UserRead)
def update_me(
    payload: UserUpdate,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    try:
        return user_service.update_user(db, user_id, payload)
    except ServiceError as error:
        raise_http_error(error)
