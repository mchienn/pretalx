# C4 — Tích hợp bottom-up

Phạm vi duy nhất của hồ sơ này là cụm C4: `submission.domain.queries.question`
và các phụ thuộc trong cây C4. Không sửa hay thay thế hồ sơ C1–C3. Bộ test gọi
trực tiếp các hàm production và dùng database test cùng Django ORM thật; không
dùng `monkeypatch`, `MagicMock`, stub hay driver giả.

## Thứ tự lắp và chạy

Quy tắc: lắp từ các lá lên gốc. Mỗi lượt chạy lại toàn bộ ca của các bước trước
để kiểm tra hồi quy rồi thêm các ca của bước hiện tại. Các test chạy trong cùng
môi trường Python/Django của pretalx; dữ liệu được tạo bằng factories và tồn tại
trong database test.

| Bước | Module thật đã được tích hợp | Chỗ nối mới được kiểm | Ca của bước |
|---|---|---|---|
| B1 — lá | `event.domain.queries.team`; `submission.models.submission` | Lọc reviewer team theo organiser/event; quan hệ ORM thật `SpeakerRole` giữa speaker và submission | `C4-B1-*` — 2 ca |
| B2 | B1 + `orga.rules` | `can_view_speaker_names` gọi truy vấn team thật; cho phép tên theo review phase hoặc ẩn theo chính sách team | `C4-B2-*` — 2 ca |
| B3 | B2 + `person.rules` | `is_reviewer` gọi truy vấn team thật với reviewer, non-reviewer và anonymous | `C4-B3-*` — 1 ca |
| B4 | B3 + `person.domain.queries.profile` | `submitters_for_event`; `speaker_by_email` dùng `SpeakerRole.objects.filter` thật để ưu tiên speaker có submission | `C4-B4-*` — 3 ca |
| B5 — gốc | B4 + `submission.domain.queries.question` | `questions_for_user`, `question_scope_speakers` và `count_missing_answers` gọi các module bên dưới thật | `C4-B5-*` — 7 ca |

Các bước trên là các lượt kiểm thử tích luỹ, không phải thay thế module bằng
phiên bản giả tại từng bước. Mã nguồn thật được import ở mọi lượt; việc chia bước
giúp xác định thời điểm mỗi tầng được đưa vào phạm vi kiểm tra và chạy hồi quy.

## Phân tích chỗ nối và trường hợp

| Interface | L — luồng chính | G-TS — truyền tham số | G-KQ — kết quả trả về | G-HU — ngoại lệ/hiệu ứng phụ | Ca |
|---|---|---|---|---|---|
| IF-01 `questions_for_user → is_reviewer` | Reviewer được phân loại bằng membership thật | User và event hiện tại được truyền qua | `True` dẫn tới lọc reviewer; `False` không vào nhánh reviewer | Anonymous trả `False`; không thay đổi dữ liệu | `C4-B3-L-G-HU-01`, `C4-B5-L-01`, `C4-B5-G-HU-03` |
| IF-02 `questions_for_user → can_view_speaker_names` | Reviewer xem câu hỏi theo review phase | Cùng user/event và chính sách phase/team thật | Cho phép câu hỏi reviewer-visible khi được phép; anonymised giới hạn về public | Team force-hide có ưu tiên, không ghi dữ liệu | `C4-B2-L-01`, `C4-B2-G-KQ-01`, `C4-B5-L-01`, `C4-B5-G-KQ-02` |
| IF-03 `question_scope_speakers(None) → submitters_for_event(include_bare=True)` | Scope mặc định lấy submitters của event | Truyền event và `include_bare=True` | Trả speaker có submission hợp lệ cùng bare ORGA/IMPORT | Bare CFP và draft-only không được tính; chỉ đọc | `C4-B4-L-G-TS-01`, `C4-B5-L-04` |
| IF-04 `question_scope_speakers(submissions) → submitters_for_event` | Scope được giới hạn vào submissions chỉ định | Truyền event rồi lọc theo submissions | Chỉ speaker thuộc submissions được chọn, kết quả distinct; filter rỗng trả rỗng | Không ghi DB | `C4-B5-G-KQ-05`, `C4-B5-G-KQ-06` |
| IF-05 `count_missing_answers → submitters_for_event(include_bare=True)` | Đếm câu trả lời thiếu của speaker trong scope | Truyền `question.event`, bật bare profiles | Số thiếu bằng submitter đủ điều kiện trừ số đã trả lời, chặn dưới ở 0 | Không tạo/sửa câu trả lời | `C4-B5-L-G-HU-07` |
| IF-06 `can_view_speaker_names → user_reviewer_teams_in_event` | Dùng team reviewer áp dụng cho event | User/event truyền nguyên vẹn | Team force-hide có thể làm kết quả `False`, nếu không xét phase | Query thật, không stub | `C4-B1-L-01`, `C4-B2-*`, `C4-B5-L-01`, `C4-B5-G-KQ-02` |
| IF-07 `is_reviewer → user_reviewer_teams_in_event` | Kiểm tra reviewer membership trong event | User/event truyền nguyên vẹn | Có team phù hợp → `True`; không có hoặc anonymous → `False` | Query thật, không ghi DB | `C4-B1-L-01`, `C4-B3-L-G-HU-01`, `C4-B5-L-01`, `C4-B5-G-HU-03` |
| IF-08 `speaker_by_email → SpeakerRole.objects.filter` | Chọn profile cho email liên hệ | Profile speaker được liên kết qua submission thật | Profile có submission được ưu tiên; không có submitter phù hợp trả `None` | ORM `Exists`/`SpeakerRole` thật, chỉ đọc | `C4-B1-G-TS-01`, `C4-B4-G-KQ-01`, `C4-B4-G-TS-02` |

