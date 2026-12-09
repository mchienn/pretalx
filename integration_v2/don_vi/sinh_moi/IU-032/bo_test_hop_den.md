# Kiểm thử Hộp đen — IU-032 (`count_missing_answers`)

- **File nguồn:** `src/pretalx/submission/domain/queries/question.py` (dòng 185–208)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_032_count_missing_answers.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-032 (count_missing_answers) — Bộ test Hộp đen.

Biến đầu vào: question.target (SUBMISSION / SPEAKER / REVIEWER), số câu trả lời, số đề xuất của sự
kiện, số speaker, filter_speakers, filter_talks (None / QuerySet có phần tử). Submission,
SpeakerProfile, submitters_for_event → stub QuerySet đếm được. Biên: hiệu (số đối tượng − số câu
trả lời) có ngưỡng 0 (không âm) → xét {−1, 0, 1}. nom: SUBMISSION, 5 đề xuất, 2 câu trả lời,
không bộ lọc.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số đề xuất − số trả lời | −1 (B−1); 0 (B); 1 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | SUBMISSION, 5 đề xuất, 2 trả lời (P1) |
| target | P2 (SPEAKER; 4 speaker, 2 trả lời); P3 (REVIEWER) |
| filter_talks | P4 (3 đề xuất được lọc) |
| filter_speakers | P5 (3 speaker được lọc, target SPEAKER) |

## 3. Bảng Test Case Hộp đen (8 ca chạy, 8 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-032-BB-01` | Phân hoạch | All-nom: SUBMISSION, 5 đề xuất, 2 trả lời (P1) | Không | count_missing_answers(q) | 3 | Đúng như kết quả mong đợi | **Pass** |
| `IU-032-BB-02` | Phân hoạch | target: P2 (SPEAKER; 4 speaker, 2 trả lời) | submitters_for_event → 4 | count_missing_answers(q(SPEAKER)) | 2; submitters_for_event(include_bare=True) | Đúng như kết quả mong đợi | **Pass** |
| `IU-032-BB-03` | Phân hoạch | target: P3 (REVIEWER) | Không | count_missing_answers(q(REVIEWER)) | 0 | Đúng như kết quả mong đợi | **Pass** |
| `IU-032-BB-04` | Phân hoạch | filter_talks: P4 (3 đề xuất được lọc) | Không | count_missing_answers(q, filter_talks=QS(3)) | 1 (3 − 2); câu trả lời bị lọc theo bộ lọc | Đúng như kết quả mong đợi | **Pass** |
| `IU-032-BB-05` | Phân hoạch | filter_speakers: P5 (3 speaker được lọc, target SPEAKER) | Không | count_missing_answers(q(SPEAKER), filter_speakers=QS(3)) | 1; không gọi submitters_for_event | Đúng như kết quả mong đợi | **Pass** |
| `IU-032-BB-06` | Cận biên | Số đề xuất − số trả lời = −1 (B−1) | Không | count_missing_answers(q(5 đề xuất, 6 trả lời)) | 0 | Đúng như kết quả mong đợi | **Pass** |
| `IU-032-BB-07` | Biên | Số đề xuất − số trả lời = 0 (B) | Không | count_missing_answers(q(5 đề xuất, 5 trả lời)) | 0 | Đúng như kết quả mong đợi | **Pass** |
| `IU-032-BB-08` | Cận biên | Số đề xuất − số trả lời = 1 (B+1) | Không | count_missing_answers(q(5 đề xuất, 4 trả lời)) | 1 | Đúng như kết quả mong đợi | **Pass** |
