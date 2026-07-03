import base64
import os

import httpx


TOSS_CONFIRM_URL = "https://api.tosspayments.com/v1/payments/confirm"

# 토스페이먼츠 문서/실습에 공개적으로 쓰이는 기본 테스트 시크릿 키.
# 실습 범위를 넘어서는 환경에서는 반드시 TOSS_SECRET_KEY 환경변수로 각자 발급받은 키로 교체한다.
DEFAULT_TEST_SECRET_KEY = "test_sk_zXLkKEypNArWmo50nX3lmeaxYG5R"


class TossPaymentError(Exception):
    def __init__(self, message: str, code: str | None = None):
        super().__init__(message)
        self.code = code


def _secret_key() -> str:
    return os.environ.get("TOSS_SECRET_KEY", DEFAULT_TEST_SECRET_KEY)


def _auth_header() -> str:
    token = base64.b64encode(f"{_secret_key()}:".encode()).decode()
    return f"Basic {token}"


def confirm_payment(payment_key: str, order_id: str, amount: int) -> dict:
    response = httpx.post(
        TOSS_CONFIRM_URL,
        json={"paymentKey": payment_key, "orderId": order_id, "amount": amount},
        headers={
            "Authorization": _auth_header(),
            "Content-Type": "application/json",
        },
        timeout=10.0,
    )
    data = response.json()
    if response.status_code >= 400:
        raise TossPaymentError(data.get("message", "결제 승인에 실패했습니다."), data.get("code"))
    return data


def cancel_payment(payment_key: str, cancel_reason: str) -> dict:
    response = httpx.post(
        f"https://api.tosspayments.com/v1/payments/{payment_key}/cancel",
        json={"cancelReason": cancel_reason},
        headers={
            "Authorization": _auth_header(),
            "Content-Type": "application/json",
        },
        timeout=10.0,
    )
    data = response.json()
    if response.status_code >= 400:
        raise TossPaymentError(data.get("message", "결제 취소에 실패했습니다."), data.get("code"))
    return data
