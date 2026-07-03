import {
  createShoppingOrder,
  getAgentProviders,
  searchShoppingCandidates,
  sendAgentChat,
  sendAgentCompare,
} from "../api/agent.js";
import { getAddresses } from "../api/addresses.js";
import { buildOrderName, requestTossPayment } from "../payments/toss.js";
import { getCurrentUser } from "../store/auth.js";
import { formatMoney } from "../types/models.js";
import { renderMarkdown } from "../utils/markdown.js";

const ORDER_INTENT_RE = /주문\s*(해|좀|할래|할게|하고)|구매\s*(해|좀|할래|할게)|사\s*줘|사\s*주세요|사주세요/;

const state = {
  open: false,
  mode: "single",
  providers: [{ value: "claude", label: "Claude" }],
  provider: "claude",
  messages: [],
  loading: false,
};

let rootEl = null;
let pageContext = null;

export function mountAgentChatPanel(container) {
  rootEl = container;
  render();

  getAgentProviders()
    .then((providers) => {
      if (Array.isArray(providers) && providers.length) {
        state.providers = providers;
      }
      render();
    })
    .catch(() => {});
}

export function setPageContext(context) {
  pageContext = context;
  if (state.open) render();
}

function render() {
  if (!rootEl) return;
  rootEl.innerHTML = state.open ? renderPanel() : renderToggleButton();
  bindEvents();
}

function renderToggleButton() {
  return `
    <button class="agent-fab" id="agent-fab" type="button" aria-label="AI 상담원 열기">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path>
      </svg>
    </button>
  `;
}

function renderPanel() {
  const panelClass = state.mode === "compare" ? "agent-panel wide" : "agent-panel";
  return `
    <div class="${panelClass}">
      <div class="agent-panel-header">
        <div class="agent-panel-title">
          <span class="agent-panel-dot"></span>
          AI 상담원
        </div>
        <div class="agent-panel-header-actions">
          ${
            state.mode === "single"
              ? `<select id="agent-provider-select" class="agent-provider-select" aria-label="모델 선택">
                  ${state.providers
                    .map(
                      (provider) =>
                        `<option value="${provider.value}" ${provider.value === state.provider ? "selected" : ""}>${provider.label}</option>`
                    )
                    .join("")}
                </select>`
              : ""
          }
          <div class="agent-mode-toggle" role="tablist" aria-label="비교 모드 선택">
            <button type="button" class="agent-mode-button ${state.mode === "single" ? "active" : ""}" data-mode="single">1개 모델</button>
            <button type="button" class="agent-mode-button ${state.mode === "compare" ? "active" : ""}" data-mode="compare">전체 비교</button>
          </div>
          <button class="agent-close-button" id="agent-close" type="button" aria-label="닫기">✕</button>
        </div>
      </div>
      ${
        pageContext?.productName
          ? `<div class="agent-context-banner">현재 보고 있는 상품: <strong>${escapeHtml(pageContext.productName)}</strong></div>`
          : ""
      }
      <div class="agent-panel-body" id="agent-panel-body">
        ${state.messages.length ? state.messages.map((message, index) => renderMessage(message, index)).join("") : renderEmptyState()}
        ${
          state.loading
            ? `<div class="agent-message assistant"><div class="agent-bubble agent-loading">${
                state.mode === "compare" ? "모든 모델에게 동시에 물어보는 중…" : "생각하는 중…"
              }</div></div>`
            : ""
        }
      </div>
      <form class="agent-panel-form" id="agent-panel-form">
        <input id="agent-input" type="text" placeholder="상품에 대해 물어보세요" autocomplete="off" />
        <button class="button" type="submit" ${state.loading ? "disabled" : ""}>전송</button>
      </form>
    </div>
  `;
}

function renderEmptyState() {
  return `
    <div class="agent-empty">
      <p>상품 추천, 리뷰, 문의 내용을 자유롭게 물어보세요.</p>
      <p class="agent-empty-example">예: "3만원 이하 사무용 마우스 추천해줘"</p>
      <p class="agent-empty-example">예: "키보드 하나 5만원 이하로 제일 평가 좋은걸로 주문해줘"</p>
      <p class="agent-empty-example">"전체 비교"를 누르면 모든 모델의 답변을 한 번에 비교할 수 있어요.</p>
    </div>
  `;
}

function renderMessage(message, index) {
  if (message.role === "user") {
    return `<div class="agent-message user"><div class="agent-bubble">${escapeHtml(message.content)}</div></div>`;
  }

  if (message.type === "compare") {
    return renderCompareMessage(message);
  }

  if (message.type === "shopping") {
    return renderShoppingMessage(message, index);
  }

  return `
    <div class="agent-message assistant">
      <div class="agent-bubble">
        ${message.provider ? `<span class="agent-bubble-provider">${escapeHtml(message.provider)}</span>` : ""}
        <div class="md-content">${renderMarkdown(message.content)}</div>
      </div>
      ${renderSourceChips(message.sources)}
    </div>
  `;
}

