# Đặc tả giao diện — C3

Phạm vi: 14 lời gọi giữa module trong cây C3 (`mail.domain.smtp`), theo `cay.txt` và `thu_tu_lap.md`.
Đây là hợp đồng quan sát được từ mã nguồn hiện tại; chưa ghi Pass/Fail và chưa thay
thế kết quả chạy kiểm thử ở I7. Module ngoài cụm (như `common.views.redirect`,
`mail.domain.placeholders`, `mail.domain.recipient`, `mail.signals`,
`schedule.domain.notifications`) được xử lý theo cấu hình stub ở `stubs_C3.py`.

## Quy ước

- `event`, `mail`, `speaker`, `submission` là các đối tượng Django/model tương ứng;
  ở kiểm thử tích hợp dùng database test và backend mail `locmem` hoặc socket giả
  (không kết nối SMTP/mạng thật).
- Kiểm tra cả giá trị thông thường, giá trị rỗng/`None` và ngoại lệ nếu caller có
  thể nhận hoặc xử lý các kết quả đó.
- Mốc dòng là vị trí lời gọi trong mã nguồn tại thời điểm lập đặc tả.

## C3-IF-01 — `render_to_mail → get_mail_context` (L84)

- **Bên gọi:** `render_to_mail(*, subject_template, text_template, event=None, locale=None, safe_extra_context=None, context_kwargs=None)` trong `mail.domain.render` (thực thi thật từ bước 7).
- **Bên được gọi:** `get_mail_context(*, safe_extra_context=None, **kwargs)` trong `mail.domain.context`.
- **Dữ liệu truyền:** `safe_extra_context` (dict hoặc `None`) và bung `**context_kwargs` đã gộp `"event": event`; lời gọi nằm trong ngữ cảnh `with override(locale):`.
- **Kiểu/kết quả:** trả đối tượng `MailContext` (lớp con `SafeFormatter`) chứa `values` (từ `safe_extra_context` và placeholder không cần account khi `degrade_account_links`) và `placeholders` đã lọc theo `required_context`.
- **Caller sử dụng kết quả:** truyền `context` làm đối số thứ hai cho ba lần gọi `format_map` (L88, L89, L91).
- **Rỗng/`None` và ngoại lệ:** `safe_extra_context=None` và `event=None` đều hợp lệ. Nếu `safe_extra_context` chứa giá trị không thuộc `(SafeString, EmailAlternativeString, UrlString, int, float, Decimal)`, `_validate_safe_extra_context` ném `TypeError`; `render_to_mail` không bắt `TypeError` nên lỗi lan thẳng ra ngoài.
- **Điểm cần kiểm tra ở I6:** truyền `safe_extra_context` hợp lệ (`SafeString`, `EmailAlternativeString`) và không hợp lệ (`str` thường ném `TypeError`).

## C3-IF-02 — `render_to_mail → format_map` (L88 — `subject`)

- **Bên gọi:** `render_to_mail` trong `mail.domain.render` (bước 6+).
- **Bên được gọi:** `format_map(template, context, raise_on_missing=True, mode=MODE_PLAIN, formatter=SafeFormatter)` trong `common.text.formatting`.
- **Dữ liệu truyền:** `template=subject_template`, `context=MailContext`, `mode=MODE_PLAIN` (từ khóa).
- **Kiểu/kết quả:** trả `FormattedString` (lớp con `str`) đã thay placeholder dạng plain-text.
- **Caller sử dụng kết quả:** truyền vào `truncate_subject(subject)` và bọc lại bằng `FormattedString(...)` ở L98.
- **Rỗng/`None` và ngoại lệ:** nếu `subject_template` chứa placeholder không có trong `context`, `format_map` ném `KeyError`; khối `try...except KeyError` ở L93–L96 bắt và ném `SendMailException`. Nếu giá trị trong `context` sai kiểu hoặc `template` đã là `FormattedString`, `TypeError`/`SuspiciousOperation` lan ra ngoài.
- **Điểm cần kiểm tra ở I6:** format thành công và ca thiếu placeholder ném `SendMailException`.

## C3-IF-03 — `render_to_mail → format_map` (L89 — `text`)

- **Bên gọi:** `render_to_mail` trong `mail.domain.render` (bước 6+).
- **Bên được gọi:** `format_map` trong `common.text.formatting`.
- **Dữ liệu truyền:** `template=text_template`, `context=MailContext`, `mode=MODE_PLAIN`.
- **Kiểu/kết quả:** trả `FormattedString` chứa nội dung plain-text (nếu có `EmailAlternativeString`, lấy phần `.plain`).
- **Caller sử dụng kết quả:** gán vào `QueuedMail(..., text=text, ...)` ở L100.
- **Rỗng/`None` và ngoại lệ:** `KeyError` do thiếu placeholder được bắt ở L93 và chuyển thành `SendMailException`.
- **Điểm cần kiểm tra ở I6:** phân tách đúng `.plain` của `EmailAlternativeString` và ném `SendMailException` khi thiếu key.

