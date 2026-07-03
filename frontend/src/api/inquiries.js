import { request } from "./client.js";

export function getProductInquiries(productId) {
  return request(`/api/products/${productId}/inquiries`);
}

export function createProductInquiry(productId, payload) {
  return request(`/api/products/${productId}/inquiries`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
