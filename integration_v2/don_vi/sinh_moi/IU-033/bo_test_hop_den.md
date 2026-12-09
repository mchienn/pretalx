# Kiểm thử Hộp đen — IU-033 (`question_scope_speakers`)

- **File nguồn:** `src/pretalx/submission/domain/queries/question.py` (dòng 111–115)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_033_question_scope_speakers.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-033 (question_scope_speakers) — Bộ test Hộp đen.

Biến đầu vào: event, submissions (None / tập rỗng / tập có phần tử). submitters_for_event → stub
ghi lại chuỗi lời gọi. Biên: số phần tử submissions B = 0 (khác None): xét {0, 1}.
nom: submissions None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số phần tử submissions | 0 (B, danh sách rỗng); 1 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | submissions None (P1) |
| submissions | P2 (có 2 đề xuất) |

## 3. Bảng Test Case Hộp đen (4 ca chạy, 4 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-033-BB-01` | Phân hoạch | All-nom: submissions None (P1) | Không | question_scope_speakers(E) | submitters_for_event(E, include_bare=True), không lọc thêm | Đúng như kết quả mong đợi | **Pass** |
| `IU-033-BB-02` | Phân hoạch | submissions: P2 (có 2 đề xuất) | Không | question_scope_speakers(E, ["S1", "S2"]) | submitters_for_event(E) rồi filter(submissions__in=["S1", "S2"]).distinct() | Đúng như kết quả mong đợi | **Pass** |
| `IU-033-BB-03` | Biên | Số phần tử submissions = 0 (B, danh sách rỗng) | Không | question_scope_speakers(E, []) | submitters_for_event(E).filter(submissions__in=[]).distinct() | Đúng như kết quả mong đợi | **Pass** |
| `IU-033-BB-04` | Cận biên | Số phần tử submissions = 1 (B+1) | Không | question_scope_speakers(E, ["S1"]) | filter(submissions__in=["S1"]).distinct() | Đúng như kết quả mong đợi | **Pass** |