function renderCompareMessage(message) {
  return `
    <div class="agent-message assistant compare">
      <div class="compare-grid">
        ${message.results.map(renderCompareCard).join("")}
      </div>
      ${renderSourceChips(message.sources)}
    </div>
  `;
}

function renderCompareCard(result) {
  const latency = `<span class="compare-latency">${result.latencyMs.toLocaleString("ko-KR")}ms</span>`;

  if (result.error) {
    return `
      <div class="compare-card error">
        <div class="compare-card-head">
          <span class="compare-provider">${escapeHtml(result.label)}</span>
          ${latency}
        </div>
        <p class="compare-error">${escapeHtml(result.error)}</p>
      </div>
    `;
  }

  const groundingClass = result.groundedCount > 0 ? "ok" : "low";
  const groundedListHtml = result.groundedSources?.length
    ? `<div class="compare-grounded">
        ${result.groundedSources
          .map(
            (source) =>
              `<a class="compare-grounded-item" href="/products/${source.productId}" data-link>· <strong>${escapeHtml(source.productName)}</strong> (${formatMoney(source.price)})</a>`
          )
          .join("")}
      </div>`
    : `<p class="compare-grounded-empty">언급된 근거 상품이 없습니다.</p>`;

  return `
    <div class="compare-card">
      <div class="compare-card-head">
        <span class="compare-provider">${escapeHtml(result.label)}</span>
        ${latency}
      </div>
      <div class="compare-answer-scroll">
        <div class="compare-answer md-content">${renderMarkdown(result.message)}</div>
      </div>
      <span class="grounding-badge ${groundingClass}">근거 ${result.sourceCount}개 중 ${result.groundedCount}개 언급</span>
      ${groundedListHtml}
    </div>
  `;
}

function renderSourceChips(sources) {
  if (!sources?.length) return "";
  return `
    <div class="agent-sources">
      ${sources
        .map(
          (source) =>
            `<a class="agent-source-chip" href="/products/${source.productId}" data-link>${escapeHtml(source.productName)} · ${formatMoney(source.price)}</a>`
        )
        .join("")}
    </div>
  `;
}

function renderShoppingMessage(message, index) {
  let body;
  if (message.step === "candidates") body = renderShoppingCandidates(message);
  else if (message.step === "quantity") body = renderShoppingQuantityAsk(message);
  else if (message.step === "confirm") body = renderShoppingConfirm(message);
  else body = renderShoppingCreated(message);

  return `
    <div class="agent-message assistant">
      <div class="agent-bubble shopping-flow" data-msg-index="${index}">
        ${body}
      </div>
    </div>
  `;
}

function renderShoppingCandidates(message) {
  const priceNote = message.maxPrice ? ` · ${formatMoney(message.maxPrice)} 이하` : "";
  return `
    <p class="shopping-intro">"${escapeHtml(message.keywords)}"${priceNote} 조건으로 평점 높은 순으로 찾아봤어요. 하나 골라주세요.</p>
    <div class="shopping-candidate-list">
      ${message.candidates
        .map(
          (candidate, i) => `
            <div class="shopping-candidate-card">
              <div class="shopping-candidate-info">
                <a href="/products/${candidate.productId}" data-link class="shopping-candidate-name">${escapeHtml(candidate.productName)}</a>
                <span class="shopping-candidate-meta">${formatMoney(candidate.price)} · ⭐ ${candidate.rating > 0 ? candidate.rating : "평점 없음"}${candidate.reviewCount ? ` (${candidate.reviewCount}개)` : ""} · 재고 ${candidate.stock}개</span>
              </div>
              <button class="button secondary" type="button" data-shopping-select="${i}">이걸로 주문</button>
            </div>
          `
        )
        .join("")}
    </div>
  `;
}

function renderShoppingQuantityAsk(message) {
  return `
    <p class="shopping-intro"><strong>${escapeHtml(message.selectedCandidate.productName)}</strong>(${formatMoney(message.selectedCandidate.price)})을(를) 선택하셨어요. 몇 개 주문할까요?</p>
    <div class="shopping-qty-row">
      <input type="number" min="1" max="${message.selectedCandidate.stock}" value="1" class="shopping-qty-input" />
      <button class="button" type="button" data-shopping-qty-confirm>확인</button>
    </div>
  `;
}

