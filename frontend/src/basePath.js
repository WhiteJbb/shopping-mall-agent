const IS_GITHUB_PAGES = window.location.hostname.endsWith(".github.io");

// GitHub Pages 프로젝트 사이트는 https://<user>.github.io/<repo>/ 서브경로로 서빙된다.
// 로컬 개발이나 Render 통합 서빙(둘 다 도메인 루트)에서는 빈 문자열이라 동작이 그대로다.
export const BASE_PATH = IS_GITHUB_PAGES ? "/shopping-mall-agent" : "";
