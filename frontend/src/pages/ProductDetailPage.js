import { addCartItem } from "../api/cart.js";
import { getProduct } from "../api/products.js";
import { categoryLabel, formatMoney } from "../types/models.js";

export async function ProductDetailPage({ outlet, productId, navigate, refreshCartCount, showToast }) {
  outlet.innerHTML = `<div class="page-status">상품을 불러오는 중입니다.</div>`;

  try {
    const product = await getProduct(productId);
    const ratingTag = product.tags.find((tag) => tag.includes("평점"));
    const ratingVal = ratingTag ? ratingTag.match(/[0-9.]+/)?.[0] : null;
    const ratingGauge = ratingVal ? getRatingGauge(ratingVal) : "";

    const tags = product.tags.map((tag) => {
      if (tag.includes("평점") && ratingVal) {
        return `<span class="detail-rating-chip"><span class="chip-gauge">${ratingGauge}</span> ${tag}</span>`;
      }
      return `<span>${tag}</span>`;
    }).join("");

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
          <div class="tag-row">${tags}</div>
          <dl class="info-list spec-datasheet-grid">
            <div><dt>장비 분류</dt><dd>${categoryLabel(product.category)}</dd></div>
            <div><dt>공급 단가</dt><dd>${formatMoney(product.price)}</dd></div>
            <div><dt>가용 재고</dt><dd>${product.stock <= 0 ? "품절 (OUT OF STOCK)" : `${product.stock} EA`}</dd></div>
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

function getRatingGauge(ratingStr) {
  const rating = parseFloat(ratingStr) || 0;
  const rounded = Math.round(rating);
  let html = "";
  for (let i = 1; i <= 5; i++) {
    const active = i <= rounded ? "active" : "";
    html += `<span class="gauge-dot ${active}"></span>`;
  }
  return `<span class="gauge-dots-container">${html}</span>`;
}
