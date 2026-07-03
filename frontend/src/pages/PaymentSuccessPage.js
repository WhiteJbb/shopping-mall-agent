import { confirmPayment } from "../api/payments.js";

export async function PaymentSuccessPage({ outlet, orderId, navigate, showToast }) {
  outlet.innerHTML = `<div class="page-status">결제를 확인하는 중입니다.</div>`;

  const params = new URLSearchParams(window.location.search);
  const paymentKey = params.get("paymentKey");
  const tossOrderId = params.get("orderId");
  const amount = Number(params.get("amount"));

  try {
    if (!paymentKey || !tossOrderId || !amount) {
      throw new Error("결제 정보가 올바르지 않습니다.");
    }
    await confirmPayment(orderId, { paymentKey, orderId: tossOrderId, amount });
  } catch (error) {
    showToast(error.message ?? "결제 승인에 실패했습니다.");
  } finally {
    navigate(`/orders/${orderId}`);
  }
}
