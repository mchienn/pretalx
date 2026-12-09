### IU-017 `send_system_mail`
`mail/domain/send.py:156-190` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `subject`, `text` | tham số keyword | str | mẫu tiêu đề / nội dung |
| `to` | tham số keyword | str | địa chỉ nhận |
| `event`, `locale`, `context_kwargs`, `safe_extra_context` | tham số keyword | tuỳ chọn | |
| `render_to_mail`, `send_transient` | hàm phụ thuộc (stub) | | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Gọi `render_to_mail(subject_template=subject, text_template=text, event, locale, context_kwargs, safe_extra_context)`; gán `mail.to = to`; gọi `send_transient(mail, force_global_backend=True)`; trả `None` |
| `render_to_mail` ném lỗi | Lỗi được truyền ra, không gọi `send_transient` |
