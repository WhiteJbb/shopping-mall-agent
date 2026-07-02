import { request } from "./client.js";

export function getAddresses() {
  return request("/api/addresses");
}

export function createAddress(payload) {
  return request("/api/addresses", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateAddress(addressId, payload) {
  return request(`/api/addresses/${addressId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function deleteAddress(addressId) {
  return request(`/api/addresses/${addressId}`, {
    method: "DELETE",
  });
}

export function setDefaultAddress(addressId) {
  return request(`/api/addresses/${addressId}/default`, {
    method: "PATCH",
  });
}
