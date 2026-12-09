# Bộ ca kiểm thử tích hợp — C2 (I6)

**Trạng thái:** I6 thiết kế xong; I7 chạy 87 ca, trong đó 86 pass và 1 fail; phủ đủ 11/11 chỗ nối.
RO/Result từng ca thực tế nằm trong `bo_test_tich_hop.csv`.
**Driver:** `kiemthu_tests/Integration_v2/test_C2_cfp_views_auth.py`.

## Quy tắc thực thi

- Tham số `step` lặp ca ở từng trạng thái lắp từ bước áp dụng đầu tiên tới bước 7,
  đảm bảo kiểm thử hồi quy sau mỗi lần lắp module thật mới.
- Các alias nội bộ chưa lắp được stub tại module gọi theo `stubs_C2.py`. Từ bước 1
  đến bước 7 lần lượt chạy thật `common.views.redirect`, `person.domain.user`,
  `common.domain.queries.log`, `common.exceptions`, `common.views.helpers`,
  `mail.domain.send`, `person.signals`.
- Module nền và CSDL test (`@pytest.mark.django_db`) dùng bản thật cho `Event`,
  `User`, `Submission`, `SpeakerProfile`, `Team`, `ActivityLog`.
- Phụ thuộc ngoài cụm của `mail.domain.send` (`render_to_mail`, `assert_rendered`,
  `delivery_text`, `delivery_html`, `to_recipients`, `mail_tasks`) được stub để
  cô lập lỗi trong C2 và không gửi thư / gọi broker thật.
- Ảnh trạng thái từng bước lắp: `cum_C2_buoc_0.svg` đến `cum_C2_buoc_7.svg`.

## Ma trận ca

