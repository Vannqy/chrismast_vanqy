# Cây thư Giáng sinh

## Cài đặt
1. Tạo project tại supabase.com.
2. SQL Editor: chạy `supabase.sql`, rồi chạy `thu_cu.sql` (3 lá cũ).
3. Lấy Project URL và secret key (hoặc `service_role`) trong Project Settings. Tuyệt đối không dùng publishable/anon key, không đưa key lên GitHub.
4. Streamlit Cloud > app > Settings > Secrets:

```toml
SUPABASE_URL = "https://xxxx.supabase.co"
SUPABASE_KEY = "sb_secret_..."
```

Chạy trên máy: đặt hai dòng trên vào `.streamlit/secrets.toml`, rồi `pip install -r requirements.txt` và `streamlit run app.py` (Python 3.11+).

## Quản lý
- Thêm người: thêm một dòng vào `names.txt` (đầy đủ họ tên).
- Xoá thư xấu: Supabase > Table Editor > letters. Xoá xong hộp thư có chỗ lại.
- Đổi giờ mở thư: `OPEN_AT` trong `app.py`.

## Quy tắc
- Đến 18h 24/12: chỉ gửi. Từ 18h: chỉ đọc.
- Mỗi người nhận tối đa 10 lá (tính cả thư cũ).
- Mỗi phiên gửi tối đa 1 lá cho mỗi tên. Tải lại trang là phiên mới.
- Ai gõ đúng họ tên đều đọc được thư của người đó.
