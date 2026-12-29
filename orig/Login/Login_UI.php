<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Đăng nhập - BG_Shop</title>
    <link rel="stylesheet" href="Login.css?v=3">
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet">
</head>
<body>
    <!-- Header trắng -->
    <header class="top-header">
        <div class="header-inner">
            <div class="brand">
                <a href="../Select/Select_UI.php" class="brand-logo" style="display:flex;align-items:center;gap:10px;">
                    <img src="../images/1.jpg" alt="BG_Shop" style="width:40px;height:40px;object-fit:cover;border-radius:8px;">
                    <span>BG_Shop</span>
                </a>
            </div>
            <a href="#" class="help-link">Bạn cần giúp đỡ?</a>
        </div>
    </header>

    <!-- Khung nền cam -->
    <main class="auth-banner">
        <div class="banner-inner">
            <!-- Bên trái: chỗ đặt hình ảnh sau -->
            <div class="banner-left">
                <img src="../images/1.jpg" alt="BG_Shop Banner" class="banner-img">
            </div>

            <!-- Bên phải: Form trắng -->
            <div class="auth-card">
                <h2 class="card-title" id="cardTitle">Đăng nhập</h2>

                <!-- Form Đăng nhập -->
                <form id="loginForm">
                    <div class="form-group">
                        <input type="email" id="loginEmail" required placeholder="Email">
                    </div>

                    <div class="form-group password-box">
                        <input type="password" id="loginPassword" required placeholder="Mật khẩu">
                        <button type="button" class="toggle-pw" id="toggleLoginPw" title="Hiện/Ẩn mật khẩu">
                            <!-- Icon mắt đóng/mở bằng SVG -->
                            <svg class="icon-eye" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                                <circle cx="12" cy="12" r="3"></circle>
                            </svg>
                        </button>
                        <button type="button" class="forgot-link" id="btnForgotPw">Quên mật khẩu?</button>
                    </div>

                    <button type="submit" class="btn-submit" id="btnLogin">ĐĂNG NHẬP</button>

                    <p class="switch-text">
                        Chưa có tài khoản? <a href="#" id="goToRegister">Đăng ký</a>
                    </p>
                </form>

                <!-- Form Đăng ký -->
                <form id="registerForm" class="hidden">
                    <div class="form-group">
                        <input type="text" id="regName" required placeholder="Họ và tên">
                    </div>
                    <div class="form-group">
                        <input type="email" id="regEmail" required placeholder="Email">
                    </div>
                    <div class="form-group">
                        <input type="text" id="regPhone" placeholder="Số điện thoại">
                    </div>
                    <div class="form-group">
                        <input type="text" id="regAddress" placeholder="Địa chỉ">
                    </div>
                    <div class="form-group password-box">
                        <input type="password" id="regPassword" required placeholder="Mật khẩu (tối thiểu 6 ký tự)">
                        <button type="button" class="toggle-pw" id="toggleRegPw" title="Hiện/Ẩn mật khẩu">
                            <svg class="icon-eye" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                                <circle cx="12" cy="12" r="3"></circle>
                            </svg>
                        </button>
                    </div>

                    <button type="submit" class="btn-submit" id="btnRegister">ĐĂNG KÝ</button>

                    <p class="switch-text">
                        Bạn đã có tài khoản? <a href="#" id="goToLogin">Đăng nhập</a>
                    </p>
                </form>

                <!-- Form Quên mật khẩu -->
                <form id="forgotForm" class="hidden">
                    <p class="forgot-desc">Nhập email đã đăng ký để nhận liên kết đặt lại mật khẩu.</p>
                    <div class="form-group">
                        <input type="email" id="forgotEmail" required placeholder="Email của bạn">
                    </div>
                    <button type="submit" class="btn-submit" id="btnSendReset">GỬI EMAIL KHÔI PHỤC</button>
                    <p class="switch-text">
                        <a href="#" id="backToLogin">Quay lại Đăng nhập</a>
                    </p>
                </form>

                <div id="authMsg" class="msg"></div>
            </div>
        </div>
    </main>

    <script type="module" src="./Login.js?v=2"></script>
</body>
</html>