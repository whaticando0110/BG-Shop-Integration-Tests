// BG_Shop/Select_detail/Product_detail.js
import { auth, db } from '../Connection/Firebase.js';
import { onAuthStateChanged } from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js';
import {
  doc,
  getDoc,
  runTransaction,
  collection,
  query,
  where,
  getDocs
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js';

let currentUser = null;
let currentProduct = null;

function formatPrice(price) {
  const num = Math.round(Number(price) || 0);
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.') + '₫';
}

function showMsg(text, isError = false) {
  const el = document.getElementById('detailMsg');
  if (!el) return;
  el.textContent = text;
  el.className = isError ? 'detail-msg error' : 'detail-msg';
}

function getQueryParam(name) {
  return new URLSearchParams(window.location.search).get(name);
}

// Kiểm tra số lượng hợp lệ (BR-01)
function getValidatedQuantity() {
  const input = document.getElementById('quantityInput');
  const raw = Number(input.value);
  const stock = Number(currentProduct?.so_luong_ton ?? 0);

  if (!Number.isInteger(raw) || raw < 1) {
    showMsg('Số lượng phải là số nguyên dương (>= 1).', true);
    return null;
  }
  if (stock <= 0) {
    showMsg('Sản phẩm đã hết hàng.', true);
    return null;
  }
  if (raw > stock) {
    showMsg(`Số lượng vượt quá tồn kho (còn ${stock}).`, true);
    return null;
  }
  return raw;
}

function renderThumbnails(mainImg, extraImages = []) {
  const mainImageEl = document.getElementById('main-image');
  const thumbContainer = document.getElementById('thumbContainer');

  const allImgs = [mainImg, ...extraImages].filter(Boolean);
  if (allImgs.length === 0) allImgs.push('default.png');

  mainImageEl.src = `../images/${allImgs[0]}`;

  thumbContainer.innerHTML = allImgs
    .map((img, i) => `
      <img class="thumb ${i === 0 ? 'active' : ''}" src="../images/${img}" alt="Ảnh ${i + 1}">
    `)
    .join('');

  thumbContainer.querySelectorAll('.thumb').forEach((thumb) => {
    thumb.addEventListener('click', () => {
      mainImageEl.src = thumb.src;
      thumbContainer.querySelectorAll('.thumb').forEach((t) => t.classList.remove('active'));
      thumb.classList.add('active');
    });
  });
}

async function loadProductDetail() {
  const productId = getQueryParam('ma_san_pham');
  const page = getQueryParam('page') || 1;

  document.getElementById('btnReturn')?.addEventListener('click', () => {
    window.location.href = `../Select/Select_UI.php?page=${encodeURIComponent(page)}`;
  });

  if (!productId) {
    document.getElementById('itemName').textContent = 'Không tìm thấy mã sản phẩm';
    return;
  }

  try {
    // 1. Thử đọc theo doc ID trực tiếp, nếu không thấy thì query theo field ma_san_pham
    let prodSnap = await getDoc(doc(db, 'products', productId));
    let prodData = null;
    let docId = productId;

    if (prodSnap.exists()) {
      prodData = prodSnap.data();
    } else {
      const q = query(collection(db, 'products'), where('ma_san_pham', '==', productId));
      const qSnap = await getDocs(q);
      if (!qSnap.empty) {
        docId = qSnap.docs[0].id;
        prodData = qSnap.docs[0].data();
      }
    }

    if (!prodData) {
      document.getElementById('itemName').textContent = 'Sản phẩm không tồn tại';
      return;
    }

    // Lấy tên thương hiệu nếu chưa có sẵn
    let vendorName = prodData.ten_thuong_hieu || '';
    if (!vendorName && prodData.ma_thuong_hieu) {
      const brandSnap = await getDoc(doc(db, 'thuong_hieu', String(prodData.ma_thuong_hieu)));
      if (brandSnap.exists()) vendorName = brandSnap.data().ten_thuong_hieu || '';
    }

    currentProduct = {
      docId,
      ma_san_pham: prodData.ma_san_pham ?? docId,
      ten_san_pham: prodData.ten_san_pham || '',
      ten_thuong_hieu: vendorName,
      gia: Number(prodData.gia) || 0,
      so_luong_ton: Number(prodData.so_luong_ton ?? 0),
      anh_chinh: prodData.anh_chinh || 'default.png',
      hinh_phu: Array.isArray(prodData.hinh_phu) ? prodData.hinh_phu : [],
      mo_ta: prodData.mo_ta || 'Chưa có mô tả cho sản phẩm'
    };

    document.title = currentProduct.ten_san_pham;
    document.getElementById('itemName').textContent = currentProduct.ten_san_pham;
    document.getElementById('itemVendor').textContent = currentProduct.ten_thuong_hieu || 'Đang cập nhật';
    document.getElementById('itemStock').textContent = currentProduct.so_luong_ton;
    document.getElementById('itemPrice').textContent = formatPrice(currentProduct.gia);
    document.getElementById('itemDescribe').textContent = currentProduct.mo_ta;
    document.getElementById('quantityInput').max = currentProduct.so_luong_ton || 999;

    renderThumbnails(currentProduct.anh_chinh, currentProduct.hinh_phu);
  } catch (err) {
    console.error(err);
    showMsg('Lỗi tải chi tiết sản phẩm: ' + err.message, true);
  }
}

async function addToCart(redirectAfter = false) {
  if (!currentUser) {
    alert('Vui lòng đăng nhập để thêm sản phẩm vào giỏ hàng.');
    window.location.href = '../Login/Login_UI.php';
    return;
  }
  if (!currentProduct) return;

  const qty = getValidatedQuantity();
  if (!qty) return;

  try {
    const cartRef = doc(db, 'carts', currentUser.uid);
    let overStock = false;
    await runTransaction(db, async (transaction) => {
    const cartSnap = await transaction.get(cartRef);
    const existingItems = cartSnap.exists() ? (cartSnap.data().items || []) : [];

    const idx = existingItems.findIndex((it) => it.ma_san_pham === currentProduct.ma_san_pham);
    if (idx >= 0) {
      const newQty = existingItems[idx].quantity + qty;
      if (newQty > currentProduct.so_luong_ton) {
        overStock = true;
        return;
      }
      existingItems[idx].quantity = newQty;
    } else {
      existingItems.push({
        docId: currentProduct.docId,
        ma_san_pham: currentProduct.ma_san_pham,
        ten_san_pham: currentProduct.ten_san_pham,
        gia: currentProduct.gia,
        anh_chinh: currentProduct.anh_chinh,
        quantity: qty
      });
    }

    transaction.set(cartRef, { items: existingItems, updatedAt: new Date() }, { merge: true });
    });
    if (overStock) {
      showMsg(`Tổng số lượng trong giỏ vượt quá tồn kho (${currentProduct.so_luong_ton}).`, true);
      return;
    }

    if (redirectAfter) {
      window.location.href = '../Cart/Cart_UI.php';
    } else {
      showMsg(`Đã thêm ${qty} sản phẩm vào giỏ hàng!`);
    }
  } catch (err) {
    showMsg('Lỗi thêm giỏ hàng: ' + err.message, true);
  }
}

// Nút tăng / giảm số lượng
document.getElementById('btnMinus')?.addEventListener('click', () => {
  const input = document.getElementById('quantityInput');
  const val = Math.max(1, (parseInt(input.value, 10) || 1) - 1);
  input.value = val;
});

document.getElementById('btnPlus')?.addEventListener('click', () => {
  const input = document.getElementById('quantityInput');
  const max = currentProduct?.so_luong_ton || 999;
  const val = Math.min(max, (parseInt(input.value, 10) || 1) + 1);
  input.value = val;
});

document.getElementById('btnAddToCart')?.addEventListener('click', () => addToCart(false));
document.getElementById('btnBuyNow')?.addEventListener('click', () => addToCart(true));

onAuthStateChanged(auth, (user) => {
  currentUser = user;
});

loadProductDetail();