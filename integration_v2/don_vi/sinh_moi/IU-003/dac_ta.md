### IU-003 `render_mail_body`
`common/templatetags/rich_text.py:358-366` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `text` | tham số | str | nội dung mail đã thay placeholder (markdown); có thể rỗng |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Trả `render_markdown(text, cleaner=mail_body_cleaner())`: HTML đã làm sạch, markdown được chuyển thành thẻ HTML |
| `text` rỗng | Trả chuỗi rỗng |
| `text` chứa thẻ nguy hiểm (`<script>`) | Thẻ bị loại/escape, không xuất hiện thẻ `<script>` trong kết quả |
