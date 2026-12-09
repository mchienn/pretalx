# Đặc tả giao diện — C4

Phạm vi: 8 lời gọi qua 6 cạnh cây trong `cay.txt`. Đây là hợp đồng quan sát từ mã nguồn, không phải kết quả chạy test. Module ngoài cụm theo `stubs_C4.py` vẫn là stub.

## Quy ước

- `event`, `user`, `question`, `submission`, `speaker` là các đối tượng Django tương ứng; test tích hợp dùng database test.
- Tham số/kết quả được kiểm tra theo kiểu thực tế mà caller truyền và dùng.
- Ngoại lệ không bị caller xử lý tại chỗ phải được để lan truyền.

## C4-IF-01 — `questions_for_user → is_reviewer` (L63)

**Bên gọi:** `questions_for_user(event, user)` trong `submission.domain.queries.question`.

**Bên được gọi:** `is_reviewer(user, event)` trong `person.rules`.

**Điều kiện gọi:** user không ẩn danh và không có quyền `submission.orga_update_submission` trên event.

**Dữ liệu/kết quả:** truyền đúng user và event; predicate trả `bool`. Predicate trả `False` nếu user thiếu, ẩn danh hoặc event không có; trường hợp còn lại có kết quả đúng khi user thuộc ít nhất một reviewer team trong event.

**Hiệu ứng:** kết quả quyết định có đi vào nhánh lọc câu hỏi dành cho reviewer hay không. Predicate lấy team qua `user_reviewer_teams_in_event`.

## C4-IF-02 — `questions_for_user → can_view_speaker_names` (L65)

**Điều kiện gọi:** nhánh reviewer hạn chế sau khi IF-01 trả `True`.

**Bên được gọi:** `can_view_speaker_names(user, event)` trong `orga.rules`. `Event.event` trả lại chính event.

**Dữ liệu/kết quả:** truyền user và event; trả `bool`. Trả `False` nếu tất cả reviewer team phù hợp buộc ẩn tên; nếu không, dựa trên review phase đang hoạt động và cờ cho phép hiện tên.

**Caller sử dụng kết quả:** `True` cho phép câu hỏi đang hoạt động hiển thị với reviewer hoặc câu hỏi target REVIEWER; `False` giới hạn về câu hỏi public.

## C4-IF-03 — `question_scope_speakers → submitters_for_event` (L114)

**Điều kiện gọi:** `submissions is None`.

**Bên được gọi:** `submitters_for_event(event, include_bare=True)` trong `person.domain.queries.profile`.

**Kết quả:** QuerySet speaker thuộc event có submission phù hợp hoặc speaker không có submission thuộc nguồn ORGA/IMPORT. Caller trả QuerySet đó, không lọc thêm.

## C4-IF-04 — `question_scope_speakers → submitters_for_event` (L115)

**Điều kiện gọi:** `submissions` khác `None`, kể cả tập rỗng.

**Dữ liệu/kết quả:** gọi `submitters_for_event(event)` (không bật `include_bare`), rồi lọc `submissions__in=submissions` và `distinct()`. Kết quả là QuerySet chỉ gồm speaker gắn với submission được chọn; tập submission rỗng cho kết quả rỗng.

## C4-IF-05 — `count_missing_answers → submitters_for_event` (L204)

**Điều kiện gọi:** target câu hỏi là SPEAKER và `filter_speakers` rỗng/không truyền.

**Bên được gọi:** `submitters_for_event(question.event, include_bare=True)`.

**Kết quả:** số thiếu là `max(số speaker trong scope - số câu trả lời sau lọc, 0)`. Target SUBMISSION dùng submission scope; target REVIEWER trả 0 và không đi qua giao diện này.

**Hiệu ứng:** chỉ đọc câu trả lời và tập speaker; không ghi dữ liệu.

## C4-IF-06 — `can_view_speaker_names → user_reviewer_teams_in_event` (L13)

**Bên được gọi:** `user_reviewer_teams_in_event(user, event)` trong `event.domain.queries.team`.

**Kết quả:** danh sách reviewer team của user cùng organiser và áp dụng cho event qua `all_events` hoặc `limit_event_pks`. Nếu danh sách không rỗng và tất cả team bật `force_hide_speaker_names`, IF-02 trả `False`; nếu không, xét review phase.

## C4-IF-07 — `is_reviewer → user_reviewer_teams_in_event` (L25)

**Bên được gọi:** cùng hàm team ở IF-06.

**Điều kiện/kết quả:** `is_reviewer` trả `False` cho user ẩn danh/không hợp lệ hoặc object không có event; nếu hợp lệ, trả bool theo việc danh sách reviewer team có rỗng hay không.

## C4-IF-08 — `speaker_by_email → SpeakerRole.objects.filter` (L22)

**Bên được gọi:** `SpeakerRole.objects.filter(speaker=OuterRef("pk"))` trong `person.domain.queries.profile`.

**Kết quả:** QuerySet dùng làm subquery `Exists`, đánh dấu profile có submission. `speaker_by_email` ưu tiên profile có submission rồi sắp theo `pk`; kết quả là profile đầu tiên hoặc `None`.

**Hiệu ứng:** truy vấn ORM chỉ đọc; không tạo/sửa submission hoặc speaker.

## Ca kiểm tra tối thiểu

Mỗi interface cần ít nhất một ca nhóm G; call-site được tính phủ khi chạy với module đích đã lắp thật. Các giá trị quan sát thực tế được ghi sau I7, không điền trước.
