# Bộ ca kiểm thử hệ thống

## US-01 — Bộ ca kiểm thử hệ thống

Phạm vi: 11 ca kiểm thử của US-01. Baseline S1b vẫn **Chờ duyệt**; người dùng cho phép triển khai và chạy thử trước khi duyệt. Suite Playwright đạt **11/11 ca**; kiểm thử thủ công trên giao diện cũng đạt **11/11 ca**.

Lượt chạy thủ công được thực hiện lại trên giao diện local ngày 2026-12-12. Kết quả từng ca và ảnh chụp kết quả cuối ca được ghi trong `chay_thu_cong.csv` và `minh_chung_thu_cong/US01-TC01` đến `US01-TC11`; ảnh thủ công không thay thế ảnh tự động trong `minh_chung/`.

### 1. Bảng quyết định của US-01

`R1`–`R11` bao phủ các nhánh trong 7 kịch bản. `title_max_80()` đã được thêm vào `tien_dieu_kien.py` và áp dụng riêng cho TC06/TC07. Mức 80 là cấu hình dữ liệu kiểm thử, không phải giới hạn mặc định của sản phẩm; baseline vẫn chờ duyệt.

| Điều kiện / Quy tắc | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 | R10 | R11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CfP đang mở | T | T | T | T | T | T | T | F | F | T | T |
| Có access code hợp lệ | – | – | – | – | – | – | – | F | T | – | – |
| Người gửi đã đăng nhập | F | T | T | T | T | T | T | F | F | T | T |
| Dữ liệu bắt buộc hợp lệ | T | T | T | F | F | T | F | – | T | T | T |
| Hành động | Gửi mới | Gửi mới | Lưu nháp | Submit, thiếu title | Submit, thiếu câu hỏi | Submit, title=80 | Submit, title=81 | Mở wizard | Gửi mới | Sửa | Withdraw |
| Kết quả mong đợi | Submitted, verify email rồi thấy Your proposals | Submitted, bỏ qua bước account | Draft, mở lại và gửi thành submitted | Lỗi title, không tạo submission | Lỗi Experience level, không tạo submission | Chấp nhận đúng giới hạn | Báo lỗi giới hạn, không tạo submission | Bị chặn, CfP đóng | Cho gửi; trong danh sách UI hiển thị `in review` | Nội dung mới lưu, trạng thái giữ submitted | Trạng thái withdrawn |
| Ca kiểm thử | US01-TC01 | US01-TC02 | US01-TC03 | US01-TC04 | US01-TC05 | US01-TC06 | US01-TC07 | US01-TC08 | US01-TC09 | US01-TC10 | US01-TC11 |

### 2. Bảng bước US-01

Các URL dùng host local do fixture `base_url` cung cấp. Các bước đăng ký/xác minh email dựa một phần vào hành vi hiện tại của mã nguồn; baseline S1b vẫn cần thành viên được phân công duyệt theo `US-01.md`.

#### US01-TC01 — [S1 / R1] Khách đăng ký, xác minh email và gửi đề xuất

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; `speaker.new@st.test` chưa tồn tại.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G1 Khách | Mở trang CfP `stconf` và bắt đầu gửi đề xuất | `/stconf/cfp` → Submit proposal | Hiển thị bước thông tin đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC01/01_open-cfp.png` |
| 02 | G1 Khách | Điền thông tin phiên và tiếp tục | Title `US01 Guest Proposal`; Abstract `A proposal submitted by a new speaker.`; Track `Web` | Thông tin hợp lệ được giữ và chuyển tới câu hỏi tùy chỉnh | Pass (tự động, thủ công) | `minh_chung/US01-TC01/02_fill-proposal-info.png` |
| 03 | G1 Khách | Trả lời câu hỏi bắt buộc và tiếp tục | Experience level `Intermediate` | Chuyển tới bước tạo/đăng nhập tài khoản | Pass (tự động, thủ công) | `minh_chung/US01-TC01/03_answer-required-question.png` |
| 04 | G1 Khách | Tạo tài khoản mới | Email `speaker.new@st.test`; mật khẩu seed test; tên đăng ký `US01 New Speaker` | Tài khoản được tạo; wizard tiếp tục tới hồ sơ diễn giả | Pass (tự động, thủ công) | `minh_chung/US01-TC01/04_register-account.png` |
| 05 | G2 Diễn giả mới | Hoàn tất hồ sơ và gửi đề xuất | Biography và Name `US01 New Speaker` | Hệ thống báo đã gửi đề xuất và yêu cầu xác minh email | Pass (tự động, thủ công) | `minh_chung/US01-TC01/05_submit-proposal.png` |
| 06 | G2 Diễn giả mới | Mở liên kết xác minh từ log email server và xác nhận | Link xác minh cho `speaker.new@st.test` | Email được xác minh; chuyển tới danh sách đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC01/06_verify-email.png` |
| 07 | G2 Diễn giả mới | Kiểm tra `Your proposals` | `/stconf/me/submissions/` | Hiển thị `US01 Guest Proposal` với trạng thái `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC01/07_proposal-submitted.png` |

