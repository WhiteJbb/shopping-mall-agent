from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.routers.common import raise_http_error
from backend.app.schemas.user import UserLogin, UserRead, UserSignup
from backend.app.services import user_service
from backend.app.services.errors import ServiceError


router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=UserRead, status_code=201)
def signup(payload: UserSignup, db: Session = Depends(get_db)):
    try:
        return user_service.register_user(db, payload)
    except ServiceError as error:
        raise_http_error(error)


@router.post("/login", response_model=UserRead)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    try:
        return user_service.authenticate(db, payload)
    except ServiceError as error:
        raise_http_error(error)