## C3-IF-04 — `render_to_mail → render_mail_body` (L90)

- **Bên gọi:** `render_to_mail` trong `mail.domain.render` (bước 5+).
- **Bên được gọi:** `render_mail_body(text: str) -> str` trong `common.templatetags.rich_text`.
- **Dữ liệu truyền:** một đối số vị trí là kết quả `FormattedString` trả về từ `format_map(text_template, context, mode=MODE_HTML)` ở L91.
- **Kiểu/kết quả:** `SafeString` chứa HTML đã chuyển Markdown và lọc qua `mail_body_cleaner()` (tự động gắn link URL trần ngoài `<span>`/`<div>`, không autolink bên trong `<span>`/`<div>`); nếu đầu vào rỗng trả `""`.
- **Caller sử dụng kết quả:** gán trực tiếp vào `text_html` của `QueuedMail` (L100).
- **Rỗng/`None` và ngoại lệ:** text rỗng trả `""`; ngoại lệ trong trình phân tích Markdown/bleach không bị caller bắt tại đây.
- **Điểm cần kiểm tra ở I6:** kiểm tra `SafeString`, chuyển URL thành thẻ `<a>` ngoài `<span>` và giữ nguyên văn bản trong `<span>` từ `EmailAlternativeString.html`.

## C3-IF-05 — `render_to_mail → format_map` (L91 — nội dung HTML)

- **Bên gọi:** `render_to_mail` trong `mail.domain.render` (bước 6+).
- **Bên được gọi:** `format_map` trong `common.text.formatting`.
- **Dữ liệu truyền:** `template=text_template`, `context=MailContext`, `mode=MODE_HTML`.
- **Kiểu/kết quả:** `FormattedString` ở chế độ HTML (escape HTML và vô hiệu hóa cú pháp link Markdown cho giá trị không phải `SafeString`, hoặc lấy `.html` của `EmailAlternativeString`).
- **Caller sử dụng kết quả:** truyền thẳng làm đầu vào cho `render_mail_body(...)` ở L90.
- **Rỗng/`None` và ngoại lệ:** `KeyError` bị bắt ở L93 để ném `SendMailException`.
- **Điểm cần kiểm tra ở I6:** chế độ `MODE_HTML` giữ `.html` của `EmailAlternativeString` và ném `SendMailException` khi thiếu key.

## C3-IF-06 — `render_to_mail → FormattedString` (L98)

- **Bên gọi:** `render_to_mail` trong `mail.domain.render` (bước 6+).
- **Bên được gọi:** lớp `FormattedString` trong `common.text.formatting`.
- **Dữ liệu truyền:** chuỗi trả về từ `truncate_subject(subject)` (độ dài `<= 200`; nếu `> 200` bị cắt còn `198 + "…"` = `199` ký tự).
- **Kiểu/kết quả:** đối tượng `FormattedString` (kế thừa `str`, ngăn format lần hai).
- **Caller sử dụng kết quả:** truyền làm `subject` cho `QueuedMail(...)` ở L100.
- **Rỗng/`None` và ngoại lệ:** chuỗi rỗng vẫn hợp lệ; không ném ngoại lệ với `str`.
- **Điểm cần kiểm tra ở I6:** xác nhận `isinstance(mail.subject, FormattedString)` và cắt đúng ngưỡng 200 ký tự.

## C3-IF-07 — `render_to_mail → QueuedMail` (L100)

- **Bên gọi:** `render_to_mail` trong `mail.domain.render` (bước 8).
- **Bên được gọi:** constructor `QueuedMail(...)` trong `mail.models`.
- **Dữ liệu truyền:** tham số từ khóa `event=event`, `subject=subject`, `text=text`, `text_html=text_html`, `locale=locale`.
- **Kiểu/kết quả:** một bản thể `QueuedMail` **chưa lưu** (`_state.adding is True`, `pk is None`, `state == QueuedMailStates.DRAFT`, `to is None`).
- **Caller sử dụng kết quả:** trả trực tiếp đối tượng `QueuedMail` cho hàm gọi ngoài.
- **Hiệu ứng phụ:** không ghi vào CSDL.
- **Điểm cần kiểm tra ở I6:** xác nhận kiểu `QueuedMail`, `_state.adding is True`, `pk is None`, các trường gán đúng và số bản ghi `QueuedMail` trong CSDL không đổi.

