### IU-026 `reset_password`
`person/domain/user.py:150-174` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `user` | tham số | `User` | có `email`, `locale`, `save()`, `log_action()` |
| `event` | tham số keyword | `Event` hoặc `None` | |
| `orga` | tham số keyword | bool | URL khôi phục thuộc trang orga |
| `log_actor` | tham số keyword | `User` hoặc `None` | người tổ chức thực hiện thay |
| `mail_text` | tham số keyword | str hoặc `None` | `None`/rỗng → dùng `PASSWORD_RESET_TEXT` |
| `get_password_reset_url`, `send_system_mail` | hàm phụ thuộc (stub) | | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | `pw_reset_token` = chuỗi ngẫu nhiên 32 ký tự; `pw_reset_time = now()`; `user.save(update_fields=["pw_reset_token", "pw_reset_time"])` |
| Luôn | Gọi `send_system_mail(subject=PASSWORD_RESET_SUBJECT, text=mail_text or PASSWORD_RESET_TEXT, to=user.email, event, locale=user.locale, safe_extra_context={"url": get_password_reset_url(user, event=event, orga=orga)}, context_kwargs={"user": user})` |
| Luôn | `user.log_action(action="pretalx.user.password.reset", person=log_actor, orga=bool(log_actor))` |
