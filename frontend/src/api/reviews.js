import { request } from "./client.js";

export function getProductReviews(productId) {
  return request(`/api/products/${productId}/reviews`);
}

export function getProductReviewSummary(productId) {
  return request(`/api/products/${productId}/reviews/summary`);
}
