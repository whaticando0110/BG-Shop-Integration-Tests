// BG_Shop/Connection/Escape.js
// Chuyển ký tự đặc biệt để dữ liệu không bị trình duyệt hiểu là mã HTML
export function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));
}

// Trang lấy lại từ bộ nhớ đệm của trình duyệt phải kiểm tra phiên từ đầu
export function reloadWhenRestored() {
  window.addEventListener('pageshow', (e) => { if (e.persisted) window.location.reload(); });
}
