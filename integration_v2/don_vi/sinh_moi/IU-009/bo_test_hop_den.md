# Kiểm thử Hộp đen — IU-009 (`get_login_redirect`)

- **File nguồn:** `src/pretalx/common/views/redirect.py` (dòng 92–113)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_009_get_login_redirect.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-009 (get_login_redirect) — Bộ test Hộp đen.

Biến đầu vào: request.GET (có/không `next`, có/không tham số khác), request.path (bắt đầu /orga
hay không), request.event (có/không), kết quả is_htmx (bool, stub), kết quả get_htmx_current_url
(str / None, stub). Độ dài giá trị `next` có biên B = 0 (rỗng → dùng path): xét {0, 1}.
Các hàm phụ thuộc build_login_redirect_url, htmx_redirect được thay bằng stub ghi lại lời gọi.
nom: GET "/democon/cfp" không query, không htmx, không có event.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài next | 0 (B); 1 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | không htmx, không next (P1) |
| GET | P2 (có next và tham số khác) |
| path | P3 (bắt đầu /orga) |
| request.event | P4 (có sự kiện) |
| htmx | P5 (htmx, có URL hiện tại); P6 (htmx, không có URL hiện tại) |

## 3. Bảng Test Case Hộp đen (8 ca chạy, 8 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-009-BB-01` | Phân hoạch | All-nom: không htmx, không next (P1) | is_htmx → False | get_login_redirect(GET "/democon/cfp") | HTTP 302 tới "/login/?next=STUB"; build(None, "/democon/cfp", orga=False, absolute=True, extra_params="") | Đúng như kết quả mong đợi | **Pass** |
| `IU-009-BB-02` | Phân hoạch | GET: P2 (có next và tham số khác) | is_htmx → False | get_login_redirect(GET "/democon/cfp?next=/democon/me/&lang=vi") | build nhận next_url "/democon/me/", extra_params "lang=vi" | Đúng như kết quả mong đợi | **Pass** |
| `IU-009-BB-03` | Biên | Độ dài next = 0 (B) | is_htmx → False | get_login_redirect(GET "/democon/cfp?next=") | next_url = "/democon/cfp" (dùng path) | Đúng như kết quả mong đợi | **Pass** |
| `IU-009-BB-04` | Cận biên | Độ dài next = 1 (B+1) | is_htmx → False | get_login_redirect(GET "/democon/cfp?next=/") | next_url = "/" | Đúng như kết quả mong đợi | **Pass** |
| `IU-009-BB-05` | Phân hoạch | path: P3 (bắt đầu /orga) | is_htmx → False | get_login_redirect(GET "/orga/event/") | build nhận orga=True | Đúng như kết quả mong đợi | **Pass** |
| `IU-009-BB-06` | Phân hoạch | request.event: P4 (có sự kiện) | is_htmx → False | get_login_redirect(GET "/democon/cfp", request.event=E) | build nhận event = E | Đúng như kết quả mong đợi | **Pass** |
| `IU-009-BB-07` | Phân hoạch | htmx: P5 (htmx, có URL hiện tại) | is_htmx → True; current → "/democon/me/" | get_login_redirect(GET "/democon/fragment?lang=vi") | Trả htmx_redirect("/login/?next=STUB"); build nhận next_url "/democon/me/", extra_params "" | Đúng như kết quả mong đợi | **Pass** |
| `IU-009-BB-08` | Phân hoạch | htmx: P6 (htmx, không có URL hiện tại) | is_htmx → True; current → None | get_login_redirect(GET "/democon/fragment?lang=vi") | Trả htmx_redirect; next_url "/democon/fragment", extra_params "lang=vi" | Đúng như kết quả mong đợi | **Pass** |
