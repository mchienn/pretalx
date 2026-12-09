### IU-029 `can_delete_access_code`
`submission/domain/access_code.py:18-20` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `access_code.submissions.exists()` | tham số `access_code` | bool | mã đã được đề xuất nào dùng hay chưa |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Chưa đề xuất nào dùng mã | `True` |
| Đã có đề xuất dùng mã | `False` |
