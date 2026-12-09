### IU-016 `render_to_mail`
`mail/domain/render.py:61-102` · hàm · V(G) 2

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| `subject_template` | tham số keyword | str | mẫu tiêu đề có placeholder; > 200 ký tự sau render bị cắt |
| `text_template` | tham số keyword | str | mẫu nội dung có placeholder |
| `event` | tham số keyword | `Event` hoặc `None` | |
| `locale` | tham số keyword | str hoặc `None` | ngôn ngữ render |
| `safe_extra_context` | tham số keyword | dict hoặc `None` | |
| `context_kwargs` | tham số keyword | dict hoặc `None` | |
| `get_mail_context`, `format_map`, `render_mail_body` | hàm phụ thuộc (stub) | | `format_map` có thể ném `KeyError` |

**Output**

| Điều kiện | Kết quả |
|---|---|
| Luôn | Gọi `get_mail_context(safe_extra_context=…, **context_kwargs, event=event)` trong `override(locale)` |
| Render thành công | Trả `QueuedMail` chưa lưu: `event`, `locale` như đầu vào; `subject = FormattedString(truncate_subject(subject_đã_render))`; `text` = render dạng plain; `text_html = render_mail_body(render dạng HTML)` |
| `format_map` ném `KeyError` | Ném `SendMailException("Experienced KeyError when rendering email text: …")` |
| `context_kwargs` là `None` | Chỉ truyền `event` vào ngữ cảnh |