function renderShoppingConfirm(message) {
  const candidate = message.selectedCandidate;
  const subtotal = candidate.price * message.finalQuantity;
  return `
    <p class="shopping-intro">아래 내용으로 주문을 만들까요? 배송지를 확인/수정한 뒤 진행해주세요.</p>
    <div class="shopping-order-summary">
      <div><span>${escapeHtml(candidate.productName)}</span><strong>${message.finalQuantity}개</strong></div>
      <div><span>결제 예정 금액</span><strong>${formatMoney(subtotal)}</strong></div>
    </div>
    <div class="shopping-shipping-form">
      <input type="text" placeholder="받는 사람" class="shopping-input" data-field="receiverName" value="${escapeHtml(message.shipping.receiverName)}" />
      <input type="text" placeholder="주소" class="shopping-input" data-field="address" value="${escapeHtml(message.shipping.address)}" />
      <input type="text" placeholder="연락처" class="shopping-input" data-field="phone" value="${escapeHtml(message.shipping.phone)}" />
    </div>
    ${message.error ? `<p class="shopping-error">${escapeHtml(message.error)}</p>` : ""}
    <div class="shopping-action-buttons">
      <button class="button" type="button" data-shopping-confirm-order ${message.creating ? "disabled" : ""}>${message.creating ? "주문 생성 중…" : "주문 생성"}</button>
      <button class="button secondary" type="button" data-shopping-cancel ${message.creating ? "disabled" : ""}>취소</button>
    </div>
  `;
}

function renderShoppingCreated(message) {
  const order = message.order;
  return `
    <p class="shopping-intro">주문이 접수됐어요! 결제도 진행할까요?</p>
    <div class="shopping-order-summary">
      <div><span>주문번호</span><strong>${escapeHtml(order.orderNumber)}</strong></div>
      <div><span>결제 금액</span><strong>${formatMoney(order.totalPrice)}</strong></div>
    </div>
    ${message.error ? `<p class="shopping-error">${escapeHtml(message.error)}</p>` : ""}
    ${
      message.paid
        ? `<p class="shopping-intro">결제창을 열었어요. 진행 상황은 <a href="/orders/${order.id}" data-link>주문 상세</a>에서 확인해주세요.</p>`
        : `<div class="shopping-action-buttons">
            <button class="button" type="button" data-shopping-pay ${message.paying ? "disabled" : ""}>${message.paying ? "결제창 여는 중…" : "결제 진행"}</button>
            <a class="button secondary" href="/orders/${order.id}" data-link>나중에 결제할게요</a>
          </div>`
    }
  `;
}

async function prefillShippingDefaults(message) {
  if (message.shipping.address) return;
  try {
    const addresses = await getAddresses();
    const defaultAddress = addresses.find((address) => address.isDefault) ?? addresses[0];
    if (defaultAddress) {
      message.shipping = {
        receiverName: defaultAddress.receiverName,
        address: defaultAddress.address,
        phone: defaultAddress.phone,
      };
      render();
    }
  } catch {
    // 비로그인 등으로 조회에 실패하면 빈 입력값을 그대로 둔다.
  }
}