#### US01-TC02 — [S2 / R2] Diễn giả đã đăng nhập gửi đề xuất

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập vào trang diễn giả | Email `speaker@st.test`, mật khẩu seed | Đăng nhập thành công | Pass (tự động, thủ công) | `minh_chung/US01-TC02/01_login-speaker.png` |
| 02 | G2 | Mở CfP và bắt đầu đề xuất | `/stconf/cfp` → Submit proposal | Wizard mở ở bước thông tin; không yêu cầu đăng nhập/đăng ký lại | Pass (tự động, thủ công) | `minh_chung/US01-TC02/02_start-submission.png` |
| 03 | G2 | Điền thông tin đề xuất và tiếp tục | Title `US01 Existing Speaker Proposal`; Abstract `Submitted by an existing account.`; Track `Web` | Chuyển tới câu hỏi `Experience level` | Pass (tự động, thủ công) | `minh_chung/US01-TC02/03_fill-proposal-info.png` |
| 04 | G2 | Trả lời câu hỏi, hoàn tất hồ sơ và gửi | Experience level `Advanced`; Biography và Name `ST Speaker` | Bỏ qua bước account; gửi thành công, đề xuất có trạng thái `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC02/04_submit-proposal.png` |
| 05 | G2 | Mở `Your proposals` và thư của mình | `/stconf/me/submissions/`, `/stconf/me/mails/` | Đề xuất hiển thị `submitted`; thư xác nhận xuất hiện trong `Your Emails` | Pass (tự động, thủ công) | `minh_chung/US01-TC02/05_check-submission-and-mail.png` |

#### US01-TC03 — [S3 / R3] Lưu nháp rồi tiếp tục gửi

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập và mở wizard CfP | `/stconf/cfp` → Submit proposal | Bước thông tin đề xuất được hiển thị | Pass (tự động, thủ công) | `minh_chung/US01-TC03/01_start-submission.png` |
| 02 | G2 | Nhập một phần thông tin rồi chọn lưu nháp | Title `US01 Draft Proposal`; Abstract `Draft to be completed later.`; action `Save as draft` | Nháp được lưu; không xuất hiện xác nhận gửi đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC03/02_save-draft.png` |
| 03 | G2 | Mở danh sách đề xuất | `/stconf/me/submissions/` | `US01 Draft Proposal` xuất hiện trong phần drafts với trạng thái `draft` | Pass (tự động, thủ công) | `minh_chung/US01-TC03/03_draft-listed.png` |
| 04 | G2 | Mở nháp, chọn gửi, hoàn tất wizard và hồ sơ | Experience level `Beginner`; Biography và Name `ST Speaker` | Dữ liệu nháp được nạp lại; gửi thành công, trạng thái chuyển `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC03/04_submit-draft.png` |
| 05 | G2 | Kiểm tra danh sách và email xác nhận | `/stconf/me/submissions/` | Đề xuất xuất hiện với trạng thái `submitted`; thư xác nhận chỉ kỳ vọng sau khi gửi hoàn tất | Pass (tự động, thủ công) | `minh_chung/US01-TC03/05_check-submitted.png` |

#### US01-TC04 — [S4 / R4] Bỏ trống title bắt buộc

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập, mở wizard và để trống Title | Title `(empty)` | Form thông tin đề xuất hiển thị | Pass (tự động, thủ công) | `minh_chung/US01-TC04/01_open-info-form.png` |
| 02 | G2 | Tiếp tục mà không nhập Title | Title `(empty)` | Ở lại bước hiện tại; trường title có `valueMissing=true`, không tạo đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC04/02_title-required-error.png` |

#### US01-TC05 — [S4 / R5] Bỏ trống câu hỏi tùy chỉnh bắt buộc

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập, mở wizard và gửi thông tin hợp lệ | Title `US01 Missing Answer`; Abstract `Required answer check.` | Chuyển tới câu hỏi `Experience level` | Pass (tự động, thủ công) | `minh_chung/US01-TC05/01_open-required-question.png` |
| 02 | G2 | Để trống Experience level và tiếp tục | Experience level `(empty)` | Ở lại bước câu hỏi; radio có `valueMissing=true`, không tạo đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC05/02_required-answer-error.png` |

#### US01-TC06 — [S4 / R6] Title đúng giới hạn tối đa đã cấu hình

**Precondition:** `title_max_80()` — cấu hình riêng `title.max_length=80`; đây là mức dùng riêng cho test.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Áp dụng `title_max_80()` | CfP title max = 80 ký tự | Cấu hình kiểm thử sẵn sàng | Pass (tự động, thủ công) | `minh_chung/US01-TC06/00_precondition.png` |
| 01 | G2 (`speaker@st.test`) | Đăng nhập, mở wizard và nhập title đúng giới hạn | Title đúng 80 ký tự; UI hiển thị `80/80` | Title không bị báo lỗi độ dài | Pass (tự động, thủ công) | `minh_chung/US01-TC06/01_fill-max-title.png` |
| 02 | G2 | Hoàn tất các bước còn lại và gửi | Experience level `Beginner` | Đề xuất được gửi ở trạng thái `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC06/02_submit-max-title.png` |

#### US01-TC07 — [S4 / R7] Title vượt giới hạn tối đa một ký tự

**Precondition:** `title_max_80()` — cùng cấu hình kiểm thử như TC06.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Dùng cấu hình `title_max_80()` từ TC06 | CfP title max = 80 ký tự | Cấu hình kiểm thử sẵn sàng | Pass (tự động, thủ công) | `minh_chung/US01-TC07/00_precondition.png` |
| 01 | G2 (`speaker@st.test`) | Đăng nhập, mở wizard và nhập title vượt giới hạn | Title dài 81 ký tự; UI hiển thị `81/80` | Form báo “Please write at most 80 characters. You wrote 81 characters.”; không thể gửi đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC07/01_title-too-long-error.png` |