| ID mẫu | Bước chạy | Chỗ nối | Nhóm | Precondition / Input | EO | RO / Result |
|---|---|---|---|---|---|---|
| `C2-Bk-L-01` | 0–7 | `VerifyView.get_success_url → build_login_redirect_url` | L, G-TS | User đang đăng nhập khác user xác minh; session có `verification_next` | Trả URL login kèm `?next=` được mã hóa; không xóa `verification_next` | Pass; xem CSV |
| `C2-Bk-G-KQ-01` | 0–7 | `VerifyView.get_success_url → build_login_redirect_url` | G-KQ | User đang đăng nhập trùng user xác minh; session có `verification_next` | Pop và trả `verification_next`; không gọi `build_login_redirect_url` | Pass; xem CSV |
| `C2-Bk-L-02` | 0–7 | `RecoverView.form_valid → change_password_after_reset` | L, G-HU | Token khôi phục hợp lệ còn hạn (< 1 ngày) | Cập nhật mật khẩu, xóa token, ghi success message, redirect 302 tới `cfp:event.login` | Pass; xem CSV |
| `C2-Bk-G-KQ-02` | 0–7 | `RecoverView.form_valid → change_password_after_reset` | G-KQ | Token hết hạn (> 1 ngày) | `change_password_after_reset` trả `False`; ghi error message, redirect 302 tới `cfp:event.reset`, giữ nguyên mật khẩu | Pass; xem CSV |
| `C2-Bk-G-TS-01` | 1–7 | `get_login_redirect → is_htmx; get_htmx_current_url; htmx_redirect` | L, G-TS | Request thường (không có `HX-Request`), có `?next=` và `tab=profile` | Redirect 302 tới login URL giữ `next` và `tab=profile`; không gọi helper HTMX | Pass; xem CSV |
| `C2-Bk-G-TS-02` | 1–7 | `get_login_redirect → is_htmx; get_htmx_current_url; htmx_redirect` | G-TS | Request HTMX với `HX-Current-URL` cùng host hợp lệ | Trả `HttpResponse(286)` với `HX-Redirect` dùng `HX-Current-URL` làm `next` và bỏ query fragment | Pass; xem CSV |
| `C2-Bk-G-KQ-03` | 5–7 | `get_login_redirect → is_htmx; get_htmx_current_url; htmx_redirect` | G-KQ | Request HTMX với `HX-Current-URL` khác host (`https://evil.example/phish`) | `get_htmx_current_url` trả `None`; giữ path & query của request và trả 286 `HX-Redirect` | Pass; xem CSV |
| `C2-Bk-G-HU-01` | 2–7 | `shred_user → actions_by; delete_user.send` | L, G-HU | User không có submission/team/answer; có `ActivityLog` trỏ `person=user` | `actions_by(user).update(person=None)` giữ log với `person=None`; phát `delete_user` (`db_delete=True`); xóa `User` | Pass; xem CSV |
| `C2-Bk-G-KQ-04` | 2–7 | `shred_user → UserDeletionError` | G-KQ | User có submission trong event | Ném `UserDeletionError` chứa `user.email`; giữ nguyên `User`; không gọi `actions_by`/`delete_user` | Pass; xem CSV |
| `C2-Bk-G-KQ-05` | 7 | `shred_user → delete_user.send` | G-KQ | Receiver thật của `delete_user` ném `RuntimeError` | Ngoại lệ lan ra và rollback giao dịch; `User` vẫn tồn tại trong CSDL | Pass; xem CSV |
| `C2-Bk-G-HU-04` | 2–7 | `deactivate_user → delete_user.send` | L, G-HU | User đang hoạt động và thuộc một team | Ẩn danh hóa tại chỗ (`is_active=False`, giữ bản ghi `User`, gỡ khỏi team) và phát `delete_user` | Pass; xem CSV |
| `C2-Bk-G-TS-03` | 7 | `deactivate_user → delete_user.send` | G-TS | Receiver thật kiểm tra hợp đồng `person/signals.py` khi `deactivate_user` không xóa DB | `User` còn trong CSDL và receiver nhận `db_delete=False` | Fail ở bước 7: `deactivate_user` truyền `db_delete=True`; xem cột Phân tích trong CSV |
| `C2-Bk-G-HU-02` | 2–7 | `reset_password → send_system_mail` | L, G-HU | User có email hợp lệ; gọi `reset_password(user, event=event)` | Sinh token 32 ký tự, gửi mail qua global backend (`event_id=None`), ghi log `pretalx.user.password.reset` | Pass; xem CSV |
| `C2-Bk-G-KQ-06` | 6–7 | `reset_password → send_system_mail` | G-KQ | `task_send_transient.apply_async` ném `OSError` | `send_transient` nuốt `OSError`; token và log reset vẫn được lưu | Pass; xem CSV |
| `C2-Bk-G-KQ-07` | 6–7 | `reset_password → send_system_mail` | G-KQ | `user.email == ""` | `send_transient` ném `ValueError`; rollback không lưu `pw_reset_token` | Pass; xem CSV |
| `C2-Bk-G-HU-03` | 2–7 | `change_password → send_system_mail` | L, G-HU | User có token reset cũ; gọi `change_password(user, new_password)` | Cập nhật hash mật khẩu, xóa token, gửi mail xác nhận (`event_id=None`), ghi log `pretalx.user.password.update` | Pass; xem CSV |
| `C2-Bk-G-KQ-08` | 6–7 | `change_password → send_system_mail` | G-KQ | `task_send_transient.apply_async` ném `OSError` | `send_transient` nuốt `OSError`; mật khẩu mới và log vẫn được lưu | Pass; xem CSV |

## Test đơn vị làm nền cho nhóm L

- `V2-227`: `test_V2_227_VerifyView_get_success_url.py`
- `IU-001`: `test_IU_001_RecoverView_form_valid.py`
- `IU-009`: `test_IU_009_get_login_redirect.py`
- `IU-023`: `test_IU_023_change_password.py`
- `IU-025`: `test_IU_025_deactivate_user.py`
- `IU-026`: `test_IU_026_reset_password.py`
- `IU-027`: `test_IU_027_shred_user.py`
