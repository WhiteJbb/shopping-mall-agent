import { request } from "./client.js";

export function getCart() {
  return request("/api/cart");
}

export function addCartItem(productId, quantity = 1) {
  return request("/api/cart/items", {
    method: "POST",
    body: JSON.stringify({ productId, quantity }),
  });
}

export function updateCartItem(cartItemId, quantity) {
  return request(`/api/cart/items/${cartItemId}`, {
    method: "PATCH",
    body: JSON.stringify({ quantity }),
  });
}

export function removeCartItem(cartItemId) {
  return request(`/api/cart/items/${cartItemId}`, {
    method: "DELETE",
  });
}

export function clearCart() {
  return request("/api/cart", {
    method: "DELETE",
  });
}
