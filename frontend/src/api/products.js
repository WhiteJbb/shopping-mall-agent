import { request, toQueryString } from "./client.js";

export function getProducts(filters = {}) {
  return request(`/api/products${toQueryString(filters)}`);
}

export function getProduct(productId) {
  return request(`/api/products/${productId}`);
}

export function createProduct(payload) {
  return request("/api/products", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
