# Đặc tả giao diện — C2

Phạm vi: mười một lời gọi giữa module trong cây C2 (`cfp.views.auth`), theo
`cay.txt` và `thu_tu_lap.md`. Đây là hợp đồng quan sát được từ mã nguồn hiện tại;
chưa ghi Pass/Fail và chưa thay thế kết quả chạy kiểm thử ở I7. Module ngoài cụm
vẫn được xử lý theo cấu hình stub ở `stubs_C2.py`.

## Quy ước

- `event`, `user`, `submission`, `team`, `activity_log` là các đối tượng
  Django/model tương ứng; ở kiểm thử tích hợp dùng database test.
- Kiểm tra cả giá trị thông thường, giá trị rỗng/`None` và ngoại lệ nếu caller có
  thể nhận hoặc xử lý các kết quả đó.
- Mốc dòng là vị trí lời gọi trong mã nguồn tại thời điểm lập đặc tả.

## C2-IF-01 — `VerifyView.get_success_url → build_login_redirect_url` (L51)

**Bên gọi:** `VerifyView.get_success_url(self, user)` trong `cfp.views.auth`.

**Bên được gọi:** `build_login_redirect_url(event, return_path, *, fragment=None, orga=False, absolute=False, extra_params="") -> str` trong `common.views.redirect`.

**Dữ liệu truyền:** hai đối số vị trí `self.request.event` (đối tượng `Event`) và
`target` (chuỗi URL tương đối của `cfp:event.user.submissions`). Chỉ gọi khi
`self.request.user != user` (người dùng đang đăng nhập khác với người vừa xác minh
email).

**Kết quả và xử lý:** trả chuỗi `"{event.urls.login}?next={quote(target)}"`; caller
trả trực tiếp chuỗi này làm URL chuyển hướng. Khi `self.request.user == user`,
caller lấy và xóa `verification_next` khỏi session (hoặc dùng `target`) mà không
gọi `build_login_redirect_url`.

**Hiệu ứng cần quan sát:** nhánh khác user không xóa `verification_next` trong
session và trả URL login có `?next=` được mã hóa đúng.

## C2-IF-02 — `RecoverView.form_valid → change_password_after_reset` (L127)

**Bên gọi:** `RecoverView.form_valid(self, form)` trong `cfp.views.auth`.

**Bên được gọi:** `change_password_after_reset(token, new_password) -> bool` trong
`person.domain.user`.

**Dữ liệu truyền:** `self.kwargs.get("token")` (`str | None`) và
`form.cleaned_data["password"]` (`str`).

**Kết quả và xử lý:**

- `True` khi token tồn tại và còn hạn trong vòng 1 ngày: callee đã khóa dòng
  `User` bằng `select_for_update`, gọi `change_password(user, new_password)` (đặt
  mật khẩu mới, xóa `pw_reset_token`/`pw_reset_time`, gửi mail thông báo, ghi log).
  Caller thêm `messages.success` và chuyển hướng tới `cfp:event.login`.
- `False` khi token rỗng/`None`, không khớp user hoặc đã hết hạn (> 1 ngày):
  caller gọi `self.token_invalid()`, thêm `messages.error` và chuyển hướng tới
  `cfp:event.reset`.
- Ngoại lệ từ `change_password` / `send_system_mail` (ví dụ `ValueError` khi
  `user.email` rỗng) không bị caller bắt và làm rollback khối `transaction.atomic`.

**Hiệu ứng cần quan sát:** mật khẩu hash được cập nhật, `pw_reset_token` và
`pw_reset_time` bị xóa về `None` khi thành công; giữ nguyên DB khi thất bại.

## C2-IF-03 — `get_login_redirect → is_htmx` (L99)

**Bên gọi:** `get_login_redirect(request)` trong `common.views.redirect`.

**Bên được gọi:** `is_htmx(request) -> bool` trong `common.views.helpers`.

**Dữ liệu truyền:** `request` (`HttpRequest` có `headers`).

**Kết quả và xử lý:** trả `True` khi header `HX-Request` có giá trị khác rỗng,
`False` khi vắng mặt hoặc rỗng. Caller lưu vào biến `htmx`:

- Nếu `htmx` là `True`: gọi tiếp `get_htmx_current_url(request)` và ở cuối trả
  `htmx_redirect(login_url)`.
- Nếu `htmx` là `False`: bỏ qua `get_htmx_current_url`, giữ `next_url` và
  `extra_params` từ `request.GET`/`request.path`, rồi trả `redirect(login_url)` (302).

## C2-IF-04 — `get_login_redirect → get_htmx_current_url` (L100)

