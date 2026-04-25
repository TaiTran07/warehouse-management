# WarehousePro - Website quản lý kho hàng xuất nhập tồn bằng Django

Đây là project web quản lý kho hàng viết bằng **Python Django**, có thể chạy local ngay sau khi cài thư viện và migrate database. Kiến trúc được chia app rõ ràng để dễ mở rộng về sau.

## Tính năng đã hoàn thành

- Đăng ký, đăng nhập, đăng xuất, đổi mật khẩu, hồ sơ người dùng
- Phân quyền theo vai trò: Super Admin, Admin, Quản lý kho, Nhân viên, Người dùng thường
- Dashboard tổng quan với thẻ thống kê, biểu đồ nhập/xuất 7 ngày, cảnh báo tồn kho thấp, cảnh báo sắp hết hạn, hoạt động gần đây
- Quản lý sản phẩm: thêm / sửa / xem chi tiết / xóa mềm, upload ảnh sản phẩm
- Quản lý danh mục liên quan: danh mục, đơn vị tính, thương hiệu, kho, vị trí lưu trữ, nhà cung cấp, khách hàng
- Phiếu nhập kho nhiều dòng, tự động cộng tồn khi xác nhận
- Phiếu xuất kho nhiều dòng, chặn xuất âm kho, tự động trừ tồn khi xác nhận
- Theo dõi lô hàng / hạn sử dụng, cảnh báo sắp hết hạn
- Tồn kho theo từng kho
- Nhật ký kho (Stock Movement)
- Phiếu kiểm kê và điều chỉnh tồn kho
- Nhật ký hoạt động cơ bản
- Báo cáo nhập kho / xuất kho / tồn kho / sắp hết / sắp hết hạn / top tồn nhiều
- Xuất báo cáo ra **XLSX**
- Dữ liệu mẫu thực tế để xem ngay sau khi seed

## Lưu ý phạm vi hiện tại

- Password reset đã có luồng chuẩn của Django. Mặc định dev dùng **console email backend**, nên link reset sẽ in trong terminal. Khi triển khai production chỉ cần cấu hình SMTP thật.
- Database mặc định là **SQLite** để test nhanh.
- Hiện tại chưa tích hợp PDF render chuyên dụng. Xuất báo cáo đang dùng XLSX, còn phiếu có thể in bằng trình duyệt.
- Chỉnh sửa phiếu sau khi đã xác nhận chưa được mở để tránh sai lệch tồn kho. Cách an toàn là tạo phiếu điều chỉnh / kiểm kê mới.

## Yêu cầu cài đặt

- Python 3.11+
- pip

## Cách chạy project local

### 1) Tạo môi trường ảo

**Windows (PowerShell):**
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Cài thư viện

```bash
pip install -r requirements.txt
```

### 3) Tạo file môi trường

```bash
copy .env.example .env
```

hoặc macOS/Linux:

```bash
cp .env.example .env
```

### 4) Tạo migration

```bash
python manage.py makemigrations accounts core catalog inventory reports
```

### 5) Migrate database

```bash
python manage.py migrate
```

### 6) Tạo dữ liệu mẫu

```bash
python manage.py seed_demo_data
```

### 7) Chạy server

```bash
python manage.py runserver
```

### 8) Truy cập

- Trang web: http://127.0.0.1:8000/
- Django admin: http://127.0.0.1:8000/admin/

## Tài khoản mẫu

- Super Admin: `admin / admin123`
- Quản lý kho: `manager / manager123`
- Nhân viên: `staff / staff123`
- Người dùng thường: `userdemo / user12345`

## Cấu trúc thư mục

```text
warehouse_management/
├── apps/
│   ├── accounts/
│   ├── catalog/
│   ├── core/
│   ├── inventory/
│   └── reports/
├── config/
├── media/
├── static/
├── templates/
├── .env.example
├── manage.py
├── README.md
└── requirements.txt
```

## Đổi sang PostgreSQL/MySQL sau này

Hiện project đang mặc định parse `DATABASE_URL` cho SQLite để dev nhanh. Khi muốn lên production:

1. Cài driver tương ứng:
   - PostgreSQL: `psycopg[binary]`
   - MySQL: `mysqlclient` hoặc `PyMySQL`
2. Mở `config/settings.py`
3. Thay phần `DATABASES` bằng cấu hình engine tương ứng
4. Cập nhật biến môi trường production

## Cấu hình production nên làm thêm

- `DEBUG=False`
- Đổi `SECRET_KEY`
- Đặt `ALLOWED_HOSTS` đúng domain
- Chuyển sang PostgreSQL/MySQL
- Cấu hình SMTP thật
- Dùng Nginx + Gunicorn/uWSGI
- Chạy `python manage.py collectstatic`
- Backup database định kỳ
