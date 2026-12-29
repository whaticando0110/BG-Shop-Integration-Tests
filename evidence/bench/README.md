# Đợt đo trên Windows • BG_Shop

[Hướng dẫn chạy lại](../../bench/README.md) · [Báo cáo Word](../../reports/BG_Shop_ZAP_JMeter.docx)

Số liệu của một đợt đo tại máy cục bộ, không trộn với số liệu có sẵn trong bộ kiểm thử của nhóm. JMeter 5.6.3 dùng 50 luồng và thời lượng 70 giây cho từng ca PT01–PT07. PT08 dùng Selenium 20 lượt mỗi phiên bản. Hai bảng tính từ [mã gốc](perf_lan1/summary.json) và [bản vá](perf_lan2/summary.json). Tệp .jtl chứa toàn bộ mẫu, .jmx là kịch bản tương ứng.

## Mã gốc · 6/8 đạt

| Ca | Số mẫu | p50 ms | p95 ms | Max ms | GD/s | Số lỗi | Lỗi % | Kết quả |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| PT01 | 3195 | 5 | 15 | 52 | 46.48 | 0 | 0.0 | Đạt |
| PT02 | 2760 | 70 | 673 | 2597 | 39.99 | 0 | 0.0 | Đạt |
| PT03 | 3167 | 11 | 22 | 213 | 46.3 | 0 | 0.0 | Đạt |
| PT04 | 3111 | 5 | 14 | 2038 | 45.44 | 0 | 0.0 | Đạt |
| PT05 | 3072 | 21 | 142 | 665 | 44.64 | 0 | 0.0 | Đạt |
| PT06 | 2943 | 40 | 374 | 2232 | 42.56 | 0 | 0.0 | Đạt |
| PT07 | 1942 | 23 | 3595 | 11796 | 28.12 | 23 | 1.184 | Không đạt |
| PT08 | 20 | 1107 | 2145 | 4920 | — | 0 | 0 | Không đạt |

- PT06 có 3 giao dịch dở dang, 2945 lần ghi trả 200, 2945 đơn và 2945 sản phẩm đã trừ.
- PT07 có 18 giao dịch dở dang, 1920 lần ghi trả 200, 1920 đơn và 1920 sản phẩm đã trừ.

## Bản vá · 7/8 đạt

| Ca | Số mẫu | p50 ms | p95 ms | Max ms | GD/s | Số lỗi | Lỗi % | Kết quả |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| PT01 | 3184 | 7 | 32 | 71 | 46.37 | 0 | 0.0 | Đạt |
| PT02 | 2811 | 39 | 445 | 4924 | 40.88 | 0 | 0.0 | Đạt |
| PT03 | 3193 | 6 | 13 | 64 | 46.43 | 0 | 0.0 | Đạt |
| PT04 | 3201 | 3 | 7 | 39 | 46.54 | 0 | 0.0 | Đạt |
| PT05 | 3100 | 26 | 99 | 479 | 44.9 | 0 | 0.0 | Đạt |
| PT06 | 2544 | 101 | 1250 | 4932 | 37.01 | 0 | 0.0 | Đạt |
| PT07 | 924 | 798 | 9764 | 16512 | 14.64 | 62 | 6.71 | Không đạt |
| PT08 | 20 | 1371 | 1811 | 3447 | — | 0 | 0 | Đạt |

- PT06 có 0 giao dịch dở dang, 2544 lần ghi trả 200, 2544 đơn và 2544 sản phẩm đã trừ.
- PT07 có 27 giao dịch dở dang, 863 lần ghi trả 200, 863 đơn và 863 sản phẩm đã trừ.

Mẫu dở dang thiếu thông báo tổng kết của JMeter không tính vào p95, tỷ lệ lỗi hoặc thông lượng. Chúng vẫn có thể đã ghi dữ liệu trước khi ngừng. Ngưỡng đạt PT01–PT07 là p95 ≤ 2.000 ms, lỗi < 1%, thông lượng ≥ 30/s. PT08 chỉ xét p95 ≤ 2.000 ms.

## HTTP qua ZAP Proxy

[Phản hồi đã rút gọn](zap-http.json) · ZAP 2.17.0 · PHP 8.3.38 · Không bật trình quét. Đối chiếu sáu yêu cầu GET đã định trước trên mỗi bản bằng mảng responses. Bộ đếm history là số bản ghi ZAP trả về, không dùng làm số lượt GET.

| Trang | HTTP gốc | HTTP vá | Cache-Control gốc | Cache-Control vá |
|---|---:|---:|---|---|
| Select/Select_UI.php?page=1 | 200 | 200 | — | — |
| Login/Login_UI.php | 200 | 200 | — | — |
| Select_detail/Product_detail_UI.php?ma_san_pham=1&page=1 | 200 | 200 | — | — |
| Cart/Cart_UI.php | 200 | 200 | — | no-store, no-cache, must-revalidate, max-age=0 |
| Profile/Profile_UI.php | 200 | 200 | — | no-store, no-cache, must-revalidate, max-age=0 |
| Admin/Product_admin.php | 200 | 200 | — | no-store, no-cache, must-revalidate, max-age=0 |

Dấu gạch ngang biểu thị không có trường Cache-Control. Máy chủ PHP tích hợp không áp dụng .htaccess của Apache. Kết quả chỉ phản ánh trang khung trước khi đăng nhập. Không có kết luận về lỗ hổng hay số cảnh báo từ lượt kiểm tra HTTP này.
