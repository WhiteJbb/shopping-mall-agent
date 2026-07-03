import { request } from "./client.js";

export function confirmPayment(orderId, payload) {
  return request(`/api/orders/${orderId}/confirm-payment`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
