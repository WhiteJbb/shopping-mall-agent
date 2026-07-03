import { request } from "./client.js";

export function createCustomerInquiry(payload) {
  return request("/api/inquiries", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getCustomerInquiry(inquiryId) {
  return request(`/api/inquiries/${inquiryId}`);
}

export function getMyInquiries() {
  return request("/api/inquiries");
}
