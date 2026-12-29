# Đo hiệu năng và kiểm tra HTTP cục bộ

Dùng Windows, Python 3.12 và Chrome, Node.js 24, Firebase CLI theo [hướng dẫn gốc](../README.md). Chạy từ thư mục gốc của kho. Không cần đăng nhập Firebase. Không trỏ các lệnh này tới hệ thống thật. Giả lập xóa và nạp lại dữ liệu của dự án demo-bg-shop trước từng ca.

## 1. Chuẩn bị

Cài [PHP 8.3 CLI](https://windows.php.net/download/), [Apache JMeter 5.6.3](https://jmeter.apache.org/download_jmeter.cgi), [ZAP 2.17.0](https://www.zaproxy.org/download/) và Java. Máy đo dùng Java 17 riêng cho JMeter và Java 27 cho Firebase CLI và ZAP. Giải nén BG_Shop.zip của nhóm để lấy hai thư mục Images và Icons. Hai thư mục này không đưa lên GitHub.

Chỉnh đường dẫn theo máy. Nếu đã cài thư viện Python và Node của kho thì bỏ qua ba dòng đầu.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
.\.venv\Scripts\python.exe bench/prepare.py "D:\BG_Shop"
~~~

Lệnh cuối tạo hai thư mục trong results/sites. Chạy một lần. Nếu cần tạo lại, đổi tên thư mục sites cũ để lưu bản trước. Không dùng trực tiếp orig hoặc fixed làm thư mục web vì kết nối giả lập được thêm trong bước chuẩn bị.

Mở hai PowerShell tại gốc kho. Mỗi cửa sổ chạy một lệnh và giữ mở.

~~~powershell
php -n -S 127.0.0.1:8000 -t results/sites/orig
~~~

~~~powershell
php -n -S 127.0.0.1:8001 -t results/sites/fixed
~~~

Đây là máy chủ PHP tích hợp trên Windows, không áp dụng .htaccess của Apache. Cổng 8000 phục vụ mã gốc, 8001 phục vụ bản vá. Chỉ mở trên địa chỉ vòng lặp. Đóng cả hai bằng Ctrl+C khi hoàn tất.

## 2. Đo tải JMeter và thời gian tải ảnh bằng Selenium

Trong PowerShell thứ ba, đặt biến môi trường. Sửa đường dẫn cho đúng máy. Biến JMETER_JAR trỏ đến tệp JAR trong thư mục bin của bản JMeter đã giải nén đầy đủ.

~~~powershell
$env:JMETER_JAR="D:\apache-jmeter-5.6.3\bin\ApacheJMeter.jar"
$env:JM_JAVA="C:\Program Files\Java\jdk-17\bin\java.exe"
$env:PYTHONUTF8="1"
$env:LAN="1"
npx.cmd firebase emulators:exec --config firebase.bench.json --only "auth,firestore" --project demo-bg-shop ".venv/Scripts/python.exe bench/do_tai.py"
~~~

Khi lệnh kết thúc, kiểm tra cổng 18080 và 19150 đã được giải phóng rồi chạy bản vá. Không chạy song song.

~~~powershell
$env:LAN="2"
npx.cmd firebase emulators:exec --config firebase.bench.json --only "auth,firestore" --project demo-bg-shop ".venv/Scripts/python.exe bench/do_tai.py"
~~~

Để chạy chọn lọc, đặt $env:CHI="PT06,PT07" trước lệnh. Mở PowerShell mới hoặc dùng Remove-Item Env:CHI để quay lại toàn bộ. Sao lưu bằng cách đổi tên results/perf_lan1 hoặc results/perf_lan2 trước khi chạy lại. Không dùng chung cổng 18080, 19099, 19150, 14400, 14500 với ứng dụng khác. Firebase CLI khởi động và dừng giả lập cho từng phiên bản.

| Ca | Đối tượng đo |
|---|---|
| PT01 | HTML trang chủ qua PHP |
| PT02 | Đọc danh sách sản phẩm từ Firestore Emulator |
| PT03 | Tải một ảnh sản phẩm |
| PT04 | Đăng nhập vào Auth Emulator |
| PT05 | Ghi giỏ qua API giả lập |
| PT06 | Đặt hàng, mỗi người dùng một mã sản phẩm |
| PT07 | Đặt hàng, 50 người dùng cùng một mã sản phẩm |
| PT08 | Selenium tải 20 lượt trong một phiên Chrome, xóa dữ liệu trang và bộ nhớ đệm trước từng lượt, tắt bộ nhớ đệm, đo thời điểm ảnh cuối trong /images/ tải xong |

PT01–PT07 dùng 50 luồng, tăng trong 10 giây, duy trì 60 giây và nghỉ 1 giây giữa hai thao tác. PT06–PT07 mô phỏng giao dịch qua API, tối đa 5 lần thử. Thất bại trung gian được thử lại, kết quả tính theo giao dịch cuối. So khớp số đơn với tổng số lượng đã trừ. Không suy ra khả năng chịu tải của máy chủ sản xuất từ kết quả trên máy cục bộ.

Xem PTxx.json trong results/perf_lan1 và results/perf_lan2. n là số mẫu mang nhãn PT, p95 là phân vị 95 theo mili giây, tps là số mẫu chia cho khoảng thời gian từ khi mẫu đầu bắt đầu đến khi mẫu cuối kết thúc. loi là số mẫu lỗi và tl là phần trăm lỗi. Ngưỡng PT01–PT07 gồm p95 ≤ 2.000 ms, tỷ lệ lỗi < 1% và thông lượng ≥ 30/s. PT08 chỉ xét p95 ≤ 2.000 ms. Tệp JTL chứa dữ liệu gốc. Để xuất giao diện thống kê JMeter, dùng thư mục đích trống:

~~~powershell
& $env:JM_JAVA -jar $env:JMETER_JAR -g results/perf_lan1/PT07.jtl -o results/dashboard-PT07
~~~

Dashboard có thể gồm các mẫu đăng nhập chuẩn bị. Báo cáo chỉ tính các hàng có nhãn bắt đầu bằng mã PT tương ứng.

## 3. Ghi nhận HTTP bằng ZAP

Giữ hai máy chủ PHP hoạt động, đợi phép đo tải kết thúc. ZAP dùng cổng 18099 riêng. Trong PowerShell tại gốc kho:

~~~powershell
$env:ZAP_JAR="C:\Program Files\ZAP\Zed Attack Proxy\zap-2.17.0.jar"
.\.venv\Scripts\python.exe bench/zap_http.py
~~~

Tệp results/zap-http.json ghi mã HTTP, kiểu HTML, kích thước nội dung và chính sách bộ nhớ đệm của sáu trang trên mỗi bản. Script đối chiếu số yêu cầu với lịch sử ZAP. Kiểm tra này dùng proxy, không chạy trình quét, không đăng nhập và không đánh giá lỗ hổng. HTTP 200 chỉ xác nhận tải được trang khung. Kiểm tra Cache-Control trên các trang giỏ hàng, hồ sơ và quản trị. Không dùng kết quả này để suy ra số lượng cảnh báo bảo mật hoặc thay thế 31 ca SEC.


## 4. Đọc dữ liệu cuối cùng

Sau khi chạy xong cả hai bản, tổng hợp lại bằng lệnh sau.

~~~powershell
.\.venv\Scripts\python.exe bench/summary.py
~~~

Đọc summary.json ở mỗi thư mục perf_lan1 và perf_lan2. Với PT06 và PT07, PTxx.json ghi số thô theo nhãn. summary.json loại các dòng giao dịch dở dang thiếu thông báo tổng kết khi dừng luồng. Các trường raw, unfinished, n và checks lần lượt là tổng số dòng mang nhãn, số dở dang, số có tổng kết và số bước xác nhận. Trường commits đếm phản hồi 200 của bước ghi. Đối chiếu commits, orders và deducted để kiểm tra số ghi thành công, số đơn và số lượng trừ kho. Một giao dịch có thể đã ghi xong trước thời điểm bị dừng. Trường pass xét ngưỡng hiệu năng.

Có thể kiểm tra lại dữ liệu đã nộp bằng cách chạy lệnh sau từ gốc kho.

~~~powershell
.\.venv\Scripts\python.exe bench/summary.py evidence/bench
~~~

### Nếu Windows báo cổng đã bị chiếm

~~~powershell
Get-NetTCPConnection -State Listen | Where-Object LocalPort -in 18080,19150,19099,14400,14500 | Select-Object LocalPort,OwningProcess
~~~

Nếu còn tiến trình Java sau khi Firebase CLI báo dừng, đối chiếu PID và dòng lệnh trong Task Manager. Chỉ kết thúc tiến trình giả lập do chính mình mở với tên cloud-firestore-emulator, cổng 18080 và demo-bg-shop. Nếu đó là chương trình khác, giữ nguyên và chờ cổng trống.

### Điều kiện so sánh

Dữ liệu minh chứng dùng bộ ảnh của BG_Shop.zip. Chỉ PT01, PT03 và PT08 tải tài nguyên từ máy chủ PHP. PT02, PT04–PT07 đo API giả lập. PT08 phụ thuộc mạng tải SDK, không đo riêng thời gian truyền dữ liệu ảnh. Mỗi bản có một đợt chạy, không đủ cơ sở quy mọi thay đổi cho bản vá.
