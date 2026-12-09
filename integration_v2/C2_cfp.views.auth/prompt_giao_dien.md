# Prompt lập đặc tả giao diện — C2

Bạn là kỹ sư kiểm thử tích hợp. Hãy chỉ đọc kế hoạch mục 2, 6, 7; cây C2;
`thu_tu_lap.md`, `stubs_C2.py`; source code của các hàm hai đầu chỗ nối; và hồ sơ
unit liên quan. Không sửa mã pretalx và không bịa kết quả chạy.

## Chỗ nối cần đặc tả

1. `cfp.views.auth.VerifyView.get_success_url`
   → `common.views.redirect.build_login_redirect_url` (L51)
2. `cfp.views.auth.RecoverView.form_valid`
   → `person.domain.user.change_password_after_reset` (L127)
3. `common.views.redirect.get_login_redirect`
   → `common.views.helpers.is_htmx` (L99)
4. `common.views.redirect.get_login_redirect`
   → `common.views.helpers.get_htmx_current_url` (L100)
5. `common.views.redirect.get_login_redirect`
   → `common.views.helpers.htmx_redirect` (L112)
6. `person.domain.user.deactivate_user`
   → `person.signals.delete_user.send` (L101)
7. `person.domain.user.shred_user`
   → `common.exceptions.UserDeletionError` (L119)
8. `person.domain.user.shred_user`
   → `common.domain.queries.log.actions_by` (L123)
9. `person.domain.user.shred_user`
   → `person.signals.delete_user.send` (L130)
10. `person.domain.user.reset_password`
    → `mail.domain.send.send_system_mail` (L161)
11. `person.domain.user.change_password`
    → `mail.domain.send.send_system_mail` (L186)

## Nội dung bắt buộc cho từng giao diện

- Module/hàm gọi và module/hàm được gọi; dòng lời gọi.
- Tham số truyền thực tế, số lượng, tên, kiểu và miền giá trị.
- Kiểu/kết quả trả về và caller dùng kết quả đó như thế nào.
- Giá trị rỗng/`None`, ngoại lệ và cách caller xử lý hoặc để lan truyền.
- Hiệu ứng phụ lên CSDL, mail, signal, log hoặc trạng thái đối tượng.
- Gợi ý điều cần kiểm tra ở I6, nhưng không viết kết quả Pass/Fail.

Tạo hai tệp trong thư mục C2:

- `dac_ta_giao_dien.md`: hợp đồng quan sát được từ source, có cấu trúc rõ theo 11 ID.
- `response_giao_dien.md`: tóm tắt nguồn đã đối chiếu, các quyết định/điểm còn
  cần xác nhận và trạng thái thực hiện. Phân biệt sự thật đọc từ source với giả định.

Không thiết kế bộ test I6 trong bước này. Mọi RO/Result của ca chạy phải để trống
hoặc `Chưa chạy` đến khi pytest thực thi ở I7.
