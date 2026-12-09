# Thứ tự tích hợp từ trên xuống — C4

Gốc: `submission.domain.queries.question`. Theo chiều rộng; sau mỗi bước chạy lại các ca của những bước trước.

| Bước | Module chuyển thành thật | Module Cx còn stub | Chỗ nối mới | Ca đơn vị làm nền / driver |
|---:|---|---|---|---|
| 0 | `submission.domain.queries.question` | `orga.rules`, `person.domain.queries.profile`, `person.rules`, `event.domain.queries.team`, `submission.models.submission` | Không — kiểm tra root với stub | Driver theo interface |
| 1 | `orga.rules` | `person.domain.queries.profile`, `person.rules`, `event.domain.queries.team`, `submission.models.submission` | questions_for_user → can_view_speaker_names (L65) | V2-041 questions_for_user |
| 2 | `person.domain.queries.profile` | `person.rules`, `event.domain.queries.team`, `submission.models.submission` | question_scope_speakers → submitters_for_event (L114); question_scope_speakers → submitters_for_event (L115); count_missing_answers → submitters_for_event (L204) | IU-033 question_scope_speakers, IU-032 count_missing_answers |
| 3 | `person.rules` | `event.domain.queries.team`, `submission.models.submission` | questions_for_user → is_reviewer (L63) | V2-041 questions_for_user |
| 4 | `event.domain.queries.team` | `submission.models.submission` | can_view_speaker_names → user_reviewer_teams_in_event (L13); is_reviewer → user_reviewer_teams_in_event (L25) | V2-311 can_view_speaker_names, IU-028 is_reviewer |
| 5 | `submission.models.submission` | Không còn | speaker_by_email → SpeakerRole.objects.filter (L22) | IU-022 speaker_by_email |

## Stub config

Các alias nội bộ và cạnh ngược được sinh trong [`stubs_C4.py`](./stubs_C4.py) từ cây/call-site I1.
Module nền dùng thật; module ngoài cụm không nền được stub tại alias mà ca I6 đi qua.

## Driver và hồi quy

Driver gọi hàm public chứa từng chỗ nối. Từ bước kế tiếp, chạy lại các ca đã có rồi mới đánh giá ca mới.
Ảnh trạng thái lắp từng bước: `cum_C4_buoc_<k>.svg`.

## Nguồn sinh

Sinh bởi `tools/integration_v2/build_cluster_dossiers.py` từ `cum_tich_hop.csv`, `loi_goi_cho_noi.csv`, `summary.json` và `danh_sach_don_vi.csv`.
