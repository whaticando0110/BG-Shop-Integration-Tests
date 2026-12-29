# BG_Shop • Kiểm thử tích hợp

21 ca kiểm thử IT01–IT21 cho mục 2.3 và 3.2.2 của bài tập lớn. Kho gồm các mô đun JavaScript và trang khung cần cho kiểm thử, không phải bản triển khai website. Mã lấy từ BG_Shop.zip và bản vá trong BoKiemThu_BG_Shop_v2.zip của nhóm. Cấu hình dự án thật đã được thay bằng cấu hình demo.

| Kết quả tham chiếu trên Windows | Đạt | Không đạt | Thời gian |
|---|---:|---:|---:|
| Mã gốc | 13 | 8 | 157 giây |
| Bản vá | 21 | 0 | 153 giây |

Tải kho về và mở [evidence/index.html](evidence/index.html) trong trình duyệt để xem dữ liệu từng ca. Đây là minh chứng của đợt chạy trước khi đóng gói. Kết quả đồng thời có thể thay đổi giữa các lần chạy.

## Đo hiệu năng và kiểm tra HTTP

- [Cài đặt và chạy JMeter, Selenium, ZAP Proxy](bench/README.md)
- [Kết quả hai phiên bản và dữ liệu gốc](evidence/bench/README.md)
- [Báo cáo Word đã cập nhật](reports/BG_Shop_ZAP_JMeter.docx)

## 1. Cài đặt trên Windows

Cài [Git](https://git-scm.com/download/win), [Python 3.12](https://www.python.org/downloads/) kèm Python Launcher, [Node.js 24](https://nodejs.org/), [JDK 21 trở lên](https://adoptium.net/) và [Google Chrome](https://www.google.com/chrome/). Mở PowerShell mới, chạy từng dòng.

~~~powershell
git --version
py -3.12 --version
node --version
npm.cmd --version
java -version
git clone https://github.com/whaticando0110/BG-Shop-Integration-Tests.git
cd BG-Shop-Integration-Tests
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
~~~

Kho riêng tư yêu cầu quyền đọc. Nếu tải ZIP, giải nén rồi mở PowerShell ở thư mục chứa run.py và bắt đầu từ dòng tạo .venv. Không cần XAMPP hoặc tài khoản Firebase. Cần Internet để tải thư viện, trình giả lập, ChromeDriver và Firebase SDK.

## 2. Chạy thử

Mỗi lệnh tự mở và tắt giả lập. Chờ lệnh trước kết thúc. Dành riêng các cổng 9099, 8080, 8002, 4400, 4500 và 9150.

> Chỉ dùng dự án giả lập demo-bg-shop. Mỗi ca xóa rồi nạp lại dữ liệu thử nghiệm. Không dùng chung giả lập với dự án khác. Không triển khai open.rules lên dịch vụ thật.

~~~powershell
npx.cmd firebase emulators:exec --only "auth,firestore" --project demo-bg-shop ".venv/Scripts/python.exe run.py fixed IT01 IT10 IT13"
~~~

Kỳ vọng 3 passed. IT01 xác minh hồ sơ, IT10 tạo đơn 5.978.000 đồng và IT13 kiểm tra hai phiên đặt cùng giỏ. Để chạy riêng một ca, chỉ giữ mã đó sau fixed.

## 3. Chạy đủ 21 ca

**Mã gốc**

~~~powershell
npx.cmd firebase emulators:exec --only "auth,firestore" --project demo-bg-shop ".venv/Scripts/python.exe run.py orig"
~~~

Mở results/orig.html. Khi pytest có ca thất bại, Firebase cũng trả mã khác 0. Đợt tham chiếu ghi nhận IT02, IT05, IT09, IT13, IT15, IT19, IT20 và IT21 không đạt. Phân biệt FAILED do điều kiện kiểm tra với ERROR khi chuẩn bị môi trường.

**Bản vá**

~~~powershell
npx.cmd firebase emulators:exec --only "auth,firestore" --project demo-bg-shop ".venv/Scripts/python.exe run.py fixed"
~~~

Mở results/fixed.html. Thư mục results còn chứa báo cáo XML và dữ liệu JSON. Tiền tố lan1 là mã gốc, lan2 là bản vá. Sao lưu kết quả trước khi chạy lại cùng phiên bản vì báo cáo được ghi đè. Nếu chạy chọn lọc, chỉ xem JSON của các mã vừa chạy.

## 4. Demo IT13 khi bảo vệ

Chạy IT13 với orig rồi fixed. Hai phiên khach1 cùng tải một giỏ có 2 sản phẩm mã 1, tồn ban đầu 10. Hai luồng chờ nhau rồi cùng đặt. Đọc kết quả bằng PowerShell.

~~~powershell
Get-Content results/lan1_IT13.json -Encoding utf8
Get-Content results/lan2_IT13.json -Encoding utf8
~~~

Đối chiếu orders (đơn), stock (tồn theo mã), carts (giỏ) và accounts (số tài khoản). Ở lượt tham chiếu mã gốc tạo 2 đơn, mỗi đơn 4.978.000 đồng, tồn còn 6. Bản vá đọc lại giỏ trong giao dịch, chỉ tạo 1 đơn và tồn còn 8.

## 5. Đọc mã

- [orig](orig) và [fixed](fixed) chứa hai phiên bản mô đun được kiểm thử.
- [test_2_tich_hop.py](e2e/test_2_tich_hop.py) chứa thao tác và điều kiện đạt của 21 ca.
- [conftest.py](e2e/conftest.py) điều khiển Selenium và ghi minh chứng.
- [khung.py](e2e/khung.py) phục vụ trang khung tại 127.0.0.1:8002, bỏ PHP và script tự chạy rồi nạp mô đun JavaScript.
- [fire.py](e2e/fire.py) khôi phục [dữ liệu mẫu](seed.json) và đọc lại trạng thái từ Firebase Emulator.

## 6. Xử lý sự cố

- Nếu không có py nhưng python --version là 3.12, dùng python -m venv .venv.
- Nếu Selenium không tìm thấy ChromeDriver, kiểm tra Chrome và mạng hoặc đặt biến SE_CHROMEDRIVER tới tệp chromedriver.exe tương thích.
- Nếu cổng bận, dừng phiên giả lập thử nghiệm cũ bằng Ctrl+C trong cửa sổ đã mở nó.
- Nếu mô đun JavaScript không tải được, kiểm tra kết nối tới www.gstatic.com. Nếu thiếu thư viện Python, chạy lại lệnh pip trong .venv.
