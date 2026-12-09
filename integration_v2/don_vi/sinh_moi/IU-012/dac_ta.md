### IU-012 `save_draft`
`mail/domain/queue.py:25-59` · hàm · V(G) 9

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `mail` | tham số | `QueuedMail` chưa lưu | có `subject`, `to`, `attachments`, `save()`, `to_speakers`, `submissions` |
| `to` | tham số keyword | str hoặc `None` | địa chỉ nhận dạng chuỗi; `None` → giữ `mail.to` |
| `to_speakers` | tham số keyword | iterable `SpeakerProfile` hoặc `None` | mỗi speaker có `effective_email` (có/rỗng), `code`, `log_action()` |
| `submissions` | tham số keyword | iterable hoặc `None` | đề xuất gắn với mail |
| `attachments` | tham số keyword | list hoặc `None` | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Speaker không có `effective_email` | Speaker ghi nhật ký `"pretalx.mail.skipped"` (orga=True, data `{"subject": str(mail.subject)}`), ghi cảnh báo log và bị loại khỏi danh sách nhận |
| `to` khác `None` | `mail.to = to` |
| Không còn người nhận (`mail.to` rỗng và không còn speaker) | Trả `None`, không lưu mail |
| `attachments` khác `None` | `mail.attachments = attachments` |
| Có người nhận | `mail.save(force_insert=True)`; trả chính `mail` |
| Còn speaker hợp lệ | `mail.to_speakers.add(*speakers)` |
| `submissions` khác rỗng | `mail.submissions.add(*submissions)` |
