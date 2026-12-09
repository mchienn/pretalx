### IU-023 `change_password`
`person/domain/user.py:177-194` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `user` | tham số | `User` | có `set_password()`, `save()`, `email`, `locale`, `log_action()` |
| `new_password` | tham số | str | mật khẩu mới |
| `send_system_mail` | hàm phụ thuộc (stub) | | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | `user.set_password(new_password)`; `pw_reset_token = None`; `pw_reset_time = None`; `user.save(update_fields=["password", "pw_reset_token", "pw_reset_time"])` |
| Luôn | Gọi `send_system_mail(subject=PASSWORD_CHANGED_SUBJECT, text=PASSWORD_CHANGED_TEXT, to=user.email, locale=user.locale, context_kwargs={"user": user})` |
| Luôn | Ghi nhật ký `user.log_action("pretalx.user.password.update")` sau khi gửi mail |
| `send_system_mail` ném lỗi | Lỗi được truyền ra, không ghi nhật ký |
