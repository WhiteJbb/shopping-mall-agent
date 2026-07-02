import { request } from "./client.js";

export function createOrder(payload) {
  return request("/api/orders", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getOrder(orderId) {
  return request(`/api/orders/${orderId}`);
}

export function getOrders() {
  return request("/api/orders");
}
