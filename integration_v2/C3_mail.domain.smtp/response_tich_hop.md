# Response thiết kế test tích hợp — C3 (I6)

## Đã tạo

- Driver test: `kiemthu_tests/Integration_v2/test_C3_mail_domain_smtp.py`.
- Bảng ca: `bo_test_tich_hop.md` và `bo_test_tich_hop.csv` (97 dòng ca thực thi theo từng bước `0..8`).
- Sơ đồ lắp từng bước: `cum_C3_buoc_0.svg` đến `cum_C3_buoc_8.svg`.
- Các alias nội bộ chưa lắp được patch tại module gọi theo `stubs_C3.py`; ca của bước trước được parameterize chạy hồi quy qua mọi bước lắp tiếp theo tới bước 8.

## Stub và giới hạn

- Các phụ thuộc ngoài cụm trong `stubs_C3.py` (`common.views.redirect.safelink`, `mail.domain.placeholders.*`, `mail.domain.recipient.*`, `mail.signals.register_mail_placeholders`, `schedule.domain.notifications.*`) được giữ ở trạng thái stub từ bước lắp module gọi tương ứng (`B5`, `B7`).
- `deliver_persisted` dùng database test và Django `locmem` outbox (`mailoutbox`) nên không mở kết nối SMTP thật.
- `create_connection` stub `mail.smtp.socket` (`getaddrinfo` và `socket`) để kiểm tra hợp đồng SSRF với `should_block_access` mà không mở mạng thật.
- I7 đã chạy 97 ca: **97 Pass, 0 Fail**. Coverage context (`COVERAGE_CORE=ctrace` + `coverage_khong_loai_noqa.toml`) xác nhận đủ **14/14** call-site; JUnit và log được lưu trong `minh_chung/`.
