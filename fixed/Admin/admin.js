// BG_Shop/Admin/admin.js
import { auth, db } from '../Connection/Firebase.js';
import { esc, reloadWhenRestored } from '../Connection/Escape.js';
reloadWhenRestored();
import {
  onAuthStateChanged,
  signOut
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js';
import {
  collection,
  getDocs,
  doc,
  getDoc,
  addDoc,
  updateDoc,
  deleteDoc,
  runTransaction
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js';

function formatPrice(price) {
  return Math.round(Number(price) || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' ₫';
}

function showMsg(text, isError = false) {
  const el = document.getElementById('adminMsg');
  if (!el) return;
  el.textContent = text;
  el.className = isError ? 'admin-msg error' : 'admin-msg';
}

// Khởi chạy toàn bộ trang Admin CHỈ SAU KHI xác nhận đúng quyền admin
onAuthStateChanged(auth, async (user) => {
  if (!user) {
    alert('Vui lòng đăng nhập bằng tài khoản quản trị.');
    window.location.href = '../Login/Login_UI.php';
    return;
  }

  try {
    const userSnap = await getDoc(doc(db, 'users', user.uid));
    const role = userSnap.exists() ? userSnap.data().role : 'customer';

    if (role !== 'admin') {
      alert('Bạn không có quyền truy cập trang quản trị!');
      window.location.href = '../Select/Select_UI.php?page=1';
      return;
    }

    initAdminPages();
  } catch (err) {
    alert('Lỗi kiểm tra quyền truy cập: ' + err.message);
    window.location.href = '../Select/Select_UI.php?page=1';
  }
});

const TRINH_TU = ['Chờ xác nhận', 'Đang chuẩn bị giao', 'Đang giao', 'Hoàn thành'];
const KET_THUC = ['Hoàn thành', 'Đã hủy'];

// Đổi trạng thái đơn, khi hủy thì hoàn lại tồn kho trong cùng một giao dịch
async function changeOrderStatus(orderId, next) {
  await runTransaction(db, async (transaction) => {
    const ref = doc(db, 'orders', orderId);
    const order = (await transaction.get(ref)).data();
    const cur = order.status || 'Chờ xác nhận';
    if (cur === next) return;
    if (KET_THUC.includes(cur)) throw new Error(`Đơn ${cur} không thể đổi trạng thái.`);
    if (next !== 'Đã hủy' && TRINH_TU.indexOf(next) < TRINH_TU.indexOf(cur)) throw new Error('Không thể chuyển đơn về trạng thái trước.');

    const restock = [];
    if (next === 'Đã hủy') {
      for (const it of order.items || []) {
        const pRef = doc(db, 'products', it.docId || String(it.ma_san_pham));
        const snap = await transaction.get(pRef);
        if (!snap.exists()) continue;
        const old = Number(snap.data().so_luong_ton) || 0;
        restock.push({ pRef, so_luong_ton: old + (Number(it.quantity) || 0), trang_thai: old === 0 ? 'con_hang' : (snap.data().trang_thai || 'con_hang') });
      }
    }
    restock.forEach(({ pRef, ...data }) => transaction.update(pRef, data));
    transaction.update(ref, { status: next });
  });
}

function initAdminPages() {
  // Đăng xuất Admin
  document.getElementById('btnAdminLogout')?.addEventListener('click', async () => {
    await signOut(auth);
    sessionStorage.clear();
    window.location.href = '../Login/Login_UI.php';
  });

  // === TRANG DANH SÁCH (Product_admin.php) ===
  const productTableBody = document.getElementById('productTableBody');
  if (productTableBody) {
    const tabProducts = document.getElementById('tabProducts');
    const tabOrders = document.getElementById('tabOrders');
    const sectionProducts = document.getElementById('sectionProducts');
    const sectionOrders = document.getElementById('sectionOrders');

    tabProducts?.addEventListener('click', () => {
      tabProducts.classList.add('active');
      tabOrders.classList.remove('active');
      sectionProducts.classList.remove('hidden');
      sectionOrders.classList.add('hidden');
    });

    tabOrders?.addEventListener('click', () => {
      tabOrders.classList.add('active');
      tabProducts.classList.remove('active');
      sectionOrders.classList.remove('hidden');
      sectionProducts.classList.add('hidden');
      loadOrders();
    });

    async function loadProducts() {
      const snap = await getDocs(collection(db, 'products'));
      if (snap.empty) {
        productTableBody.innerHTML = '<tr><td colspan="8">Không có dữ liệu.</td></tr>';
        return;
      }

      const rows = [];
      snap.forEach((d) => rows.push({ id: d.id, ...d.data() }));
      rows.sort((a, b) => String(b.ma_san_pham ?? b.id).localeCompare(String(a.ma_san_pham ?? a.id)));

      productTableBody.innerHTML = rows.map((p) => {
        const img = p.anh_chinh ? `../images/${esc(p.anh_chinh)}` : '../images/default.png';
        return `
          <tr>
            <td>${esc(p.ma_san_pham ?? p.id)}</td>
            <td><strong>${esc(p.ten_san_pham)}</strong></td>
            <td>${esc(p.ten_thuong_hieu)}</td>
            <td class="price-cell">${formatPrice(p.gia)}</td>
            <td>${p.so_luong_ton ?? 0}</td>
            <td>${esc(p.trang_thai || 'con_hang')}</td>
            <td><img src="${img}" class="thumb-img" alt=""></td>
            <td class="actions-cell">
              <a href="Update_admin.php?id=${encodeURIComponent(p.id)}" class="btn-outline">Sửa</a>
              <button type="button" class="btn-danger btn-delete" data-id="${p.id}">Xóa</button>
            </td>
          </tr>
        `;
      }).join('');

      productTableBody.querySelectorAll('.btn-delete').forEach((btn) => {
        btn.addEventListener('click', async () => {
          if (!confirm('Bạn có chắc muốn xóa sản phẩm này?')) return;
          try {
            await deleteDoc(doc(db, 'products', btn.dataset.id));
            sessionStorage.removeItem('bg_shop_products_cache_v1');
            showMsg('Đã xóa sản phẩm.');
            loadProducts();
          } catch (err) {
            showMsg('Lỗi xóa: ' + err.message, true);
          }
        });
      });
    }

    async function loadOrders() {
      const orderBody = document.getElementById('orderTableBody');
      const snap = await getDocs(collection(db, 'orders'));
      if (snap.empty) {
        orderBody.innerHTML = '<tr><td colspan="5">Chưa có đơn hàng nào.</td></tr>';
        return;
      }

      const orders = [];
      snap.forEach((d) => orders.push({ id: d.id, ...d.data() }));
      orders.sort((a, b) => (b.createdAt?.seconds || 0) - (a.createdAt?.seconds || 0));

      orderBody.innerHTML = orders.map((o) => {
        const itemsText = (o.items || []).map((it) => `${esc(it.ten_san_pham)} (x${esc(it.quantity)})`).join(', ');
        const curStatus = o.status || 'Chờ xác nhận';
        return `
          <tr>
            <td><strong>#${o.id.slice(0, 8).toUpperCase()}</strong></td>
            <td>${itemsText}</td>
            <td class="price-cell">${formatPrice(o.totalAmount)}</td>
            <td>
              <select class="status-select" data-id="${o.id}" ${KET_THUC.includes(curStatus) ? 'disabled' : ''}>
                <option value="Chờ xác nhận" ${curStatus === 'Chờ xác nhận' ? 'selected' : ''}>Chờ xác nhận</option>
                <option value="Đang chuẩn bị giao" ${curStatus === 'Đang chuẩn bị giao' ? 'selected' : ''}>Đang chuẩn bị giao</option>
                <option value="Đang giao" ${curStatus === 'Đang giao' ? 'selected' : ''}>Đang giao</option>
                <option value="Hoàn thành" ${curStatus === 'Hoàn thành' ? 'selected' : ''}>Hoàn thành</option>
                <option value="Đã hủy" ${curStatus === 'Đã hủy' ? 'selected' : ''}>Đã hủy</option>
              </select>
            </td>
            <td>
              <button type="button" class="btn-primary btn-save-order" data-id="${o.id}">Lưu</button>
            </td>
          </tr>
        `;
      }).join('');

      orderBody.querySelectorAll('.btn-save-order').forEach((btn) => {
        btn.addEventListener('click', async () => {
          const orderId = btn.dataset.id;
          const select = orderBody.querySelector(`.status-select[data-id="${orderId}"]`);
          try {
            await changeOrderStatus(orderId, select.value);
            showMsg(`Đã cập nhật đơn #${orderId.slice(0, 8).toUpperCase()} → ${select.value}`);
          } catch (err) {
            showMsg('Lỗi cập nhật đơn hàng: ' + err.message, true);
            loadOrders();
          }
        });
      });
    }

    loadProducts();
  }

  // === TRANG CẬP NHẬT SẢN PHẨM (Update_admin.php) ===
  const updateForm = document.getElementById('updateForm');
  if (updateForm) {
    const id = new URLSearchParams(window.location.search).get('id');
    const previewImg = document.getElementById('previewImg');
    const imgInput = document.getElementById('anh_chinh');

    imgInput?.addEventListener('input', () => {
      const val = imgInput.value.trim();
      previewImg.src = val ? `../images/${val}` : '../images/default.png';
    });

    if (id) {
      getDoc(doc(db, 'products', id)).then((snap) => {
        if (!snap.exists()) {
          showMsg('Không tìm thấy sản phẩm.', true);
          return;
        }
        const p = snap.data();
        document.getElementById('ten_san_pham').value = p.ten_san_pham || '';
        document.getElementById('ten_thuong_hieu').value = p.ten_thuong_hieu || '';
        document.getElementById('gia').value = p.gia ?? 0;
        document.getElementById('so_luong_ton').value = p.so_luong_ton ?? 0;
        document.getElementById('trang_thai').value = p.trang_thai || 'con_hang';
        imgInput.value = p.anh_chinh || '';
        document.getElementById('mo_ta').value = p.mo_ta || '';
        if (p.anh_chinh) previewImg.src = `../images/${p.anh_chinh}`;
      });
    }

    updateForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!id) return;
      if (!document.getElementById('ten_san_pham').value.trim()) {
        showMsg('Tên sản phẩm không được để trống.', true);
        return;
      }

      const stock = Number(document.getElementById('so_luong_ton').value);
      const status = stock === 0 ? 'het_hang' : document.getElementById('trang_thai').value;

      try {
        await updateDoc(doc(db, 'products', id), {
          ten_san_pham: document.getElementById('ten_san_pham').value.trim(),
          ten_thuong_hieu: document.getElementById('ten_thuong_hieu').value.trim(),
          gia: Number(document.getElementById('gia').value),
          so_luong_ton: stock,
          trang_thai: status,
          anh_chinh: imgInput.value.trim(),
          mo_ta: document.getElementById('mo_ta').value.trim()
        });
        sessionStorage.removeItem('bg_shop_products_cache_v1');
        showMsg('Cập nhật thành công! Đang quay lại...');
        setTimeout(() => (window.location.href = 'Product_admin.php'), 700);
      } catch (err) {
        showMsg('Lỗi cập nhật: ' + err.message, true);
      }
    });
  }

  // === TRANG THÊM SẢN PHẨM (Add_admin.php) ===
  const addForm = document.getElementById('addForm');
  if (addForm) {
    const previewImg = document.getElementById('previewImg');
    const imgInput = document.getElementById('anh_chinh');

    imgInput?.addEventListener('input', () => {
      const val = imgInput.value.trim();
      previewImg.src = val ? `../images/${val}` : '../images/default.png';
    });

    addForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!document.getElementById('ten_san_pham').value.trim()) {
        showMsg('Tên sản phẩm không được để trống.', true);
        return;
      }
      const stock = Number(document.getElementById('so_luong_ton').value);
      const status = stock === 0 ? 'het_hang' : document.getElementById('trang_thai').value;

      try {
        await addDoc(collection(db, 'products'), {
          ma_san_pham: String(Date.now()).slice(-6),
          ten_san_pham: document.getElementById('ten_san_pham').value.trim(),
          ten_thuong_hieu: document.getElementById('ten_thuong_hieu').value.trim(),
          ten_loai: document.getElementById('ten_loai').value,
          gia: Number(document.getElementById('gia').value),
          so_luong_ton: stock,
          trang_thai: status,
          anh_chinh: imgInput.value.trim() || 'default.png',
          mo_ta: document.getElementById('mo_ta').value.trim()
        });
        sessionStorage.removeItem('bg_shop_products_cache_v1');
        showMsg('Thêm sản phẩm thành công! Đang quay lại...');
        setTimeout(() => (window.location.href = 'Product_admin.php'), 700);
      } catch (err) {
        showMsg('Lỗi thêm sản phẩm: ' + err.message, true);
      }
    });
  }
}