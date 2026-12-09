# Kết quả chạy tích hợp — C4 (I7)

## Kết quả chạy

- Bộ test C4: **31 passed**, **0 failed**, **0 skipped**.
- JUnit: `minh_chung/junit.xml`; log pytest: `minh_chung/pytest.log`.
- Coverage context theo test: `.wb_cache/.coverage_C4`.
- Call-site thật: **8/8 (100%)**, chi tiết testcase và context ở `phu_cho_noi.json`.
- Unit evidence I3: đủ **8/8** đơn vị có giao diện trong cụm.

## Bằng chứng từng chỗ nối

| ID | Call-site | Module đích thật từ bước |
|---|---|---:|
| C4-IF-01 | `can_view_speaker_names → user_reviewer_teams_in_event` (L13) | 4 |
| C4-IF-02 | `speaker_by_email → SpeakerRole.objects.filter` (L22) | 5 |
| C4-IF-03 | `is_reviewer → user_reviewer_teams_in_event` (L25) | 4 |
| C4-IF-04 | `questions_for_user → is_reviewer` (L63) | 3 |
| C4-IF-05 | `questions_for_user → can_view_speaker_names` (L65) | 1 |
| C4-IF-06 | `question_scope_speakers → submitters_for_event` (L114) | 2 |
| C4-IF-07 | `question_scope_speakers → submitters_for_event` (L115) | 2 |
| C4-IF-08 | `count_missing_answers → submitters_for_event` (L204) | 2 |

Coverage statement/branch tổng hợp không được dùng thay cho tiêu chí coverage context của call-site. Ca ORM chạy trên database test; không gọi dịch vụ ngoài.