**Bên gọi:** `get_login_redirect(request)` trong `common.views.redirect`.

**Bên được gọi:** `get_htmx_current_url(request) -> str | None` trong
`common.views.helpers`.

**Dữ liệu truyền:** `request` (`HttpRequest` có `headers`, `get_host()`,
`is_secure()`). Chỉ được gọi khi `is_htmx(request)` là `True`.

**Kết quả và xử lý:**

- Trả `"{path}?{query}"` hoặc `"{path}"` nếu header `HX-Current-URL` hợp lệ (cùng
  host và đúng yêu cầu HTTPS theo `request.is_secure()`): caller ghi đè
  `next_url = current_url` và đặt `extra_params = ""` (bỏ query params của request
  fragment).
- Trả `None` khi thiếu `HX-Current-URL`, khác host (open-redirect) hoặc sai scheme:
  caller giữ nguyên `next_url` và `extra_params` lấy từ `request`.

## C2-IF-05 — `get_login_redirect → htmx_redirect` (L112)

**Bên gọi:** `get_login_redirect(request)` trong `common.views.redirect`.

**Bên được gọi:** `htmx_redirect(url) -> HttpResponse` trong `common.views.helpers`.

**Dữ liệu truyền:** `login_url` (chuỗi URL đầy đủ từ `build_login_redirect_url(..., absolute=True)`). Chỉ gọi khi `htmx` là `True`.

**Kết quả và xử lý:** trả `HttpResponse(status=286)` với header
`HX-Redirect = str(login_url)`. Caller trả trực tiếp response này.

## C2-IF-06 — `deactivate_user → delete_user.send` (L101)

**Bên gọi:** `deactivate_user(user)` trong `person.domain.user`.

**Bên được gọi:** `delete_user.send(sender, user=..., db_delete=...)` trên
`Signal` `delete_user` trong `person.signals`.

**Hợp đồng tín hiệu (`person/signals.py`):**

- `delete_user` được phát cho cả hai trường hợp: vô hiệu hóa trên giao diện
  (`deactivate_user`) và xóa hẳn khỏi CSDL (`shred_user`).
