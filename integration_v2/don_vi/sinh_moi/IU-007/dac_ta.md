### IU-007 `is_htmx`
`common/views/helpers.py:27-28` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `request.headers["HX-Request"]` | tham số `request` | str hoặc không có | `"true"`, chuỗi rỗng, hoặc không có header |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Header `HX-Request` có và khác rỗng | `True` |
| Header `HX-Request` rỗng hoặc không có | `False` |
