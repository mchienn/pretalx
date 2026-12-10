# Prompt lập đặc tả giao diện — C3

Bạn là kỹ sư kiểm thử tích hợp. Hãy chỉ đọc kế hoạch mục 2, 6, 7; cây C3;
`thu_tu_lap.md`, `stubs_C3.py`; source code của các hàm hai đầu chỗ nối; và hồ sơ
unit liên quan. Không sửa mã pretalx và không bịa kết quả chạy.

## Chỗ nối cần đặc tả

1. `mail.domain.render.render_to_mail`
   → `mail.domain.context.get_mail_context` (L84)
2. `mail.domain.render.render_to_mail`
   → `common.text.formatting.format_map` (L88)
3. `mail.domain.render.render_to_mail`
   → `common.text.formatting.format_map` (L89)
4. `mail.domain.render.render_to_mail`
   → `common.templatetags.rich_text.render_mail_body` (L90)
5. `mail.domain.render.render_to_mail`
   → `common.text.formatting.format_map` (L91)
6. `mail.domain.render.render_to_mail`
   → `common.text.formatting.FormattedString` (L98)
7. `mail.domain.render.render_to_mail`
   → `mail.models.QueuedMail` (L100)
8. `mail.domain.render.build_trusted_mail`
   → `mail.models.QueuedMail` (L110)
9. `mail.domain.render.delivery_html_body`
   → `common.templatetags.rich_text.render_markdown_abslinks` (L172)
10. `mail.domain.smtp.mail_backend_for_event`
    → `mail.smtp.CustomSMTPBackend` (L47)
11. `mail.domain.smtp.deliver_persisted`
    → `common.exceptions.SendMailException` (L260)
12. `mail.domain.smtp.deliver_persisted`
    → `mail.domain.render.delivery_text` (L268)
13. `mail.domain.smtp.deliver_persisted`
    → `mail.domain.render.delivery_html` (L269)
14. `mail.smtp.create_connection`
    → `common.ssrf.should_block_access` (L36)

## Nội dung bắt buộc cho từng giao diện

- Module/hàm gọi và module/hàm được gọi; dòng lời gọi.
- Tham số truyền thực tế, số lượng, tên, kiểu và miền giá trị.
- Kiểu/kết quả trả về và caller dùng kết quả đó như thế nào.
- Giá trị rỗng/`None`, ngoại lệ và cách caller xử lý hoặc để lan truyền.
- Hiệu ứng phụ lên CSDL, mail, log hoặc trạng thái đối tượng.
- Gợi ý điều cần kiểm tra ở I6, nhưng không viết kết quả Pass/Fail.

Tạo ba tệp trong thư mục C3:

- `prompt_giao_dien.md`: danh sách 14 chỗ nối và yêu cầu đặc tả.
- `dac_ta_giao_dien.md`: hợp đồng quan sát được từ source, có cấu trúc rõ theo 14 ID (`C3-IF-01`..`C3-IF-14`).
- `response_giao_dien.md`: tóm tắt nguồn đã đối chiếu, các quyết định/điểm còn
  cần xác nhận và trạng thái thực hiện. Phân biệt sự thật đọc từ source với giả định.

Không thiết kế bộ test I6 trong bước này. Mọi RO/Result của ca chạy phải để trống
hoặc `Chưa chạy` đến khi pytest thực thi ở I7.
