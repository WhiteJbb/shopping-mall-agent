import { getCart } from "../api/cart.js";
import { createOrder } from "../api/orders.js";
import { EmptyState } from "../components/EmptyState.js";
import { formatMoney } from "../types/models.js";

export async function CheckoutPage({ outlet, navigate, refreshCartCount, showToast }) {
  outlet.innerHTML = `<div class="page-status">주문 정보를 불러오는 중입니다.</div>`;

  try {
    const cart = await getCart();
    if (!cart.items.length) {
      outlet.innerHTML = EmptyState({
        title: "주문할 상품이 없습니다.",
        description: "장바구니에 상품을 먼저 담아주세요.",
        actionLabel: "상품 보러 가기",
        actionPath: "/",
      });
      return;
    }

    outlet.innerHTML = `
      <section class="page-heading">
        <h1>체크아웃</h1>
      </section>
      <section class="checkout-layout">
        <form id="checkout-form" class="checkout-form">
          <h2>배송 정보</h2>
          <label>
            받는 사람
            <input name="receiverName" required autocomplete="name" />
          </label>
          <label>
            주소
            <input name="address" required autocomplete="street-address" />
          </label>
          <label>
            연락처
            <input name="phone" required autocomplete="tel" />
          </label>
          <button class="button wide" type="submit">주문 생성</button>
        </form>
        <aside class="summary-panel">
          <h2>주문 상품</h2>
          <div class="order-preview">
            ${cart.items
              .map(
                (item) => `
                  <div>
                    <span>${item.product.name} x ${item.quantity}</span>
                    <strong>${formatMoney(item.product.price * item.quantity)}</strong>
                  </div>
                `
              )
              .join("")}
          </div>
          <dl>
            <div><dt>총 수량</dt><dd>${cart.totalQuantity}</dd></div>
            <div><dt>결제 금액</dt><dd>${formatMoney(cart.totalPrice)}</dd></div>
          </dl>
        </aside>
      </section>
    `;

    outlet.querySelector("#checkout-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const formData = new FormData(event.currentTarget);
      const payload = {
        receiverName: String(formData.get("receiverName") ?? "").trim(),
        address: String(formData.get("address") ?? "").trim(),
        phone: String(formData.get("phone") ?? "").trim(),
      };
      try {
        const order = await createOrder(payload);
        await refreshCartCount();
        navigate(`/orders/${order.id}`);
      } catch (error) {
        showToast(error.message);
      }
    });
  } catch (error) {
    outlet.innerHTML = `<div class="page-status error">${error.message}</div>`;
  }
}