Không thêm test riêng cho nhánh không có event ở IF-07 vì IF-07 trong cụm này
được gọi từ `questions_for_user(event, user)` với event hợp lệ; trường hợp đó
không phải chỗ nối phát sinh từ luồng thuộc phạm vi. Các kết quả của test được
ghi sau khi chạy, không điền trước vào cột kết quả.

## Lập luận số ca và độ phủ

Thiết kế gồm 15 ca: 2 ca lá (team query và quan hệ `SpeakerRole`), 2 ca policy
hiện/ẩn tên, 1 ca phân loại reviewer, 3 ca truy vấn profile, và 7 ca của module
gốc. Hai điều kiện allow/hide ở IF-02 được tách vì cùng review phase nhưng kết
quả chính sách team khác nhau. IF-03 và IF-04 tách `submissions=None` với
queryset xác định; queryset rỗng có ca riêng vì là giá trị khác với `None`.
Case speaker-by-email tách profile có submission và không có eligible profile.

Call-site coverage được tính bằng coverage context theo từng hàm test, không
suy ra từ số ca Pass. Phạm vi là 8 call-site trong đặc tả C4; đây không phải
tuyên bố 100% line/branch coverage của toàn bộ pretalx.

## Chạy

Từ thư mục `kiemthu_tests`, chạy lần lượt các lượt tích luỹ:

```powershell
..\.venv\Scripts\python.exe -m pytest -m integration -k "C4_B1" -c pytest.ini Integration_bottom_up\test_C4_question_queries.py --junitxml=..\integration_bottom_up\C4\junit_B1.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -k "C4_B1 or C4_B2" -c pytest.ini Integration_bottom_up\test_C4_question_queries.py --junitxml=..\integration_bottom_up\C4\junit_B1_B2.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -k "C4_B1 or C4_B2 or C4_B3" -c pytest.ini Integration_bottom_up\test_C4_question_queries.py --junitxml=..\integration_bottom_up\C4\junit_B1_B2_B3.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -k "C4_B1 or C4_B2 or C4_B3 or C4_B4" -c pytest.ini Integration_bottom_up\test_C4_question_queries.py --junitxml=..\integration_bottom_up\C4\junit_B1_B2_B3_B4.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -c pytest.ini Integration_bottom_up\test_C4_question_queries.py --junitxml=..\integration_bottom_up\C4\junit.xml -q
```

Sau các lượt tích luỹ, chạy toàn bộ file một lần nữa với `pytest-cov` cho sáu
module C4, `--cov-branch --cov-context=test`, rồi xuất
`coverage_contexts.json` bằng `coverage json --show-contexts`. Script
`tools/integration_bottom_up/summarize_c4.py` tổng hợp JUnit, ca và 8 call-site.

Lệnh đo coverage đã dùng:

```powershell
..\.venv\Scripts\python.exe -m pytest -m integration -c pytest.ini Integration_bottom_up\test_C4_question_queries.py --junitxml=..\integration_bottom_up\C4\junit.xml --cov=pretalx.event.domain.queries.team --cov=pretalx.submission.models.submission --cov=pretalx.orga.rules --cov=pretalx.person.rules --cov=pretalx.person.domain.queries.profile --cov=pretalx.submission.domain.queries.question --cov-branch --cov-context=test --cov-report= --cov-fail-under=0 -q
..\.venv\Scripts\python.exe -m coverage json --show-contexts -o ..\integration_bottom_up\C4\coverage_contexts.json
```

## Kết quả chạy

Chạy ngày 2026-12-18 trên database test của dự án, bằng Python 3.13 và pytest.
Tổng cộng **15/15 Pass, 0 Fail, 0 Skip**; tất cả 8/8 call-site có coverage
context từ test C4. Các lượt tích luỹ đều đạt:

| Lượt | Test được chạy tích luỹ | Kết quả |
|---|---:|---|
| B1 | 2 | 2 Pass |
| B1+B2 | 4 | 4 Pass |
| B1+B2+B3 | 5 | 5 Pass |
| B1+B2+B3+B4 | 8 | 8 Pass |
| B1+B2+B3+B4+B5 | 15 | 15 Pass |

| Chỗ nối | Có test context |
|---|---|
| IF-01 đến IF-08 | **8/8** |

Coverage trên đây đo việc test đi qua các lời gọi giữa module C4, không phải
tuyên bố 100% line/branch coverage. Các test gọi mã production và ORM thật; không
có test double. Kết quả từng ca và test phủ mỗi lời gọi xem trong các CSV; JUnit
chứng minh từng lượt tích luỹ.

## Minh chứng

- Test: `kiemthu_tests/Integration_bottom_up/test_C4_question_queries.py`
- Danh sách ca: `ca_kiem_thu.csv`
- Kết quả theo ca: `bo_test_tich_hop.csv`
- Coverage theo call-site: `callsite_coverage.csv`
- JUnit tích luỹ: `junit_B1.xml` đến `junit.xml`
- Coverage contexts: `coverage_contexts.json`
- Sơ đồ lắp: `cum_C4_buoc_B1.svg` đến `cum_C4_buoc_B5.svg`
- Log console: `pytest_B1.log`, `pytest_B1_B2.log`,
  `pytest_B1_B2_B3.log`, `pytest_B1_B2_B3_B4.log`,
  `pytest_B1_B2_B3_B4_B5.log`, `pytest_coverage.log`
