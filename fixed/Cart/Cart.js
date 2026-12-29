// BG_Shop/Cart/Cart.js
import { auth, db } from '../Connection/Firebase.js';
import { esc, reloadWhenRestored } from '../Connection/Escape.js';
reloadWhenRestored();
import { onAuthStateChanged } from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js';
import {
  doc,
  getDoc,
  setDoc,
  addDoc,
  collection,
  serverTimestamp,
  runTransaction
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js';

let currentUser = null;
let cartItems = [];

function formatPrice(price) {
  const num = Math.round(Number(price) || 0);
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' ₫';
}

function showMsg(text, isError = false) {
  const el = document.getElementById('cartMsg');
  if (!el) return;
  el.textContent = text;
  el.className = isError ? 'cart-msg error' : 'cart-msg';
}

function updateCartTotal() {
  const total = cartItems.reduce(
    (sum, it) => sum + (Number(it.gia) || 0) * (Number(it.quantity) || 1),
    0
  );
  document.getElementById('cart-total').textContent =
    total.toLocaleString('vi-VN') + ' VNĐ';
  document.getElementById('btnCheckout').disabled = cartItems.length === 0;
}

async function saveCart() {
  if (!currentUser) return;
  await setDoc(
    doc(db, 'carts', currentUser.uid),
    { items: cartItems, updatedAt: new Date() },
    { merge: true }
  );
}

function renderCart() {
  const container = document.getElementById('cartItemsContainer');
  if (cartItems.length === 0) {
    container.innerHTML =
      '<p class="empty-cart">Giỏ hàng của bạn đang trống.</p>';
    updateCartTotal();
    return;
  }

  container.innerHTML = cartItems
    .map((it, idx) => {
      const img = it.anh_chinh
        ? `../images/${esc(it.anh_chinh)}`
        : '../images/default.png';
      const itemTotal = (Number(it.gia) || 0) * (Number(it.quantity) || 1);
      return `
        <div class="product-detail" data-idx="${idx}">
          <div class="product-name-col">
            <a href="../Select_detail/Product_detail_UI.php?ma_san_pham=${encodeURIComponent(it.ma_san_pham)}">
              <img src="${img}" alt="${esc(it.ten_san_pham)}" class="product-image">
            </a>
            <a href="../Select_detail/Product_detail_UI.php?ma_san_pham=${encodeURIComponent(it.ma_san_pham)}" class="cart-product-name-grid">
              ${esc(it.ten_san_pham)}
            </a>
          </div>

          <div class="cart-product-price-grid">${formatPrice(it.gia)}</div>

          <div class="cart-product-bought-grid">
            <button type="button" class="btn-left" data-idx="${idx}">-</button>
            <input type="number" class="quan-number" min="1" value="${it.quantity}" data-idx="${idx}">
            <button type="button" class="btn-right" data-idx="${idx}">+</button>
          </div>

          <div class="cart-product-total-grid" id="total-${idx}">${formatPrice(itemTotal)}</div>

          <div>
            <button type="button" class="btn-remove" data-idx="${idx}">Xóa</button>
          </div>
        </div>
      `;
    })
    .join('');

  // Giảm số lượng
  container.querySelectorAll('.btn-left').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const idx = Number(btn.dataset.idx);
      if (cartItems[idx].quantity > 1) {
        cartItems[idx].quantity--;
        renderCart();
        await saveCart();
      }
    });
  });

// Hàm lấy tồn kho mới nhất của sản phẩm trên Firestore
  async function getProductStock(item) {
    const prodRef = doc(db, 'products', item.docId || String(item.ma_san_pham));
    const prodSnap = await getDoc(prodRef);
    return prodSnap.exists() ? Number(prodSnap.data().so_luong_ton ?? 0) : 0;
  }

  // Tăng số lượng (chặn vượt tồn kho)
  container.querySelectorAll('.btn-right').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const idx = Number(btn.dataset.idx);
      const item = cartItems[idx];
      const stock = await getProductStock(item);

      if (item.quantity + 1 > stock) {
        showMsg(`"${item.ten_san_pham}" chỉ còn ${stock} sản phẩm trong kho.`, true);
        return;
      }

      item.quantity++;
      renderCart();
      await saveCart();
      showMsg('');
    });
  });

  // Nhập số lượng trực tiếp (chặn < 1 hoặc vượt tồn kho)
  container.querySelectorAll('.quan-number').forEach((input) => {
    input.addEventListener('change', async () => {
      const idx = Number(input.dataset.idx);
      const item = cartItems[idx];
      let val = Number(input.value);

      if (!Number.isInteger(val) || val < 1) {
        val = item.quantity;
        showMsg('Số lượng phải là số nguyên dương (>= 1).', true);
      } else {
        const stock = await getProductStock(item);
        if (val > stock) {
          val = Math.max(1, stock);
          showMsg(`"${item.ten_san_pham}" chỉ còn ${stock} sản phẩm trong kho.`, true);
        } else {
          showMsg('');
        }
      }

      item.quantity = val;
      renderCart();
      await saveCart();
    });
  });

  // Xóa sản phẩm khỏi giỏ
  container.querySelectorAll('.btn-remove').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const idx = Number(btn.dataset.idx);
      const removedName = cartItems[idx].ten_san_pham;
      cartItems.splice(idx, 1);
      renderCart();
      await saveCart();
      showMsg(`Đã xóa "${removedName}" khỏi giỏ hàng.`);
    });
  });

  updateCartTotal();

  
}