function bindEvents() {
  const fab = rootEl.querySelector("#agent-fab");
  fab?.addEventListener("click", () => {
    state.open = true;
    render();
  });

  const closeButton = rootEl.querySelector("#agent-close");
  closeButton?.addEventListener("click", () => {
    state.open = false;
    render();
  });

  const providerSelect = rootEl.querySelector("#agent-provider-select");
  providerSelect?.addEventListener("change", (event) => {
    state.provider = event.target.value;
  });

  rootEl.querySelectorAll(".agent-mode-button").forEach((button) => {
    button.addEventListener("click", () => {
      const mode = button.dataset.mode;
      if (mode && mode !== state.mode) {
        state.mode = mode;
        render();
      }
    });
  });

  const form = rootEl.querySelector("#agent-panel-form");
  form?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const input = rootEl.querySelector("#agent-input");
    const message = input.value.trim();
    if (!message || state.loading) return;

    const history = state.messages
      .filter((item) => item.role === "user" || (item.role === "assistant" && !item.type))
      .map((item) => ({ role: item.role, content: item.content }));

    state.messages.push({ role: "user", content: message });
    state.loading = true;
    render();

    try {
      if (state.mode === "single" && ORDER_INTENT_RE.test(message)) {
        const response = await searchShoppingCandidates({ message, provider: state.provider });
        if (!response.candidates.length) {
          state.messages.push({
            role: "assistant",
            content: "조건에 맞는 상품을 찾지 못했어요. 가격대나 키워드를 다르게 말씀해주시겠어요?",
          });
        } else {
          state.messages.push({
            role: "assistant",
            type: "shopping",
            step: "candidates",
            keywords: response.keywords,
            maxPrice: response.maxPrice,
            quantity: response.quantity,
            candidates: response.candidates,
            selectedCandidate: null,
            finalQuantity: null,
            shipping: { receiverName: getCurrentUser()?.name ?? "", address: "", phone: "" },
            order: null,
          });
        }
      } else if (state.mode === "compare") {
        const response = await sendAgentCompare({ message, history, productId: pageContext?.productId });
        state.messages.push({ role: "assistant", type: "compare", results: response.results, sources: response.sources });
      } else {
        const response = await sendAgentChat({
          message,
          provider: state.provider,
          history,
          productId: pageContext?.productId,
        });
        state.messages.push({
          role: "assistant",
          content: response.message,
          provider: response.provider,
          sources: response.sources,
        });
      }
    } catch (error) {
      state.messages.push({
        role: "assistant",
        content: error.message ?? "오류가 발생했습니다. 잠시 후 다시 시도해주세요.",
        provider: state.provider,
      });
    } finally {
      state.loading = false;
      render();
    }
  });

  rootEl.querySelectorAll("[data-shopping-select]").forEach((button) => {
    button.addEventListener("click", async () => {
      const message = state.messages[Number(button.closest(".shopping-flow").dataset.msgIndex)];
      message.selectedCandidate = message.candidates[Number(button.dataset.shoppingSelect)];
      if (message.quantity) {
        message.finalQuantity = message.quantity;
        message.step = "confirm";
        render();
        await prefillShippingDefaults(message);
      } else {
        message.step = "quantity";
        render();
      }
    });
  });

  rootEl.querySelectorAll("[data-shopping-qty-confirm]").forEach((button) => {
    button.addEventListener("click", async () => {
      const flow = button.closest(".shopping-flow");
      const message = state.messages[Number(flow.dataset.msgIndex)];
      const qty = Math.max(1, Math.min(message.selectedCandidate.stock, Number(flow.querySelector(".shopping-qty-input").value) || 1));
      message.finalQuantity = qty;
      message.step = "confirm";
      render();
      await prefillShippingDefaults(message);
    });
  });

  rootEl.querySelectorAll("[data-shopping-cancel]").forEach((button) => {
    button.addEventListener("click", () => {
      const index = Number(button.closest(".shopping-flow").dataset.msgIndex);
      state.messages[index] = { role: "assistant", content: "주문을 취소했어요. 다른 상품을 찾아드릴까요?" };
      render();
    });
  });

  rootEl.querySelectorAll("[data-shopping-confirm-order]").forEach((button) => {
    button.addEventListener("click", async () => {
      const flow = button.closest(".shopping-flow");
      const message = state.messages[Number(flow.dataset.msgIndex)];
      const receiverName = flow.querySelector('[data-field="receiverName"]').value.trim();
      const address = flow.querySelector('[data-field="address"]').value.trim();
      const phone = flow.querySelector('[data-field="phone"]').value.trim();

      if (!receiverName || !address || !phone) {
        message.error = "받는 사람 / 주소 / 연락처를 모두 입력해주세요.";
        render();
        return;
      }

      message.shipping = { receiverName, address, phone };
      message.error = null;
      message.creating = true;
      render();

      try {
        message.order = await createShoppingOrder({
          productId: message.selectedCandidate.productId,
          quantity: message.finalQuantity,
          receiverName,
          address,
          phone,
        });
        message.step = "created";
      } catch (error) {
        message.error = error.message;
      } finally {
        message.creating = false;
        render();
      }
    });
  });

  rootEl.querySelectorAll("[data-shopping-pay]").forEach((button) => {
    button.addEventListener("click", async () => {
      const flow = button.closest(".shopping-flow");
      const message = state.messages[Number(flow.dataset.msgIndex)];
      message.paying = true;
      message.error = null;
      render();

      try {
        await requestTossPayment({
          dbOrderId: message.order.id,
          orderNumber: message.order.orderNumber,
          amount: message.order.totalPrice,
          orderName: buildOrderName([message.selectedCandidate.productName]),
          customerName: message.shipping.receiverName,
        });
        message.paid = true;
      } catch (error) {
        message.error = "결제 창을 여는 데 실패했습니다. 주문 상세 페이지에서 다시 시도해주세요.";
      } finally {
        message.paying = false;
        render();
      }
    });
  });

  const input = rootEl.querySelector("#agent-input");
  input?.focus();
  scrollToBottom();
}

function scrollToBottom() {
  const body = rootEl?.querySelector("#agent-panel-body");
  if (body) body.scrollTop = body.scrollHeight;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
