### IU-013 `build_trusted_mail`
`mail/domain/render.py:105-116` · hàm · V(G) 1

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `event` | tham số keyword | `Event` hoặc `None` | |
| `to` | tham số keyword | str hoặc `None` | |
| `subject` | tham số keyword | str | độ dài 0..n; > 200 ký tự bị cắt |
| `text` | tham số keyword | str | nội dung do ban tổ chức soạn |
| `locale` | tham số keyword | str hoặc `None` | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Trả `QueuedMail` chưa lưu với `event`, `to`, `locale` như đầu vào; `subject = mark_safe(truncate_subject(subject))`; `text = mark_safe(text)` (kiểu `SafeString`); `text_html` để `None` |
| `len(subject) ≤ 200` | `subject` giữ nguyên |
| `len(subject) > 200` | `subject` = 198 ký tự đầu + `"…"` (199 ký tự) |