#### US01-TC08 — [S5 / R8] CfP đã đóng, không có access code

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; `stclosed` đã hết hạn.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G1 Khách | Mở trang gửi của `stclosed` không có code | `/stclosed/submit/` | Chuyển khỏi wizard, hiển thị `Proposals are closed`; không tạo đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC08/01-closed-cfp-blocked.png` |

#### US01-TC09 — [S5 / R9] CfP đã đóng, gửi bằng access code hợp lệ

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; `STACCESS` còn hiệu lực và còn lượt.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G1 Khách | Mở wizard bằng access code | `/stclosed/submit/?access_code=STACCESS` | Wizard bắt đầu dù CfP đã đóng | Pass (tự động, thủ công) | `minh_chung/US01-TC09/01_open-with-access-code.png` |
| 02 | G1 Khách | Điền thông tin đề xuất | Title `US01 Access Code Guest TC09`; Abstract về gửi khi CfP đã đóng | Thông tin hợp lệ được chấp nhận | Pass (tự động, thủ công) | `minh_chung/US01-TC09/02_fill-proposal-info.png` |
| 03 | G1 Khách | Hoàn tất đăng ký và hồ sơ diễn giả | Email `manual.tc09@st.test`; Biography và Name `US01 Access Code Manual Speaker` | Tài khoản/hồ sơ hoàn tất; wizard cho phép gửi | Pass (tự động, thủ công) | `minh_chung/US01-TC09/03_register-and-profile.png` |
| 04 | G2 Diễn giả mới | Gửi đề xuất, xác minh email và kiểm tra danh sách | Access code `STACCESS` | Email được xác minh; đề xuất xuất hiện, UI `stclosed` hiển thị `in review` | Pass (tự động, thủ công) | `minh_chung/US01-TC09/04_submit-with-code.png` |

#### US01-TC10 — [S6 / R10] Sửa đề xuất submitted trước deadline

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; P1 thuộc `speaker@st.test`, CfP đang mở.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập và mở `Your proposals` | `/stconf/me/submissions/` | P1 hiển thị ở trạng thái `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC10/01_open-proposals.png` |
| 02 | G2 | Mở P1, sửa title và lưu | Title `P1 Edited by Speaker` | Thông báo thay đổi đã lưu; trang hiển thị title mới | Pass (tự động, thủ công) | `minh_chung/US01-TC10/02_edit-title.png` |
| 03 | G2 | Mở lại danh sách đề xuất | `/stconf/me/submissions/` | P1 có title mới và vẫn ở trạng thái `submitted`; đã khôi phục title gốc trước TC11 | Pass (tự động, thủ công) | `minh_chung/US01-TC10/03_verify-edited-proposal.png` |

#### US01-TC11 — [S7 / R11] Rút đề xuất submitted còn chỉnh sửa được

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; P1 thuộc `speaker@st.test`, trạng thái `submitted`, CfP đang mở.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập và mở P1 | `/stconf/me/submissions/` → P1 | P1 có thao tác `Withdraw` | Pass (tự động, thủ công) | `minh_chung/US01-TC11/01_open-submission.png` |
| 02 | G2 | Chọn Withdraw và xác nhận | P1 | Trang xác nhận hỏi “Do you really want to withdraw your proposal?”; xác nhận hoàn tất | Pass (tự động, thủ công) | `minh_chung/US01-TC11/02_confirm-withdraw.png` |
| 03 | G2 | Kiểm tra danh sách sau khi rút | `/stconf/me/submissions/` | P1 hiển thị trạng thái `withdrawn` | Pass (tự động, thủ công) | `minh_chung/US01-TC11/03_verify-withdrawn.png` |

### 3. Kết quả thực thi

- Tự động: **11/11 ca đạt** bằng Chromium/Playwright; JUnit: `junit_US01.xml`.
- Thủ công: **11/11 ca đạt** qua giao diện local. TC09 đã đăng ký và xác minh email `manual.tc09@st.test`; TC10 đã khôi phục title P1 trước TC11. Không lưu ảnh riêng cho lần chạy thủ công; ảnh trong thư mục minh chứng là ảnh do suite tự động ghi lại.
- Với TC09, UI của sự kiện đã đóng hiển thị `in review`; đây là nhãn trạng thái thực tế quan sát được trên danh sách.

---

## Phần US-02 — Người phản biện chấm điểm đề xuất

Phần này gồm các ca US-02 (`S1`–`S9`, `US02-TC01`..`US02-TC09`). Mỗi ca là một đơn vị độc lập: trước mỗi ca khôi phục CSDL sạch từ `seed.sqlite3` (`khoi_phuc.py`), sau đó chạy hàm precondition (nếu có) trong `tien_dieu_kien.py`. Kết quả từng lượt chạy được ghi trong bảng CSV chung và báo cáo tương ứng.

---

## 1. Bảng quyết định quyền chấm điểm (US-02)

Điều kiện được xét theo đúng thứ tự trong `can_be_reviewed` (`C1`–`C2`), `has_reviewer_access` (`C3`–`C5`) và `is_speaker` (`C6`):

| Điều kiện / Quy tắc | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|---|
| **C1:** Pha hoạt động bật `Can review` | T | F | T | T | T | T | T |
| **C2:** `P` ở trạng thái `submitted` | T | – | F | T | T | T | T |
| **C3:** `Proposal visibility` của pha = `Assigned only` | F | – | – | F | F | T | T |
| **C4:** `P` được phân công cho người phản biện | – | – | – | – | – | F | T |
| **C5:** Đội có quyền với track của `P` (không giới hạn track, hoặc `P` thuộc track được giới hạn) | T | – | – | F | T | – | – |
| **C6:** Người phản biện là diễn giả của `P` | F | – | – | – | T | – | F |
| **Kết quả** | Có trong danh sách, chấm được | Xem được, không lưu được | Xem được, không lưu được | Không có trong danh sách, mở URL bị từ chối | Không có trong danh sách, mở URL thì chỉ đọc | Không có trong danh sách, mở URL bị từ chối | Có trong danh sách, chấm được |
| **Ca kiểm thử** | `US02-TC01`..`04` (`S1`–`S4`) | `US02-TC06` (`S6`) | `US02-TC08` (`S8`) | `US02-TC07` (`S7`) | `US02-TC05` (`S5`) | `US02-TC09` bước 03 (`S9`) | `US02-TC09` bước 04–05 (`S9`) |

---

## 2. Bảng bước chi tiết các ca kiểm thử (US-02)

### US02-TC01 — [S1 / R1] `reviewer@st.test` chấm điểm và nhận xét `P1`, lưu bằng `Save`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer@st.test`) | Mở trang đăng nhập tổ chức và đăng nhập | Email `reviewer@st.test`, mật khẩu seed | Chuyển vào trang sự kiện `/orga/event/stconf/` | Đạt | `minh_chung/US02-TC01/01_login-reviewer.png` |
| 02 | G3 (`reviewer@st.test`) | Mở bảng điều khiển `Reviews` | URL `/orga/event/stconf/reviews/` | Hiển thị bảng phản biện của `stconf`, có đề xuất `P1` | Đạt | `minh_chung/US02-TC01/02_open-review-dashboard.png` |
| 03 | G3 (`reviewer@st.test`) | Mở trang chấm đề xuất `P1` | URL `/orga/event/stconf/submissions/P1/reviews/` | Hiển thị thông tin `P1`, form `#own-review` với hạng mục `"Content"` (0–3) và nút `Save`, `Save and next` | Đạt | `minh_chung/US02-TC01/03_open-p1-review-form.png` |
| 04 | G3 (`reviewer@st.test`) | Chọn điểm `3` ở `"Content"` và nhập nhận xét | Score `3`, Text `"Strong technical depth for P1."` | Điểm `3` được chọn và ô nhận xét hiển thị đúng nội dung | Đạt | `minh_chung/US02-TC01/04_fill-p1-score-and-text.png` |
| 05 | G3 (`reviewer@st.test`) | Bấm nút `Save` | `review_submit=save` | Ở lại trang `P1`; bảng bài chấm hiển thị điểm `3` và nhận xét vừa lưu | Đạt | `minh_chung/US02-TC01/05_p1-review-saved.png` |
| 06 | G3 (`reviewer@st.test`) | Mở lại bảng tổng hợp `Reviews` | URL `/orga/event/stconf/reviews/` | Dòng `P1` hiển thị điểm `3` của `reviewer@st.test` | Đạt | `minh_chung/US02-TC01/06_dashboard-shows-p1-score.png` |

