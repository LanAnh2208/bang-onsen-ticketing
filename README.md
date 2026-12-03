# ♨️ BANG ONSEN SPA & RESORT — HỆ THỐNG BÁN VÉ ĐIỆN TỬ & QUẢN LÝ VẬN HÀNH

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2.8-092E20?style=flat-square&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite%203-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Frontend-Bootstrap%205-7952B3?style=flat-square&logo=bootstrap&logoColor=white)
![VNPAY](https://img.shields.io/badge/Payment-VNPAY%20Sandbox-005BAA?style=flat-square)
![Status](https://img.shields.io/badge/Release-RC%20v1.0-success?style=flat-square)

**Hệ thống Bán vé điện tử & Quản lý vận hành Bang Onsen Spa & Resort** là ứng dụng Web Responsive được xây dựng trên nền tảng **Python / Django**, nhằm số hóa toàn diện quy trình đặt vé trực tuyến, bán vé tại quầy (POS), kiểm soát vào cổng bằng mã QR động và đối soát doanh thu cuối ca cho khu nghỉ dưỡng suối khoáng nóng Bang Onsen Spa & Resort (Quảng Bình / Quảng Trị).

---

## 📋 Mục lục

1. [Tổng quan bài toán & Mục tiêu giải pháp](#-1-tổng-quan-bài-toán--mục-tiêu-giải-pháp)
2. [Kiến trúc 03 phân hệ & Tính năng nổi bật](#-2-kiến-trúc-03-phân-hệ--tính-năng-nổi-bật)
3. [Quy tắc nghiệp vụ cốt lõi (Business Rules)](#-3-quy-tắc-nghiệp-vụ-cốt-lõi-business-rules)
4. [Công nghệ sử dụng & Cấu trúc mã nguồn](#-4-công-nghệ-sử-dụng--cấu-trúc-mã-nguồn)
5. [Hướng dẫn cài đặt & Khởi chạy cục bộ](#-5-hướng-dẫn-cài-đặt--khởi-chạy-cục-bộ)
6. [Bộ tài khoản & Dữ liệu kiểm thử mẫu](#-6-bộ-tài-khoản--dữ-liệu-kiểm-thử-mẫu)
7. [Quy trình Git & Nhóm thực hiện](#-7-quy-trình-git--nhóm-thực-hiện)

---

## 🎯 1. Tổng quan bài toán & Mục tiêu giải pháp

Hệ thống được thiết kế để giải quyết triệt để **03 nút thắt vận hành** trong quy trình bán vé thủ công:
* **Giảm ùn tắc tại quầy vé giờ cao điểm:** Cho phép du khách chủ động tra cứu giá, đặt vé trực tuyến 24/7 và nhận vé điện tử QR tức thì qua Email, rút ngắn thời gian xếp hàng check-in từ `30–60 phút` xuống dưới `1 phút`.
* **Triệt tiêu 100% sai sót tính giá vé:** Tự động hóa ma trận tính giá phức tạp theo 03 gói dịch vụ Onsen, khung ngày (Đầu tuần / Cuối tuần), nhóm chiều cao, chính sách ưu đãi công dân Quảng Trị và mã khuyến mãi Voucher.
* **Đồng bộ dữ liệu & Đối soát minh bạch:** Thống nhất tồn kho sức chứa theo ngày giữa kênh Online và quầy POS, tự động tổng hợp doanh thu cuối ca và cảnh báo chênh lệch quỹ cho quản lý.

---

## 🧩 2. Kiến trúc 03 phân hệ & Tính năng nổi bật

### 🌐 Phân hệ 1: Cổng thông tin & Đặt vé Khách hàng (`Customer Portal`)
* Xem thông tin chi tiết, tiện ích và bảng giá cập nhật của các gói dịch vụ khoáng nóng (`Khu Onsen 1`, `Khu Onsen 2`, `Khu Onsen 3`).
* Đặt vé trực tuyến đa gói, chọn ngày sử dụng, phân loại vé theo chiều cao và tự động áp dụng ưu đãi CCCD Quảng Trị.
* Cơ chế **giữ chỗ tạm thời trong 15 phút** khi chuyển sang cổng thanh toán trực tuyến **VNPAY Sandbox**.
* Tự động sinh **mã QR vé điện tử duy nhất** và gửi thông báo kèm mã vé qua **Gmail SMTP** ngay sau khi thanh toán thành công.
* Tra cứu lịch sử đặt vé theo **Số điện thoại** hoặc **Mã đơn hàng**; hỗ trợ **Đổi lịch vé** hoặc **Hủy vé & Hoàn tiền** trực tuyến trước 48 giờ.

### 🖥️ Phân hệ 2: Nghiệp vụ Lễ tân tại quầy (`POS Portal`)
* Giao diện bán vé tốc độ cao tại quầy, tự động tính tổng hóa đơn trong `≤ 1 giây`.
* Hỗ trợ áp dụng ưu đãi CCCD Quảng Trị, mã giảm giá và linh hoạt phương thức thanh toán (**Tiền mặt** hoặc **Chuyển khoản VietQR**).
* **Soát vé vào cổng (Check-in QR):** Quét hoặc nhập mã QR để xác thực vé, chống quét trùng lặp (mã QR chỉ có hiệu lực sử dụng 01 lần duy nhất).
* **Kết ca & Đối soát cuối ca:** Tự động tổng hợp doanh thu tiền mặt và chuyển khoản theo ca sáng (`< 14:00`) / ca tối (`>= 14:00`), đối chiếu tiền mặt thực đếm và ghi nhận chênh lệch quỹ.

### 📊 Phân hệ 3: Bảng điều khiển Quản trị viên (`Admin Dashboard`)
* Báo cáo trực quan KPI doanh thu, sản lượng vé theo kênh bán và biểu đồ thống kê lọc theo ngày / tháng / năm; hỗ trợ xuất dữ liệu báo cáo.
* Cảnh báo tức thời các biên bản đối soát cuối ca phát sinh chênh lệch tiền mặt.
* Quản lý danh mục gói dịch vụ Onsen (mở bán / tạm ngừng), cập nhật ma trận bảng giá và lưu vết lịch sử chỉnh sửa giá (`PriceAuditLog`).
* Quản lý chiến dịch khuyến mãi (`Voucher`) và phân quyền tài khoản nhân sự (`RBAC`: Admin / Lễ tân POS).

---

## ⚖️ 3. Quy tắc nghiệp vụ cốt lõi (Business Rules)

1. **Ma trận giá đa điều kiện & Ưu đãi Quảng Trị:**
   * Phân loại theo 03 nhóm chiều cao: *Người lớn & Trẻ em > 1,4m*, *Trẻ em 1m – 1,4m*, và *Trẻ em dưới 1m* (Miễn phí vé vào).
   * Tự động áp dụng giá cuối tuần cho **Thứ 7 & Chủ Nhật**.
   * Công dân có **CCCD 12 chữ số bắt đầu bằng đầu số `044` hoặc `045`** được tự động áp dụng bảng giá ưu đãi địa phương (mỗi dòng vé ưu đãi gắn với 01 số CCCD duy nhất).
2. **Giữ chỗ tạm thời 15 phút:** Đơn hàng Online chờ thanh toán sẽ khóa tạm sức chứa trong `15 phút`; quá thời hạn chưa thanh toán hệ thống tự động hủy đơn và giải phóng vé về tồn kho.
3. **Quy tắc Đổi vé & Hủy vé trước 48 giờ:**
   * Chỉ áp dụng đối với đơn hàng Online chưa sử dụng (`UNUSED`) và thao tác trước `09:00` ngày sử dụng tối thiểu **48 giờ**.
   * Mỗi đơn hàng chỉ được phép **đổi vé tối đa 01 lần** sang gói/ngày mới có giá trị **ngang bằng hoặc cao hơn** đơn cũ (thanh toán bổ sung phần chênh lệch nếu có).
   * Hủy vé hợp lệ sẽ vô hiệu hóa mã QR cũ, hoàn trả tồn kho và sinh giao dịch hoàn tiền `100%`.
4. **Kiểm soát Check-in một lần & Bảo mật đồng thời:** Áp dụng khóa mức dòng cơ sở dữ liệu (`select_for_update()`) và giao dịch nguyên tử (`@transaction.atomic`) để ngăn chặn xung đột quét trùng QR tại cổng.

---

## 🛠️ 4. Công nghệ sử dụng & Cấu trúc mã nguồn

### Ngăn xếp công nghệ (Tech Stack)
* **Backend:** Python 3.11+, Django 4.2.8 (`Asia/Ho_Chi_Minh`)
* **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, Font Montserrat
* **Database:** SQLite 3 (`db.sqlite3` — Thiết kế chuẩn hóa 3NF với 10 thực thể)
* **Tích hợp & Thư viện:** VNPAY Sandbox API (HMAC-SHA512), Gmail SMTP, `qrcode`, `Pillow`, VietQR

### Cấu trúc thư mục dự án

    bang-onsen-ticketing/
    ├── config/                 # Cấu hình trung tâm dự án Django (settings.py, urls.py, wsgi.py)
    ├── core/                   # Tầng dữ liệu lõi (models.py), admin, decorators phân quyền RBAC
    ├── booking/                # Phân hệ Khách hàng (Đặt vé online, VNPAY, Tra cứu, Đổi/Hủy vé)
    ├── pos/                    # Phân hệ Nhân viên lễ tân (Bán vé quầy, Quét QR, Kết ca đối soát)
    ├── dashboard/              # Phân hệ Quản trị viên (Dashboard, Dịch vụ & Giá, Voucher, Nhân sự)
    ├── templates/              # Giao diện HTML chuẩn hóa theo Design System của 03 phân hệ
    ├── static/                 # Tài nguyên tĩnh (CSS, JS validation/checkout/POS, hình ảnh)
    ├── seed_data.py            # Kịch bản khởi tạo dữ liệu mô phỏng hoàn chỉnh (06/2026 - 02/2027)
    ├── manage.py               # Tiện ích dòng lệnh quản trị Django
    ├── requirements.txt        # Danh sách các gói thư viện Python phụ thuộc
    ├── .env.example            # Mẫu cấu hình biến môi trường (VNPAY Sandbox, Gmail SMTP)
    ├── .gitignore              # Quy tắc loại trừ tệp tạm và thông tin nhạy cảm
    └── README.md               # Tài liệu hướng dẫn cài đặt và sử dụng hệ thống

---

## 🚀 5. Hướng dẫn cài đặt & Khởi chạy cục bộ

### Yêu cầu môi trường
* **Python 3.11** trở lên đã được cài đặt trên máy tính.
* Công cụ quản lý mã nguồn **Git**.

### Các bước thực hiện

**Bước 1: Nhân bản kho lưu trữ mã nguồn từ GitHub**

    git clone https://github.com/LanAnh2208/bang-onsen-ticketing.git
    cd bang-onsen-ticketing

**Bước 2: Khởi tạo và kích hoạt môi trường ảo (`venv`)**
* Trên **Windows (Command Prompt / PowerShell):**

      python -m venv venv
      venv\Scripts\activate

* Trên **macOS / Linux:**

      python3 -m venv venv
      source venv/bin/activate

**Bước 3: Cài đặt các thư viện phụ thuộc**

    pip install -r requirements.txt

**Bước 4: Cấu hình biến môi trường (`.env`)**
Sao chép tệp `.env.example` thành `.env` tại thư mục gốc và điền thông số thử nghiệm (nếu muốn kiểm thử thực tế cổng VNPAY Sandbox và gửi Email QR):

    cp .env.example .env

*(Lưu ý: Hệ thống vẫn vận hành đầy đủ các luồng nghiệp vụ cục bộ ngay cả khi chưa cấu hình thông số SMTP/VNPAY thực).*

**Bước 5: Khởi tạo cơ sở dữ liệu và nạp bộ dữ liệu mẫu (`seed_data.py`)**

    python manage.py makemigrations
    python manage.py migrate
    python seed_data.py

> **Kết quả sau khi chạy `seed_data.py`:** Hệ thống tự động khởi tạo **07 tài khoản**, **65 khách hàng**, **03 gói dịch vụ Onsen** (gồm `Onsen 1`, `Onsen 2` đang mở bán và `Onsen 3` tạm ngừng từ 09/2026), **18 mức giá**, **03 lịch sử điều chỉnh giá**, **05 mã voucher**, **560 đơn vé** (từ 06/2026 đến 02/2027), **> 600 giao dịch thanh toán** và đầy đủ **biên bản đối soát ca sáng/tối**.

**Bước 6: Khởi chạy máy chủ phát triển**

    python manage.py runserver

Truy cập ứng dụng trên trình duyệt tại địa chỉ: **`http://127.0.0.1:8000/`**

---

## 🧪 6. Bộ tài khoản & Dữ liệu kiểm thử mẫu

### 6.1. Tài khoản đăng nhập nội bộ
| Vai trò | Tên đăng nhập (`Username`) | Mật khẩu (`Password`) | Ghi chú |
| :--- | :--- | :--- | :--- |
| **Quản trị viên (Admin)** | `admin` | `Admin@123` | Toàn quyền truy cập Admin Dashboard |
| **Quản lý (Admin)** | `quanly_onsen` | `Admin@123` | Tài khoản quản lý vận hành |
| **Lễ tân POS (Active)** | `letan01` *(đến `letan04`)* | `Letan@123` | Đăng nhập giao diện bán vé & soát vé tại quầy |
| **Lễ tân đã nghỉ (Locked)** | `letan05_nghi` | `Letan@123` | Tài khoản bị vô hiệu hóa (`Inactive`) để kiểm thử khóa quyền |

### 6.2. Khách hàng tiêu biểu kiểm thử toàn luồng (`Full-Flow Test`)
* **Họ và tên:** Nguyễn Minh Anh
* **Số điện thoại tra cứu:** `0905123456`
* **Email:** `minhanh.test@bangonsen.vn`
* **CCCD ưu đãi Quảng Trị:** `045095001234`
* **Danh sách 08 mã đơn định danh sẵn có:**
  * `ORD-VIP-CANMOD`: Vé Online chưa check-in, ngày đi còn **> 48h** $\rightarrow$ Kiểm thử đồng thời chức năng **Đổi vé** và **Hủy vé**.
  * `ORD-VIP-EXCH01`: Vé Online **đã đổi 1/1 lần**, ngày đi còn > 48h $\rightarrow$ Kiểm thử khóa nút Đổi vé, vẫn mở nút Hủy vé.
  * `ORD-VIP-LESS48`: Vé Online chưa check-in, ngày đi còn **< 48h** $\rightarrow$ Kiểm thử hệ thống khóa cả Đổi vé và Hủy vé.
  * `ORD-VIP-USED01`: Vé Online **đã check-in** (`USED`) $\rightarrow$ Kiểm thử cảnh báo chống quét lại mã QR.
  * `ORD-VIP-EXP001`: Vé Online **quá hạn check-in** (`EXPIRED`).
  * `ORD-VIP-CANC01`: Vé Online **đã hủy & hoàn tiền** (`Cancelled` / `VOID`).
  * `ORD-VIP-202701`: Vé Online đặt trước cho **tháng 01/2027** kết hợp đa gói dịch vụ.
  * `ORD-VIP-POS001`: Vé xuất trực tiếp **tại quầy POS** bằng tiền mặt.

### 6.3. Danh sách mã khuyến mãi (`Voucher`) mẫu
* `ONSEN10`: Giảm **10%** tổng hóa đơn *(Đang hoạt động — Active)*.
* `BANG50K`: Giảm trực tiếp **50.000 VNĐ** *(Đang hoạt động — Active)*.
* `DEMO99`: Giảm **99%** phục vụ kiểm thử thanh toán nhanh qua cổng VNPAY Sandbox *(Đang hoạt động — Active)*.
* `CHAOHE2026` / `LE2THANG9`: Các mã chiến dịch đã hết hiệu lực *(Inactive)*.

### 6.4. Thông tin thẻ kiểm thử cổng VNPAY Sandbox
* **Ngân hàng:** `NCB`
* **Số thẻ:** `9704198526191432198`
* **Tên chủ thẻ:** `NGUYEN VAN A`
* **Ngày phát hành:** `07/15`
* **Mã OTP xác thực:** `123456`

---

## 🌿 7. Quy trình Git & Nhóm thực hiện

### Cấu trúc phân nhánh GitHub (`04 nhánh`)
* `main` *(default)*: Nhánh gốc lưu trữ phiên bản Release Candidate ổn định.
* `feature/khach-hang`: Nhánh phát triển Phân hệ Khách hàng.
* `feature/nhan-vien-pos`: Nhánh phát triển Phân hệ Nhân viên lễ tân POS.
* `feature/admin`: Nhánh phát triển Phân hệ Quản trị viên Admin.

### Nhóm 34 — Đồ án Capstone 2
* **Giảng viên hướng dẫn (Sponsor):** TS. Võ Quang Trí
* **Thành viên thực hiện:**
  1. **Tô Ngọc Lan Anh** (`@LanAnh2208`) — *Project Manager & Dev Lead* (Phụ trách Phân hệ Khách hàng & Tích hợp hệ thống)
  2. **Trần Hà Thư** (`@tranhathu1303-code`) — *UI/UX Lead & QA Lead* (Phụ trách Phân hệ Lễ tân POS & Đảm bảo chất lượng)
  3. **Nguyễn Thị Thu Hiền** (`@thuhienqn1306-eng`) — *BA Lead & Data Lead* (Phụ trách Phân hệ Quản trị Admin & Thiết kế CSDL)