import { getUserId } from "../store/auth.js";
import { getSessionId } from "../store/session.js";

// Render에 배포한 백엔드 주소로 교체한다 (Render 대시보드에 표시되는 URL).
const PRODUCTION_API_BASE_URL = "https://shopping-mall-agent-backend.onrender.com";

const IS_LOCALHOST = ["localhost", "127.0.0.1"].includes(window.location.hostname);

const API_BASE_URL =
  window.SHOPPING_MALL_API_BASE_URL ??
  (IS_LOCALHOST
    ? window.location.port === "8000"
      ? ""
      : "http://localhost:8000"
    : PRODUCTION_API_BASE_URL);

export async function request(path, options = {}) {
  const headers = new Headers(options.headers ?? {});
  headers.set("X-Session-Id", getSessionId());

  const userId = getUserId();
  if (userId) {
    headers.set("X-User-Id", String(userId));
  }

  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const message = data?.detail ?? "요청을 처리하지 못했습니다.";
    throw new Error(Array.isArray(message) ? message[0]?.msg : message);
  }

  return data;
}

export function toQueryString(params) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      search.set(key, value);
    }
  });
  const query = search.toString();
  return query ? `?${query}` : "";
}
