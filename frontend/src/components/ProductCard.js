import { formatMoney } from "../types/models.js";

export function ProductCard(product) {
  const soldOut = product.stock <= 0;
  const lowStock = !soldOut && product.stock <= 3;
  const badge = soldOut
    ? `<span class="status-badge sold-out">품절</span>`
    : lowStock
      ? `<span class="status-badge low-stock">품절임박</span>`
      : "";
  const meta = getProductMeta(product);
  
  // Exclude technical metadata tags and pick first 2 items
  const tagsHtml = product.tags
    .filter(tag => !tag.includes("평점") && !tag.includes("리뷰") && !tag.includes("네이버상위"))
    .slice(0, 2)
    .map(tag => `<span class="card-tag">#${tag}</span>`)
    .join("");

  return `
    <article class="product-card">
      <div class="product-image-wrap">
        <div class="tech-frame">
          <a class="product-image-link ${soldOut ? "is-sold-out" : ""}" href="/products/${product.id}" data-link aria-label="${product.name}">
            <img src="${product.imageUrl}" alt="${product.name}" />
            ${badge}
          </a>
        </div>
        <button class="wish-button" type="button" aria-label="찜하기" aria-pressed="false" data-wishlist-product-id="${product.id}">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M20.8 4.6c-1.6-1.7-4.3-1.7-5.9 0L12 7.5 9.1 4.6c-1.6-1.7-4.3-1.7-5.9 0-1.7 1.8-1.6 4.6.1 6.3L12 19.5l8.7-8.6c1.7-1.7 1.8-4.5.1-6.3Z"></path>
          </svg>
        </button>
      </div>
      <div class="product-card-body">
        <a class="product-name" href="/products/${product.id}" data-link>${product.name}</a>
        <div class="card-tag-row">${tagsHtml}</div>
        <div class="list-price">${formatMoney(meta.listPrice)}</div>
        <div class="price-row">
          <span class="discount-rate">${meta.discountRate}%</span>
          <strong>${formatMoney(product.price)}</strong>
        </div>
        <div class="review-row">
          <span class="review-gauge">${getRatingGauge(meta.rating)}</span>
          <span class="review-rating">${meta.rating}</span>
          ${meta.reviews ? `<span class="review-divider">·</span><span class="review-count">리뷰 ${meta.reviews}</span>` : ""}
        </div>
      </div>
    </article>
  `;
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

function getProductMeta(product) {
  const rank = Number(product.tags.find((tag) => tag.includes("네이버상위"))?.match(/\d+/)?.[0] ?? 3);
  const discountRate = rank === 1 ? 15 : rank === 2 ? 7 : 5;
  const listPrice = Math.ceil(product.price / (1 - discountRate / 100) / 100) * 100;
  const rating =
    product.tags.find((tag) => tag.includes("평점"))?.match(/[0-9.]+/)?.[0] ??
    product.description.match(/평점\s*([0-9.]+)/)?.[1] ??
    "4.9";
  const reviewsFromData =
    product.tags.find((tag) => tag.includes("리뷰"))?.replace("리뷰", "").trim() ??
    product.description.match(/리뷰\s*([0-9.,만]+)개/)?.[1] ??
    "";
  const reviews = reviewsFromData || getFallbackReviewCount(product);

  return {
    discountRate,
    listPrice,
    rating,
    reviews,
  };
}

function getFallbackReviewCount(product) {
  const seed = `${product.id}-${product.name}`;
  let hash = 0;

  for (let index = 0; index < seed.length; index += 1) {
    hash = (hash * 31 + seed.charCodeAt(index)) >>> 0;
  }

  return Number(24 + (hash % 876)).toLocaleString("ko-KR");
}
