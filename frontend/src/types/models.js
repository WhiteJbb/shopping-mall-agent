export const CATEGORIES = [
  "keyboard",
  "mouse",
  "monitor",
  "earphone",
  "charger",
  "laptop_accessory",
];

export const CATEGORY_LABELS = {
  keyboard: "키보드",
  mouse: "마우스",
  monitor: "모니터",
  earphone: "이어폰",
  charger: "충전기",
  laptop_accessory: "노트북 액세서리",
};

export function categoryLabel(category) {
  return CATEGORY_LABELS[category] ?? category;
}

export function formatMoney(value) {
  return `${Number(value).toLocaleString("ko-KR")}원`;
}
