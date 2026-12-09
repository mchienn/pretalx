### IU-006 `htmx_redirect`
`common/views/helpers.py:45-49` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `url` | tham số | str hoặc đối tượng có `__str__` | URL đích (tương đối hoặc tuyệt đối) |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Trả `HttpResponse` mã trạng thái `286`, header `HX-Redirect` = `str(url)`, thân rỗng |
