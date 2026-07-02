import { login, signup } from "../api/auth.js";
import { setCurrentUser } from "../store/auth.js";

export async function LoginPage({ outlet, navigate, showToast }) {
  renderLoginForm({ outlet, navigate, showToast });
}

function renderLoginForm({ outlet, navigate, showToast }) {
  outlet.innerHTML = `
    <section class="page-heading">
      <h1>LOG IN</h1>
    </section>
    <section class="auth-layout">
      <div class="tech-frame auth-form">
        <form id="login-form" class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
          <div style="margin-bottom: 8px;">
            <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em; display: block; margin-bottom: 2px;">
              DESKGEAR // SECURE_AUTH_PROTOCOL
            </span>
            <h2 style="margin: 0; font-size: 16px;">아이디로 로그인</h2>
          </div>
          <label>
            아이디
            <input name="username" required autocomplete="username" minlength="3" maxlength="20" placeholder="ENTER USERNAME" style="font-family: var(--font-mono);" />
          </label>
          <label>
            비밀번호
            <input name="password" type="password" required autocomplete="current-password" minlength="6" maxlength="64" placeholder="ENTER PASSWORD" style="font-family: var(--font-mono);" />
          </label>
          <div style="display: grid; gap: 8px; margin-top: 8px;">
            <button class="button wide" type="submit">로그인</button>
            <button class="button secondary wide" type="button" id="go-signup">회원가입</button>
          </div>
        </form>
      </div>
    </section>
  `;

  outlet.querySelector("#login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const payload = {
      username: String(formData.get("username") ?? "").trim(),
      password: String(formData.get("password") ?? ""),
    };

    try {
      const user = await login(payload);
      setCurrentUser(user);
      showToast(`${user.name}님, 환영합니다.`);
      navigate("/mypage");
    } catch (error) {
      showToast(error.message);
    }
  });

  outlet.querySelector("#go-signup").addEventListener("click", () => {
    renderSignupForm({ outlet, navigate, showToast });
  });
}

function renderSignupForm({ outlet, navigate, showToast }) {
  outlet.innerHTML = `
    <section class="page-heading">
      <h1>SIGN UP</h1>
    </section>
    <section class="auth-layout">
      <div class="tech-frame auth-form">
        <form id="signup-form" class="checkout-form" style="border: none; background: var(--surface); margin: 0;">
          <div style="margin-bottom: 8px;">
            <span style="font-family: var(--font-mono); font-size: 10px; color: var(--brand); font-weight: 700; letter-spacing: 0.05em; display: block; margin-bottom: 2px;">
              DESKGEAR // USER_REGISTRATION
            </span>
            <h2 style="margin: 0; font-size: 16px;">회원 정보 입력</h2>
          </div>
          <label>
            아이디
            <input name="username" required autocomplete="username" minlength="3" maxlength="20" placeholder="영문/숫자/_ 3~20자" style="font-family: var(--font-mono);" />
            <span class="auth-form-hint" style="font-family: var(--font-mono);">※ 3~20자의 영문 소문자, 숫자, 언더바(_)만 사용 가능합니다.</span>
          </label>
          <label>
            비밀번호
            <input name="password" type="password" required autocomplete="new-password" minlength="6" maxlength="64" placeholder="6자 이상" style="font-family: var(--font-mono);" />
            <span class="auth-form-hint" style="font-family: var(--font-mono);">※ 최소 6자 이상의 비밀번호를 설정해주세요.</span>
          </label>
          <label>
            비밀번호 확인
            <input name="passwordConfirm" type="password" required autocomplete="new-password" minlength="6" maxlength="64" placeholder="비밀번호 확인" style="font-family: var(--font-mono);" />
          </label>
          <label>
            이름
            <input name="name" required autocomplete="name" placeholder="이름 입력" />
          </label>
          <label>
            연락처
            <input name="phone" placeholder="010-0000-0000 (선택)" autocomplete="tel" style="font-family: var(--font-mono);" />
          </label>
          <div style="display: grid; gap: 8px; margin-top: 8px;">
            <button class="button wide" type="submit">회원가입</button>
            <button class="button secondary wide" type="button" id="go-login">이미 계정이 있어요</button>
          </div>
        </form>
      </div>
    </section>
  `;

  outlet.querySelector("#go-login").addEventListener("click", () => {
    renderLoginForm({ outlet, navigate, showToast });
  });

  outlet.querySelector("#signup-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const password = String(formData.get("password") ?? "");
    const passwordConfirm = String(formData.get("passwordConfirm") ?? "");

    if (password !== passwordConfirm) {
      showToast("비밀번호가 일치하지 않습니다.");
      return;
    }

    const payload = {
      username: String(formData.get("username") ?? "").trim(),
      password,
      name: String(formData.get("name") ?? "").trim(),
      phone: String(formData.get("phone") ?? "").trim() || undefined,
    };

    try {
      const user = await signup(payload);
      setCurrentUser(user);
      showToast(`${user.name}님, 환영합니다. 회원가입이 완료되었습니다.`);
      navigate("/mypage");
    } catch (error) {
      showToast(error.message);
    }
  });
}
