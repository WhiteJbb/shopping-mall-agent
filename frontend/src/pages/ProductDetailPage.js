import { addCartItem } from "../api/cart.js";
import { getProduct } from "../api/products.js";
import { categoryLabel, formatMoney } from "../types/models.js";

export async function ProductDetailPage({ outlet, productId, navigate, refreshCartCount, showToast }) {
  outlet.innerHTML = `<div class="page-status">상품을 불러오는 중입니다.</div>`;

  try {
    const product = await getProduct(productId);
    const tags = product.tags.map((tag) => `<span>${tag}</span>`).join("");
    const disabled = product.stock <= 0 ? "disabled" : "";
    outlet.innerHTML = `
      <section class="detail-layout">
        <div class="detail-media">
          <img src="${product.imageUrl}" alt="${product.name}" />
        </div>
        <div class="detail-panel">
          <a class="back-link" href="/" data-link>← 목록</a>
          <span class="category-pill">${categoryLabel(product.category)}</span>
          <h1>${product.name}</h1>
          <p>${product.description}</p>
          <div class="tag-row">${tags}</div>
          <dl class="info-list">
            <div><dt>가격</dt><dd>${formatMoney(product.price)}</dd></div>
            <div><dt>재고</dt><dd>${product.stock}</dd></div>
          </dl>
          <form id="detail-cart-form" class="detail-cart-form">
            <input name="quantity" type="number" min="1" max="${product.stock}" value="1" ${disabled} />
            <button class="button" type="submit" ${disabled}>장바구니 담기</button>
          </form>
        </div>
      </section>
    `;

    outlet.querySelector("#detail-cart-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const formData = new FormData(event.currentTarget);
      const quantity = Number(formData.get("quantity") ?? 1);
      try {
        await addCartItem(product.id, quantity);
        await refreshCartCount();
        navigate("/cart");
      } catch (error) {
        showToast(error.message);
      }
    });
  } catch (error) {
    outlet.innerHTML = `<div class="page-status error">${error.message}</div>`;
  }
}