## C3-IF-08 — `build_trusted_mail → QueuedMail` (L110)

- **Bên gọi:** `build_trusted_mail(*, event, to, subject, text, locale=None)` trong `mail.domain.render` (bước 8).
- **Bên được gọi:** constructor `QueuedMail(...)` trong `mail.models`.
- **Dữ liệu truyền:** `event=event`, `to=to`, `subject=mark_safe(truncate_subject(subject))`, `text=mark_safe(text)`, `locale=locale`.
- **Kiểu/kết quả:** `QueuedMail` **chưa lưu**, trong đó `subject` và `text` có kiểu `SafeString` và `text_html` là `None`.
- **Caller sử dụng kết quả:** trả trực tiếp đối tượng `QueuedMail`.
- **Rỗng/`None` và hiệu ứng phụ:** `locale=None`, `to=None` hợp lệ trên model; không ghi vào CSDL.
- **Điểm cần kiểm tra ở I6:** kiểm tra `SafeString` trên `subject`/`text`, cắt tiêu đề `> 200` ký tự, `text_html is None` và không lưu CSDL.

## C3-IF-09 — `delivery_html_body → render_markdown_abslinks` (L172)

- **Bên gọi:** `delivery_html_body(mail)` trong `mail.domain.render` (bước 5+).
- **Bên được gọi:** `render_markdown_abslinks(text: str) -> str` trong `common.templatetags.rich_text`.
- **Dữ liệu truyền:** `mail.text` (chỉ gọi khi `mail.text_html is None`).
- **Kiểu/kết quả:** `SafeString` HTML đã sanitize qua `abslink_cleaner()`, hoặc `""` khi `mail.text` rỗng/`None`.
- **Caller sử dụng kết quả:** trả trực tiếp kết quả làm phần thân HTML cho `delivery_html` hoặc `mail.body_html`.
- **Rỗng/`None` và ngoại lệ:** khi `mail.text_html is not None`, `delivery_html_body` trả `mark_safe(mail.text_html)` ở L162 và không gọi `render_markdown_abslinks`; khi `mail.text == ""`, hàm dưới trả `""`.
- **Điểm cần kiểm tra ở I6:** nhánh `text_html is None` với Markdown/URL/HTML nguy hiểm và nhánh rỗng `text=""`.

## C3-IF-10 — `mail_backend_for_event → CustomSMTPBackend` (L47)

- **Bên gọi:** `mail_backend_for_event(event, force_custom: bool = False)` trong `mail.domain.smtp` (bước 3+).
- **Bên được gọi:** `CustomSMTPBackend(**kwargs)` trong `mail.smtp` (kế thừa `django.core.mail.backends.smtp.EmailBackend`).
- **Dữ liệu truyền:** khi `event.mail_settings["smtp_use_custom"]` hoặc `force_custom` là truthy: `timeout=10 if force_custom else 600`, `host=smtp_host`, `port=smtp_port`, `username=smtp_username`, `password=smtp_password`, `use_tls=smtp_use_tls`, `use_ssl=smtp_use_ssl`.
- **Kiểu/kết quả:** bản thể `CustomSMTPBackend` với `connection_class` là `SMTP_SSL` (nếu `use_ssl`) hoặc `SMTP`. Nếu cả `smtp_use_custom` lẫn `force_custom` đều False, trả `mailers.default` và không gọi `CustomSMTPBackend`.
- **Rỗng/`None` và ngoại lệ:** nếu đồng thời `use_tls=True` và `use_ssl=True`, `EmailBackend.__init__` của Django (nhánh `alias="event"`) ném `InvalidMailer`; `mail_backend_for_event` không bắt và để lan ra ngoài.
- **Hiệu ứng phụ:** khởi tạo backend thuần túy, chưa mở kết nối mạng.
- **Điểm cần kiểm tra ở I6:** `timeout=600` vs `timeout=10`, chọn đúng `SMTP`/`SMTP_SSL`, và xung đột `use_tls=True` + `use_ssl=True` ném `InvalidMailer`.

## C3-IF-11 — `deliver_persisted → SendMailException` (L260)

- **Bên gọi:** `deliver_persisted(mail)` trong `mail.domain.smtp` (bước 1+).
- **Bên được gọi:** `SendMailException(message)` trong `common.exceptions`.
- **Dữ liệu truyền:** chuỗi thông báo `f"No reachable recipients for mail {mail.pk}: none of its recipients has an email address."`.
- **Điều kiện phát sinh:** sau khi tách `mail.to` bằng `to_recipients` và lọc `mail.to_speakers` (chỉ giữ speaker có `effective_email` truthy), danh sách `recipients` vẫn rỗng.
- **Kiểu/kết quả:** tạo và ném `SendMailException` trước khi gọi `delivery_text`, `delivery_html`, hoặc `deliver_payload`.
- **Hiệu ứng phụ:** ghi `logger.warning` cho speaker thiếu `effective_email`; không gửi email.
- **Điểm cần kiểm tra ở I6:** ca không có `to` và speaker không có email ném `SendMailException` và không gọi render/gửi.

