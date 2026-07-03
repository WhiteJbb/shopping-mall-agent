import {
  approveInquiryAction,
  compareInquiryPipelines,
  getAdminInquiryDetail,
  getAgentSettings,
  listAdminInquiries,
  listAdminProviders,
  rejectInquiryAction,
  updateAgentSettings,
} from "../api/admin.js";
import { clearAdminToken, getAdminToken } from "../store/adminAuth.js";
import { renderMarkdown } from "../utils/markdown.js";

const CATEGORY_LABELS = {
  상품문의: "상품문의",
  주문배송: "주문/배송",
  결제환불: "결제/환불",
  기타: "기타",
};

const ROLE_LABELS = {
  classifier: "1. 분류 에이전트",
  handler: "2. 처리 에이전트",
  reviewer: "3. 검수 에이전트",
};

const ACTION_LABELS = {
  cancel_order: "주문 취소 / 환불",
};

const ACTION_STATUS_LABELS = {
  PENDING: "승인 대기",
  APPROVED: "승인됨",
  REJECTED: "거부됨",
  EXECUTED: "처리 완료",
  FAILED: "처리 실패",
};

export async function AdminDashboardPage({ outlet, navigate, showToast }) {
  if (!getAdminToken()) {
    navigate("/admin/login");
    return;
  }

  const state = {
    tab: "list",
    inquiries: [],
    selectedId: null,
    detail: null,
    loading: true,
    settings: null,
    providers: [],
    settingsLoading: true,
    compareContent: "",
    compareLoading: false,
    compareResult: null,
  };

  function render() {
    outlet.innerHTML = renderShell(state);
    bindEvents();
  }

  function bindEvents() {
    outlet.querySelectorAll(".admin-tab-button").forEach((button) => {
      button.addEventListener("click", () => {
        state.tab = button.dataset.tab;
        render();
      });
    });

    outlet.querySelectorAll("[data-select-inquiry]").forEach((row) => {
      row.addEventListener("click", async () => {
        const id = Number(row.dataset.selectInquiry);
        state.selectedId = id;
        state.tab = "trace";
        state.detail = null;
        render();
        try {
          state.detail = await getAdminInquiryDetail(id);
        } catch (error) {
          showToast(error.message);
        }
        render();
      });
    });

    outlet.querySelectorAll("[data-set-mode]").forEach((button) => {
      button.addEventListener("click", async () => {
        try {
          state.settings = await updateAgentSettings({ activeMode: button.dataset.setMode });
          showToast("실제 고객 응답 모드가 변경되었습니다.");
        } catch (error) {
          showToast(error.message);
        }
        render();
      });
    });

    outlet.querySelectorAll("[data-agent-provider]").forEach((select) => {
      select.addEventListener("change", async () => {
        try {
          state.settings = await updateAgentSettings({ [select.dataset.agentProvider]: select.value });
          showToast("모델 설정이 저장되었습니다.");
        } catch (error) {
          showToast(error.message);
        }
        render();
      });
    });

    outlet.querySelector("#compare-content")?.addEventListener("input", (event) => {
      state.compareContent = event.target.value;
    });

    outlet.querySelector("#compare-run")?.addEventListener("click", async () => {
      const content = state.compareContent.trim();
      if (!content || state.compareLoading) return;
      state.compareLoading = true;
      render();
      try {
        state.compareResult = await compareInquiryPipelines(content);
      } catch (error) {
        showToast(error.message);
      } finally {
        state.compareLoading = false;
        render();
      }
    });

    outlet.querySelector("#action-approve")?.addEventListener("click", async (event) => {
      const id = Number(event.currentTarget.dataset.inquiryId);
      event.currentTarget.disabled = true;
      try {
        state.detail = await approveInquiryAction(id);
        showToast("승인 처리되어 실제로 실행되었습니다.");
        state.inquiries = await listAdminInquiries().catch(() => state.inquiries);
      } catch (error) {
        showToast(error.message);
      }
      render();
    });

    outlet.querySelector("#action-reject")?.addEventListener("click", async (event) => {
      const id = Number(event.currentTarget.dataset.inquiryId);
      event.currentTarget.disabled = true;
      try {
        state.detail = await rejectInquiryAction(id);
        showToast("요청을 거부했습니다.");
        state.inquiries = await listAdminInquiries().catch(() => state.inquiries);
      } catch (error) {
        showToast(error.message);
      }
      render();
    });

    outlet.querySelector("#admin-logout")?.addEventListener("click", () => {
      clearAdminToken();
      navigate("/admin/login");
    });
  }

  render();

  try {
    const [inquiries, settings, providers] = await Promise.all([
      listAdminInquiries(),
      getAgentSettings(),
      listAdminProviders(),
    ]);
    state.inquiries = inquiries;
    state.settings = settings;
    state.providers = providers;
  } catch (error) {
    if (String(error.message ?? "").includes("인증")) {
      clearAdminToken();
      navigate("/admin/login");
      return;
    }
    showToast(error.message);
  }
  state.loading = false;
  state.settingsLoading = false;
  render();
}

