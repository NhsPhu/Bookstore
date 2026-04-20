# 📚 Bookstore Pro Manager

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![GUI Framework](https://img.shields.io/badge/UI-CustomTkinter-blueviolet)](https://github.com/TomSchimansky/CustomTkinter)
[![Database](https://img.shields.io/badge/Database-MySQL-orange)](https://www.mysql.com/)

**Bookstore Pro Manager** là một hệ thống quản lý nhà sách toàn diện dành cho máy tính để bàn (Desktop App). Ứng dụng được thiết kế để số hóa quy trình vận hành từ khâu nhập kho, quản lý nhân sự đến bán hàng tại quầy (POS) và báo cáo doanh thu.

---

## ✨ Tính năng chính theo Vai trò

Hệ thống phân quyền thông minh dựa trên 3 nhóm người dùng:

### 🔑 Quản trị viên (Admin)
- **Quản lý nhân sự**: Cấp quyền, quản lý tài khoản nhân viên (Thu ngân, Kho).
- **Phân tích Dashboard**: Xem báo cáo doanh thu theo ngày, biểu đồ sản phẩm bán chạy.
- **Cấu hình hệ thống**: Thiết lập danh mục sách, nhà cung cấp và cấu hình giá.

### 📦 Nhân viên Kho (Warehouse)
- **Quản lý tồn kho**: Theo dõi số lượng sách thời gian thực, cảnh báo hàng sắp hết.
- **Nhập hàng**: Tạo phiếu nhập kho, quản lý giá vốn và đối chiếu với Nhà cung cấp.
- **Log Giao dịch**: Lưu vết lịch sử xuất/nhập kho chi tiết (Inventory Logs).

### 🛒 Nhân viên Thu ngân (Cashier)
- **Hệ thống POS**: Giao diện bán hàng hiện đại, quét SKU, tính toán chiết khấu và in hóa đơn.
- **Quản lý CRM**: Lưu trữ thông tin khách hàng, tích điểm tự động và phân hạng thành viên (Vàng, Bạc, VIP).
- **Tra cứu nhanh**: Tìm kiếm sách theo tên hoặc mã vạch ngay lập tức.

---

## 🛠️ Công nghệ sử dụng

| Thành phần | Công nghệ |
| :--- | :--- |
| **Ngôn ngữ** | Python 3.10+ |
| **Giao diện (GUI)** | CustomTkinter (Modern look & Dark Mode support) |
| **Cơ sở dữ liệu** | MySQL Server |
| **Thư viện DB** | `mysql-connector-python` |
| **Bảo mật** | Mã hóa mật khẩu SHA-256 |
| **Quản lý biến** | `python-dotenv` |

---

## 📁 Cấu trúc dự án

```text
Application Book/
├── main.py                 # Điểm khởi chạy ứng dụng
├── config/                 # Cấu hình hệ thống & Giao diện
│   └── settings.py
├── database/               # Tầng xử lý dữ liệu
│   └── db_manager.py       # Kết nối MySQL & Xử lý Query
├── views/                  # Tầng giao diện (Tabs & Windows)
│   ├── pos_tab.py          # Module Bán hàng
│   ├── warehouse_tab.py    # Module Kho hàng
│   ├── report_tab.py       # Module Báo cáo
│   └── ...
├── utils/                  # Các hàm hỗ trợ (Style, Validator)
├── Data.sql                # File dump dữ liệu mẫu
└── .env                    # Biến môi trường (DB Host, User, Pass)
```

---

## 🚀 Hướng dẫn cài đặt

### 1. Yêu cầu hệ thống
- Đã cài đặt **Python 3.9+**
- Đã có **MySQL Server** (XAMPP, Laragon hoặc MySQL Installer)

### 2. Cài đặt thư viện
Mở terminal tại thư mục dự án và chạy:
```bash
pip install customtkinter mysql-connector-python python-dotenv
```

### 3. Cấu hình Database
1. Tạo một Database mới trong MySQL (Vd: `bookstore_pro`).
2. Tạo tệp `.env` tại thư mục gốc với nội dung:
```env
DB_HOST=localhost
DB_USER=root
DB_PASS=your_password
DB_NAME=bookstore_pro
```
3. Chương trình sẽ tự động khởi tạo bảng (Schema) và dữ liệu mẫu Admin khi chạy lần đầu.

### 4. Khởi chạy
```bash
python main.py
```
**Tài khoản đăng nhập mặc định:**
- **Username:** `admin`
- **Password:** `123456`

---

## 📸 Hình ảnh minh họa
*(Bạn có thể chụp ảnh màn hình và lưu vào thư mục `assets/` sau đó thay đường dẫn tại đây)*
- Giao diện Dashboard: `![Dashboard](assets/dashboard.png)`
- Giao diện POS: `![POS](assets/pos.png)`

---

## 📬 Liên hệ
- **Tác giả:** NhsPhu
- **GitHub:** [https://github.com/NhsPhu/Bookstore](https://github.com/NhsPhu/Bookstore)
- **Phiên bản:** 2.1.0-pro

---
*⭐ Nếu dự án này có ích cho bạn, hãy tặng nó một dấu sao nhé!*
