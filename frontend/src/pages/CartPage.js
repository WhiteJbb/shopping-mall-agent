import { getCart, removeCartItem, updateCartItem } from "../api/cart.js";
import { CartItemRow } from "../components/CartItemRow.js";
import { EmptyState } from "../components/EmptyState.js";
import { formatMoney } from "../types/models.js";

export async function CartPage({ outlet, navigate, refreshCartCount, showToast }) {
  outlet.innerHTML = `<div class="page-status">장바구니를 불러오는 중입니다.</div>`;

  try {
    const cart = await getCart();
    if (!cart.items.length) {
      outlet.innerHTML = EmptyState({
        title: "장바구니가 비어 있습니다.",
        description: "마음에 드는 상품을 담아보세요.",
        actionLabel: "상품 보러 가기",
        actionPath: "/",
      });
      return;
    }

    outlet.innerHTML = `
      <section class="page-heading">
        <h1>장바구니</h1>
      </section>
      <section class="cart-layout">
        <div class="cart-list">
          ${cart.items.map(CartItemRow).join("")}
        </div>
        <aside class="summary-panel">
          <h2>주문 요약</h2>
          <dl>
            <div><dt>총 수량</dt><dd>${cart.totalQuantity}</dd></div>
            <div><dt>총 금액</dt><dd>${formatMoney(cart.totalPrice)}</dd></div>
          </dl>
          <button class="button wide" id="checkout-button">주문하기</button>
        </aside>
      </section>
    `;

    outlet.querySelector("#checkout-button").addEventListener("click", () => navigate("/checkout"));

    outlet.querySelectorAll("[data-decrease]").forEach((button) => {
      button.addEventListener("click", () => changeQuantity(cart, Number(button.dataset.decrease), -1));
    });
    outlet.querySelectorAll("[data-increase]").forEach((button) => {
      button.addEventListener("click", () => changeQuantity(cart, Number(button.dataset.increase), 1));
    });
    outlet.querySelectorAll("[data-quantity-input]").forEach((input) => {
      input.addEventListener("change", () => setQuantity(Number(input.dataset.quantityInput), Number(input.value)));
    });
    outlet.querySelectorAll("[data-remove]").forEach((button) => {
      button.addEventListener("click", async () => {
        try {
          await removeCartItem(Number(button.dataset.remove));
          await refreshCartCount();
          await CartPage({ outlet, navigate, refreshCartCount, showToast });
        } catch (error) {
          showToast(error.message);
        }
      });
    });

    async function changeQuantity(currentCart, cartItemId, delta) {
      const item = currentCart.items.find((entry) => entry.id === cartItemId);
      if (!item) return;
      await setQuantity(cartItemId, item.quantity + delta);
    }

    async function setQuantity(cartItemId, quantity) {
      if (quantity < 1) return;
      try {
        await updateCartItem(cartItemId, quantity);
        await refreshCartCount();
        await CartPage({ outlet, navigate, refreshCartCount, showToast });
      } catch (error) {
        showToast(error.message);
      }
    }
  } catch (error) {
    outlet.innerHTML = `<div class="page-status error">${error.message}</div>`;
  }
}
