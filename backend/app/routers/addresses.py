from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.routers.common import raise_http_error, require_user_id
from backend.app.schemas.address import AddressCreate, AddressRead, AddressUpdate
from backend.app.services import address_service
from backend.app.services.errors import ServiceError


router = APIRouter(prefix="/api/addresses", tags=["addresses"])


@router.get("", response_model=list[AddressRead])
def list_addresses(
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    return address_service.list_addresses(db, user_id)


@router.post("", response_model=AddressRead, status_code=201)
def create_address(
    payload: AddressCreate,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    return address_service.create_address(db, user_id, payload)


@router.patch("/{address_id}", response_model=AddressRead)
def update_address(
    address_id: int,
    payload: AddressUpdate,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    try:
        return address_service.update_address(db, user_id, address_id, payload)
    except ServiceError as error:
        raise_http_error(error)


@router.delete("/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_address(
    address_id: int,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    try:
        address_service.delete_address(db, user_id, address_id)
    except ServiceError as error:
        raise_http_error(error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{address_id}/default", response_model=AddressRead)
def set_default_address(
    address_id: int,
    user_id: int = Depends(require_user_id),
    db: Session = Depends(get_db),
):
    try:
        return address_service.set_default_address(db, user_id, address_id)
    except ServiceError as error:
        raise_http_error(error)
