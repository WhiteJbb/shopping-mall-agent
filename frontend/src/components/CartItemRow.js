import { formatMoney } from "../types/models.js";

export function CartItemRow(item) {
  const lineTotal = item.product.price * item.quantity;
  return `
    <article class="cart-row" data-cart-item-id="${item.id}">
      <img src="${item.product.imageUrl}" alt="${item.product.name}" />
      <div class="cart-row-main">
        <strong>${item.product.name}</strong>
        <span>${formatMoney(item.product.price)}</span>
      </div>
      <div class="quantity-control" aria-label="수량 변경">
        <button class="square-button" data-decrease="${item.id}" aria-label="수량 감소">-</button>
        <input type="number" min="1" max="${item.product.stock}" value="${item.quantity}" data-quantity-input="${item.id}" />
        <button class="square-button" data-increase="${item.id}" aria-label="수량 증가">+</button>
      </div>
      <strong class="line-total">${formatMoney(lineTotal)}</strong>
      <button class="square-button danger" data-remove="${item.id}" aria-label="삭제">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="14" height="14">
          <path d="M18 6 6 18M6 6l12 12"></path>
        </svg>
      </button>
    </article>
  `;
}
