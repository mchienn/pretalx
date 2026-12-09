# Kiểm thử Hộp đen — IU-011 (`get_mail_context`)

- **File nguồn:** `src/pretalx/mail/domain/context.py` (dòng 85–121)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_011_get_mail_context.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-011 (get_mail_context) — Bộ test Hộp đen.

Biến đầu vào: safe_extra_context (None / dict an toàn / chứa UrlString / chứa str thường),
kwargs (có/không event, submission, slot, user; giá trị None), slot của submission (đủ/thiếu
start-room), kết quả recipient_account (stub), phản hồi tín hiệu register_mail_placeholders
(stub, placeholder đơn hoặc danh sách). Số placeholder phản hồi có biên B = 0: xét {0, 1, 2}.
nom: không safe_extra_context, kwargs {event: E}, tín hiệu trả 1 placeholder "event_name"
yêu cầu ["event"].
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số placeholder phản hồi | 0 (B); 2 (B+2, dạng danh sách) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | kwargs {event}, 1 placeholder đủ ngữ cảnh (P1) |
| kwargs | P2 (có giá trị None) |
| safe_extra_context | P3 (SafeString); P4 (UrlString); I1 (str thường) |
| slot của submission | P5 (có start và room); P6 (thiếu room) |
| recipient_account | P7 (None, placeholder cần tài khoản); P8 (có tài khoản) |
| placeholder | P9 (thiếu ngữ cảnh bắt buộc) |

## 3. Bảng Test Case Hộp đen (12 ca chạy, 12 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-011-BB-01` | Phân hoạch | All-nom: kwargs {event}, 1 placeholder đủ ngữ cảnh (P1) | tín hiệu → [event_name] | get_mail_context(event=E) | MailContext; placeholders gồm "event_name"; context_args = {"event": E}; values (ctx.context) = {} | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-02` | Phân hoạch | kwargs: P2 (có giá trị None) | Không | get_mail_context(event=E, user=None) | context_args = {"event": E} | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-03` | Phân hoạch | safe_extra_context: P3 (SafeString) | Không | get_mail_context(safe_extra_context={"code": mark_safe("ABC")}, event=E) | values (ctx.context) = {"code": "ABC"} | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-04` | Phân hoạch | safe_extra_context: P4 (UrlString) | Không | get_mail_context(safe_extra_context={"url": UrlString("https://x.example/r")}, event=E) | values (ctx.context)["url"] = "https://x.example/r" | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-05` | Phân hoạch | safe_extra_context: I1 (str thường) | Không | get_mail_context(safe_extra_context={"x": "plain"}, event=E) | Ném TypeError | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-06` | Phân hoạch | slot của submission: P5 (có start và room) | Không | get_mail_context(event=E, submission=S(slot đủ)) | context_args["slot"] là slot của S | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-07` | Phân hoạch | slot của submission: P6 (thiếu room) | Không | get_mail_context(event=E, submission=S(slot thiếu room)) | context_args không có "slot" | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-08` | Phân hoạch | recipient_account: P7 (None, placeholder cần tài khoản) | tín hiệu → [login(account_required, cần user)] | get_mail_context(event=E, user=U) | placeholders không có "login"; values (ctx.context)["login"] = "" | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-09` | Phân hoạch | recipient_account: P8 (có tài khoản) | tín hiệu → [login(account_required, cần user)] | get_mail_context(event=E, user=U) | placeholders có "login" | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-10` | Phân hoạch | placeholder: P9 (thiếu ngữ cảnh bắt buộc) | tín hiệu → [speaker_name cần "submission"] | get_mail_context(event=E) | placeholders rỗng | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-11` | Biên | Số placeholder phản hồi = 0 (B) | tín hiệu → [] | get_mail_context(event=E) | placeholders = {}, values (ctx.context) = {} | Đúng như kết quả mong đợi | **Pass** |
| `IU-011-BB-12` | Cận biên | Số placeholder phản hồi = 2 (B+2, dạng danh sách) | tín hiệu → [(r, [a, b])] | get_mail_context(event=E) | placeholders gồm "a" và "b" | Đúng như kết quả mong đợi | **Pass** |
