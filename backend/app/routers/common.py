from fastapi import Header, HTTPException

from backend.app.services.errors import ServiceError


def require_session_id(x_session_id: str | None = Header(default=None, alias="X-Session-Id")) -> str:
    if not x_session_id or not x_session_id.strip():
        raise HTTPException(status_code=400, detail="X-Session-Id header is required")
    return x_session_id.strip()


def require_user_id(x_user_id: str | None = Header(default=None, alias="X-User-Id")) -> int:
    user_id = optional_user_id(x_user_id)
    if user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header is required")
    return user_id


def optional_user_id(x_user_id: str | None = Header(default=None, alias="X-User-Id")) -> int | None:
    if not x_user_id or not x_user_id.strip():
        return None
    try:
        return int(x_user_id.strip())
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id header") from None


def raise_http_error(error: ServiceError) -> None:
    raise HTTPException(status_code=error.status_code, detail=str(error))
