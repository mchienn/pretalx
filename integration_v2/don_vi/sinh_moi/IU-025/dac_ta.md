### IU-025 `deactivate_user`
`person/domain/user.py:49-101` · hàm · V(G) 4

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `user` | tham số | `User` | có `profiles`, `teams`, `set_unusable_password()`, `delete_files()`, `save()` |
| kết quả `User.objects.filter(email__iexact=…).exists()` | CSDL (stub) | bool | email ngẫu nhiên đã tồn tại hay chưa |
| các `Answer` chứa dữ liệu cá nhân của người dùng | CSDL (stub) | 0..n | |
| `user.teams.all()` | CSDL (stub) | 0..n đội | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | `email = "deleted_user_<12 ký tự ngẫu nhiên>@localhost"`; nếu trùng thì sinh lại đến khi không trùng |
| Luôn | `name = "Deleted User"`, `is_active = is_superuser = is_administrator = False`, `locale = "en"`, `timezone = "UTC"`, token/mốc khôi phục, `pending_email`, `pending_email_sent`, `profile_picture` về `None`, `email_verification_state = UNVERIFIED`; mật khẩu không dùng được; xoá tệp; `user.save()` |
| Luôn | Các trường hồ sơ speaker (trừ `id, created, updated, user, event, code, guid, origin, has_arrived`) được đặt về giá trị mặc định |
| Có câu trả lời chứa dữ liệu cá nhân | Xoá từng câu trả lời |
| Có đội | Gỡ người dùng khỏi từng đội |
| Luôn | Phát tín hiệu `delete_user` với `user=user, db_delete=True` |
