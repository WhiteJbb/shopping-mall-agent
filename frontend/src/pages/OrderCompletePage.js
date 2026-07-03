import { getOrder } from "../api/orders.js";
import { EmptyState } from "../components/EmptyState.js";
import { buildOrderName, requestTossPayment } from "../payments/toss.js";
import { formatMoney } from "../types/models.js";

export async function OrderCompletePage({ outlet, orderId, showToast }) {
  outlet.innerHTML = `<div class="page-status">주문을 불러오는 중입니다.</div>`;

  try {
    const order = await getOrder(orderId);
    const statusBanner = renderStatusBanner(order.status);
    outlet.innerHTML = `
      <section class="order-complete">
        <div class="complete-mark">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
            <path d="M20 6 9 17l-5-5"></path>
          </svg>
        </div>
        <h1>${statusBanner.title}</h1>
        <p>${statusBanner.description}</p>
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
        ${order.status === "CREATED" || order.status === "PAYMENT_FAILED" ? `<button class="button wide" id="retry-payment-button" type="button">결제하기</button>` : ""}
        <div class="button-row">
          <a class="button" href="/" data-link>상품 보기</a>
          <a class="button secondary" href="/orders" data-link>주문 내역</a>
        </div>
      </section>
    `;

    const retryButton = outlet.querySelector("#retry-payment-button");
    if (retryButton) {
      retryButton.addEventListener("click", async () => {
        try {
          await requestTossPayment({
            dbOrderId: order.id,
            orderNumber: order.orderNumber,
            amount: order.totalPrice,
            orderName: buildOrderName(order.items.map((item) => item.productName)),
            customerName: order.receiverName,
          });
        } catch (error) {
          showToast?.("결제 창을 여는 데 실패했습니다.");
        }
      });
    }
  } catch (error) {
    outlet.innerHTML = EmptyState({
      title: error.message,
      actionLabel: "상품 보러 가기",
      actionPath: "/",
    });
  }
}

function renderStatusBanner(status) {
  switch (status) {
    case "PAID":
      return { title: "주문 완료", description: "결제가 완료되었습니다." };
    case "PAYMENT_FAILED":
      return { title: "결제 실패", description: "결제에 실패했습니다. 다시 시도해주세요." };
    case "CANCELLED":
      return { title: "주문 취소", description: "취소된 주문입니다." };
    default:
      return { title: "결제 대기 중", description: "아직 결제가 완료되지 않았습니다." };
  }
}
