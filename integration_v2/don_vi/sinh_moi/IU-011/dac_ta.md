### IU-011 `get_mail_context`
`mail/domain/context.py:85-121` · hàm · V(G) 9

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `safe_extra_context` | tham số keyword | dict hoặc `None` | giá trị phải là `SafeString`, `EmailAlternativeString`, `UrlString` hoặc số; giá trị khác bị `_validate_safe_extra_context` từ chối bằng `TypeError` |
| `**kwargs` | tham số keyword | đối tượng hoặc `None` | `event`, `submission`, `slot`, `user`, …; giá trị `None` bị bỏ |
| `kwargs["submission"].slot` | thuộc tính | `TalkSlot` hoặc `None` | slot có/không có `start` và `room` |
| kết quả `recipient_account(user)` | hàm phụ thuộc (stub) | đối tượng hoặc `None` | `None` → người nhận không có tài khoản |
| phản hồi tín hiệu `register_mail_placeholders` | tín hiệu (stub) | danh sách `(receiver, placeholder hoặc list/tuple)` | placeholder có `identifier`, `required_context`, `account_required` |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Trả `MailContext(context_args=kwargs_đã_lọc, placeholders=registered, values=values)` |
| `safe_extra_context` chứa `UrlString` | Giá trị được thay bằng `mark_safe(value.full())` |
| `safe_extra_context` có | Các khoá được gộp vào `values` |
| Có `submission`, không có `slot`, và slot có `start` và `room` | `kwargs["slot"]` = slot của submission |
| Placeholder đủ `required_context` | Được đưa vào `registered` |
| Placeholder `account_required` và `user` không có tài khoản | Không đăng ký; `values[identifier] = ""` |
| Placeholder thiếu ngữ cảnh bắt buộc | Bị bỏ qua |
| `safe_extra_context` chứa giá trị không an toàn (vd str thường) | Ném `TypeError("safe_extra_context[...] must be a SafeString …")` |
