import { addCartItem } from "../api/cart.js";
import { getProducts } from "../api/products.js";
import { ProductCard } from "../components/ProductCard.js";
import { CATEGORIES, categoryLabel } from "../types/models.js";

const SORT_OPTIONS = [
  { value: "latest", label: "최신순" },
  { value: "price_asc", label: "낮은 가격순" },
  { value: "price_desc", label: "높은 가격순" },
];

const CATEGORY_OPTIONS = [
  { value: "", label: "전체 카테고리" },
  ...CATEGORIES.map((category) => ({ value: category, label: categoryLabel(category) })),
];

export async function ProductListPage({ outlet, navigate, refreshCartCount, showToast }) {
  const params = new URLSearchParams(window.location.search);
  const filters = {
    q: params.get("q") ?? "",
    category: params.get("category") ?? "",
    sort: params.get("sort") ?? "latest",
    minPrice: params.get("minPrice") ?? "",
    maxPrice: params.get("maxPrice") ?? "",
  };

  outlet.innerHTML = `<div class="page-status">상품을 불러오는 중입니다.</div>`;

  try {
    const products = await getProducts(filters);
    const selectedCategory = filters.category
      ? categoryLabel(filters.category)
      : filters.q
        ? "검색 결과"
        : "전체 상품";
    outlet.innerHTML = `
      <section class="category-row" aria-label="상품 카테고리">
        <a class="${filters.category === "" ? "selected" : ""}" href="/" data-link>전체</a>
        ${CATEGORIES.map(
      (category) =>
        `<a class="${filters.category === category ? "selected" : ""}" href="/?category=${category}" data-link>${categoryLabel(category)}</a>`
    ).join("")}
      </section>
      <section class="search-hero-section">
        <form class="mall-search-bar-wrap" id="mall-search-form">
          <div class="mall-search-bar">
            <input name="q" type="search" value="${escapeHtml(filters.q)}" placeholder="데스크 주변기기 검색 (예: 키보드, 마우스)" aria-label="상품 검색" />
            <span class="search-shortcut">/</span>
            <button type="submit" class="mall-search-btn" aria-label="검색">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="11" cy="11" r="7"></circle>
                <path d="m21 21-4.3-4.3"></path>
              </svg>
            </button>
          </div>
        </form>
        <div class="trending-keywords">
          <span class="keyword-label">추천 키워드</span>
          <a href="/?q=키보드" data-link class="keyword-tag">#기계식키보드</a>
          <a href="/?q=마우스" data-link class="keyword-tag">#무소음마우스</a>
          <a href="/?q=저소음" data-link class="keyword-tag">#저소음적축</a>
          <a href="/?q=패드" data-link class="keyword-tag">#데스크패드</a>
          <a href="/?q=Keychron" data-link class="keyword-tag">#키크론</a>
          <a href="/?q=NuPhy" data-link class="keyword-tag">#누피</a>
        </div>
      </section>

      <section class="filter-action-band">
        <form class="product-filter-bar" id="product-filter-form">
          <input name="sort" type="hidden" value="${escapeHtml(filters.sort)}" />
          <div class="filter-inputs-group">
            ${FilterDropdown({
              name: "category",
              label: "카테고리",
              options: CATEGORY_OPTIONS,
              value: filters.category,
            })}
            <div class="price-filter" aria-label="가격 범위">
              <div class="price-field-wrap">
                <input name="minPrice" type="number" min="0" value="${escapeHtml(filters.minPrice)}" placeholder="최소 가격" aria-label="최소 가격" />
                <span class="currency-label">원</span>
              </div>
              <span class="price-range-tilde">~</span>
              <div class="price-field-wrap">
                <input name="maxPrice" type="number" min="0" value="${escapeHtml(filters.maxPrice)}" placeholder="최대 가격" aria-label="최대 가격" />
                <span class="currency-label">원</span>
              </div>
            </div>
            
            <div class="sort-tabs-group">
              ${SORT_OPTIONS.map((option) => `
                <button type="button" class="sort-tab-btn ${filters.sort === option.value ? "active" : ""}" data-sort-value="${option.value}">
                  ${option.label}
                </button>
              `).join("<span class='sort-tab-divider'>•</span>")}
            </div>
          </div>
        </form>
      </section>
      <section class="ranking-section">
        <div class="ranking-title-row">
          <h1>${selectedCategory}</h1>
          <span class="result-count">총 ${products.length}개</span>
        </div>
        <div class="product-grid">
          ${products.length
        ? products.map(ProductCard).join("")
        : `<div class="empty-state inline"><div class="empty-mark"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"></circle><path d="m21 21-4.3-4.3"></path></svg></div><h2>조건에 맞는 상품이 없습니다.</h2><p>검색어나 필터를 바꿔보세요.</p></div>`
      }
        </div>
      </section>
    `;

    const searchForm = outlet.querySelector("#mall-search-form");
    const filterForm = outlet.querySelector("#product-filter-form");

    searchForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const formData = new FormData(event.currentTarget);
      const next = new URLSearchParams(window.location.search);
      const query = String(formData.get("q") ?? "").trim();
      if (query) {
        next.set("q", query);
      } else {
        next.delete("q");
      }
      navigate(`/${next.toString() ? `?${next.toString()}` : ""}`);
    });

    filterForm.querySelectorAll("[data-dropdown]").forEach((dropdown) => {
      dropdown.addEventListener("toggle", () => {
        if (!dropdown.open) return;
        filterForm.querySelectorAll("[data-dropdown]").forEach((otherDropdown) => {
          if (otherDropdown !== dropdown) {
            otherDropdown.removeAttribute("open");
          }
        });
      });
    });

    filterForm.querySelectorAll("[data-dropdown-option]").forEach((button) => {
      button.addEventListener("click", () => {
        const dropdown = button.closest("[data-dropdown]");
        let input = filterForm.querySelector(`input[name="${button.dataset.dropdownName}"]`);
        if (!input) {
          input = document.createElement("input");
          input.type = "hidden";
          input.name = button.dataset.dropdownName;
          filterForm.appendChild(input);
        }
        input.value = button.dataset.dropdownValue;
        dropdown.querySelector("[data-dropdown-label]").textContent = button.dataset.dropdownLabel;
        dropdown.querySelectorAll("[data-dropdown-option]").forEach((option) => {
          const selected = option === button;
          option.classList.toggle("selected", selected);
          option.setAttribute("aria-selected", String(selected));
        });
        dropdown.removeAttribute("open");

        // Auto-submit form when category is chosen
        filterForm.dispatchEvent(new Event("submit"));
      });
    });

    // Handle One-Click Sorting tab button triggers
    const sortInput = filterForm.querySelector("input[name='sort']");
    filterForm.querySelectorAll("[data-sort-value]").forEach((button) => {
      button.addEventListener("click", () => {
        sortInput.value = button.dataset.sortValue;
        filterForm.dispatchEvent(new Event("submit"));
      });
    });

    // Handle Price Input Auto-Apply (Trigger on enter key or blur event)
    filterForm.querySelectorAll("input[name='minPrice'], input[name='maxPrice']").forEach((input) => {
      input.addEventListener("blur", () => {
        filterForm.dispatchEvent(new Event("submit"));
      });
      input.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
          event.preventDefault();
          filterForm.dispatchEvent(new Event("submit"));
        }
      });
    });

    filterForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const formData = new FormData(event.currentTarget);
      const next = new URLSearchParams(window.location.search);
      ["category", "sort", "minPrice", "maxPrice"].forEach((key) => {
        const value = String(formData.get(key) ?? "").trim();
        if (value && !(key === "sort" && value === "latest")) {
          next.set(key, value);
        } else {
          next.delete(key);
        }
      });
      navigate(`/${next.toString() ? `?${next.toString()}` : ""}`);
    });

    outlet.querySelectorAll("[data-add-product-id]").forEach((button) => {
      button.addEventListener("click", async () => {
        try {
          await addCartItem(Number(button.dataset.addProductId), 1);
          await refreshCartCount();
          navigate("/cart");
        } catch (error) {
          showToast(error.message);
        }
      });
    });

    outlet.querySelectorAll("[data-wishlist-product-id]").forEach((button) => {
      button.addEventListener("click", () => {
        const selected = button.getAttribute("aria-pressed") !== "true";
        button.setAttribute("aria-pressed", String(selected));
        button.classList.toggle("selected", selected);
      });
    });

    const handleGlobalKeydown = (event) => {
      if (!document.body.contains(searchForm)) {
        window.removeEventListener("keydown", handleGlobalKeydown);
        return;
      }
      const activeTag = document.activeElement ? document.activeElement.tagName.toLowerCase() : "";
      if (activeTag === "input" || activeTag === "textarea" || activeTag === "select") {
        return;
      }
      if (event.key === "/") {
        event.preventDefault();
        const searchInput = searchForm.querySelector("input[name='q']");
        if (searchInput) {
          searchInput.focus();
        }
      }
    };
    window.addEventListener("keydown", handleGlobalKeydown);
  } catch (error) {
    outlet.innerHTML = `<div class="page-status error">${error.message}</div>`;
  }
}

function FilterDropdown({ name, label, options, value }) {
  const selectedOption = options.find((option) => option.value === value) ?? options[0];
  return `
    <details class="filter-dropdown" data-dropdown>
      <summary class="filter-dropdown-trigger">
        <span class="filter-dropdown-label-text">${label}: <strong data-dropdown-label>${selectedOption.label}</strong> ▾</span>
      </summary>
      <div class="filter-dropdown-menu" role="listbox" aria-label="${label}">
        ${options
      .map(
        (option) => `
              <button
                class="filter-dropdown-option ${option.value === value ? "selected" : ""}"
                type="button"
                role="option"
                aria-selected="${option.value === value}"
                data-dropdown-option
                data-dropdown-name="${name}"
                data-dropdown-value="${escapeHtml(option.value)}"
                data-dropdown-label="${escapeHtml(option.label)}"
              >${option.label}</button>
            `
      )
      .join("")}
      </div>
    </details>
  `;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll('"', "&quot;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}
