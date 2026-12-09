# Kiểm thử Hộp đen — IU-008 (`build_login_redirect_url`)

- **File nguồn:** `src/pretalx/common/views/redirect.py` (dòng 76–89)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_008_build_login_redirect_url.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-008 (build_login_redirect_url) — Bộ test Hộp đen.

Biến đầu vào: event (Event / None), return_path (str), fragment (str / None), orga (bool),
absolute (bool), extra_params (str). Biên: độ dài fragment và extra_params có biên B = 0
(rỗng → không thêm): xét {0, 1} (độ dài -1 bất khả thi). nom: event có URL đăng nhập
"/democon/login/" (đầy đủ "https://pretalx.example/democon/login/"), return_path "/democon/me/",
fragment None, orga False, absolute False, extra_params "".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài fragment | 0 (B); 1 (B+1) |
| Độ dài extra_params | 0 (B); 1 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | event có, orga=False, absolute=False (P1) |
| event | P2 (None) |
| orga | P3 (True) |
| absolute | P4 (True) |
| return_path | P5 (có ký tự cần mã hoá) |
| extra_params | P6 (chuỗi query thường) |

## 3. Bảng Test Case Hộp đen (10 ca chạy, 10 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-008-BB-01` | Phân hoạch | All-nom: event có, orga=False, absolute=False (P1) | Không | build_login_redirect_url(event, "/democon/me/") | "/democon/login/?next=/democon/me/" | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-02` | Phân hoạch | event: P2 (None) | Không | build_login_redirect_url(None, "/orga/") | "/orga/login/?next=/orga/" | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-03` | Phân hoạch | orga: P3 (True) | Không | build_login_redirect_url(event, "/x/", orga=True) | "/orga/event/democon/login/?next=/x/" | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-04` | Phân hoạch | absolute: P4 (True) | Không | build_login_redirect_url(event, "/x/", absolute=True) | "https://pretalx.example/democon/login/?next=/x/" | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-05` | Phân hoạch | return_path: P5 (có ký tự cần mã hoá) | Không | build_login_redirect_url(event, "/a b?c=1&d=2") | "/democon/login/?next=/a%20b%3Fc%3D1%26d%3D2" | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-06` | Biên | Độ dài fragment = 0 (B) | Không | build_login_redirect_url(event, "/x/", fragment="") | "/democon/login/?next=/x/" (không thêm #) | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-07` | Cận biên | Độ dài fragment = 1 (B+1) | Không | build_login_redirect_url(event, "/x/", fragment="a") | "/democon/login/?next=/x/%23a" | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-08` | Biên | Độ dài extra_params = 0 (B) | Không | build_login_redirect_url(event, "/x/", extra_params="") | "/democon/login/?next=/x/" (không thêm &) | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-09` | Cận biên | Độ dài extra_params = 1 (B+1) | Không | build_login_redirect_url(event, "/x/", extra_params="a") | "/democon/login/?next=/x/&a" | Đúng như kết quả mong đợi | **Pass** |
| `IU-008-BB-10` | Phân hoạch | extra_params: P6 (chuỗi query thường) | Không | build_login_redirect_url(event, "/x/", extra_params="lang=vi") | "/democon/login/?next=/x/&lang=vi" | Đúng như kết quả mong đợi | **Pass** |
