# Response thiết kế test tích hợp — C1 (I6)

## Đã tạo

- Driver test: `kiemthu_tests/Integration_v2/test_C1_api_views_access_code.py`.
- Bảng ca: `bo_test_tich_hop.md` và `bo_test_tich_hop.csv`.
- Sơ đồ lắp từng bước: `cum_C1_buoc_0.svg` đến `cum_C1_buoc_6.svg`.
- Các module internal chưa lắp được thay tại alias của module gọi. Driver ở gốc gọi
  `perform_destroy`; các driver cho redeem và gửi mã gọi trực tiếp hàm public tương ứng.
- Ca của bước trước được parameterize để chạy lại ở mọi bước lắp sau.
- CSV có 43 dòng ca thực thi dự kiến (không tính header), tương ứng các giá trị
  tham số theo bước trong driver.

## Điểm giao diện có chủ ý đưa vào bộ test

Nếu `speaker_by_email` không trả profile và `recipient` rỗng, `save_draft` trả
`None`; hợp đồng tích hợp yêu cầu caller dừng và trả `False`. Ca I7 xác nhận caller
vẫn gọi `send_draft` thật từ bước 5, khiến hàm ném `RuntimeError`. Hai ca bước 5–6
được ghi Fail và phân loại lỗi giao diện trong CSV.

## Stub và giới hạn

- `QueuedMail` và Celery task ở ngoài C1 nên không dùng implementation thật. Task
  dispatch không gọi broker và không phát email.
- `speaker_by_email` và helper ORM `submitters_for_event` chạy thật ở bước 6 với
  `Event`/`SpeakerProfile` trong database test.
- Root/delete và redeem dùng model/database test thật; các test gửi dùng mail object
  giả vì model mail nằm ngoài cụm.
- I7 đã chạy 43 ca: 41 Pass, 2 Fail ở trường hợp recipient rỗng. Coverage context
  xác nhận đủ 6/6 call-site; JUnit và log được lưu trong `minh_chung/`.
