# Kiểm thử Hộp đen — IU-021 (`create_connection`)

- **File nguồn:** `src/pretalx/mail/smtp.py` (dòng 19–68)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_021_create_connection.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-021 (create_connection) — Bộ test Hộp đen.

Biến đầu vào: address (host, port), timeout (sentinel / số), source_address (None / tuple),
all_errors (bool), danh sách địa chỉ getaddrinfo trả về (stub), kết quả should_block_access (stub),
kết quả connect từng địa chỉ (stub). Module `socket` được thay bằng stub nên không mở mạng thật.
Biên: số địa chỉ phân giải có biên B = 0: xét {0, 1, 2}. nom: 1 địa chỉ công cộng 93.184.216.34,
kết nối thành công, timeout mặc định, không source_address, all_errors False.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số địa chỉ phân giải | 0 (B); 2 (B+2, địa chỉ đầu lỗi) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| timeout, source_address | P2 (timeout 10, source ("10.0.0.5", 0)) |
| Địa chỉ phân giải | I1 (bị chặn – địa chỉ nội bộ) |
| all_errors | P3 (False, mọi địa chỉ lỗi); P4 (True, mọi địa chỉ lỗi) |

## 3. Bảng Test Case Hộp đen (7 ca chạy, 7 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-021-BB-01` | Phân hoạch | All-nom (P1) | getaddrinfo → [93.184.216.34]; connect thành công | create_connection(("smtp.example.org", 587)) | Trả socket đã connect tới ("93.184.216.34", 587); không gọi settimeout, bind | Đúng như kết quả mong đợi | **Pass** |
| `IU-021-BB-02` | Phân hoạch | timeout, source_address: P2 (timeout 10, source ("10.0.0.5", 0)) | connect thành công | create_connection(("smtp.example.org", 587), 10, ("10.0.0.5", 0)) | socket gọi settimeout(10), bind(("10.0.0.5", 0)), connect | Đúng như kết quả mong đợi | **Pass** |
| `IU-021-BB-03` | Phân hoạch | Địa chỉ phân giải: I1 (bị chặn – địa chỉ nội bộ) | should_block_access → True | create_connection(("internal", 25)) với getaddrinfo → [10.0.0.1] | Ném OSError("blocked 10.0.0.1"); không tạo socket | Đúng như kết quả mong đợi | **Pass** |
| `IU-021-BB-04` | Phân hoạch | all_errors: P3 (False, mọi địa chỉ lỗi) | connect lỗi với 2 địa chỉ | create_connection(("h", 25)) với [1.1.1.1, 8.8.8.8] | Ném OSError "refused 8.8.8.8" (lỗi cuối); 2 socket đều được đóng | Đúng như kết quả mong đợi | **Pass** |
| `IU-021-BB-05` | Phân hoạch | all_errors: P4 (True, mọi địa chỉ lỗi) | connect lỗi với 2 địa chỉ | create_connection(("h", 25), all_errors=True) | Ném ExceptionGroup "create_connection failed" chứa 2 OSError | Đúng như kết quả mong đợi | **Pass** |
| `IU-021-BB-06` | Biên | Số địa chỉ phân giải = 0 (B) | getaddrinfo → [] | create_connection(("h", 25)) | Ném OSError("getaddrinfo returns an empty list") | Đúng như kết quả mong đợi | **Pass** |
| `IU-021-BB-07` | Cận biên | Số địa chỉ phân giải = 2 (B+2, địa chỉ đầu lỗi) | connect lỗi với 1.1.1.1 | create_connection(("h", 25)) với [1.1.1.1, 8.8.8.8] | Trả socket connect tới 8.8.8.8; socket đầu được đóng | Đúng như kết quả mong đợi | **Pass** |
