const SESSION_KEY = "shopping_mall_session_id";

export function getSessionId() {
  const existing = localStorage.getItem(SESSION_KEY);
  if (existing) {
    return existing;
  }

  const generated =
    crypto.randomUUID?.() ??
    `session-${Date.now()}-${Math.random().toString(16).slice(2)}`;
  localStorage.setItem(SESSION_KEY, generated);
  return generated;
}
