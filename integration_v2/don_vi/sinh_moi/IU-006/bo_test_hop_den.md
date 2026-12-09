# Kiểm thử Hộp đen — IU-006 (`htmx_redirect`)

- **File nguồn:** `src/pretalx/common/views/helpers.py` (dòng 45–49)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_006_htmx_redirect.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-006 (htmx_redirect) — Bộ test Hộp đen.

Biến đầu vào: `url` (str hoặc đối tượng có __str__). Không có biên số → chỉ phân hoạch.
nom: "/democon/me/".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | url tương đối (P1) |
| url | P2 (URL tuyệt đối); P3 (đối tượng không phải str) |

## 3. Bảng Test Case Hộp đen (3 ca chạy, 3 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-006-BB-01` | Phân hoạch | All-nom: url tương đối (P1) | Không | htmx_redirect("/democon/me/") | status 286, header HX-Redirect = "/democon/me/", thân rỗng | Đúng như kết quả mong đợi | **Pass** |
| `IU-006-BB-02` | Phân hoạch | url: P2 (URL tuyệt đối) | Không | htmx_redirect("https://pretalx.example/orga/") | HX-Redirect = "https://pretalx.example/orga/" | Đúng như kết quả mong đợi | **Pass** |
| `IU-006-BB-03` | Phân hoạch | url: P3 (đối tượng không phải str) | Không | htmx_redirect(Obj()) với str(Obj()) = "/x/" | HX-Redirect = "/x/" | Đúng như kết quả mong đợi | **Pass** |
