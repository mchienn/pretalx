# Kiểm thử Hộp đen — IU-022 (`speaker_by_email`)

- **File nguồn:** `src/pretalx/person/domain/queries/profile.py` (dòng 16–29)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_022_speaker_by_email.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-022 (speaker_by_email) — Bộ test Hộp đen.

Biến đầu vào: event, email (str), tập hồ sơ do submitters_for_event trả về (stub QuerySet ghi lại
chuỗi lời gọi). Biên: số hồ sơ khớp email có biên B = 0: xét {0, 1, 2}.
nom: email "Speaker@Example.org", 1 hồ sơ khớp.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số hồ sơ khớp | 0 (B); 2 (B+2) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | 1 hồ sơ khớp (P1) |

## 3. Bảng Test Case Hộp đen (3 ca chạy, 3 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-022-BB-01` | Phân hoạch | All-nom: 1 hồ sơ khớp (P1) | Không | speaker_by_email(E, "Speaker@Example.org") | Trả hồ sơ P1 với profile.event = E; submitters_for_event(E, include_bare=True); lọc effective_email__iexact; sắp "-has_submissions", "pk" | Đúng như kết quả mong đợi | **Pass** |
| `IU-022-BB-02` | Biên | Số hồ sơ khớp = 0 (B) | Không | speaker_by_email(E, "khong@co.org") | None | Đúng như kết quả mong đợi | **Pass** |
| `IU-022-BB-03` | Cận biên | Số hồ sơ khớp = 2 (B+2) | Thứ tự sau sắp xếp: P_có_đề_xuất, P_không | speaker_by_email(E, "x@y.org") | Trả hồ sơ đầu tiên (P_có_đề_xuất) | Đúng như kết quả mong đợi | **Pass** |
