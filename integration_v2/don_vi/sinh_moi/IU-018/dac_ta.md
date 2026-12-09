### IU-018 `deliver_persisted`
`mail/domain/smtp.py:241-274` · hàm · V(G) 4

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `mail.to` | tham số `mail` | str hoặc rỗng | danh sách địa chỉ phân tách bằng dấu phẩy |
| `mail.to_speakers.select_related("user")` | tham số `mail` | iterable speaker | mỗi speaker có `effective_email` (có/rỗng) và `code` |
| `mail.reply_to`, `mail.cc`, `mail.bcc` | tham số `mail` | str hoặc rỗng | |
| `mail.event`, `mail.prefixed_subject`, `mail.attachments`, `mail.pk` | tham số `mail` | | |
| `delivery_text`, `delivery_html`, `deliver_payload` | hàm phụ thuộc (stub) | | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Có ít nhất 1 người nhận (từ `to` hoặc speaker có email) | Gọi `deliver_payload(event, to=recipients, subject=prefixed_subject, body=delivery_text(mail), html=delivery_html(mail), reply_to, cc, bcc, attachments)`; trả `None` |
| Speaker không có email | Bỏ qua speaker đó, ghi cảnh báo log |
| Không có người nhận nào | Ném `SendMailException("No reachable recipients for mail {pk}: …")`, không gọi `deliver_payload` |
| `reply_to`/`cc`/`bcc` rỗng | Truyền `[]` |
