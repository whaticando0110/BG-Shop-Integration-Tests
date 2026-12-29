<?php include __DIR__ . '/../Connection/NoStore.php'; ?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Quản trị - BG_Shop</title>
    <link rel="stylesheet" href="admin.css?v=2">
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet">
</head>
<body>
    <div class="admin-container">
        <div class="admin-header">
            <div class="header-left">
                <a href="../Select/Select_UI.php?page=1" class="header-logo" title="Về trang chủ">
                    <img src="../images/1.jpg" alt="BG_Shop">
                </a>
                <h1 class="admin-title">Quản trị BG_Shop</h1>
            </div>

            <div class="header-actions">
                <a href="Add_admin.php" class="btn-primary">+ Thêm sản phẩm</a>
                <a href="../Select/Select_UI.php?page=1" class="btn-outline">Trang bán hàng</a>
                <button type="button" id="btnAdminLogout" class="btn-danger">Đăng xuất</button>
            </div>
        </div>

        <div class="admin-tabs">
            <button type="button" class="tab-btn active" id="tabProducts">Sản phẩm</button>
            <button type="button" class="tab-btn" id="tabOrders">Đơn hàng</button>
        </div>

        <div id="adminMsg" class="admin-msg"></div>

        <!-- TAB SẢN PHẨM -->
        <div class="admin-box" id="sectionProducts">
            <table class="admin-table">
                <thead>
                    <tr>
                        <th>Mã SP</th>
                        <th>Tên sản phẩm</th>
                        <th>Thương hiệu</th>
                        <th>Giá</th>
                        <th>Tồn kho</th>
                        <th>Trạng thái</th>
                        <th>Ảnh</th>
                        <th>Thao tác</th>
                    </tr>
                </thead>
                <tbody id="productTableBody">
                    <tr><td colspan="8">Đang tải dữ liệu...</td></tr>
                </tbody>
            </table>
        </div>

        <!-- TAB ĐƠN HÀNG -->
        <div class="admin-box hidden" id="sectionOrders">
            <table class="admin-table">
                <thead>
                    <tr>
                        <th>Mã đơn</th>
                        <th>Sản phẩm</th>
                        <th>Tổng tiền</th>
                        <th>Trạng thái</th>
                        <th>Cập nhật</th>
                    </tr>
                </thead>
                <tbody id="orderTableBody">
                    <tr><td colspan="5">Đang tải đơn hàng...</td></tr>
                </tbody>
            </table>
        </div>
    </div>

    <script type="module" src="./admin.js?v=1"></script>
</body>
</html>