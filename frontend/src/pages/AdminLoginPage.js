import { adminLogin } from "../api/admin.js";
import { setAdminToken } from "../store/adminAuth.js";

export async function AdminLoginPage({ outlet, navigate, showToast }) {
  outlet.innerHTML = `
    <section class="page-heading">
      <h1>ADMIN LOGIN</h1>
    </section>
    <section class="auth-layout">
      <div class="tech-frame auth-form">
        <form id="admin-login-form" class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
          <div style="margin-bottom: 8px;">
            <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em; display: block; margin-bottom: 2px;">
              DESKGEAR // ADMIN_CONSOLE_ACCESS
            </span>
            <h2 style="margin: 0; font-size: 16px;">관리자 로그인</h2>
          </div>
          <label>
            아이디
            <input name="username" required autocomplete="username" style="font-family: var(--font-mono);" />
          </label>
          <label>
            비밀번호
            <input name="password" type="password" required autocomplete="current-password" style="font-family: var(--font-mono);" />
          </label>
          <button class="button wide" type="submit">로그인</button>
        </form>
      </div>
    </section>
  `;

  outlet.querySelector("#admin-login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    try {
      const { token } = await adminLogin({
        username: String(formData.get("username") ?? "").trim(),
        password: String(formData.get("password") ?? ""),
      });
      setAdminToken(token);
      navigate("/admin");
    } catch (error) {
      showToast(error.message);
    }
  });
}
