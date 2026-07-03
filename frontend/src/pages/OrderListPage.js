import { getOrders } from "../api/orders.js";
import { EmptyState } from "../components/EmptyState.js";
import { formatMoney } from "../types/models.js";

const ORDER_STATUS_LABELS = {
  CREATED: "결제 대기",
  PAID: "결제 완료",
  PAYMENT_FAILED: "결제 실패",
  CANCELLED: "취소됨",
};

const ORDER_STATUS_CLASSES = {
  CREATED: "pending",
  PAID: "answered",
  PAYMENT_FAILED: "escalated",
  CANCELLED: "pending",
};

export async function OrderListPage({ outlet }) {
  outlet.innerHTML = `<div class="page-status">주문 내역을 불러오는 중입니다.</div>`;

  try {
    const orders = await getOrders();
    if (!orders.length) {
      outlet.innerHTML = EmptyState({
        title: "주문 내역이 없습니다.",
        description: "첫 주문을 만들어보세요.",
        actionLabel: "상품 보러 가기",
        actionPath: "/",
      });
      return;
    }

    outlet.innerHTML = `
      <section class="page-heading">
        <h1>주문 내역</h1>
      </section>
      <section class="order-list">
        ${orders
          .map(
            (order) => `
              <a class="order-list-row" href="/orders/${order.id}" data-link>
                <span>${order.orderNumber}</span>
                <span>${new Date(order.createdAt).toLocaleDateString("ko-KR")}</span>
                <span class="inquiry-status-badge ${ORDER_STATUS_CLASSES[order.status] ?? "pending"}">
                  ${ORDER_STATUS_LABELS[order.status] ?? order.status}
                </span>
                <strong>${formatMoney(order.totalPrice)}</strong>
              </a>
            `
          )
          .join("")}
      </section>
    `;
  } catch (error) {
    outlet.innerHTML = `<div class="page-status error">${error.message}</div>`;
  }
}
