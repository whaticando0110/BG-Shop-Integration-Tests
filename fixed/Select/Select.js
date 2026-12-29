// BG_Shop/Select/Select.js
import { auth, db } from '../Connection/Firebase.js';
import { esc } from '../Connection/Escape.js';
import { signOut } from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js';
import {
  collection,
  getDocs,
} from 'https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js';

const NUMBER_ITEM_PER_ROW = 4;
const NUMBER_OF_ITEM_PER_PAGE = 8;
const CACHE_KEY = 'bg_shop_products_cache_v1';

let cachedProducts = [];

function formatPrice(price) {
  const num = Math.round(Number(price) || 0);
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.') + '₫';
}

function getCurrentPage() {
  const params = new URLSearchParams(window.location.search);
  const page = parseInt(params.get('page'), 10);
  return isNaN(page) || page < 1 ? 1 : page;
}

// Render ngay từ bộ nhớ RAM (không gọi lại Firestore khi chuyển trang)
function renderPage(page) {
  const productContainer = document.getElementById('productContainer');
  const paginationContainer = document.getElementById('paginationContainer');

  if (cachedProducts.length === 0) {
    productContainer.innerHTML = 'Chưa có sản phẩm nào.';
    paginationContainer.innerHTML = '';
    return;
  }

  const totalItems = cachedProducts.length;
  const totalPages = Math.ceil(totalItems / NUMBER_OF_ITEM_PER_PAGE);
  const safePage = Math.min(Math.max(page, 1), totalPages);
  const offset = (safePage - 1) * NUMBER_OF_ITEM_PER_PAGE;
  const pageItems = cachedProducts.slice(
    offset,
    offset + NUMBER_OF_ITEM_PER_PAGE
  );

  let html = '';
  pageItems.forEach((row, index) => {
    const c = index + 1;
    if (c % NUMBER_ITEM_PER_ROW === 1) {
      html += `<div class="row">`;
    }

    const imgSrc = row.anh_chinh
      ? `../images/${esc(row.anh_chinh)}`
      : `../images/default.png`;
    const imgAlt = row.anh_chinh ? esc(row.ten_san_pham) : 'Error';

    html += `
      <div class="item_product_main">
        <a class="product_image_main" href="../Select_detail/Product_detail_UI.php?ma_san_pham=${encodeURIComponent(row.ma_san_pham)}&page=${safePage}">
          <img src="${imgSrc}" alt="${imgAlt}">
        </a>
        <div class="product_info_main">
          <h2 class="product_vendor">${esc(row.ten_thuong_hieu)}</h2>
          <h4 class="product_name">${esc(row.ten_san_pham)}</h4>
          <div class="product_price">${formatPrice(row.gia)}</div>
        </div>
      </div>
    `;

    if (c % NUMBER_ITEM_PER_ROW === 0) {
      html += `</div>`;
    }
  });

  if (pageItems.length % NUMBER_ITEM_PER_ROW !== 0) {
    html += `</div>`;
  }

  productContainer.innerHTML = html;

  // Render phân trang giữ nguyên kiểu [] 1 [] 2 [] và chặn reload trang
  let pagHtml = '[]';
  for (let p = 1; p <= totalPages; p++) {
    const activeClass = p === safePage ? 'class="active-page"' : '';
    pagHtml += `<a href="Select_UI.php?page=${p}" data-page="${p}" ${activeClass}>  ${p}  </a>[]`;
  }
  paginationContainer.innerHTML = pagHtml;

  paginationContainer.querySelectorAll('a[data-page]').forEach((link) => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const targetPage = parseInt(link.dataset.page, 10);
      history.pushState(
        { page: targetPage },
        '',
        `Select_UI.php?page=${targetPage}`
      );
      renderPage(targetPage);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  });
}

async function initProducts() {
  const productContainer = document.getElementById('productContainer');
  const currentPage = getCurrentPage();

  // 1. Thử đọc từ sessionStorage trước cho nhanh
  try {
    const saved = sessionStorage.getItem(CACHE_KEY);
    if (saved) {
      cachedProducts = JSON.parse(saved);
      if (Array.isArray(cachedProducts) && cachedProducts.length > 0) {
        renderPage(currentPage); // hiện tạm, bước 2 sẽ tải lại dữ liệu mới
      }
    }
  } catch (e) {
    // Bỏ qua nếu sessionStorage lỗi
  }

  // 2. Luôn tải song song từ Firestore (nhanh hơn tải tuần tự)
  try {
    const [brandSnap, productSnap] = await Promise.all([
      getDocs(collection(db, 'thuong_hieu')),
      getDocs(collection(db, 'products')),
    ]);

    const brandMap = {};
    brandSnap.forEach((doc) => {
      const data = doc.data();
      const key = data.ma_thuong_hieu ?? doc.id;
      brandMap[key] = data.ten_thuong_hieu || '';
    });

    const allProducts = [];
    productSnap.forEach((doc) => {
      const data = doc.data();
      allProducts.push({
        ma_san_pham: data.ma_san_pham ?? doc.id,
        ten_san_pham: data.ten_san_pham || '',
        gia: data.gia || 0,
        anh_chinh: data.anh_chinh || null,
        ten_thuong_hieu:
          data.ten_thuong_hieu || brandMap[data.ma_thuong_hieu] || '',
      });
    });

    cachedProducts = allProducts;
    sessionStorage.setItem(CACHE_KEY, JSON.stringify(allProducts));
    renderPage(getCurrentPage());
  } catch (err) {
    console.error('Lỗi tải sản phẩm:', err);
    productContainer.innerHTML = `<p style="text-align:center;color:red;">Lỗi tải dữ liệu: ${err.message}</p>`;
  }
}

// Hỗ trợ nút Back/Forward của trình duyệt
window.addEventListener('popstate', () => {
  renderPage(getCurrentPage());
});

// --- Xử lý menu Profile dropdown & Đăng xuất ---
const profileBtn = document.getElementById('profileBtn');
const profileDropdown = document.getElementById('profileDropdown');
const profileWrapper = document.getElementById('profileWrapper');
const btnLogout = document.getElementById('btnLogout');

if (profileBtn && profileDropdown) {
  profileBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    profileDropdown.classList.toggle('hidden');
  });

  // Bấm ra ngoài thì tự đóng menu
  document.addEventListener('click', (e) => {
    if (!profileWrapper.contains(e.target)) {
      profileDropdown.classList.add('hidden');
    }
  });
}

if (btnLogout) {
  btnLogout.addEventListener('click', async () => {
    try {
      await signOut(auth);
      sessionStorage.removeItem(CACHE_KEY);
      window.location.href = '../Login/Login_UI.php';
    } catch (err) {
      alert('Lỗi đăng xuất: ' + err.message);
    }
  });
}

initProducts();
