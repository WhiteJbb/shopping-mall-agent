import { getOrder } from "../api/orders.js";
import { EmptyState } from "../components/EmptyState.js";
import { formatMoney } from "../types/models.js";

export async function OrderCompletePage({ outlet, orderId }) {
  outlet.innerHTML = `<div class="page-status">주문을 불러오는 중입니다.</div>`;

  try {
    const order = await getOrder(orderId);
    outlet.innerHTML = `
      <section class="order-complete">
        <div class="complete-mark">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
            <path d="M20 6 9 17l-5-5"></path>
          </svg>
        </div>
        <h1>주문 완료</h1>
        <p>${order.orderNumber}</p>
        <dl class="info-list">
          <div><dt>받는 사람</dt><dd>${order.receiverName}</dd></div>
          <div><dt>주소</dt><dd>${order.address}</dd></div>
          <div><dt>연락처</dt><dd>${order.phone}</dd></div>
          <div><dt>총 금액</dt><dd>${formatMoney(order.totalPrice)}</dd></div>
        </dl>
        <div class="order-items">
          ${order.items
            .map(
              (item) => `
                <div>
                  <span>${item.productName} x ${item.quantity}</span>
                  <strong>${formatMoney(item.price * item.quantity)}</strong>
                </div>
              `
            )
            .join("")}
        </div>
        <div class="button-row">
          <a class="button" href="/" data-link>상품 보기</a>
          <a class="button secondary" href="/orders" data-link>주문 내역</a>
        </div>
      </section>
    `;
  } catch (error) {
    outlet.innerHTML = EmptyState({
      title: error.message,
      actionLabel: "상품 보러 가기",
      actionPath: "/",
    });
  }
}
