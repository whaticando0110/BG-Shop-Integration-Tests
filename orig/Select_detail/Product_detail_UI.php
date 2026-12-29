<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chi tiết sản phẩm - BG_Shop</title>
    <link rel="stylesheet" href="Product_detail.css?v=2">
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body>
    <section class="layout-product">
        <div class="details-product">
            <div class="product-split-top">
                <div class="product-images">
                    <div class="product-images-sideblock" id="thumbContainer"></div>
                    <div class="product-images-mainblock">
                        <img id="main-image" src="../images/default.png" alt="Đang tải...">
                    </div>
                </div>

                <div class="product-buying-box">
                    <div class="product-details">
                        <h2 class="item-name" id="itemName">Đang tải...</h2>
                        <h3 class="item-vendor">Thương hiệu: <span class="vendor-name" id="itemVendor">...</span></h3>
                        <p class="stock">Số lượng tồn: <span class="stock-number" id="itemStock">0</span></p>
                    </div>

                    <div class="buying-box">
                        <p class="item-price"><strong id="itemPrice">0₫</strong></p>

                        <h4 class="so-luong">Số lượng:</h4>
                        <div class="input-number-product">
                            <button type="button" class="btn-left" id="btnMinus">-</button>
                            <input class="quan-number" type="number" id="quantityInput" value="1" min="1">
                            <button type="button" class="btn-right" id="btnPlus">+</button>
                        </div>

                        <div class="shop-btn">
                            <button type="button" class="add-cart" id="btnAddToCart">Add To Cart</button>
                            <button type="button" class="buy-now" id="btnBuyNow">Buy Now</button>
                            <a href="../Cart/Cart_UI.php" title="Xem giỏ hàng">
                                <img id="cart" src="../icons/shop_icon.ico" alt="Giỏ hàng">
                            </a>
                        </div>
                        <div class="return-homepage">
                            <br>
                            <button type="button" class="return-mainpage" id="btnReturn">Return to Homepage</button>
                        </div>

                        <div id="detailMsg" class="detail-msg"></div>

                    </div>
                </div>
            </div>

            <div class="product-split-bot">
                <div class="product-describe">
                    <p class="item-describe" id="itemDescribe">Chưa có mô tả cho sản phẩm</p>
                </div>
            </div>
        </div>
    </section>

    <script type="module" src="./Product_detail.js?v=2"></script>
</body>
</html>