### IU-014 `delivery_html`
`mail/domain/render.py:175-195` · hàm · V(G) 3

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `mail.event` | tham số `mail` | `Event` hoặc `None` | có `mail_settings["signature"]`, `primary_color` |
| `event.mail_settings["signature"]` | thuộc tính sự kiện | str | có thể bắt đầu bằng `"-- "` (sau khi bỏ khoảng trắng) |
| `event.primary_color` | thuộc tính sự kiện | str | mã màu hoặc rỗng |
| `mail.locale` | tham số `mail` | str hoặc `None` | ngôn ngữ RTL (`ar`, `he`, …) hoặc không |
| `mail.subject` | tham số `mail` | str | |
| kết quả `delivery_html_body(mail)` | hàm phụ thuộc (stub) | str | thân HTML |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Trả chuỗi HTML render từ template `mail/mailwrapper.html` với ngữ cảnh `body, event, color, locale, rtl, subject, signature` |
| `event` là `None` | `signature = None`; `color = settings.DEFAULT_EVENT_PRIMARY_COLOR` |
| Chữ ký bắt đầu bằng `"-- "` | Bỏ tiền tố `"-- "` và khoảng trắng hai đầu |
| Chữ ký không có tiền tố | Giữ nguyên |
| `primary_color` rỗng | Dùng `settings.DEFAULT_EVENT_PRIMARY_COLOR` |
| `mail.locale` thuộc `settings.LANGUAGES_BIDI` | `rtl = True`; ngược lại `False` |
