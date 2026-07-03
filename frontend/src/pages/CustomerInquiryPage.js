import { createCustomerInquiry, getMyInquiries } from "../api/customerInquiries.js";
import { getOrders } from "../api/orders.js";
import { getCurrentUser } from "../store/auth.js";
import { formatMoney } from "../types/models.js";
import { renderMarkdown } from "../utils/markdown.js";

const CATEGORY_LABELS = {
  상품문의: "상품문의",
  주문배송: "주문/배송",
  결제환불: "결제/환불",
  기타: "기타",
};

export async function CustomerInquiryPage({ outlet, showToast }) {
  outlet.innerHTML = `<div class="page-status">불러오는 중입니다.</div>`;
  const [orders, myInquiries] = await Promise.all([
    getOrders().catch(() => []),
    getMyInquiries().catch(() => []),
  ]);
  renderForm({ outlet, showToast, orders, myInquiries });
}

function renderForm({ outlet, showToast, orders, myInquiries }) {
  const currentUser = getCurrentUser();
  let selectedOrderId = null;

  outlet.innerHTML = `
    <section class="page-heading">
      <h1>1:1 문의</h1>
    </section>
    <section class="inquiry-layout ${orders.length ? "" : "no-orders"}">
      ${orders.length ? renderOrderPicker(orders) : ""}
      <div class="inquiry-main">
        <div class="tech-frame auth-form">
          <form id="inquiry-form" class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
            <div style="margin-bottom: 8px;">
              <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em; display: block; margin-bottom: 2px;">
                DESKGEAR // AI_AGENT_ORCHESTRATION
              </span>
              <h2 style="margin: 0; font-size: 16px;">문의를 남겨주시면 AI 에이전트가 자동으로 답변합니다</h2>
            </div>
            <label>
              이름
              <input name="name" required maxlength="80" value="${currentUser?.name ?? ""}" placeholder="이름 입력" />
            </label>
            <label>
              연락처 (선택)
              <input name="contact" maxlength="120" placeholder="010-0000-0000 또는 이메일" style="font-family: var(--font-mono);" />
            </label>
            <label>
              문의 내용
              <textarea name="content" required minlength="1" rows="5" placeholder="${orders.length ? "왼쪽에서 주문을 선택하면 주문번호를 몰라도 됩니다." : "주문번호(ORD-로 시작)가 있다면 함께 적어주세요."}"></textarea>
            </label>
            <button class="button wide" type="submit">문의 접수 및 AI 답변 받기</button>
          </form>
        </div>
        <div id="inquiry-result"></div>
      </div>
    </section>
    ${renderHistorySection(myInquiries)}
  `;

  if (orders.length) {
    outlet.querySelectorAll("[data-select-order]").forEach((button) => {
      button.addEventListener("click", () => {
        selectedOrderId = button.dataset.selectOrder ? Number(button.dataset.selectOrder) : null;
        outlet.querySelectorAll("[data-select-order]").forEach((btn) => btn.classList.toggle("active", btn === button));
      });
    });
  }

  outlet.querySelector("#inquiry-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const formData = new FormData(form);
    const payload = {
      name: String(formData.get("name") ?? "").trim(),
      contact: String(formData.get("contact") ?? "").trim() || undefined,
      content: String(formData.get("content") ?? "").trim(),
      orderId: selectedOrderId ?? undefined,
    };

    const submitButton = form.querySelector("button[type=submit]");
    submitButton.disabled = true;
    submitButton.textContent = "AI 에이전트가 분류·답변·검수 중입니다…";

    const resultEl = outlet.querySelector("#inquiry-result");
    resultEl.innerHTML = "";

    try {
      const inquiry = await createCustomerInquiry(payload);
      resultEl.innerHTML = renderResult(inquiry);
      myInquiries = [inquiry, ...myInquiries];
      outlet.querySelector("#inquiry-history")?.remove();
      outlet.insertAdjacentHTML("beforeend", renderHistorySection(myInquiries));
    } catch (error) {
      showToast(error.message);
    } finally {
      submitButton.disabled = false;
      submitButton.textContent = "문의 접수 및 AI 답변 받기";
    }
  });
}

function renderOrderPicker(orders) {
  return `
    <div class="tech-frame order-picker">
      <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
        <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em; display: block; margin-bottom: 2px;">
          DESKGEAR // MY_ORDERS
        </span>
        <h2 style="margin: 0 0 12px; font-size: 16px;">문의할 주문 선택 (선택)</h2>
        <div class="order-picker-list">
          <button type="button" class="order-picker-item active" data-select-order="">
            <span class="order-picker-number">선택 안 함</span>
          </button>
          ${orders
            .map(
              (order) => `
                <button type="button" class="order-picker-item" data-select-order="${order.id}">
                  <span class="order-picker-number">${order.orderNumber}</span>
                  <span class="order-picker-meta">${formatMoney(order.totalPrice)} · ${order.status}</span>
                </button>
              `
            )
            .join("")}
        </div>
      </div>
    </div>
  `;
}

function renderHistorySection(inquiries) {
  if (!inquiries.length) return "";
  return `
    <section id="inquiry-history" class="inquiry-history">
      <div class="page-heading" style="margin-top: 48px;">
        <h1 style="font-size: 20px;">내 문의 내역</h1>
      </div>
      ${inquiries.map((inquiry) => renderResult(inquiry, { showDate: true })).join("")}
    </section>
  `;
}

function renderResult(inquiry, { showDate = false } = {}) {
  const statusLabel = inquiry.status === "ESCALATED" ? "상담원 확인 필요" : "AI 자동 응답 완료";
  const statusClass = inquiry.status === "ESCALATED" ? "escalated" : "answered";
  const actionNote =
    inquiry.proposedAction === "cancel_order"
      ? `<p class="inquiry-action-note">담당자 승인 후 주문 취소/환불이 실제로 처리됩니다. (현재 상태: ${ACTION_STATUS_LABELS[inquiry.actionStatus] ?? inquiry.actionStatus})</p>`
      : "";
  const dateLine = showDate && inquiry.createdAt ? ` · ${formatDateTime(inquiry.createdAt)}` : "";

  return `
    <div class="tech-frame inquiry-result-card">
      <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
          <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em;">
            DESKGEAR // INQUIRY_#${inquiry.id}
          </span>
          <span class="inquiry-status-badge ${statusClass}">${statusLabel}</span>
        </div>
        <p style="font-family: var(--font-mono); font-size: 12px; color: var(--muted); margin: 0 0 8px;">
          분류: ${CATEGORY_LABELS[inquiry.category] ?? inquiry.category ?? "-"} · 모드: ${inquiry.mode === "sk_only" ? "SKT AX K1 전용" : "혼합 모델"}${dateLine}
        </p>
        <div class="md-content" style="line-height: 1.6;">${renderMarkdown(inquiry.answer ?? "")}</div>
        ${actionNote}
      </div>
    </div>
  `;
}

function formatDateTime(value) {
  const date = new Date(value);
  const mm = String(date.getMonth() + 1).padStart(2, "0");
  const dd = String(date.getDate()).padStart(2, "0");
  const hh = String(date.getHours()).padStart(2, "0");
  const min = String(date.getMinutes()).padStart(2, "0");
  return `${mm}.${dd} ${hh}:${min}`;
}

const ACTION_STATUS_LABELS = {
  PENDING: "승인 대기",
  APPROVED: "승인됨",
  REJECTED: "거부됨",
  EXECUTED: "처리 완료",
  FAILED: "처리 실패",
};

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