## C3-IF-12 — `deliver_persisted → delivery_text` (L268)

- **Bên gọi:** `deliver_persisted(mail)` trong `mail.domain.smtp` (bước 2+).
- **Bên được gọi:** `delivery_text(mail)` trong `mail.domain.render`.
- **Dữ liệu truyền:** đối số vị trí `mail` (`QueuedMail` đã lưu, chỉ tới L268 khi `recipients` không rỗng).
- **Kiểu/kết quả:** `str` nội dung plain-text; nếu `mail.event` có `mail_settings["signature"]` khác rỗng thì nối thêm `\n-- \n<signature>` (hoặc giữ nguyên tiền tố `-- ` nếu đã có); nếu `event is None` hoặc không có chữ ký thì trả nguyên `mail.text`.
- **Caller sử dụng kết quả:** truyền vào `deliver_payload(..., body=...)`.
- **Điểm cần kiểm tra ở I6:** thư thuộc event có chữ ký và thư hệ thống `event=None`.

## C3-IF-13 — `deliver_persisted → delivery_html` (L269)

- **Bên gọi:** `deliver_persisted(mail)` trong `mail.domain.smtp` (bước 2+).
- **Bên được gọi:** `delivery_html(mail)` trong `mail.domain.render`.
- **Dữ liệu truyền:** đối số vị trí `mail`.
- **Kiểu/kết quả:** `str` HTML đầy đủ sau khi render template `mail/mailwrapper.html` với `body=delivery_html_body(mail)`, `event`, `color`, `locale`, `rtl`, `subject`, `signature`.
- **Caller sử dụng kết quả:** truyền vào `deliver_payload(..., html=...)` để `build_message` inline CSS và đính kèm `text/html`.
- **Rỗng/`None` và ngoại lệ:** `event=None` vẫn hợp lệ (dùng `DEFAULT_EVENT_PRIMARY_COLOR`, `signature=None`). Lỗi render template không được `deliver_persisted` bắt.
- **Điểm cần kiểm tra ở I6:** phối hợp thật giữa `deliver_persisted → delivery_html → delivery_html_body → render_markdown_abslinks` (và nhánh `text_html` dựng sẵn với `event=None`).

## C3-IF-14 — `create_connection → should_block_access` (L36)

- **Bên gọi:** `create_connection(address, timeout=..., source_address=None, *, all_errors=False)` trong `mail.smtp` (bước 4+).
- **Bên được gọi:** `should_block_access(sa)` trong `common.ssrf`.
- **Dữ liệu truyền:** `sa` là tuple địa chỉ socket từ `socket.getaddrinfo(host, port, 0, socket.SOCK_STREAM)` (dạng `(ip, port)` cho IPv4 hoặc `(ip, port, flowinfo, scope_id)` cho IPv6).
- **Kiểu/kết quả:** tuple `(blocked: bool, reason: str | None)`.
- **Caller sử dụng kết quả:** nếu `is_private` là `True`, caller lập tức ném `OSError(msg)` ở L38 **trước khi** gọi `socket.socket(...)` hoặc `sock.connect(sa)`. Nếu `False`, mới mở socket và kết nối.
- **Rỗng/`None` và ngoại lệ:** hỗ trợ cả IPv4, IPv6, IPv4-mapped IPv6 (kiểm tra CGNAT `100.64.0.0/10`, loopback, link-local, multicast, private). Địa chỉ không hợp lệ về IP có thể ném `ValueError` từ `ipaddress.ip_address`.
- **Điểm cần kiểm tra ở I6:** địa chỉ công cộng cho phép kết nối (với socket giả); loopback `127.0.0.1` và IPv4-mapped CGNAT `::ffff:100.64.0.1` bị chặn và không tạo socket.

## Đầu vào cho thiết kế ca I6

14 giao diện trên là phạm vi cần phủ. Mỗi giao diện cần ít nhất một ca G; bổ sung
ca L khi có test đơn vị nền đi qua lời gọi đó. Ghi rõ các đầu ra khả dĩ, hiệu ứng
CSDL/mail/socket và ngoại lệ; để RO/Result là `Chưa chạy` cho tới khi I7 chạy thật.
