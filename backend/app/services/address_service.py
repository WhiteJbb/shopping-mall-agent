from sqlalchemy.orm import Session

from backend.app.models.address import Address
from backend.app.schemas.address import AddressCreate, AddressUpdate
from backend.app.services.errors import NotFoundError


def list_addresses(db: Session, user_id: int) -> list[Address]:
    return (
        db.query(Address)
        .filter(Address.user_id == user_id)
        .order_by(Address.is_default.desc(), Address.created_at.desc())
        .all()
    )


def create_address(db: Session, user_id: int, payload: AddressCreate) -> Address:
    if payload.is_default:
        _clear_default(db, user_id)

    address = Address(
        user_id=user_id,
        label=payload.label or "배송지",
        receiver_name=payload.receiver_name,
        phone=payload.phone,
        address=payload.address,
        is_default=payload.is_default,
    )
    db.add(address)
    db.commit()
    db.refresh(address)
    return address


def update_address(db: Session, user_id: int, address_id: int, payload: AddressUpdate) -> Address:
    address = _get_owned_address(db, user_id, address_id)

    if payload.label is not None:
        address.label = payload.label
    if payload.receiver_name is not None:
        address.receiver_name = payload.receiver_name
    if payload.phone is not None:
        address.phone = payload.phone
    if payload.address is not None:
        address.address = payload.address
    if payload.is_default is not None:
        if payload.is_default:
            _clear_default(db, user_id)
        address.is_default = payload.is_default

    db.commit()
    db.refresh(address)
    return address


def delete_address(db: Session, user_id: int, address_id: int) -> None:
    address = _get_owned_address(db, user_id, address_id)
    db.delete(address)
    db.commit()


def set_default_address(db: Session, user_id: int, address_id: int) -> Address:
    address = _get_owned_address(db, user_id, address_id)
    _clear_default(db, user_id)
    address.is_default = True
    db.commit()
    db.refresh(address)
    return address


def _clear_default(db: Session, user_id: int) -> None:
    db.query(Address).filter(Address.user_id == user_id, Address.is_default.is_(True)).update(
        {"is_default": False}
    )


def _get_owned_address(db: Session, user_id: int, address_id: int) -> Address:
    address = (
        db.query(Address)
        .filter(Address.id == address_id, Address.user_id == user_id)
        .one_or_none()
    )
    if not address:
        raise NotFoundError("Address not found")
    return address