### US02-TC02 — [S2 / R1] Chấm `P2` bằng `Save and next` → mở form chấm `P3`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P2` và `P3` được phân công cho `reviewer@st.test`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer@st.test`) | Đăng nhập và mở trang chấm `P2` | `reviewer@st.test`, `/orga/event/stconf/submissions/P2/reviews/` | Hiển thị form chấm cho `P2` | Đạt | `minh_chung/US02-TC02/01_open-p2-review-form.png` |
| 02 | G3 (`reviewer@st.test`) | Chọn điểm `"Content"` và nhập nhận xét cho `P2` | Score `2`, Text `"Good Web talk P2."` | Form nhận đủ điểm `2` và nhận xét | Đạt | `minh_chung/US02-TC02/02_fill-p2-review.png` |
| 03 | G3 (`reviewer@st.test`) | Bấm nút `Save and next` | `review_submit=save_and_next` | Bài chấm `P2` được lưu; trình duyệt chuyển thẳng sang `/orga/event/stconf/submissions/P3/reviews/` (đề xuất được phân công chưa chấm còn lại duy nhất) | Đạt | `minh_chung/US02-TC02/03_redirected-to-p3.png` |
| 04 | G3 (`reviewer@st.test`) | Mở lại bảng `Reviews` kiểm tra | URL `/orga/event/stconf/reviews/` | `P2` hiển thị điểm `2`; `P3` vẫn chưa có điểm của `reviewer@st.test` | Đạt | `minh_chung/US02-TC02/04_dashboard-shows-p2-score.png` |

