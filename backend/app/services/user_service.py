import hashlib
import hmac
import secrets

from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.schemas.user import UserLogin, UserSignup, UserUpdate
from backend.app.services.errors import ConflictError, NotFoundError, UnauthorizedError

_HASH_ALGORITHM = "pbkdf2_sha256"
_HASH_ITERATIONS = 200_000


def register_user(db: Session, payload: UserSignup) -> User:
    existing = db.query(User).filter(User.username == payload.username).one_or_none()
    if existing:
        raise ConflictError("이미 사용 중인 아이디입니다.")

    user = User(
        username=payload.username,
        password_hash=_hash_password(payload.password),
        name=payload.name,
        phone=payload.phone or None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, payload: UserLogin) -> User:
    user = db.query(User).filter(User.username == payload.username).one_or_none()
    if not user or not _verify_password(payload.password, user.password_hash):
        raise UnauthorizedError("아이디 또는 비밀번호가 올바르지 않습니다.")
    return user


def get_user(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).one_or_none()
    if not user:
        raise NotFoundError("User not found")
    return user


def update_user(db: Session, user_id: int, payload: UserUpdate) -> User:
    user = get_user(db, user_id)
    if payload.name is not None:
        user.name = payload.name
    if payload.phone is not None:
        user.phone = payload.phone or None

    db.commit()
    db.refresh(user)
    return user


def _hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), _HASH_ITERATIONS)
    return f"{_HASH_ALGORITHM}${_HASH_ITERATIONS}${salt}${digest.hex()}"


def _verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, iterations, salt, hex_digest = password_hash.split("$")
    except ValueError:
        return False
    if algorithm != _HASH_ALGORITHM:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iterations))
    return hmac.compare_digest(digest.hex(), hex_digest)
