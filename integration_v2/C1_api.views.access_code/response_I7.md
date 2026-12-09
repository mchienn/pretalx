# Kết quả chạy tích hợp — C1 (I7)

## Kết quả chạy

- Bộ test C1: **43 passed**, 0 failed, 0 skipped.
- JUnit: `minh_chung/junit.xml` (43 testcase, không có failure/error).
- Log lệnh và coverage: `minh_chung/pytest.log`.
- Coverage data có context theo testcase: `.wb_cache/.coverage_C1`.
- Kiểm tra call-site bằng `tools/integration_v2/check_interfaces.py`:
  **6/6 chỗ nối được thực thi ở trạng thái module đích đã lắp thật (100%)**.
- Chi tiết testcase → call-site ở `phu_cho_noi.json`; RO/Result từng dòng ở
  `bo_test_tich_hop.csv`.

## Bằng chứng từng chỗ nối

| ID | Call-site | Bước dùng module thật | Context kiểm chứng |
|---|---|---:|---|
| C1-IF-01 | `perform_destroy → can_delete_access_code` (L52) | 1 | Ca xóa cho phép và bị từ chối ở B1–B6 |
| C1-IF-02 | `redeem_access_code → SubmissionError` (L32) | 2 | Ca bản ghi thiếu và hết lượt ở B2–B6 |
| C1-IF-03 | `send_access_code → speaker_by_email` (L63) | 6 | Ca có/không có profile ở B6 |
| C1-IF-04 | `send_access_code → build_trusted_mail` (L64) | 4 | Ca gửi trực tiếp và gửi tới speaker ở B4–B6 |
| C1-IF-05 | `send_access_code → save_draft` (L71) | 3 | Ca recipient và speaker ở B3–B6; cả ca không lưu được mail ở B5–B6 |
| C1-IF-06 | `send_access_code → send_draft` (L72) | 5 | Ca gửi thành công, dispatch lỗi và mail chưa lưu ở B5–B6 |

## Coverage theo module

Coverage tổng của bảy tệp module trong lệnh là **41% statement/branch tổng hợp**.
Đây không phải tiêu chí đạt I7: coverage.py đang tính cả các hàm khác ngoài sáu
call-site thuộc C1. Tiêu chí chỗ nối được đo riêng bằng context ở đúng dòng gọi và
đạt 6/6. Không diễn giải 41% module coverage thành độ phủ C2 hay độ phủ giao diện.

## Phân tích ca bất thường theo thiết kế

Ca `recipient=""` pass vì test xác nhận hành vi dự kiến của ca: queue không lưu mail,
`send_draft` thật ném `RuntimeError` do nhận đối tượng chưa lưu. Đây là hành vi giao
diện được ghi nhận ở I5/I6; không sửa mã nguồn pretalx.

Mail model và Celery task ngoài C1 được stub, nên không gửi thư thật và không kiểm tra
broker. Query helper `submitters_for_event` cũng được stub; module `speaker_by_email`
được chạy thật ở bước 6 với QuerySet giả để cô lập phụ thuộc ngoài cụm.