- Receiver luôn nhận `user=<User>` để xóa dữ liệu cá nhân liên quan.
- Tham số `db_delete` cho biết đối tượng `User` **có sắp bị xóa khỏi CSDL hay không**
  ("you will get the keyword argument `db_delete` when the user object will be
  deleted from the database. If you have any foreign keys to the user object, you
  should delete them here.").

**Dữ liệu truyền và điểm cần kiểm tra ở I6:** `deactivate_user` chỉ ẩn danh hóa
tại chỗ (`is_active=False`, `user.save()`), **không xóa dòng `User` khỏi CSDL**,
do đó hợp đồng giao diện yêu cầu `db_delete=False`. Mã nguồn hiện tại tại L101
truyền `delete_user_signal.send(None, user=user, db_delete=True)`. Ở I6 cần tạo ca
kiểm tra nhận tín hiệu thật xác nhận `db_delete is False`; nếu thực tế nhận `True`,
ghi Fail và phân loại lỗi sử dụng giao diện không đúng (truyền sai tham số).

**Ngoại lệ:** `Signal.send` không bắt ngoại lệ từ receiver; nếu receiver ném lỗi,
ngoại lệ lan ra và rollback giao dịch `transaction.atomic`.

## C2-IF-07 — `shred_user → UserDeletionError` (L119)

**Bên gọi:** `shred_user(user)` trong `person.domain.user`.

**Bên được gọi:** constructor `UserDeletionError(message)` trong `common.exceptions`.

**Dữ liệu truyền:** chuỗi thông báo chứa `user.email`:
`"Cannot delete user <{user.email}> because they have submissions, answers, or teams. Please deactivate this user instead."`

**Điều kiện phát sinh:** user còn ít nhất một submission (kể cả đã xóa mềm trong
`Submission.all_objects`), hoặc còn thuộc `team`, hoặc còn `Answer` gắn với
`speaker__user=user` hay `submission__speakers__user=user`.

**Kết quả và xử lý:** ném `UserDeletionError`; caller không bắt. Bản ghi `User` và
các dữ liệu liên quan không bị xóa.

## C2-IF-08 — `shred_user → actions_by` (L123)

**Bên gọi:** `shred_user(user)` trong `person.domain.user`.

**Bên được gọi:** `actions_by(person) -> QuerySet[ActivityLog]` trong
`common.domain.queries.log`.

**Dữ liệu truyền:** `user` (`User`) sau khi đã kiểm tra điều kiện được phép xóa và
đã gọi `user.logged_actions().delete()`.

**Kết quả và xử lý:** `actions_by(user)` trả `QuerySet` các `ActivityLog` có
`person=user` (kèm `select_related("event")` và `prefetch_related(...)`). Caller
gọi tiếp `.update(person=None)` để giữ lại log hành động của đối tượng khác nhưng
gỡ liên kết khóa ngoại tới `user` trước khi xóa `user`.

**Hiệu ứng cần quan sát:** `ActivityLog` do `user` thực hiện trên đối tượng khác
vẫn tồn tại trong CSDL nhưng có `person_id = None`; nếu không có log nào,
`.update(person=None)` trả `0` và không lỗi.

## C2-IF-09 — `shred_user → delete_user.send` (L130)

**Bên gọi:** `shred_user(user)` trong `person.domain.user`.

**Bên được gọi:** `delete_user.send(sender, user=..., db_delete=...)` trong
`person.signals`.

**Dữ liệu truyền:** `sender=None`, `user=user`, `db_delete=True`. Gọi ngay trước
`user.delete()` (L131).

**Kết quả và xử lý:** khớp hợp đồng `person/signals.py` vì `User` sắp bị xóa hẳn
khỏi CSDL. Receiver nhận `user` khi bản ghi còn tồn tại (còn `pk`) để dọn khóa
ngoại. Nếu receiver ném ngoại lệ, `Signal.send` để ngoại lệ lan ra và
`transaction.atomic` rollback toàn bộ việc xóa (`User` vẫn còn trong CSDL).

## C2-IF-10 — `reset_password → send_system_mail` (L161)

**Bên gọi:** `reset_password(user, *, event=None, orga=False, log_actor=None, mail_text=None)` trong `person.domain.user`.

**Bên được gọi:** `send_system_mail(*, subject, text, to, event=None, locale=None, context_kwargs=None, safe_extra_context=None) -> None` trong `mail.domain.send`.

**Dữ liệu truyền:**
- `subject = PASSWORD_RESET_SUBJECT`
- `text = mail_text or PASSWORD_RESET_TEXT`
- `to = user.email`
- `event = event` (`Event | None`)
- `locale = user.locale`
- `safe_extra_context = {"url": get_password_reset_url(user, event=event, orga=orga)}`
- `context_kwargs = {"user": user}`

**Kết quả và xử lý:** `send_system_mail` dựng mail qua `render_to_mail`, gán
`mail.to = to` rồi gọi `send_transient(mail, force_global_backend=True)` (luôn gửi
với `event_id=None` trên global backend). Trả `None`; caller không kiểm tra giá trị
trả về và ghi tiếp `user.log_action("pretalx.user.password.reset", ...)`.

- Khi broker/Celery ném `OSError`/`OperationalError`: `send_transient` ghi log lỗi
  và nuốt ngoại lệ, nên `reset_password` vẫn lưu token mới và ghi log action.
- Khi `user.email` rỗng (không có người nhận hợp lệ): `send_transient` ném
  `ValueError("send_transient called with empty mail.to")`; caller không bắt nên
  `transaction.atomic` rollback `pw_reset_token`/`pw_reset_time`.

## C2-IF-11 — `change_password → send_system_mail` (L186)

**Bên gọi:** `change_password(user, new_password)` trong `person.domain.user`.

**Bên được gọi:** `send_system_mail(...) -> None` trong `mail.domain.send`.

**Dữ liệu truyền:**
- `subject = PASSWORD_CHANGED_SUBJECT`
- `text = PASSWORD_CHANGED_TEXT`
- `to = user.email`
- `locale = user.locale`
- `context_kwargs = {"user": user}`
- `event` và `safe_extra_context` không truyền (mặc định `None`).

**Kết quả và xử lý:** tương tự C2-IF-10. Sau lời gọi, caller ghi
`user.log_action("pretalx.user.password.update")`. Khi broker ném `OSError`,
`send_transient` nuốt ngoại lệ và mật khẩu mới vẫn được lưu. Khi `user.email` rỗng,
`send_transient` ném `ValueError` và rollback cập nhật mật khẩu.

## Đầu vào cho thiết kế ca I6

Mười một giao diện trên là phạm vi cần phủ. Mỗi giao diện cần ít nhất một ca G;
bổ sung ca L từ `reaching_cases.csv` khi có test đơn vị nền đi qua lời gọi đó.
Ghi rõ đầu ra khả dĩ, hiệu ứng CSDL/signal/HTTP và ngoại lệ; để RO/Result trống
hoặc `Chưa chạy` cho tới khi I7 chạy thật.
