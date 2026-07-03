import { BASE_PATH } from "../basePath.js";
import { TOSS_CLIENT_KEY } from "../tossConfig.js";

export function buildOrderName(itemNames) {
  if (!itemNames.length) return "주문 상품";
  return itemNames.length > 1 ? `${itemNames[0]} 외 ${itemNames.length - 1}건` : itemNames[0];
}

export function requestTossPayment({ dbOrderId, orderNumber, amount, orderName, customerName }) {
  const tossPayments = window.TossPayments(TOSS_CLIENT_KEY);
  return tossPayments.requestPayment("카드", {
    amount,
    orderId: orderNumber,
    orderName,
    customerName,
    successUrl: `${window.location.origin}${BASE_PATH}/orders/${dbOrderId}/payment/success`,
    failUrl: `${window.location.origin}${BASE_PATH}/orders/${dbOrderId}/payment/fail`,
  });
}
