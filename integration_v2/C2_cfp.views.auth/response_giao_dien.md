# Kết quả lập đặc tả giao diện — C2 (I5)

## Phạm vi đã rà soát

Đã đối chiếu mười một chỗ nối trong `cay.txt` với chữ ký và phần thân hàm hiện tại
của tám module thuộc cụm C2:

| ID | Chỗ nối | Hợp đồng chính đã ghi |
|---|---|---|
| C2-IF-01 | `VerifyView.get_success_url → build_login_redirect_url` | Tạo URL login kèm `?next=` khi user đang đăng nhập khác user xác minh |
| C2-IF-02 | `RecoverView.form_valid → change_password_after_reset` | `bool`; thành công chuyển hướng login + message success, thất bại gọi `token_invalid()` |
| C2-IF-03 | `get_login_redirect → is_htmx` | `bool`; nhánh HTMX hay redirect 302 thường |
| C2-IF-04 | `get_login_redirect → get_htmx_current_url` | `str | None`; ghi đè `next_url` khi hợp lệ, giữ nguyên khi `None`/khác host |
| C2-IF-05 | `get_login_redirect → htmx_redirect` | `HttpResponse(status=286)` với header `HX-Redirect` |
| C2-IF-06 | `deactivate_user → delete_user.send` | Signal `delete_user`; ẩn danh hóa tại chỗ không xóa DB nên hợp đồng yêu cầu `db_delete=False` |
| C2-IF-07 | `shred_user → UserDeletionError` | Ném ngoại lệ khi user còn submission/answer/team; không xóa DB |
| C2-IF-08 | `shred_user → actions_by` | Trả `QuerySet[ActivityLog]` để caller `.update(person=None)` trước khi xóa user |
| C2-IF-09 | `shred_user → delete_user.send` | Signal `delete_user` với `db_delete=True` ngay trước `user.delete()` |
| C2-IF-10 | `reset_password → send_system_mail` | Gửi mail khôi phục qua `send_transient(force_global_backend=True)`; lỗi broker được nuốt, `to` rỗng ném `ValueError` |
| C2-IF-11 | `change_password → send_system_mail` | Gửi mail xác nhận đổi mật khẩu qua `send_transient(force_global_backend=True)` |

## Quyết định và điểm cần chú ý

- **Phát hiện xung đột giao diện tại C2-IF-06 (`deactivate_user → delete_user.send`):**
  Docstring của `person/signals.py` quy định rõ `delete_user` phát cho cả
  deactivated lẫn shredded, và `db_delete` chỉ dành cho trường hợp đối tượng `User`
  sắp bị xóa khỏi CSDL (khi đó receiver phải xóa các khóa ngoại trỏ tới `User`).
  Tuy nhiên `deactivate_user` (L101) truyền `db_delete=True` dù chỉ cập nhật
  `is_active=False` và không xóa bản ghi `User`. Cần giữ nguyên EO theo đặc tả
  giao diện (`db_delete is False`) ở I6 để kiểm chứng và ghi nhận đúng Fail nếu
  xảy ra ở I7.
- **Stub ngoài cụm:** các phụ thuộc của `mail.domain.send` sang `mail.domain.render`,
  `mail.domain.smtp`, `mail.tasks` và `mail.signals` nằm ngoài C2 nên được stub
  theo `stubs_C2.py` (không gọi Celery broker thật).
- **CSDL test:** `User`, `Event`, `Submission`, `Team`, `ActivityLog` chạy trên
  CSDL test của Django để kiểm chứng hiệu ứng phụ thực tế của `shred_user`,
  `deactivate_user`, `reset_password` và `change_password_after_reset`.

## Trạng thái

- Hoàn tất tài liệu đặc tả I5: `dac_ta_giao_dien.md`.
- Chưa có kết quả chạy I7 tại thời điểm lập đặc tả.
