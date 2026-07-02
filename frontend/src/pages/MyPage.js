import {
  createAddress,
  deleteAddress,
  getAddresses,
  setDefaultAddress,
} from "../api/addresses.js";
import { getOrders } from "../api/orders.js";
import { getMe, updateMe } from "../api/users.js";
import { getCurrentUser, setCurrentUser } from "../store/auth.js";
import { formatMoney } from "../types/models.js";

export async function MyPage({ outlet, navigate, showToast }) {
  if (!getCurrentUser()) {
    navigate("/login");
    return;
  }

  outlet.innerHTML = `<div class="page-status">마이페이지를 불러오는 중입니다.</div>`;

  try {
    const [user, addresses, orders] = await Promise.all([getMe(), getAddresses(), getOrders()]);
    renderMyPage({ outlet, navigate, showToast, user, addresses, orders });
  } catch (error) {
    outlet.innerHTML = `<div class="page-status error">${error.message}</div>`;
  }
}

function renderMyPage({ outlet, navigate, showToast, user, addresses, orders }) {
  const recentOrders = orders.slice(0, 5);

  const formatDate = (dateStr) => {
    const d = new Date(dateStr);
    const yy = String(d.getFullYear()).slice(-2);
    const mm = String(d.getMonth() + 1).padStart(2, "0");
    const dd = String(d.getDate()).padStart(2, "0");
    return `${yy}.${mm}.${dd}`;
  };

  outlet.innerHTML = `
    <section class="page-heading">
      <h1>MY PAGE</h1>
    </section>
    <section class="mypage-layout">
      <div class="mypage-column">
        <div class="tech-frame" style="margin-bottom: 20px;">
          <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
            <div style="margin-bottom: 8px;">
              <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em; display: block; margin-bottom: 2px;">
                DESKGEAR // PROFILE_DATAGRID
              </span>
              <h2 style="margin: 0; font-size: 16px;">프로필 정보</h2>
            </div>
            <form id="profile-form">
              <label>
                아이디
                <input value="${user.username}" disabled style="font-family: var(--font-mono); color: var(--muted); background: var(--surface-strong);" />
              </label>
              <label>
                이름
                <input name="name" value="${user.name}" required />
              </label>
              <label>
                연락처
                <input name="phone" value="${user.phone ?? ""}" placeholder="010-0000-0000" style="font-family: var(--font-mono);" />
              </label>
              <button class="button wide" type="submit">정보 저장</button>
            </form>
          </div>
        </div>

        <div class="tech-frame">
          <div class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
            <div style="margin-bottom: 8px;">
              <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em; display: block; margin-bottom: 2px;">
                DESKGEAR // SHIPPING_DIRECTORY
              </span>
              <h2 style="margin: 0; font-size: 16px;">배송지 관리</h2>
            </div>
            <div class="address-list">
              ${
                addresses.length
                  ? addresses.map(renderAddressRow).join("")
                  : `<p class="empty-inline-text">등록된 배송지가 없습니다.</p>`
              }
            </div>
            <form id="address-form" class="address-form">
              <label>
                배송지 이름
                <input name="label" placeholder="집, 회사 등" maxlength="40" />
              </label>
              <label>
                받는 사람
                <input name="receiverName" required />
              </label>
              <label>
                연락처
                <input name="phone" required placeholder="010-0000-0000" style="font-family: var(--font-mono);" />
              </label>
              <label>
                주소
                <input name="address" required />
              </label>
              <label class="checkbox-label">
                <input type="checkbox" name="isDefault" />
                기본 배송지로 설정
              </label>
              <button class="button wide secondary" type="submit">배송지 추가</button>
            </form>
          </div>
        </div>
      </div>

      <div class="mypage-column">
        <div class="tech-frame" style="position: sticky; top: 84px;">
          <div class="summary-panel" style="border: none; background: var(--surface); margin: 0; position: static;">
            <div style="margin-bottom: 8px;">
              <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em; display: block; margin-bottom: 2px;">
                DESKGEAR // ORDER_LOGS
              </span>
              <h2 style="margin: 0; font-size: 16px;">최근 주문 내역</h2>
            </div>
            ${
              recentOrders.length
                ? `<div class="order-list">${recentOrders
                    .map(
                      (order) => `
                        <a class="order-list-row" href="/orders/${order.id}" data-link style="font-family: var(--font-mono); font-size: 12px; white-space: nowrap; gap: 8px; display: flex; justify-content: space-between; align-items: center;">
                          <span style="font-weight: 700; color: var(--brand); text-overflow: ellipsis; overflow: hidden; white-space: nowrap; flex: 1 1 40%; text-align: left;">${order.orderNumber}</span>
                          <span style="color: var(--muted); flex: 1 1 30%; text-align: center; white-space: nowrap;">${formatDate(order.createdAt)}</span>
                          <strong style="color: var(--text); flex: 1 1 30%; text-align: right; white-space: nowrap;">${formatMoney(order.totalPrice)}</strong>
                        </a>
                      `
                    )
                    .join("")}</div>`
                : `<p class="empty-inline-text">주문 내역이 없습니다.</p>`
            }
            <a class="button secondary wide" href="/orders" data-link style="margin-top: 8px;">전체 주문 내역 보기</a>
          </div>
        </div>
      </div>
    </section>
  `;

  const reload = () => MyPage({ outlet, navigate, showToast });

  outlet.querySelector("#profile-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const payload = {
      name: String(formData.get("name") ?? "").trim(),
      phone: String(formData.get("phone") ?? "").trim(),
    };

    try {
      const updated = await updateMe(payload);
      setCurrentUser(updated);
      showToast("프로필 정보를 저장했습니다.");
    } catch (error) {
      showToast(error.message);
    }
  });

  outlet.querySelector("#address-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const payload = {
      label: String(formData.get("label") ?? "").trim() || "배송지",
      receiverName: String(formData.get("receiverName") ?? "").trim(),
      phone: String(formData.get("phone") ?? "").trim(),
      address: String(formData.get("address") ?? "").trim(),
      isDefault: formData.get("isDefault") === "on",
    };

    try {
      await createAddress(payload);
      showToast("배송지를 추가했습니다.");
      await reload();
    } catch (error) {
      showToast(error.message);
    }
  });

  outlet.querySelectorAll("[data-set-default]").forEach((button) => {
    button.addEventListener("click", async () => {
      try {
        await setDefaultAddress(button.dataset.setDefault);
        await reload();
      } catch (error) {
        showToast(error.message);
      }
    });
  });

  outlet.querySelectorAll("[data-delete-address]").forEach((button) => {
    button.addEventListener("click", async () => {
      try {
        await deleteAddress(button.dataset.deleteAddress);
        showToast("배송지를 삭제했습니다.");
        await reload();
      } catch (error) {
        showToast(error.message);
      }
    });
  });
}

function renderAddressRow(address) {
  return `
    <div class="address-row" style="background: var(--surface); border-color: var(--line);">
      <div class="address-row-main">
        <strong style="font-family: var(--font-sans); font-size: 14px; font-weight: 700;">
          ${address.label}
          ${address.isDefault ? ` <span class="default-badge" style="font-family: var(--font-mono); margin-left: 4px;">기본</span>` : ""}
        </strong>
        <span style="font-family: var(--font-mono); font-size: 13px; color: var(--muted);">${address.receiverName} · ${address.phone}</span>
        <span style="font-size: 13px; color: var(--text);">${address.address}</span>
      </div>
      <div class="address-row-actions">
        ${
          address.isDefault
            ? ""
            : `<button class="button secondary" type="button" data-set-default="${address.id}" style="min-height: 32px; font-size: 12px; padding: 0 10px;">기본 설정</button>`
        }
        <button class="square-button danger" type="button" data-delete-address="${address.id}" aria-label="삭제" style="width: 32px; height: 32px;">✕</button>
      </div>
    </div>
  `;
}
