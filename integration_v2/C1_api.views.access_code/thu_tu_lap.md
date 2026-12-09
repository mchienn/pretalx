# Thứ tự tích hợp từ trên xuống — C1

Gốc: `api.views.access_code`. Theo chiều rộng; sau mỗi bước chạy lại các ca của những bước trước.

| Bước | Module chuyển thành thật | Module Cx còn stub | Chỗ nối mới | Ca đơn vị làm nền / driver |
|---:|---|---|---|---|
| 0 | `api.views.access_code` | `submission.domain.access_code`, `common.exceptions`, `mail.domain.queue`, `mail.domain.render`, `mail.domain.send`, `person.domain.queries.profile` | Không — kiểm tra root với stub | Driver theo interface |
| 1 | `submission.domain.access_code` | `common.exceptions`, `mail.domain.queue`, `mail.domain.render`, `mail.domain.send`, `person.domain.queries.profile` | SubmitterAccessCodeViewSet.perform_destroy → can_delete_access_code (L52) | V2-215 SubmitterAccessCodeViewSet.perform_destroy |
| 2 | `common.exceptions` | `mail.domain.queue`, `mail.domain.render`, `mail.domain.send`, `person.domain.queries.profile` | redeem_access_code → SubmissionError (L32) | IU-030 redeem_access_code |
| 3 | `mail.domain.queue` | `mail.domain.render`, `mail.domain.send`, `person.domain.queries.profile` | send_access_code → save_draft (L71) | IU-031 send_access_code |
| 4 | `mail.domain.render` | `mail.domain.send`, `person.domain.queries.profile` | send_access_code → build_trusted_mail (L64) | IU-031 send_access_code |
| 5 | `mail.domain.send` | `person.domain.queries.profile` | send_access_code → send_draft (L72) | IU-031 send_access_code |
| 6 | `person.domain.queries.profile` | Không còn | send_access_code → speaker_by_email (L63) | IU-031 send_access_code |

## Stub config

Các alias nội bộ và cạnh ngược được sinh trong [`stubs_C1.py`](./stubs_C1.py) từ cây/call-site I1.
Module nền dùng thật; module ngoài cụm không nền được stub tại alias mà ca I6 đi qua.

## Driver và hồi quy

Driver gọi hàm public chứa từng chỗ nối. Từ bước kế tiếp, chạy lại các ca đã có rồi mới đánh giá ca mới.
Ảnh trạng thái lắp từng bước: `cum_C1_buoc_<k>.svg`.

## Nguồn sinh

Sinh bởi `tools/integration_v2/build_cluster_dossiers.py` từ `cum_tich_hop.csv`, `loi_goi_cho_noi.csv`, `summary.json` và `danh_sach_don_vi.csv`.
