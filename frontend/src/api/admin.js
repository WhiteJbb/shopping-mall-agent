import { request } from "./client.js";
import { getAdminToken } from "../store/adminAuth.js";

export function adminLogin(payload) {
  return request("/api/admin/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listAdminInquiries() {
  return request("/api/admin/inquiries", {
    headers: { Authorization: `Bearer ${getAdminToken()}` },
  });
}

export function getAdminInquiryDetail(inquiryId) {
  return request(`/api/admin/inquiries/${inquiryId}`, {
    headers: { Authorization: `Bearer ${getAdminToken()}` },
  });
}

export function listAdminProviders() {
  return request("/api/admin/providers", {
    headers: { Authorization: `Bearer ${getAdminToken()}` },
  });
}

export function getAgentSettings() {
  return request("/api/admin/settings", {
    headers: { Authorization: `Bearer ${getAdminToken()}` },
  });
}

export function updateAgentSettings(payload) {
  return request("/api/admin/settings", {
    method: "PUT",
    headers: { Authorization: `Bearer ${getAdminToken()}` },
    body: JSON.stringify(payload),
  });
}

export function compareInquiryPipelines(content) {
  return request("/api/admin/inquiries/compare", {
    method: "POST",
    headers: { Authorization: `Bearer ${getAdminToken()}` },
    body: JSON.stringify({ content }),
  });
}

export function approveInquiryAction(inquiryId) {
  return request(`/api/admin/inquiries/${inquiryId}/actions/approve`, {
    method: "POST",
    headers: { Authorization: `Bearer ${getAdminToken()}` },
  });
}

export function rejectInquiryAction(inquiryId) {
  return request(`/api/admin/inquiries/${inquiryId}/actions/reject`, {
    method: "POST",
    headers: { Authorization: `Bearer ${getAdminToken()}` },
  });
}
