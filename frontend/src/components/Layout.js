export function Layout({ cartCount, currentUser }) {
  const isCartEmpty = !cartCount;
  return `
    <header class="app-header">
      <div class="header-inner">
        <a class="brand-logo" href="/" data-link>Desk<span>Gear</span></a>
        <nav class="mall-tabs" aria-label="주요 메뉴">
          <a class="active" href="/" data-link>전체 상품</a>
          <a href="/orders" data-link>주문 내역</a>
          <a href="/inquiries" data-link>1:1 문의</a>
        </nav>
        <div class="header-actions">
          ${
            currentUser
              ? `
                <div class="header-user-group">
                  <a class="header-user-link" href="/mypage" data-link>
                    <span class="header-user-status-dot"></span>
                    ${currentUser.name}님
                  </a>
                  <button class="header-logout-btn" id="logout-button" type="button">LOGOUT</button>
                </div>
              `
              : `<a class="header-text-link" href="/login" data-link>로그인</a>`
          }
          <a class="icon-link" href="/cart" data-link aria-label="장바구니">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="9" cy="21" r="1"></circle>
              <circle cx="20" cy="21" r="1"></circle>
              <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"></path>
            </svg>
            <span class="cart-count" id="cart-count" data-empty="${isCartEmpty}">${cartCount}</span>
          </a>
        </div>
      </div>
    </header>
    <main id="view" class="app-main"></main>
  `;
}