function renderShell(state) {
  return `
    <section class="page-heading">
      <h1>ADMIN CONSOLE</h1>
    </section>
    <div class="admin-toolbar">
      <div class="admin-tabs" role="tablist">
        <button class="admin-tab-button ${state.tab === "list" ? "active" : ""}" data-tab="list" type="button">문의 목록</button>
        <button class="admin-tab-button ${state.tab === "trace" ? "active" : ""}" data-tab="trace" type="button">에이전트 트레이스</button>
        <button class="admin-tab-button ${state.tab === "settings" ? "active" : ""}" data-tab="settings" type="button">모델 설정 / 비교</button>
      </div>
      <button class="button secondary" id="admin-logout" type="button">로그아웃</button>
    </div>
    ${state.tab === "list" ? renderListTab(state) : state.tab === "trace" ? renderTraceTab(state) : renderSettingsTab(state)}
  `;
}

function renderListTab(state) {
  if (state.loading) {
    return `<div class="page-status">불러오는 중입니다.</div>`;
  }
  if (!state.inquiries.length) {
    return `<div class="page-status">접수된 문의가 없습니다.</div>`;
  }
  return `
    <div class="admin-inquiry-list">
      <div class="admin-inquiry-row admin-inquiry-head">
        <span>ID</span>
        <span>이름</span>
        <span>분류</span>
        <span>모드</span>
        <span>상태</span>
        <span>접수 시각</span>
      </div>
      ${state.inquiries.map((inquiry) => renderInquiryRow(inquiry, state.selectedId)).join("")}
    </div>
  `;
}

function renderInquiryRow(inquiry, selectedId) {
  const statusClass =
    inquiry.status === "ESCALATED" ? "escalated" : inquiry.status === "ANSWERED" ? "answered" : "pending";
  return `
    <div class="admin-inquiry-row ${inquiry.id === selectedId ? "active" : ""}" data-select-inquiry="${inquiry.id}">
      <span class="admin-inquiry-id">#${inquiry.id}</span>
      <span>${escapeHtml(inquiry.name)}</span>
      <span>${CATEGORY_LABELS[inquiry.category] ?? inquiry.category ?? "-"}</span>
      <span>${inquiry.mode === "sk_only" ? "SK전용" : "혼합"}</span>
      <span class="inquiry-status-badge ${statusClass}">${inquiry.status}</span>
      <span class="admin-inquiry-date">
        ${formatDateTime(inquiry.createdAt)}
        ${inquiry.actionStatus === "PENDING" ? `<span class="action-pending-dot" title="승인 대기 중인 조치가 있습니다"></span>` : ""}
      </span>
    </div>
  `;
}

