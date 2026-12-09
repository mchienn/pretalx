# Bộ ca kiểm thử tích hợp — C4 (I6)

**Driver:** `kiemthu_tests/Integration_v2/test_C4_submission_domain_queries_question.py`.

## Cách chạy theo bước

- Bước 0–5 lần lượt lắp module thật theo `thu_tu_lap.md`; module dưới chưa lắp vẫn được stub tại alias của module gọi.
- Ca đã có được chạy lại ở các bước sau để kiểm tra hồi quy.
- Test dùng database test, không gọi dịch vụ ngoài. Các kết quả kỳ vọng lấy từ `dac_ta_giao_dien.md`.
- Mỗi ID trong bảng CSV tương ứng một node ID pytest; RO/Result chỉ được điền theo lần chạy I7.

## Ma trận ca

| ID mẫu | Bước | Interface | Nhóm | Mục tiêu |
|---|---:|---|---|---|
| `C4-Bk-L-G-TS-01` | 0–5 | `questions_for_user → is_reviewer` (L63), `questions_for_user → can_view_speaker_names` (L65), hai lời gọi tới `user_reviewer_teams_in_event` (L13/L25) | L, G-TS | Reviewer được xem câu hỏi hiển thị và câu hỏi dành cho reviewer khi phase cho phép |
| `C4-Bk-G-KQ-01` | 0–5 | Cùng bốn call-site rule ở trên | G-KQ | Reviewer team buộc ẩn tên; chỉ câu hỏi public được trả về |
| `C4-Bk-L-G-KQ-02` | 0–5 | `questions_for_user → is_reviewer` (L63), `is_reviewer → user_reviewer_teams_in_event` (L25) | L, G-KQ | User không thuộc reviewer team không thấy câu hỏi private |
| `C4-Bk-L-G-TS-02` | 2–5 | `question_scope_speakers → submitters_for_event` (L114) | L, G-TS | Scope mặc định bao gồm speaker ORGA độc lập, loại speaker CFP chưa có submission |
| `C4-Bk-G-KQ-03` | 2–5 | `question_scope_speakers → submitters_for_event` (L115) | G-KQ | Scope chỉ trả speaker của submission được chọn |
| `C4-Bk-L-G-HU-01` | 2–5 | `count_missing_answers → submitters_for_event` (L204) | L, G-HU | Đếm speaker thuộc scope chưa trả lời câu hỏi |
| `C4-B5-L-G-TS-03` | 5 | `speaker_by_email → SpeakerRole.objects.filter` | L, G-TS | Khi trùng email, ưu tiên profile có submission |

`k` là từng bước áp dụng trong cột Bước. Các ca theo scope được bắt đầu khi `person.domain.queries.profile` được lắp thật; ca ORM của `SpeakerRole` chỉ áp dụng ở bước 5.
