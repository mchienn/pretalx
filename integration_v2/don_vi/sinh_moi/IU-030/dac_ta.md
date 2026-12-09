### IU-030 `redeem_access_code`
`submission/domain/access_code.py:23-36` · hàm · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `access_code` | tham số | `SubmitterAccessCode` | có `pk`, `refresh_from_db()` |
| bản ghi khoá `select_for_update().filter(pk=…).first()` | CSDL (stub) | `SubmitterAccessCode` hoặc `None` | |
| `locked.redemptions_valid` | thuộc tính bản ghi khoá | bool | còn lượt dùng hay không |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Không tìm thấy bản ghi khoá, hoặc hết lượt dùng | Ném `SubmissionError("This access code can no longer be used.")`, không tăng số lần dùng |
| Còn lượt | Tăng `redeemed` thêm 1 bằng `update(redeemed=F("redeemed") + 1)`; gọi `access_code.refresh_from_db(fields=["redeemed"])`; trả `None` |
