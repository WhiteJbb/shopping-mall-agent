export async function PaymentFailPage({ orderId, navigate, showToast }) {
  const params = new URLSearchParams(window.location.search);
  const message = params.get("message");
  showToast(message ? `결제가 취소되었습니다: ${message}` : "결제가 취소되었습니다.");
  navigate(`/orders/${orderId}`);
}
