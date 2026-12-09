### IU-024 `change_password_after_reset`
`person/domain/user.py:197-211` · hàm · V(G) 3

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `token` | tham số | str hoặc `None` | token khôi phục; rỗng/None là không hợp lệ |
| `new_password` | tham số | str | |
| kết quả truy vấn `User.objects.select_for_update(...).filter(pw_reset_token=token, pw_reset_time__gte=now()-1 ngày).first()` | CSDL (stub) | `User` hoặc `None` | token còn hạn trong 1 ngày |
| `change_password` | hàm phụ thuộc (stub) | | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| `token` rỗng hoặc `None` | Trả `False`, không truy vấn người dùng |
| Không tìm thấy người dùng có token còn hạn | Trả `False`, không đổi mật khẩu |
| Tìm thấy người dùng | Gọi `change_password(user, new_password)`; trả `True` |
| Luôn khi có token | Mốc hạn là `now() - 1 ngày` (`pw_reset_time__gte`) |
