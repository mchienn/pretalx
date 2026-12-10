# Kết quả lập đặc tả giao diện — C3 (I5)

## Phạm vi đã rà soát

Đã đối chiếu 14 chỗ nối trong `cay.txt` với chữ ký và phần thân hàm hiện tại trong `src/pretalx/`:

| ID | Chỗ nối | Hợp đồng chính đã ghi |
|---|---|---|
| C3-IF-01 | `render_to_mail → get_mail_context` | Tạo `MailContext`; kiểm tra kiểu `safe_extra_context`, ném `TypeError` nếu không an toàn |
| C3-IF-02 | `render_to_mail → format_map` (L88) | Format `subject_template` với `MODE_PLAIN` → `FormattedString`; bắt `KeyError` thành `SendMailException` |
| C3-IF-03 | `render_to_mail → format_map` (L89) | Format `text_template` với `MODE_PLAIN` → `FormattedString` |
| C3-IF-04 | `render_to_mail → render_mail_body` | Render Markdown + bleach cho nội dung HTML, bảo vệ `<span>`/`<div>` |
| C3-IF-05 | `render_to_mail → format_map` (L91) | Format `text_template` với `MODE_HTML` làm đầu vào cho `render_mail_body` |
| C3-IF-06 | `render_to_mail → FormattedString` | Đánh dấu tiêu đề đã cắt là `FormattedString` để chặn format lần hai |
| C3-IF-07 | `render_to_mail → QueuedMail` (L100) | Trả `QueuedMail` chưa lưu (`pk is None`, `_state.adding is True`) |
| C3-IF-08 | `build_trusted_mail → QueuedMail` | Trả `QueuedMail` chưa lưu với `SafeString` cho `subject`/`text`, `text_html=None` |
| C3-IF-09 | `delivery_html_body → render_markdown_abslinks` | Fallback render Markdown khi `mail.text_html is None` |
| C3-IF-10 | `mail_backend_for_event → CustomSMTPBackend` | Chọn backend riêng (`timeout=600` hoặc `10`), ném `InvalidMailer` nếu bật cả TLS và SSL |
| C3-IF-11 | `deliver_persisted → SendMailException` | Ném `SendMailException` khi không còn người nhận hợp lệ |
| C3-IF-12 | `deliver_persisted → delivery_text` | Tạo plain-text kèm chữ ký sự kiện (hoặc nguyên bản nếu `event=None`) |
| C3-IF-13 | `deliver_persisted → delivery_html` | Render layout HTML `mail/mailwrapper.html` từ `delivery_html_body` |
| C3-IF-14 | `create_connection → should_block_access` | Kiểm tra SSRF trước khi mở socket; ném `OSError` nếu là địa chỉ nội bộ/CGNAT |

## Quyết định và điểm cần chú ý

- `deliver_persisted` gọi `deliver_payload`, sử dụng `mailers.default` (trong test là Django `locmem` outbox) nên không mở kết nối SMTP thật ra mạng.
- `create_connection` phải chặn socket trong test bằng `monkeypatch` trên `mail.smtp.socket` để kiểm tra hợp đồng với `should_block_access` mà không nối mạng thật.
- Lưu ý cấu hình đo coverage ở I7: `src/pretalx/mail/smtp.py:21` có `# noqa: SLF001` trên dòng `def create_connection(...)`, nên phải chạy pytest kèm `--cov-config=Integration_v2/coverage_khong_loai_noqa.toml` giống I3 của `IU-021`, nếu không `coverage.py` sẽ loại cả hàm và không ghi nhận context tại L36 (`C3-IF-14`).
- Các helper/tín hiệu ngoài cụm trong `common.templatetags.rich_text` (`sl`) và `mail.domain.context` (`register_mail_placeholders`, `recipient_*`, `notifications`, `placeholders`) được stub theo `stubs_C3.py`.

## Trạng thái

- Hoàn tất tài liệu đặc tả I5: `prompt_giao_dien.md`, `dac_ta_giao_dien.md`, `response_giao_dien.md`.
- Đã cập nhật ghi nhận `InvalidMailer` tại `C3-IF-10` theo nhánh `alias="event"` của Django 6.1 khi kiểm chứng ở I7.
- I7 chạy 97 ca: 97 Pass, 0 Fail; cả 14 call-site đều có coverage context đầy đủ (`14/14`).
