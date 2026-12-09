# Kiểm thử Hộp đen — IU-026 (`reset_password`)

- **File nguồn:** `src/pretalx/person/domain/user.py` (dòng 151–174)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_026_reset_password.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-026 (reset_password) — Bộ test Hộp đen.

Biến đầu vào: user (email, locale), event (None / có), orga (bool), log_actor (None / User),
mail_text (None / rỗng / str). get_random_string, now, get_password_reset_url, send_system_mail
→ stub. Gọi qua `__wrapped__`. Biên: độ dài mail_text có biên B = 0 (rỗng → dùng mẫu mặc định):
xét {0, 1}. nom: event None, orga False, log_actor None, mail_text None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài mail_text | 0 (B, ""); 1 (B+1, "x") |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| event, orga, log_actor | P2 (có sự kiện, orga=True, có người thực hiện) |
| mail_text | P3 (nội dung riêng) |

## 3. Bảng Test Case Hộp đen (5 ca chạy, 5 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-026-BB-01` | Phân hoạch | All-nom (P1) | Không | reset_password(user(email="a@x.org", locale="vi")) | token = "T"*32; pw_reset_time = now(); save(update_fields=["pw_reset_token", "pw_reset_time"]); send_system_mail(subject=PASSWORD_RESET_SUBJECT, text=PASSWORD_RESET_TEXT, to="a@x.org", event=None, locale="vi", safe_extra_context={"url": "URL"}, context_kwargs={"user": user}); log_action(action="pretalx.user.password.reset", person=None, orga=False) | Đúng như kết quả mong đợi | **Pass** |
| `IU-026-BB-02` | Phân hoạch | event, orga, log_actor: P2 (có sự kiện, orga=True, có người thực hiện) | Không | reset_password(user, event=E, orga=True, log_actor=A) | get_password_reset_url(event=E, orga=True); mail có event=E; log_action(person=A, orga=True) | Đúng như kết quả mong đợi | **Pass** |
| `IU-026-BB-03` | Phân hoạch | mail_text: P3 (nội dung riêng) | Không | reset_password(user, mail_text="Mẫu riêng {url}") | send_system_mail text = "Mẫu riêng {url}" | Đúng như kết quả mong đợi | **Pass** |
| `IU-026-BB-04` | Biên | Độ dài mail_text = 0 (B, "") | Không | reset_password(user, mail_text="") | send_system_mail text = PASSWORD_RESET_TEXT | Đúng như kết quả mong đợi | **Pass** |
| `IU-026-BB-05` | Cận biên | Độ dài mail_text = 1 (B+1, "x") | Không | reset_password(user, mail_text="x") | send_system_mail text = "x" | Đúng như kết quả mong đợi | **Pass** |
