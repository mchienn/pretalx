# Prompt lập đặc tả giao diện — C1

Bạn là kỹ sư kiểm thử tích hợp. Hãy chỉ đọc kế hoạch mục 2, 6, 7; cây C1;
`thu_tu_lap.md`, `stubs_C1.py`; source code của các hàm hai đầu chỗ nối; và hồ sơ
unit liên quan. Không sửa mã pretalx và không bịa kết quả chạy.

## Chỗ nối cần đặc tả

1. `api.views.access_code.SubmitterAccessCodeViewSet.perform_destroy`
   → `submission.domain.access_code.can_delete_access_code` (L52)
2. `submission.domain.access_code.redeem_access_code`
   → `common.exceptions.SubmissionError` (L32)
3. `submission.domain.access_code.send_access_code`
   → `person.domain.queries.profile.speaker_by_email` (L63)
4. `submission.domain.access_code.send_access_code`
   → `mail.domain.render.build_trusted_mail` (L64)
5. `submission.domain.access_code.send_access_code`
   → `mail.domain.queue.save_draft` (L71)
6. `submission.domain.access_code.send_access_code`
   → `mail.domain.send.send_draft` (L72)

## Nội dung bắt buộc cho từng giao diện

- Module/hàm gọi và module/hàm được gọi; dòng lời gọi.
- Tham số truyền thực tế, số lượng, tên, kiểu và miền giá trị.
- Kiểu/kết quả trả về và caller dùng kết quả đó như thế nào.
- Giá trị rỗng/`None`, ngoại lệ và cách caller xử lý hoặc để lan truyền.
- Hiệu ứng phụ lên CSDL, mail, log hoặc trạng thái đối tượng.
- Gợi ý điều cần kiểm tra ở I6, nhưng không viết kết quả Pass/Fail.

Tạo hai tệp trong thư mục C1:

- `dac_ta_giao_dien.md`: hợp đồng quan sát được từ source, có cấu trúc rõ theo 6 ID.
- `response_giao_dien.md`: tóm tắt nguồn đã đối chiếu, các quyết định/điểm còn
  cần xác nhận và trạng thái thực hiện. Phân biệt sự thật đọc từ source với giả định.

Không thiết kế bộ test I6 trong bước này. Mọi RO/Result của ca chạy phải để trống
hoặc `Chưa chạy` đến khi pytest thực thi ở I7.