function renderTraceTab(state) {
  if (!state.selectedId) {
    return `<div class="page-status">"문의 목록" 탭에서 문의를 선택하면 에이전트 파이프라인을 볼 수 있습니다.</div>`;
  }
  if (!state.detail) {
    return `<div class="page-status">트레이스를 불러오는 중입니다.</div>`;
  }

  const inquiry = state.detail;
  return `
    <div class="tech-frame trace-summary">
      <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
        <p style="font-family: var(--font-mono); font-size: 11px; color: var(--muted); margin: 0 0 6px;">
          문의 #${inquiry.id} · ${inquiry.mode === "sk_only" ? "SKT AX K1 전용" : "혼합 모델"} · ${CATEGORY_LABELS[inquiry.category] ?? inquiry.category ?? "-"}
          ${inquiry.orderId ? ` · 주문 #${inquiry.orderId}` : ""}
        </p>
        <p style="font-weight: 700; margin: 0 0 8px;">${escapeHtml(inquiry.content)}</p>
        <div class="md-content" style="color: var(--muted); font-size: 13px;">
          <strong style="color: var(--muted); font-weight: 400;">최종 답변:</strong> ${renderMarkdown(inquiry.answer ?? "-")}
        </div>
      </div>
    </div>
    ${renderActionCard(inquiry)}
    <div class="trace-pipeline">
      ${inquiry.traceSteps.map((step, index) => renderTraceCard(step, index, inquiry.traceSteps.length)).join("")}
    </div>
  `;
}

function renderActionCard(inquiry) {
  if (!inquiry.proposedAction) return "";

  const isPending = inquiry.actionStatus === "PENDING";
  return `
    <div class="tech-frame action-card ${isPending ? "pending" : ""}">
      <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
        <div style="display: flex; justify-content: space-between; align-items: center; gap: 12px;">
          <div>
            <span class="settings-label">DESKGEAR // PROPOSED_ACTION</span>
            <p style="margin: 4px 0 0; font-weight: 700;">
              ${ACTION_LABELS[inquiry.proposedAction] ?? inquiry.proposedAction}
              ${inquiry.orderId ? ` · 주문 #${inquiry.orderId}` : ""}
            </p>
          </div>
          <span class="inquiry-status-badge ${isPending ? "pending" : inquiry.actionStatus === "EXECUTED" ? "answered" : "escalated"}">
            ${ACTION_STATUS_LABELS[inquiry.actionStatus] ?? inquiry.actionStatus}
          </span>
        </div>
        ${
          isPending
            ? `<div class="action-card-buttons">
                <button class="button" id="action-approve" data-inquiry-id="${inquiry.id}" type="button">승인 및 실행</button>
                <button class="button secondary" id="action-reject" data-inquiry-id="${inquiry.id}" type="button">거부</button>
              </div>`
            : ""
        }
      </div>
    </div>
  `;
}

function renderTraceCard(step, index, total) {
  let decision = null;
  if (step.decisionJson) {
    try {
      decision = JSON.parse(step.decisionJson);
    } catch {
      decision = null;
    }
  }

  const card = `
    <div class="trace-card ${step.error ? "error" : ""}">
      <div class="trace-card-head">
        <span class="trace-role">${ROLE_LABELS[step.agentRole] ?? step.agentRole}</span>
        <span class="trace-latency">${step.latencyMs.toLocaleString("ko-KR")}ms</span>
      </div>
      <span class="trace-model-badge">${escapeHtml(step.provider)} · ${escapeHtml(step.modelName)}</span>
      ${step.toolUsed ? `<span class="trace-tool-badge">TOOL: ${escapeHtml(step.toolUsed)}</span>` : ""}
      ${step.error ? `<p class="trace-error">${escapeHtml(step.error)}</p>` : ""}
      ${decision ? `<pre class="trace-decision">${escapeHtml(JSON.stringify(decision, null, 2))}</pre>` : ""}
      ${!decision && step.outputText ? `<div class="trace-output md-content">${renderMarkdown(step.outputText)}</div>` : ""}
    </div>
  `;
  return index < total - 1 ? `${card}<div class="trace-arrow">→</div>` : card;
}

function renderSettingsTab(state) {
  if (state.settingsLoading || !state.settings) {
    return `<div class="page-status">설정을 불러오는 중입니다.</div>`;
  }

  const { settings, providers } = state;
  const providerOptions = (selected) =>
    providers
      .map((provider) => `<option value="${provider.value}" ${provider.value === selected ? "selected" : ""}>${provider.label}</option>`)
      .join("");

  return `
    <div class="tech-frame settings-panel">
      <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
        <span class="settings-label">DESKGEAR // LIVE_RESPONSE_MODE</span>
        <h2 class="settings-heading">실제 고객에게 내려줄 응답 모드</h2>
        <div class="admin-mode-toggle">
          <button type="button" class="admin-mode-button ${settings.activeMode === "mixed" ? "active" : ""}" data-set-mode="mixed">혼합 모델</button>
          <button type="button" class="admin-mode-button ${settings.activeMode === "sk_only" ? "active" : ""}" data-set-mode="sk_only">SKT AX K1 전용</button>
        </div>
        <p class="settings-hint">여기서 고른 모드로 실제 "1:1 문의"에서 접수되는 문의가 자동 처리됩니다. 고객은 더 이상 모드를 직접 고르지 않습니다.</p>
      </div>
    </div>

    <div class="tech-frame settings-panel">
      <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
        <span class="settings-label">DESKGEAR // MIXED_MODE_MODEL_MAP</span>
        <h2 class="settings-heading">혼합 모드 에이전트별 모델</h2>
        <div class="agent-model-grid">
          <label>1. 분류 에이전트
            <select data-agent-provider="classifierProvider">${providerOptions(settings.classifierProvider)}</select>
          </label>
          <label>2. 처리 에이전트
            <select data-agent-provider="handlerProvider">${providerOptions(settings.handlerProvider)}</select>
          </label>
          <label>3. 검수 에이전트
            <select data-agent-provider="reviewerProvider">${providerOptions(settings.reviewerProvider)}</select>
          </label>
        </div>
        <p class="settings-hint">SK 전용 모드는 비교 기준선이라 항상 SKT AX K1로 고정되며 여기서 바꿀 수 없습니다.</p>
      </div>
    </div>

    <div class="tech-frame settings-panel">
      <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
        <span class="settings-label">DESKGEAR // AB_TEST_COMPARE</span>
        <h2 class="settings-heading">혼합 모드 vs SK 전용 답변 비교</h2>
        <textarea id="compare-content" rows="3" placeholder="테스트할 문의 내용을 입력하세요. 예: 환불하고 싶어요 ORD-20260703-ABCD1234">${escapeHtml(state.compareContent)}</textarea>
        <button class="button" id="compare-run" type="button" ${state.compareLoading ? "disabled" : ""}>
          ${state.compareLoading ? "두 모드로 동시에 실행 중…" : "비교 실행"}
        </button>
      </div>
    </div>

    ${state.compareResult ? renderCompareResult(state.compareResult) : ""}
  `;
}

function renderCompareResult(result) {
  return `
    <div class="compare-pipeline-grid">
      ${renderPipelineColumn("혼합 모델", result.mixed)}
      ${renderPipelineColumn("SKT AX K1 전용", result.skOnly)}
    </div>
  `;
}

function renderPipelineColumn(title, result) {
  return `
    <div class="compare-pipeline-column">
      <div class="compare-pipeline-head">
        <h3>${title}</h3>
        <span class="inquiry-status-badge ${result.needsHuman ? "escalated" : "answered"}">${result.needsHuman ? "상담원 확인 필요" : "자동 응답"}</span>
      </div>
      <p class="settings-hint">분류: ${CATEGORY_LABELS[result.category] ?? result.category ?? "-"}</p>
      <div class="compare-pipeline-answer md-content">${renderMarkdown(result.answer)}</div>
      <div class="trace-pipeline vertical">
        ${result.steps.map((step) => renderTraceCard(step, 0, 1)).join("")}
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

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}
