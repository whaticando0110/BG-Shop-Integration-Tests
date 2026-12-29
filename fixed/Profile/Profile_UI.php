<?php include __DIR__ . '/../Connection/NoStore.php'; ?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hồ sơ cá nhân - BG_Shop</title>
    <link rel="stylesheet" href="Profile.css?v=2">
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body>
    <header class="profile-header">
        <a href="../Select/Select_UI.php" class="header-logo" title="Về trang sản phẩm">
            <img src="../images/1.jpg" alt="BG_Shop Logo">
        </a>

        <div class="header-right">
            <div class="avatar-circle" id="avatarCircle">U</div>
        </div>
    </header>

    <div class="profile-layout">
        <aside class="profile-sidebar">
            <button type="button" class="side-tab" id="tabOrders">Đơn hàng</button>
            <button type="button" class="side-tab active" id="tabProfile">Hồ sơ</button>
        </aside>

        <main class="profile-main">
            <!-- TAB: HỒ SƠ -->
            <section id="sectionProfile">
                <div class="section-row">
                    <h2 class="section-title" id="displayName">Đang tải...</h2>
                    <button type="button" class="btn-outline" id="btnEditProfile">Chỉnh sửa</button>
                </div>

                <div class="info-card">
                    <span class="info-label">Email</span>
                    <span class="info-value" id="displayEmail">...</span>
                </div>
                <div class="info-card" style="margin-top: 10px;">
                    <span class="info-label">Số điện thoại</span>
                    <span class="info-value" id="displayPhone">Chưa cập nhật</span>
                </div>

                <div class="section-row" style="margin-top: 32px;">
                    <h2 class="section-title">Địa chỉ</h2>
                    <button type="button" class="btn-outline" id="btnEditAddress">Thêm</button>
                </div>

                <div class="info-card address-card">
                    <div class="pin-icon">
                        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path>
                            <circle cx="12" cy="10" r="3"></circle>
                        </svg>
                    </div>
                    <span class="info-address" id="displayAddress">Chưa thêm địa chỉ nào</span>
                </div>

                <div class="logout-actions">
                    <button type="button" class="btn-outline btn-logout" id="btnLogout">Đăng xuất</button>
                </div>

                <div id="profileMsg" class="msg"></div>
            </section>

            <!-- TAB: ĐƠN HÀNG -->
            <section id="sectionOrders" class="hidden">
                <h2 class="section-title" style="margin-bottom: 18px;">Đơn hàng của bạn</h2>
                <div id="ordersList" class="orders-list">
                    <p class="empty-text">Đang tải đơn hàng...</p>
                </div>
            </section>
        </main>
    </div>

    <!-- Modal chỉnh sửa -->
    <div class="modal-backdrop hidden" id="editModal">
        <div class="modal-box">
            <h3 id="modalTitle">Chỉnh sửa thông tin</h3>
            <form id="editForm">
                <div id="groupProfileFields">
                    <div class="form-group">
                        <label>Họ và tên</label>
                        <input type="text" id="inputName" placeholder="Nhập họ và tên">
                    </div>
                    <div class="form-group">
                        <label>Số điện thoại</label>
                        <input type="text" id="inputPhone" placeholder="0981234567">
                    </div>
                </div>

                <div id="groupAddressField" class="hidden">
                    <div class="form-group">
                        <label>Địa chỉ giao hàng</label>
                        <input type="text" id="inputAddress" placeholder="Số nhà, đường, quận/huyện, tỉnh/thành">
                    </div>
                </div>

                <div class="modal-actions">
                    <button type="button" class="btn-outline" id="btnCancelModal">Hủy</button>
                    <button type="submit" class="btn-primary" id="btnSaveModal">Lưu thay đổi</button>
                </div>
            </form>
        </div>
    </div>

    <script type="module" src="./Profile.js?v=2"></script>
</body>
</html>