### US02-TC03 — [S3 / R1] Sửa bài chấm `P1` đã lưu

**Precondition:** `p1_da_cham(reviewer, 2)` — khôi phục `seed.sqlite3` rồi tạo bài chấm `P1` điểm `2` cho `reviewer@st.test`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Chạy `khoi_phuc.py` và `tien_dieu_kien.py p1_da_cham` rồi mở `P1` | `P1` có sẵn điểm `2` của `reviewer@st.test` | Trang `P1` hiển thị bảng bài chấm hiện tại với điểm `2` | Đạt | `minh_chung/US02-TC03/00_precondition.png` |
| 01 | G3 (`reviewer@st.test`) | Mở phần chỉnh sửa bài chấm của mình trên `P1` | Bấm `Edit` (mở `#own-review`) | Form sửa hiện sẵn điểm `2` và nhận xét cũ | Đạt | `minh_chung/US02-TC03/01_open-edit-form.png` |
| 02 | G3 (`reviewer@st.test`) | Chọn điểm mới `3`, sửa nhận xét và bấm `Save` | Score `3`, Text `"Updated review score to 3."` | Bảng bài chấm trên `P1` hiển thị điểm mới `3` và nhận xét mới thay thế bản cũ (vẫn chỉ 1 bài chấm của mình) | Đạt | `minh_chung/US02-TC03/02_updated-review-saved.png` |

### US02-TC04 — [S4 / R1] Bỏ trống hạng mục điểm bắt buộc `"Content"`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer@st.test`) | Đăng nhập và mở trang chấm `P1` | `reviewer@st.test`, `/orga/event/stconf/submissions/P1/reviews/` | Hiển thị form chấm `#own-review` với hạng mục bắt buộc `"Content"` chưa chọn | Đạt | `minh_chung/US02-TC04/01_open-p1-form.png` |
| 02 | G3 (`reviewer@st.test`) | Chỉ nhập nhận xét, bỏ trống `"Content"` và bấm `Save` | Score `(trống)`, Text `"Comment without score"` | Giữ nguyên URL `P1`; hiển thị lỗi trường bắt buộc (`This field is required.`) | Đạt | `minh_chung/US02-TC04/02_required-score-error.png` |
| 03 | G3 (`reviewer@st.test`) | Mở bảng `Reviews` kiểm tra | URL `/orga/event/stconf/reviews/` | `P1` vẫn chưa có bài chấm/điểm của `reviewer@st.test` | Đạt | `minh_chung/US02-TC04/03_p1-still-unreviewed.png` |

### US02-TC05 — [S5 / R5] `reviewer.speaker@st.test` mở đề xuất của chính mình (`P5`)

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P5` có diễn giả là `reviewer.speaker@st.test`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer.speaker@st.test`) | Đăng nhập và mở bảng phản biện `Reviews` | `reviewer.speaker@st.test`, `/orga/event/stconf/reviews/` | Bảng phản biện hiển thị `P1`..`P4`, **không** có đề xuất `P5` | Đạt | `minh_chung/US02-TC05/01_dashboard-excludes-p5.png` |
| 02 | G3 (`reviewer.speaker@st.test`) | Mở thẳng URL trang chấm của `P5` | URL `/orga/event/stconf/submissions/P5/reviews/` | Hiển thị cảnh báo `"You’re not allowed to review or see reviews for your own proposals."`, không có `#own-review` và không có nút `Save` | Đạt | `minh_chung/US02-TC05/02_p5-own-proposal-blocked.png` |

### US02-TC06 — [S6 / R2] Pha `Selection` đang hoạt động (`Can review = tắt`)

**Precondition:** `pha_selection_hoat_dong()` — khôi phục `seed.sqlite3` rồi đặt pha `"Selection"` làm pha hoạt động trên `stconf`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Chạy `khoi_phuc.py` và `tien_dieu_kien.py pha_selection_hoat_dong` rồi đăng nhập `reviewer@st.test` | Pha hoạt động là `Selection` (`Can review = tắt`) | Mở được `/orga/event/stconf/reviews/` thấy `P1` | Đạt | `minh_chung/US02-TC06/00_precondition.png` |
| 01 | G3 (`reviewer@st.test`) | Mở trang chấm của `P1` (`submitted`) | URL `/orga/event/stconf/submissions/P1/reviews/` | Trang hiển thị chỉ đọc: thấy thông tin `P1`, không có `#own-review` và không có nút `Save` | Đạt | `minh_chung/US02-TC06/01_selection-phase-readonly.png` |

