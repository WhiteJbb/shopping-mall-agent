import { request } from "./client.js";

export function getMe() {
  return request("/api/users/me");
}

export function updateMe(payload) {
  return request("/api/users/me", {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}
