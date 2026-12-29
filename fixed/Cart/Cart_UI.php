<?php include __DIR__ . '/../Connection/NoStore.php'; ?>
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Giỏ hàng - BG_Shop</title>
    <link rel="stylesheet" href="Cart.css?v=2">
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&display=swap">
</head>
<body>
    <section class="main-cart">
        <div class="cart-container">
            <div class="header-cart">
                <a href="../Select/Select_UI.php?page=1" class="header-logo" title="Về trang chủ">
                    <img src="../images/1.jpg" alt="BG_Shop">
                </a>
                <h1 class="title-cart">Giỏ hàng của bạn</h1>
            </div>

            <div class="row-cart">
                <div class="cart-product-box">
                    <div class="cart-product-header">
                        <div>Thông tin sản phẩm</div>
                        <div>Đơn giá</div>
                        <div>Số lượng</div>
                        <div>Thành tiền</div>
                        <div style="text-align:center;">Xóa</div>
                    </div>

                    <div class="cart-product-info" id="cartItemsContainer">
                        <p class="empty-cart">Đang tải giỏ hàng...</p>
                    </div>

                    <div class="cart-product-paying">
                        <div class="cart-summary">
                            <div class="total-label">Tổng tiền:</div>
                            <div class="total-value" id="cart-total">0 VNĐ</div>
                        </div>

                        <div class="checkout">
                            <button type="button" class="checkout-btn" id="btnCheckout">Đặt hàng</button>
                        </div>
                    </div>
                </div>

                <div id="cartMsg" class="cart-msg"></div>

                <div class="return">
                    <a href="../Select/Select_UI.php?page=1" class="return-mainpage">Quay lại mua sắm</a>
                </div>
            </div>
        </div>
    </section>

    <script type="module" src="./Cart.js?v=2"></script>
</body>
</html>