// Thanh toán -> tạo đơn hàng trong collection orders
// Thanh toán -> kiểm tra tồn kho, trừ tồn kho và tạo đơn hàng trong orders
document.getElementById('btnCheckout')?.addEventListener('click', async () => {
  if (!currentUser) {
    window.location.href = '../Login/Login_UI.php';
    return;
  }
  if (cartItems.length === 0) return;

  const btn = document.getElementById('btnCheckout');
  btn.disabled = true;
  showMsg('Đang kiểm tra tồn kho và tạo đơn hàng...');

  const priceChanges = [];
  try {
    await runTransaction(db, async (transaction) => {
      // 0. Giỏ hàng trên máy chủ phải đúng là giỏ đang hiển thị
      const cartSnap = await transaction.get(doc(db, 'carts', currentUser.uid));
      const key = (list) => JSON.stringify((list || []).map((it) => [String(it.ma_san_pham), Number(it.quantity)]));
      if (!cartSnap.exists() || key(cartSnap.data().items) !== key(cartItems)) {
        throw new Error('Giỏ hàng đã được đặt hoặc thay đổi ở nơi khác. Vui lòng tải lại trang.');
      }

      // 1. Đọc & kiểm tra tồn kho từng sản phẩm
      const productUpdates = [];
      priceChanges.length = 0;
      for (const item of cartItems) {
        const prodRef = doc(db, 'products', item.docId || String(item.ma_san_pham));
        const prodSnap = await transaction.get(prodRef);

        if (!prodSnap.exists()) {
          throw new Error(`Sản phẩm "${item.ten_san_pham}" không còn tồn tại.`);
        }

        const currentPrice = Number(prodSnap.data().gia) || 0;
        if (currentPrice !== Number(item.gia)) {
          priceChanges.push({ item, gia: currentPrice });
          continue;
        }

        const currentStock = Number(prodSnap.data().so_luong_ton ?? 0);
        const buyQty = Number(item.quantity) || 0;

        if (buyQty < 1 || !Number.isInteger(buyQty)) {
          throw new Error(`Số lượng "${item.ten_san_pham}" không hợp lệ.`);
        }
        if (buyQty > currentStock) {
          throw new Error(`"${item.ten_san_pham}" chỉ còn ${currentStock} sản phẩm trong kho.`);
        }

        const newStock = currentStock - buyQty;
        productUpdates.push({
          ref: prodRef,
          so_luong_ton: newStock,
          trang_thai: newStock === 0 ? 'het_hang' : (prodSnap.data().trang_thai || 'con_hang')
        });
      }

      if (priceChanges.length > 0) throw new Error('Giá sản phẩm đã thay đổi. Vui lòng kiểm tra tổng tiền mới rồi đặt lại.');

      // 2. Trừ tồn kho
      for (const u of productUpdates) {
        transaction.update(u.ref, {
          so_luong_ton: u.so_luong_ton,
          trang_thai: u.trang_thai
        });
      }

      // 3. Tạo đơn hàng mới
      const totalAmount = cartItems.reduce(
        (sum, it) => sum + (Number(it.gia) || 0) * (Number(it.quantity) || 1),
        0
      );
      const orderRef = doc(collection(db, 'orders'));
      transaction.set(orderRef, {
        userId: currentUser.uid,
        items: cartItems,
        totalAmount,
        status: 'Chờ xác nhận',
        createdAt: serverTimestamp()
      });

      // 4. Làm trống giỏ hàng
      transaction.set(
        doc(db, 'carts', currentUser.uid),
        { items: [], updatedAt: new Date() },
        { merge: true }
      );
    });

    cartItems = [];
    sessionStorage.removeItem('bg_shop_products_cache_v1');
    renderCart();
    showMsg('Đặt hàng thành công! Tồn kho đã được cập nhật.');
  } catch (err) {
    if (priceChanges.length > 0) {
      priceChanges.forEach((c) => { c.item.gia = c.gia; });
      renderCart();
      await saveCart();
    }
    showMsg('Lỗi thanh toán: ' + err.message, true);
    btn.disabled = false;
  }
});

onAuthStateChanged(auth, async (user) => {
  if (!user) {
    window.location.href = '../Login/Login_UI.php';
    return;
  }
  currentUser = user;
  try {
    const snap = await getDoc(doc(db, 'carts', user.uid));
    cartItems = snap.exists() ? snap.data().items || [] : [];
    renderCart();
  } catch (err) {
    showMsg('Lỗi tải giỏ hàng: ' + err.message, true);
  }
});
