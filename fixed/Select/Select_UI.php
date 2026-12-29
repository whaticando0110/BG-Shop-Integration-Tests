<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Trang chủ - BG_Shop</title>
    <link rel="stylesheet" href="Select.css?v=5">
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet">
</head>
<body>
    <div id="app">
        <div class="Header">
            <div class="header-left">
                <a href="Select_UI.php?page=1" class="header-logo" title="Trang chủ BG_Shop">
                    <img src="../images/1.jpg" alt="BG_Shop Logo">
                </a>
                <h1 class="title">Tất cả sản phẩm</h1>
            </div>

            <div class="header-actions">
                <a href="../Cart/Cart_UI.php" class="cart-link" title="Giỏ hàng">
                    <img id="cart" src="../icons/shop_icon.ico" alt="Giỏ hàng">
                </a>

                <div class="profile-wrapper" id="profileWrapper">
                    <button type="button" class="profile-btn" id="profileBtn" title="Tài khoản">
                        <svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                            <circle cx="12" cy="7" r="4"></circle>
                        </svg>
                    </button>

                    <div class="profile-dropdown hidden" id="profileDropdown">
                        <a href="../Profile/Profile_UI.php" class="dropdown-item">Thông tin cá nhân</a>
                        <button type="button" class="dropdown-item logout-item" id="btnLogout">Đăng xuất</button>
                    </div>
                </div>
            </div>
        </div>

        <div class="all_product" id="productContainer">
            <p style="text-align: center; font-family: 'Montserrat', sans-serif;">Đang tải sản phẩm...</p>
        </div>

        <div class="Menu" id="paginationContainer"></div>
    </div>

    <script type="module" src="./Select.js?v=2"></script>
</body>
</html>