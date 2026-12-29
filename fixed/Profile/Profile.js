// BG_Shop/Profile/Profile.js
import { auth, db } from '../Connection/Firebase.js';
import { esc, reloadWhenRestored } from '../Connection/Escape.js';
reloadWhenRestored();
import { onAuthStateChanged, signOut } from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js';
import {
  doc,
  getDoc,
  setDoc,
  collection,
  query,
  where,
  getDocs
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js';

let currentUser = null;
let currentProfile = {};
let editMode = 'profile'; // 'profile' | 'address'

function formatPrice(price) {
  const num = Math.round(Number(price) || 0);
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.') + '₫';
}

function showMsg(text, isError = false) {
  const el = document.getElementById('profileMsg');
  if (!el) return;
  el.textContent = text;
  el.className = isError ? 'msg error' : 'msg';
}

function renderProfile() {
  const name = currentProfile.ten_kh || currentUser.email.split('@')[0];
  document.getElementById('displayName').textContent = name;
  document.getElementById('displayEmail').textContent = currentUser.email;
  document.getElementById('displayPhone').textContent = currentProfile.dien_thoai || 'Chưa cập nhật';
  document.getElementById('avatarCircle').textContent = name.charAt(0).toUpperCase();

  const addr = (currentProfile.dia_chi || '').trim();
  document.getElementById('displayAddress').textContent = addr || 'Chưa thêm địa chỉ nào';
  document.getElementById('btnEditAddress').textContent = addr ? 'Sửa' : 'Thêm';
}

async function loadOrders() {
  const listEl = document.getElementById('ordersList');
  listEl.innerHTML = '<p class="empty-text">Đang tải đơn hàng...</p>';

  try {
    const q = query(collection(db, 'orders'), where('userId', '==', currentUser.uid));
    const snap = await getDocs(q);

    if (snap.empty) {
      listEl.innerHTML = '<p class="empty-text">Bạn chưa có đơn hàng nào.</p>';
      return;
    }

    const orders = [];
    snap.forEach((d) => orders.push({ id: d.id, ...d.data() }));
    orders.sort((a, b) => (b.createdAt?.seconds || 0) - (a.createdAt?.seconds || 0));

    listEl.innerHTML = orders.map((order) => {
      const itemsText = (order.items || [])
        .map((it) => `${esc(it.ten_san_pham)} (x${esc(it.quantity)})`)
        .join(', ');
      return `
        <div class="order-card">
          <div class="order-head">
            <span>Mã đơn: #${order.id.slice(0, 8).toUpperCase()}</span>
            <span class="order-status">${esc(order.status || 'Chờ xác nhận')}</span>
          </div>
          <div class="order-items">${itemsText || 'Không có sản phẩm'}</div>
          <div class="order-total">Tổng: ${formatPrice(order.totalAmount)}</div>
        </div>
      `;
    }).join('');
  } catch (err) {
    listEl.innerHTML = `<p class="empty-text" style="color:#d93025;">Lỗi tải đơn hàng: ${err.message}</p>`;
  }
}

// Chuyển tab Đơn hàng / Hồ sơ
const tabOrders = document.getElementById('tabOrders');
const tabProfile = document.getElementById('tabProfile');
const sectionOrders = document.getElementById('sectionOrders');
const sectionProfile = document.getElementById('sectionProfile');

tabOrders?.addEventListener('click', () => {
  tabOrders.classList.add('active');
  tabProfile.classList.remove('active');
  sectionOrders.classList.remove('hidden');
  sectionProfile.classList.add('hidden');
  loadOrders();
});

tabProfile?.addEventListener('click', () => {
  tabProfile.classList.add('active');
  tabOrders.classList.remove('active');
  sectionProfile.classList.remove('hidden');
  sectionOrders.classList.add('hidden');
});

// Modal chỉnh sửa
const editModal = document.getElementById('editModal');
const groupProfileFields = document.getElementById('groupProfileFields');
const groupAddressField = document.getElementById('groupAddressField');
const modalTitle = document.getElementById('modalTitle');

document.getElementById('btnEditProfile')?.addEventListener('click', () => {
  editMode = 'profile';
  modalTitle.textContent = 'Chỉnh sửa hồ sơ';
  groupProfileFields.classList.remove('hidden');
  groupAddressField.classList.add('hidden');
  document.getElementById('inputName').value = currentProfile.ten_kh || '';
  document.getElementById('inputPhone').value = currentProfile.dien_thoai || '';
  editModal.classList.remove('hidden');
});

document.getElementById('btnEditAddress')?.addEventListener('click', () => {
  editMode = 'address';
  modalTitle.textContent = currentProfile.dia_chi ? 'Cập nhật địa chỉ' : 'Thêm địa chỉ';
  groupProfileFields.classList.add('hidden');
  groupAddressField.classList.remove('hidden');
  document.getElementById('inputAddress').value = currentProfile.dia_chi || '';
  editModal.classList.remove('hidden');
});

document.getElementById('btnCancelModal')?.addEventListener('click', () => {
  editModal.classList.add('hidden');
});

document.getElementById('editForm')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (!currentUser) return;

  if (editMode === 'profile') {
    const ten = document.getElementById('inputName').value.trim();
    const sdt = document.getElementById('inputPhone').value.trim();
    if (ten.length < 2) return alert('Vui lòng nhập họ tên hợp lệ.');
    if (sdt && !/^[0-9]{9,11}$/.test(sdt)) return alert('Số điện thoại phải gồm 9 đến 11 chữ số.');
  }

  try {
    const updates = editMode === 'profile'
      ? {
          ten_kh: document.getElementById('inputName').value.trim(),
          dien_thoai: document.getElementById('inputPhone').value.trim()
        }
      : {
          dia_chi: document.getElementById('inputAddress').value.trim()
        };

    await setDoc(doc(db, 'users', currentUser.uid), updates, { merge: true });
    currentProfile = { ...currentProfile, ...updates };
    renderProfile();
    editModal.classList.add('hidden');
    showMsg('Đã lưu thay đổi.');
  } catch (err) {
    showMsg('Lỗi lưu thông tin: ' + err.message, true);
  }
});

// Đăng xuất
document.getElementById('btnLogout')?.addEventListener('click', async () => {
  await signOut(auth);
  sessionStorage.clear();
  window.location.href = '../Login/Login_UI.php';
});

// Kiểm tra trạng thái đăng nhập và tải dữ liệu
onAuthStateChanged(auth, async (user) => {
  if (!user) {
    window.location.href = '../Login/Login_UI.php';
    return;
  }
  currentUser = user;
  const snap = await getDoc(doc(db, 'users', user.uid));
  currentProfile = snap.exists() ? snap.data() : {};
  renderProfile();
});