# Kết quả đặc tả giao diện — C4

Đã lập đặc tả cho 8 lời gọi qua chỗ nối thuộc cụm C4 trong `dac_ta_giao_dien.md`. Đặc tả dựa trên mã nguồn hiện tại và danh sách call-site ở `cay.txt`; chưa ghi nhận kết quả chạy.

Các nhóm giao diện:

- Quyền reviewer và quyền xem tên diễn giả: `questions_for_user` → `is_reviewer` / `can_view_speaker_names`.
- Truy vấn speaker theo scope: `question_scope_speakers` và `count_missing_answers` → `submitters_for_event`.
- Tra cứu reviewer team: hai predicate gọi `user_reviewer_teams_in_event`.
- ORM: `speaker_by_email` dùng `SpeakerRole.objects.filter` trong subquery `Exists`.

Tất cả 8 giao diện có ca nhóm G dự kiến trong bảng test tích hợp.
