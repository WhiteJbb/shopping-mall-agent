import { getCart } from "./api/cart.js";
import { BASE_PATH } from "./basePath.js";
import { Layout } from "./components/Layout.js";
import { CartPage } from "./pages/CartPage.js";
import { CheckoutPage } from "./pages/CheckoutPage.js";
import { LoginPage } from "./pages/LoginPage.js";
import { MyPage } from "./pages/MyPage.js";
import { OrderCompletePage } from "./pages/OrderCompletePage.js";
import { OrderListPage } from "./pages/OrderListPage.js";
import { ProductDetailPage } from "./pages/ProductDetailPage.js";
import { ProductListPage } from "./pages/ProductListPage.js";
import { clearCurrentUser, getCurrentUser } from "./store/auth.js";

const app = document.querySelector("#app");
const toast = document.querySelector("#toast");

async function render() {
  const cartCount = await getCartCount();
  const currentUser = getCurrentUser();
  app.innerHTML = Layout({ cartCount, currentUser });
  const outlet = app.querySelector("#view");
  const context = {
    outlet,
    navigate,
    refreshCartCount,
    showToast,
  };

  const logoutButton = app.querySelector("#logout-button");
  if (logoutButton) {
    logoutButton.addEventListener("click", () => {
      clearCurrentUser();
      showToast("로그아웃 되었습니다.");
      navigate("/");
    });
  }

  const rawPath = window.location.pathname;
  const path =
    BASE_PATH && rawPath.startsWith(BASE_PATH) ? rawPath.slice(BASE_PATH.length) || "/" : rawPath;
  const productMatch = path.match(/^\/products\/(\d+)$/);
  const orderMatch = path.match(/^\/orders\/(\d+)$/);

  if (path === "/" || path === "") {
    await ProductListPage(context);
  } else if (productMatch) {
    await ProductDetailPage({ ...context, productId: Number(productMatch[1]) });
  } else if (path === "/cart") {
    await CartPage(context);
  } else if (path === "/checkout") {
    await CheckoutPage(context);
  } else if (orderMatch) {
    await OrderCompletePage({ ...context, orderId: Number(orderMatch[1]) });
  } else if (path === "/orders") {
    await OrderListPage(context);
  } else if (path === "/login") {
    await LoginPage(context);
  } else if (path === "/mypage") {
    await MyPage(context);
  } else {
    navigate("/");
  }
}

function navigate(path) {
  window.history.pushState({}, "", BASE_PATH + path);
  render();
}

async function refreshCartCount() {
  const count = await getCartCount();
  const badge = document.querySelector("#cart-count");
  if (badge) {
    badge.textContent = String(count);
    badge.dataset.empty = String(count === 0);
  }
}

async function getCartCount() {
  try {
    const cart = await getCart();
    return cart.totalQuantity;
  } catch {
    return 0;
  }
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("visible");
  window.setTimeout(() => toast.classList.remove("visible"), 2400);
}

document.addEventListener("click", (event) => {
  const link = event.target.closest("a[data-link]");
  if (!link) return;
  const url = new URL(link.href);
  if (url.origin !== window.location.origin) return;
  event.preventDefault();
  navigate(`${url.pathname}${url.search}`);
});

window.addEventListener("popstate", render);
render();