### US02-TC07 — [S7 / R4] Giới hạn theo track (`reviewer.track@st.test` chỉ track `"Security"`)

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`reviewer.track@st.test` thuộc `"ST Track Reviewers"` giới hạn track `"Security"`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer.track@st.test`) | Đăng nhập và mở bảng phản biện `Reviews` | `reviewer.track@st.test`, `/orga/event/stconf/reviews/` | Bảng chỉ hiển thị `P4` (track `Security`); không thấy `P1`, `P2`, `P3`, `P5` (track `Web`) | Đạt | `minh_chung/US02-TC07/01_dashboard-only-security.png` |
| 02 | G3 (`reviewer.track@st.test`) | Mở thẳng URL chấm của `P1` (track `Web`) | URL `/orga/event/stconf/submissions/P1/reviews/` | Hệ thống từ chối truy cập (HTTP 403/404, không hiển thị form chấm) | Đạt | `minh_chung/US02-TC07/02_p1-track-denied.png` |

### US02-TC08 — [S8 / R3] Đề xuất đã `accepted` (`P6`) trong pha `"Review"`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P6` ở trạng thái `accepted`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G3 (`reviewer@st.test`) | Đăng nhập và mở URL trang chấm của `P6` (`accepted`) | `reviewer@st.test`, `/orga/event/stconf/submissions/P6/reviews/` | Trang hiển thị chỉ đọc: thấy thông tin `P6`, không có `#own-review` và không có nút `Save` | Đạt | `minh_chung/US02-TC08/01_p6-accepted-readonly.png` |

### US02-TC09 — [S9 / R6, R7] Pha đặt `Proposal visibility = Assigned only`

**Precondition:** `pha_chi_phan_cong()` — khôi phục `seed.sqlite3` rồi đặt `proposal_visibility="assigned"` cho pha `"Review"` của `stconf`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Chạy `khoi_phuc.py` và `tien_dieu_kien.py pha_chi_phan_cong` rồi đăng nhập `reviewer@st.test` | `Proposal visibility = Assigned only` | Vào được `/orga/event/stconf/` | Đạt | `minh_chung/US02-TC09/00_precondition.png` |
| 01 | G3 (`reviewer@st.test`) | Mở bảng phản biện `Reviews` | URL `/orga/event/stconf/reviews/` | Chỉ hiển thị `P2` và `P3` (được phân công); không thấy `P1`, `P4`, `P5` | Đạt | `minh_chung/US02-TC09/01_dashboard-only-assigned.png` |
| 02 | G3 (`reviewer@st.test`) | Mở thẳng URL chấm của `P1` (không được phân công — quy tắc `R6`) | URL `/orga/event/stconf/submissions/P1/reviews/` | Hệ thống từ chối truy cập (HTTP 403/404, không hiển thị form chấm) | Đạt | `minh_chung/US02-TC09/02_p1-unassigned-denied.png` |
| 03 | G3 (`reviewer@st.test`) | Mở trang chấm `P2` (được phân công — quy tắc `R7`), chọn điểm `3` và bấm `Save` | `/orga/event/stconf/submissions/P2/reviews/`, Score `3` | Lưu bài chấm `P2` thành công và hiển thị điểm `3` | Đạt | `minh_chung/US02-TC09/03_p2-assigned-reviewed.png` |


---

## Phần US-03 — Ban tổ chức quyết định và thông báo kết quả

### Bảng quyết định US-03 (vai trò × pha phản biện)

| Điều kiện / Quy tắc | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| C1 Người dùng thuộc đội có `can_change_submissions` (G4) | T | F | F | F | F |
| C2 Người dùng thuộc đội có `is_reviewer` (G3) | – | T | T | T | F |
| C3 Pha hoạt động bật `can_change_submission_state` | – | F | T | T | – |
| C4 Người phản biện có quyền truy cập đề xuất (`has_reviewer_access`) | – | – | T | F | – |
| **Kết quả mong đợi** | Đổi được trạng thái (`accepted`/`not accepted`) | Không có nút; mở `/accept` trả HTTP 404 | Đổi được trạng thái | Không có quyền truy cập đề xuất | Diễn giả chỉ xác nhận (`Confirm`) đề xuất `accepted` của mình |
| **Ca kiểm thử / Lý do** | `US03-TC01`, `US03-TC02` | `US03-TC05` | Không tạo ca (ngoài 5 kịch bản US-03 mục 4) | Không tạo ca (đã kiểm ở US-02 S7, S9) | `US03-TC03` |

