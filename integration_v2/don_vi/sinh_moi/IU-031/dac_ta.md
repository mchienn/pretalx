### IU-031 `send_access_code`
`submission/domain/access_code.py:56-79` · hàm · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `access_code` | tham số | `SubmitterAccessCode` | có `event`, `log_action()` |
| `user` | tham số keyword | `User` | người tổ chức gửi |
| `recipient` | tham số keyword | str | email người nhận |
| `subject`, `text` | tham số keyword | str | nội dung do ban tổ chức soạn |
| kết quả `speaker_by_email(event, recipient)` | hàm phụ thuộc (stub) | hồ sơ speaker hoặc `None` | |
| `build_trusted_mail`, `save_draft`, `send_draft` | hàm phụ thuộc (stub) | | |
| `mail.state` sau `refresh_from_db` | CSDL (stub) | `DRAFT`, `SENDING`, `SENT` | |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Có hồ sơ speaker khớp email | Mail dựng với `to=None`; `save_draft(mail, to_speakers=[speaker])` |
| Không có hồ sơ khớp | Mail dựng với `to=recipient`; `save_draft(mail, to_speakers=None)` |
| Luôn | `build_trusted_mail(event, to, subject, text, locale=get_language())`; `send_draft(mail, requestor=user)`; `mail.refresh_from_db(fields=["state"])` |
| Mail vẫn ở trạng thái `DRAFT` | Trả `False`, không ghi nhật ký |
| Mail đã chuyển trạng thái | Ghi nhật ký `"pretalx.access_code.send"` (person=user, orga=True, data `{"email": recipient}`); trả `True` |
