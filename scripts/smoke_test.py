import json
import urllib.error
import urllib.request
from uuid import uuid4


BASE_URL = "http://localhost:8000"
SESSION_ID = f"smoke-{uuid4()}"


def request(path, method="GET", body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=data,
        method=method,
        headers={
            "Content-Type": "application/json",
            "X-Session-Id": SESSION_ID,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.status == 204:
                return None
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8")
        raise RuntimeError(f"{method} {path} failed: {error.code} {detail}") from error


def main():
    products = request("/api/products")
    assert len(products) >= 12, "expected at least 12 seed products"
    first_product = products[0]

    created = request(
        "/api/products",
        method="POST",
        body={
            "name": "Smoke Test USB-C 허브",
            "description": "Smoke test에서 등록한 노트북 액세서리입니다.",
            "category": "laptop_accessory",
            "price": 51000,
            "stock": 5,
            "imageUrl": "/assets/product-images/laptop-accessory.svg",
            "tags": ["개발자용", "휴대용"],
        },
    )
    assert created["id"], "product creation should return id"

    cart = request(
        "/api/cart/items",
        method="POST",
        body={"productId": first_product["id"], "quantity": 1},
    )
    assert cart["totalQuantity"] == 1, "cart should contain one item"

    order = request(
        "/api/orders",
        method="POST",
        body={
            "receiverName": "Smoke Tester",
            "address": "Localhost 8000",
            "phone": "010-0000-0000",
        },
    )
    assert order["status"] == "CREATED", "order should be created"

    order_detail = request(f"/api/orders/{order['id']}")
    assert order_detail["orderNumber"] == order["orderNumber"], "order detail should match"

    emptied = request("/api/cart")
    assert emptied["totalQuantity"] == 0, "cart should be empty after order"

    print("Smoke test passed")


if __name__ == "__main__":
    main()
