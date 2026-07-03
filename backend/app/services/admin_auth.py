import secrets

from fastapi import Header, HTTPException

# 데모용 하드코딩 관리자 계정. 실제 서비스라면 해시된 비밀번호 + 세션/JWT로 교체해야 한다.
_ADMIN_USERNAME = "admin"
_ADMIN_PASSWORD = "admin"
_ADMIN_TOKEN = "admin-demo-token"


def verify_admin_login(username: str, password: str) -> str | None:
    if username != _ADMIN_USERNAME or not secrets.compare_digest(password, _ADMIN_PASSWORD):
        return None
    return _ADMIN_TOKEN


def require_admin(authorization: str | None = Header(default=None)) -> None:
    token = (authorization or "").removeprefix("Bearer ").strip()
    if not token or token != _ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="관리자 인증이 필요합니다.")