### US03-TC01 — [S1 / R1] Ban tổ chức chấp nhận `P1` và gửi thư báo kết quả

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P1` ở trạng thái `submitted`, Outbox trống).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | G4 (`orga@st.test`) | Đăng nhập và mở `/orga/event/stconf/submissions/P1/` | `orga@st.test`, `P1` | Trang chi tiết `P1` hiển thị `P1 Web Architecture Overview` và trạng thái `submitted` | Đạt | `minh_chung/US03-TC01/00_trang-thai-xuat-phat.png` |
| 01 | G4 (`orga@st.test`) | Mở menu trạng thái, chọn `accepted`, bấm `Do it` | `P1` → `accepted` | Trạng thái `P1` trên trang chi tiết đổi thành `accepted` | Đạt | `minh_chung/US03-TC01/01_chap-nhan-de-xuat.png` |
| 02 | G4 (`orga@st.test`) | Mở `/orga/event/stconf/mails/outbox/` | — | Outbox có 1 thư nháp gửi tới `ST Speaker` tiêu đề `Your proposal: P1 Web Architecture Overview` | Đạt | `minh_chung/US03-TC01/02_kiem-tra-outbox-nhap.png` |
| 03 | G4 (`orga@st.test`) | Bấm `Send all`, sau đó bấm `Send` xác nhận | — | Hiện thông báo `1 emails have been processed.`; mở lại Outbox không còn thư `P1` | Đạt | `minh_chung/US03-TC01/03_gui-thu-outbox.png` |
| 04 | G2 (`speaker@st.test`) | Phiên trình duyệt riêng: đăng nhập `/stconf/login/`, mở `/stconf/me/mails/` | `speaker@st.test` | Trang `Your Emails` hiển thị thư `Your proposal: P1 Web Architecture Overview` | Đạt | `minh_chung/US03-TC01/04_dien-gia-thay-thu.png` |

### US03-TC02 — [S2 / R1] Ban tổ chức từ chối `P2` tạo thư từ chối trong Outbox

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P2` ở trạng thái `submitted`, Outbox trống).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | G4 (`orga@st.test`) | Đăng nhập và mở `/orga/event/stconf/submissions/P2/` | `orga@st.test`, `P2` | Trang chi tiết `P2` hiển thị `P2 Assigned Web Patterns` và trạng thái `submitted` | Đạt | `minh_chung/US03-TC02/00_trang-thai-xuat-phat.png` |
| 01 | G4 (`orga@st.test`) | Mở menu trạng thái, chọn `not accepted`, bấm `Do it` | `P2` → `rejected` | Trạng thái `P2` trên trang chi tiết đổi thành `not accepted` | Đạt | `minh_chung/US03-TC02/01_tu-choi-de-xuat.png` |
| 02 | G4 (`orga@st.test`) | Mở `/orga/event/stconf/mails/outbox/` | — | Outbox có 1 thư từ chối dạng nháp gửi tới `ST Other Speaker` tiêu đề `Your proposal: P2 Assigned Web Patterns` | Đạt | `minh_chung/US03-TC02/02_kiem-tra-outbox-tu-choi.png` |

