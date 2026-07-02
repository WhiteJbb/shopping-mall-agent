from fastapi import Header, HTTPException

from backend.app.services.errors import ServiceError


def require_session_id(x_session_id: str | None = Header(default=None, alias="X-Session-Id")) -> str:
    if not x_session_id or not x_session_id.strip():
        raise HTTPException(status_code=400, detail="X-Session-Id header is required")
    return x_session_id.strip()


def raise_http_error(error: ServiceError) -> None:
    raise HTTPException(status_code=error.status_code, detail=str(error))
