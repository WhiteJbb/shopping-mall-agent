import { request } from "./client.js";

export function getAgentProviders() {
  return request("/api/agent/providers");
}

export function sendAgentChat(payload) {
  return request("/api/agent/chat", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function sendAgentCompare(payload) {
  return request("/api/agent/compare", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function searchShoppingCandidates(payload) {
  return request("/api/agent/shopping/search", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function createShoppingOrder(payload) {
  return request("/api/agent/shopping/order", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
