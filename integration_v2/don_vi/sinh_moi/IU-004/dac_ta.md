### IU-004 `render_markdown_abslinks`
`common/templatetags/rich_text.py:352-355` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `text` | tham số | str | văn bản markdown; có thể chứa liên kết, URL trần hoặc rỗng |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Trả `render_markdown(text, cleaner=abslink_cleaner())` |
| `text` chứa liên kết `http(s)://…` | Thẻ `<a>` giữ nguyên URL tuyệt đối (không đổi thành liên kết chuyển hướng an toàn `/redirect/`) |
| `text` rỗng | Trả chuỗi rỗng |
| `text` chứa thẻ nguy hiểm (`<script>`) | Thẻ bị loại/escape |
