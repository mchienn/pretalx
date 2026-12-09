# Kiểm thử Hộp đen — IU-030 (`redeem_access_code`)

- **File nguồn:** `src/pretalx/submission/domain/access_code.py` (dòng 24–36)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_030_redeem_access_code.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-030 (redeem_access_code) — Bộ test Hộp đen.

Biến đầu vào: access_code (pk), bản ghi khoá (có / None), còn lượt dùng (redemptions_valid).
SubmitterAccessCode.objects → stub. Gọi qua `__wrapped__`. Không có biên số trực tiếp (số lượt còn
lại được tính trong model, ở đây chỉ nhận bool) → chỉ phân hoạch.
nom: tìm thấy bản ghi khoá, còn lượt.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | còn lượt (P1) |
| Lượt dùng | I1 (hết lượt) |
| Bản ghi khoá | I2 (không tìm thấy) |

## 3. Bảng Test Case Hộp đen (3 ca chạy, 3 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-030-BB-01` | Phân hoạch | All-nom: còn lượt (P1) | bản ghi khoá có redemptions_valid=True | redeem_access_code(code(pk=3)) | update(redeemed=F("redeemed") + 1) trên pk=3; refresh_from_db(fields=["redeemed"]); trả None | Đúng như kết quả mong đợi | **Pass** |
| `IU-030-BB-02` | Phân hoạch | Lượt dùng: I1 (hết lượt) | redemptions_valid=False | redeem_access_code(code) | Ném SubmissionError "This access code can no longer be used."; không update | Đúng như kết quả mong đợi | **Pass** |
| `IU-030-BB-03` | Phân hoạch | Bản ghi khoá: I2 (không tìm thấy) | truy vấn → None | redeem_access_code(code) | Ném SubmissionError; không update | Đúng như kết quả mong đợi | **Pass** |
