# Response thiết kế test tích hợp — C2 (I6)

## Đã tạo

- Driver test: `kiemthu_tests/Integration_v2/test_C2_cfp_views_auth.py`.
- Bảng ca: `bo_test_tich_hop.md` và `bo_test_tich_hop.csv`.
- Sơ đồ lắp từng bước: `cum_C2_buoc_0.svg` đến `cum_C2_buoc_7.svg`.
- 17 kịch bản kiểm thử lặp theo từng bước lắp (tổng 87 ca trong CSV và JUnit),
  bảo đảm chạy hồi quy liên tiếp ở mọi bước sau khi một module mới được lắp thật.

## Điểm giao diện có chủ ý đưa vào bộ test

Hợp đồng của `person.signals.delete_user` (`src/pretalx/person/signals.py`) quy
định `db_delete` chỉ được đặt `True` khi bản ghi `User` sắp bị xóa khỏi CSDL.
Ca `C2-B7-G-TS-03` kết nối receiver thật ở bước 7 và kiểm tra `db_delete is False`
khi gọi `deactivate_user(user)` (ẩn danh hóa tại chỗ, không xóa dòng `User`).
Thực tế I7 ghi nhận `deactivate_user` truyền `db_delete=True`, nên ca này Fail và
được phân loại là lỗi sử dụng giao diện không đúng (truyền sai tham số).

## Stub và giới hạn

- Các phụ thuộc ngoài cụm của `mail.domain.send` (`render_to_mail`, `assert_rendered`,
  `delivery_text`, `delivery_html`, `to_recipients`, `mail_tasks`) được stub theo
  `stubs_C2.py`, không kết nối broker hay gửi email thật.
- `Event`, `User`, `Submission`, `SpeakerProfile`, `Team`, `ActivityLog` chạy thật
  trên CSDL test của Django để kiểm chứng hiệu ứng phụ và rollback giao dịch.
- I7 đã chạy 87 ca: 86 Pass, 1 Fail; coverage context xác nhận phủ 11/11 call-site.
