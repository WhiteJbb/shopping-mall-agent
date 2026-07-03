// 외부 라이브러리 없이 챗봇/문의 답변에 흔히 나오는 마크다운(굵게, 목록, 인라인 코드)만 가볍게 처리한다.
// HTML은 먼저 escape한 뒤 그 위에 태그를 씌우는 방식이라 XSS 걱정 없이 안전하다.

export function renderMarkdown(rawText) {
  if (!rawText) return "";

  const escaped = escapeHtml(rawText);
  const blocks = escaped.split(/\n{2,}/);

  return blocks.map(renderBlock).join("");
}

const BULLET_RE = /^[-*]\s+/;
const NUMBERED_RE = /^\d+\.\s+/;
const HEADING_RE = /^#{1,6}\s+/;
const HR_RE = /^(-{3,}|\*{3,})$/;
const TABLE_ROW_RE = /\|/;
const TABLE_SEPARATOR_RE = /^\|?[\s:-]+\|[\s:|-]*$/;

function splitTableRow(line) {
  return line
    .trim()
    .replace(/^\|/, "")
    .replace(/\|$/, "")
    .split("|")
    .map((cell) => cell.trim());
}

// 헤더 문장 바로 다음 줄에 목록이 이어지는(빈 줄 없는) 경우가 흔해서, 블록 전체가
// 아니라 줄 단위로 훑으면서 불릿/번호목록/제목/문단을 각각 구분해 렌더링한다.
function renderBlock(block) {
  const lines = block
    .split("\n")
    .map((line) => line.trim())
    .filter((line) => line.length > 0);

  if (!lines.length) return "";

  const html = [];
  let i = 0;
  while (i < lines.length) {
    if (BULLET_RE.test(lines[i])) {
      const items = [];
      while (i < lines.length && BULLET_RE.test(lines[i])) {
        items.push(inlineMarkdown(lines[i].replace(BULLET_RE, "")));
        i += 1;
      }
      html.push(`<ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>`);
      continue;
    }

    if (NUMBERED_RE.test(lines[i])) {
      const items = [];
      while (i < lines.length && NUMBERED_RE.test(lines[i])) {
        items.push(inlineMarkdown(lines[i].replace(NUMBERED_RE, "")));
        i += 1;
      }
      html.push(`<ol>${items.map((item) => `<li>${item}</li>`).join("")}</ol>`);
      continue;
    }

    if (HEADING_RE.test(lines[i])) {
      html.push(`<p class="md-heading">${inlineMarkdown(lines[i].replace(HEADING_RE, ""))}</p>`);
      i += 1;
      continue;
    }

    if (HR_RE.test(lines[i])) {
      html.push(`<hr class="md-hr" />`);
      i += 1;
      continue;
    }

    if (
      TABLE_ROW_RE.test(lines[i]) &&
      i + 1 < lines.length &&
      TABLE_SEPARATOR_RE.test(lines[i + 1]) &&
      TABLE_ROW_RE.test(lines[i + 1])
    ) {
      const headerCells = splitTableRow(lines[i]);
      i += 2;
      const bodyRows = [];
      while (i < lines.length && TABLE_ROW_RE.test(lines[i]) && !TABLE_SEPARATOR_RE.test(lines[i])) {
        bodyRows.push(splitTableRow(lines[i]));
        i += 1;
      }
      const thead = `<thead><tr>${headerCells.map((cell) => `<th>${inlineMarkdown(cell)}</th>`).join("")}</tr></thead>`;
      const tbody = `<tbody>${bodyRows
        .map((row) => `<tr>${row.map((cell) => `<td>${inlineMarkdown(cell)}</td>`).join("")}</tr>`)
        .join("")}</tbody>`;
      html.push(`<div class="md-table-wrap"><table class="md-table">${thead}${tbody}</table></div>`);
      continue;
    }

    const paragraphLines = [];
    while (
      i < lines.length &&
      !BULLET_RE.test(lines[i]) &&
      !NUMBERED_RE.test(lines[i]) &&
      !HEADING_RE.test(lines[i]) &&
      !HR_RE.test(lines[i]) &&
      !(TABLE_ROW_RE.test(lines[i]) && i + 1 < lines.length && TABLE_SEPARATOR_RE.test(lines[i + 1]))
    ) {
      paragraphLines.push(lines[i]);
      i += 1;
    }
    html.push(`<p>${paragraphLines.map(inlineMarkdown).join("<br />")}</p>`);
  }

  return html.join("");
}

function inlineMarkdown(text) {
  return text
    .replace(/`([^`]+?)`/g, "<code>$1</code>")
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/(?<!\*)\*([^*\n]+?)\*(?!\*)/g, "<em>$1</em>")
    .replace(/_([^_\n]+?)_/g, "<em>$1</em>");
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}
