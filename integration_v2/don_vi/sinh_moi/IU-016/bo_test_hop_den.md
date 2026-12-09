# Kiểm thử Hộp đen — IU-016 (`render_to_mail`)

- **File nguồn:** `src/pretalx/mail/domain/render.py` (dòng 61–102)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_016_render_to_mail.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-016 (render_to_mail) — Bộ test Hộp đen.

Biến đầu vào: subject_template, text_template (str), event (None / có), locale (str / None),
safe_extra_context, context_kwargs (None / dict). Phụ thuộc get_mail_context, format_map,
render_mail_body, QueuedMail → stub ghi lại lời gọi. Biên: độ dài tiêu đề sau render, ngưỡng 200
→ xét {199, 200, 201}. nom: tiêu đề "Chào {name}", nội dung "Nội dung {name}", event None,
locale "vi", context_kwargs {"user": "U"}.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài tiêu đề sau render | 199 (B-1); 200 (B); 201 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| event, safe_extra_context | P2 (có) |
| context_kwargs | P3 (None) |
| Mẫu | I1 (placeholder không tồn tại → format_map ném KeyError) |

## 3. Bảng Test Case Hộp đen (7 ca chạy, 7 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-016-BB-01` | Phân hoạch | All-nom (P1) | Không | render_to_mail(subject_template="Chào {name}", text_template="Nội dung {name}", locale="vi", context_kwargs={"user": "U"}) | QueuedMail(event=None, subject="Chào {name}\|P" kiểu FormattedString, text="Nội dung {name}\|P", text_html="BODY<Nội dung {name}\|H>", locale="vi"); get_mail_context(None, user="U", event=None) | Đúng như kết quả mong đợi | **Pass** |
| `IU-016-BB-02` | Phân hoạch | event, safe_extra_context: P2 (có) | Không | render_to_mail(…, event=E, safe_extra_context={"url": "u"}) | get_mail_context nhận safe_extra_context {"url": "u"} và event=E; mail.event = E | Đúng như kết quả mong đợi | **Pass** |
| `IU-016-BB-03` | Phân hoạch | context_kwargs: P3 (None) | Không | render_to_mail(…, context_kwargs=None) | get_mail_context chỉ nhận event=None | Đúng như kết quả mong đợi | **Pass** |
| `IU-016-BB-04` | Phân hoạch | Mẫu: I1 (placeholder không tồn tại → format_map ném KeyError) | format_map → KeyError | render_to_mail(…) | Ném SendMailException chứa "Experienced KeyError when rendering email text" | Đúng như kết quả mong đợi | **Pass** |
| `IU-016-BB-05` | Cận biên | Độ dài tiêu đề sau render = 199 (B-1) | format_map thêm "\|P" | render_to_mail(subject_template="a"*197) | subject giữ nguyên (199 ký tự) | Đúng như kết quả mong đợi | **Pass** |
| `IU-016-BB-06` | Biên | Độ dài tiêu đề sau render = 200 (B) | format_map thêm "\|P" | render_to_mail(subject_template="a"*198) | subject giữ nguyên (200 ký tự) | Đúng như kết quả mong đợi | **Pass** |
| `IU-016-BB-07` | Cận biên | Độ dài tiêu đề sau render = 201 (B+1) | format_map thêm "\|P" | render_to_mail(subject_template="a"*199) | subject = "a"*198 + "…" (199 ký tự) | Đúng như kết quả mong đợi | **Pass** |
