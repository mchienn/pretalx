# Thứ tự tích hợp từ trên xuống — C1

Gốc: `api.views.access_code`. Tích hợp theo chiều rộng: xong tầng 1, sau đó lần lượt
các module tầng 2 theo tên. Sau mỗi bước, chạy lại các ca của bước 0 và mọi bước
đã hoàn tất trước đó.

| Bước | Module chuyển thành thật | Module C1 còn stub | Chỗ nối mới | Ca đơn vị làm nền / driver |
|---:|---|---|---|---|
| 0 | `api.views.access_code` | `submission.domain.access_code`, `common.exceptions`, `mail.domain.queue`, `mail.domain.render`, `mail.domain.send`, `person.domain.queries.profile` | Không; kiểm tra gốc với stub | `V2-215` `SubmitterAccessCodeViewSet.perform_destroy` |
| 1 | `submission.domain.access_code` | `common.exceptions`, `mail.domain.queue`, `mail.domain.render`, `mail.domain.send`, `person.domain.queries.profile` | `perform_destroy → can_delete_access_code` (L52) | Lấy lại `V2-215`; mô-đun nền `submission.models` dùng thật với DB test |
| 2 | `common.exceptions` | `mail.domain.queue`, `mail.domain.render`, `mail.domain.send`, `person.domain.queries.profile` | `redeem_access_code → SubmissionError` (L32) | `IU-030`; driver gọi `redeem_access_code` |
| 3 | `mail.domain.queue` | `mail.domain.render`, `mail.domain.send`, `person.domain.queries.profile` | `send_access_code → save_draft` (L71) | `IU-031`; driver gọi `send_access_code`; back-edge queue → render/send vẫn stub |
| 4 | `mail.domain.render` | `mail.domain.send`, `person.domain.queries.profile` | `send_access_code → build_trusted_mail` (L64) | `IU-013`, `IU-031`; `mail.models.QueuedMail` nằm ngoài C1 và vẫn stub |
| 5 | `mail.domain.send` | `person.domain.queries.profile` | `send_access_code → send_draft` (L72) | `V2-033`, `IU-031`; back-edge send → render dùng thật sau bước 4 |
| 6 | `person.domain.queries.profile` | Không còn module C1 nào | `send_access_code → speaker_by_email` (L63) | `IU-022`, `IU-031` |

## Cấu hình stub

Các alias được thay bằng `monkeypatch` tại module gọi, không thay trực tiếp module
được import. Bảng theo từng bước nằm trong [stubs_C1.py](./stubs_C1.py). Cạnh
phụ thuộc ngược trong `cum_tich_hop.csv` không tạo bước lắp mới; giữ stub cho tới
khi module đích được lắp thật. `mail.models.QueuedMail` nằm ngoài C1, nên vẫn là
stub xuyên suốt, trừ khi được xếp vào tầng nền trong hồ sơ chung.

## Lưu ý về driver

Các lời gọi `redeem_access_code` và `send_access_code` không thể được kích hoạt
bởi `perform_destroy` ở gốc. Do đó driver phải gọi trực tiếp hàm public của module
trên chứa chỗ nối (ví dụ `redeem_access_code` hoặc `send_access_code`) cho các
bước tương ứng; driver ở bước 0–1 gọi API root. Điều này cần được giữ nhất quán
trong bảng ca I6 để mọi chỗ nối trong C1 có thể được thực thi.

## Quy tắc hồi quy

Ở bước `k`, chạy lại toàn bộ ca của các bước `0..k-1` rồi mới đánh giá ca mới.
Không ghi Pass/Fail cho đến khi chạy thật; mỗi bước phải có ảnh `cum_C1_buoc_k.svg`.
