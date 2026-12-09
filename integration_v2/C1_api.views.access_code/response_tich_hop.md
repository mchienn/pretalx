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
`None` mà caller không kiểm tra. Khi `send_draft` thật được lắp từ bước 5, mail vẫn
chưa lưu và hàm gửi ném `RuntimeError`. Ca này kiểm tra kết quả thực tế của hợp đồng
liên module, không sửa mã nguồn. Ghi nhận kết quả và phân loại ở I7.

## Stub và giới hạn

- `QueuedMail` và Celery task ở ngoài C1 nên không dùng implementation thật. Task
  dispatch không gọi broker và không phát email.
- `speaker_by_email` là module thật ở bước 6; helper truy vấn `submitters_for_event`
  và QuerySet được stub để cô lập phụ thuộc ngoài cụm.
- Root/delete và redeem dùng model/database test thật; các test gửi dùng mail object
  giả vì model mail nằm ngoài cụm.
- Chưa chạy pytest, chưa đo coverage-context, chưa ghi Pass/Fail. Sẽ làm các việc đó
  ở I7; nếu có lỗi cú pháp hoặc lỗi fixture, sửa trong I6 trước khi chốt.
- Đã kiểm tra cú pháp driver bằng `py_compile`; bước này không thực thi các test.