### US03-TC03 — [S3 / R5] Diễn giả xác nhận tham gia đề xuất `P8` (`accepted` → `confirmed`)

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (`P8` của `speaker@st.test` ở trạng thái `accepted`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | G2 (`speaker@st.test`) | Đăng nhập `/stconf/login/`, mở `/stconf/me/submissions/` | `speaker@st.test` | Danh sách hiển thị `P8 Accepted Unconfirmed Talk` ở trạng thái `accepted` kèm liên kết `Confirm` | Đạt | `minh_chung/US03-TC03/00_trang-thai-xuat-phat.png` |
| 01 | G2 (`speaker@st.test`) | Bấm `Confirm` ở dòng `P8` | `P8` | Mở `/stconf/me/submissions/P8/confirm` có nút `Confirm` | Đạt | `minh_chung/US03-TC03/01_mo-trang-xac-nhan.png` |
| 02 | G2 (`speaker@st.test`) | Bấm nút `Confirm` | — | Chuyển về `/stconf/me/submissions/`, hiện `Your session has been confirmed – we’re looking forward to seeing you!` và trạng thái `P8` đổi thành `confirmed` | Đạt | `minh_chung/US03-TC03/02_xac-nhan-tham-gia.png` |

### US03-TC04 — [S4 / R1] Thư quyết định còn dạng nháp trong Outbox chưa hiện với diễn giả

**Precondition:** `p1_da_chap_nhan_chua_gui_thu()` — khôi phục `seed.sqlite3` rồi chấp nhận `P1` qua domain (tạo 1 thư nháp chưa gửi trong Outbox).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | G4 (`orga@st.test`) | Đăng nhập và mở `/orga/event/stconf/mails/outbox/` | `orga@st.test` | Xác nhận Outbox đang có 1 thư nháp `Your proposal: P1 Web Architecture Overview` chưa gửi | Đạt | `minh_chung/US03-TC04/00_trang-thai-xuat-phat.png` |
| 01 | G2 (`speaker@st.test`) | Phiên trình duyệt riêng: đăng nhập `/stconf/login/`, mở `/stconf/me/mails/` | `speaker@st.test` | Trang `Your Emails` **không** hiển thị thư `Your proposal: P1 Web Architecture Overview` | Đạt | `minh_chung/US03-TC04/01_dien-gia-chua-thay-thu.png` |

### US03-TC05 — [S5 / R2] Người phản biện không đổi được trạng thái trong pha `Review`

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3` (pha `Review` hoạt động với `can_change_submission_state = False`; không gọi `pha_selection_hoat_dong()`).

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | G3 (`reviewer@st.test`) | Đăng nhập và mở `/orga/event/stconf/submissions/P1/` | `reviewer@st.test`, `P1` | Xem được chi tiết `P1` ở trạng thái `submitted`, không có nút/liên kết `accepted` hoặc `not accepted` | Đạt | `minh_chung/US03-TC05/00_trang-thai-xuat-phat.png` |
| 01 | G3 (`reviewer@st.test`) | Mở `/orga/event/stconf/reviews/` | — | Bảng điều khiển phản biện không có nút chấp nhận/từ chối cho `P1` | Đạt | `minh_chung/US03-TC05/01_kiem-tra-bang-phan-bien.png` |
| 02 | G3 (`reviewer@st.test`) | Truy cập trực tiếp `/orga/event/stconf/submissions/P1/accept`, rồi mở lại chi tiết `P1` | `P1` | Truy cập `/accept` trả về HTTP 404; chi tiết `P1` vẫn giữ trạng thái `submitted` | Đạt | `minh_chung/US03-TC05/02_truy-cap-truc-tiep-accept.png` |

# Bộ ca kiểm thử hệ thống — phạm vi US-04

**Trạng thái:** Baseline US-04 được duyệt S1b ngày 2026-12-10. Chạy tay baseline
đã hoàn tất: 20 Pass, 1 Fail (TC05c). Các US còn lại chưa được thiết kế.

## Môi trường và dữ liệu chung

- Sự kiện `stconf` phải có `is_public=True`, `show_schedule=True`; khách dùng phiên
  trình duyệt ẩn danh. Giao diện kiểm lịch dùng `/stconf/schedule/nojs`.
- Khôi phục CSDL gốc trước từng ca; chạy hàm precondition nếu ca cần trạng thái
  khác dữ liệu gốc. Không dùng kết quả ca trước làm dữ liệu đầu vào.
- `event_day_1` là ngày đầu tiên của sự kiện trong seed. Các giờ dưới đây dùng giờ
  địa phương của sự kiện; không có phiên nào khác đặt trùng phòng/giờ.
- Khi release, dùng đúng tên phiên bản được nêu và tắt gửi email thông báo diễn giả
  để chỉ kiểm luồng công bố lịch.
- Mỗi dòng bước trong CSV có mã bước cố định. `00` là ảnh precondition; ảnh bước
  lỗi phải có hậu tố `_FAIL` theo kế hoạch.

## Ma trận ca

| ID | Kịch bản | Precondition | Kết quả chính |
|---|---|---|---|
| `US04-TC01` | US-04 S1: xếp P7 trong WIP trước lần release đầu | Dữ liệu gốc; P7 confirmed chưa có slot | Ban tổ chức thấy slot trong WIP; khách chưa thấy P7 trên lịch công khai |
| `US04-TC02` | US-04 S2: release v1 | `p7_da_xep_gio()`; P7 ở Hall A, 09:00–09:30 | Khách thấy P7 ở lịch no-JS và trang phiên với đúng phòng/giờ |
| `US04-TC03` | US-04 S3: lọc phiên không đủ điều kiện công khai | `p8_accepted_da_xep_gio()`; P8 accepted có slot; P7 confirmed chưa có slot; release v1 | Khách không thấy P8 (chưa confirmed) hoặc P7 (chưa có slot) |
| `US04-TC04` | US-04 S4: release v2 và changelog | `da_release_v1()`; P7 ở Hall A, 09:00–09:30 trong v1 | Trước v2 khách vẫn thấy v1; sau v2 thấy Hall B, 10:00–10:30 và ghi chú changelog |
| `US04-TC05a` | US-04 S5: URL lịch có JS trước release | Dữ liệu gốc; chưa có phiên bản lịch | Khách được chuyển tới `/stconf/featured/` |
| `US04-TC05b` | US-04 S5: URL lịch no-JS trước release | Dữ liệu gốc; chưa có phiên bản lịch | Khách được chuyển tới `/stconf/featured/` |
| `US04-TC05c` | US-04 S5: URL trang phiên trước release | Dữ liệu gốc; dùng URL của P7 | Khách được chuyển tới `/stconf/featured/` |

## Quyết định về tính hiển thị lịch

| Quy tắc | Có phiên bản công khai? | Trạng thái phiên | Có phòng/giờ? | Thao tác hiện tại | Kết quả mong đợi | Ca |
|---|---|---|---|---|---|---|
| R1 | Có | confirmed | Có | Xem lịch | Hiện | TC02, TC04 |
| R2 | Có | accepted | Có | Xem lịch | Ẩn | TC03 (P8) |
| R3 | Có | confirmed | Không | Xem lịch | Ẩn | TC03 (P7) |
| R4 | Chưa có | bất kỳ | WIP có thể có thay đổi | Khách mở lịch/trang phiên | Chuyển tới Featured; WIP không công khai | TC01, TC05a–c |
| R5 | v1 là phiên bản hiện hành; v2 chưa release | confirmed | WIP đã đổi | Khách xem trước release v2 | Vẫn thấy dữ liệu v1 | TC04 |

## Quy ước ghi kết quả

RO, Result, Phân tích và đường dẫn ảnh được điền sau lượt chạy tương ứng; không
điền trước Pass/Fail. Bảng từng bước và dữ liệu máy đọc được nằm trong
[`bo_test_he_thong.csv`](./bo_test_he_thong.csv). Ma trận truy vết AC/BR → ca ở
[`ma_tran_truy_vet.csv`](./ma_tran_truy_vet.csv); quy tắc decision table ở
[`bang_quyet_dinh.csv`](./bang_quyet_dinh.csv).

---
