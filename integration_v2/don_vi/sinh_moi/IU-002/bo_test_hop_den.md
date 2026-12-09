# Kiểm thử Hộp đen — IU-002 (`actions_by`)

- **File nguồn:** `src/pretalx/common/domain/queries/log.py` (dòng 48–53)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_002_actions_by.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-002 (actions_by) — Bộ test Hộp đen.

Biến đầu vào: `person` (User hoặc None). Không có biên số → chỉ phân hoạch.
nom: một User chưa lưu (pk=7). Hàm chỉ dựng QuerySet, không chạy truy vấn.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO
(generic_event_prefetch được thay bằng stub vì đọc bảng ContentType.)

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | person là User (P1) |
| person | P2 (None) |

## 3. Bảng Test Case Hộp đen (2 ca chạy, 2 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-002-BB-01` | Phân hoạch | All-nom: person là User (P1) | Không | actions_by(User(pk=7)) | QuerySet của ActivityLog lọc person_id = 7, select_related "event", prefetch ["person__profile_picture", "STUB_GENERIC_PREFETCH"] | Đúng như kết quả mong đợi | **Pass** |
| `IU-002-BB-02` | Phân hoạch | person: P2 (None) | Không | actions_by(None) | QuerySet của ActivityLog lọc person IS NULL | Đúng như kết quả mong đợi | **Pass** |
