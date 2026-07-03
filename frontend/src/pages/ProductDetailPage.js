import { addCartItem } from "../api/cart.js";
import { createProductInquiry, getProductInquiries } from "../api/inquiries.js";
import { getProduct } from "../api/products.js";
import { getProductReviews, getProductReviewSummary } from "../api/reviews.js";
import { setPageContext } from "../components/AgentChatPanel.js";
import { getCurrentUser } from "../store/auth.js";
import { categoryLabel, formatMoney } from "../types/models.js";
import { renderMarkdown } from "../utils/markdown.js";

export async function ProductDetailPage({ outlet, productId, navigate, refreshCartCount, showToast }) {
  outlet.innerHTML = `<div class="page-status">상품을 불러오는 중입니다.</div>`;

  try {
    const [product, reviews, reviewSummary, inquiries] = await Promise.all([
      getProduct(productId),
      getProductReviews(productId).catch(() => []),
      getProductReviewSummary(productId).catch(() => ({ averageRating: 0, reviewCount: 0 })),
      getProductInquiries(productId).catch(() => []),
    ]);
    setPageContext({ productId: product.id, productName: product.name });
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

      <section class="detail-extra">
        <div class="detail-extra-block">
          <div class="detail-extra-heading">
            <h2>리뷰</h2>
            ${
              reviewSummary.reviewCount
                ? `<span class="rating-summary">${getRatingGauge(reviewSummary.averageRating)} <strong>${reviewSummary.averageRating}</strong><span class="result-count">(${reviewSummary.reviewCount}개)</span></span>`
                : ""
            }
          </div>
          ${
            reviews.length
              ? `<ul class="review-list">
                  ${reviews
                    .map(
                      (review) => `
                        <li class="review-item">
                          <div class="review-item-head">
                            <span class="review-gauge">${getRatingGauge(review.rating)}</span>
                            <span class="review-author">${review.authorName}</span>
                          </div>
                          <div class="md-content">${renderMarkdown(review.content)}</div>
                        </li>
                      `
                    )
                    .join("")}
                </ul>`
              : `<p class="detail-extra-empty">아직 등록된 리뷰가 없습니다.</p>`
          }
        </div>

        <div class="detail-extra-block">
          <div class="detail-extra-heading">
            <h2>상품 문의</h2>
          </div>
          ${
            inquiries.length
              ? `<ul class="qna-list">
                  ${inquiries
                    .map(
                      (inquiry) => `
                        <li class="qna-item">
                          <div class="qna-question"><span class="qna-badge">Q</span><div class="md-content">${renderMarkdown(inquiry.question)}</div></div>
                          ${
                            inquiry.answer
                              ? `<div class="qna-answer"><span class="qna-badge answer">A</span><div class="md-content">${renderMarkdown(inquiry.answer)}</div></div>`
                              : `<p class="qna-answer pending">아직 답변이 등록되지 않았습니다.</p>`
                          }
                        </li>
                      `
                    )
                    .join("")}
                </ul>`
              : `<p class="detail-extra-empty">아직 등록된 문의가 없습니다.</p>`
          }
          <form id="inquiry-form" class="qna-form">
            <input name="authorName" required maxlength="40" placeholder="이름" value="${getCurrentUser()?.name ?? ""}" />
            <textarea name="question" required minlength="1" rows="3" placeholder="상품에 대해 궁금한 점을 남겨주세요."></textarea>
            <button class="button secondary" type="submit">문의 등록</button>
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

    outlet.querySelector("#inquiry-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const formData = new FormData(event.currentTarget);
      const payload = {
        authorName: String(formData.get("authorName") ?? "").trim(),
        question: String(formData.get("question") ?? "").trim(),
      };

      try {
        await createProductInquiry(product.id, payload);
        showToast("문의가 등록되었습니다.");
        await ProductDetailPage({ outlet, productId, navigate, refreshCartCount, showToast });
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
