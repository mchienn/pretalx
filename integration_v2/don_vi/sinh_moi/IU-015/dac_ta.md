### IU-015 `delivery_html_body`
`mail/domain/render.py:151-172` · hàm · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `mail.text_html` | tham số `mail` | str hoặc `None` | HTML đã render sẵn; có thể là chuỗi rỗng |
| `mail.text` | tham số `mail` | str | văn bản markdown dự phòng |
| kết quả `render_markdown_abslinks(text)` | hàm phụ thuộc (stub) | str | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| `mail.text_html is not None` (kể cả chuỗi rỗng) | Trả `mark_safe(mail.text_html)` (kiểu `SafeString`), không gọi `render_markdown_abslinks` |
| `mail.text_html is None` | Trả `render_markdown_abslinks(mail.text)` |
