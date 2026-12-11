# US-01 — Bộ ca kiểm thử hệ thống

Phạm vi: 11 ca kiểm thử của US-01. Baseline S1b vẫn **Chờ duyệt**; người dùng cho phép triển khai và chạy thử trước khi duyệt. Suite Playwright đạt **11/11 ca**; kiểm thử thủ công trên giao diện cũng đạt **11/11 ca**.

## 1. Bảng quyết định của US-01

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

## 2. Bảng bước US-01

Các URL dùng host local do fixture `base_url` cung cấp. Các bước đăng ký/xác minh email dựa một phần vào hành vi hiện tại của mã nguồn; baseline S1b vẫn cần thành viên được phân công duyệt theo `US-01.md`.

### US01-TC01 — [S1 / R1] Khách đăng ký, xác minh email và gửi đề xuất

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

### US01-TC02 — [S2 / R2] Diễn giả đã đăng nhập gửi đề xuất

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập vào trang diễn giả | Email `speaker@st.test`, mật khẩu seed | Đăng nhập thành công | Pass (tự động, thủ công) | `minh_chung/US01-TC02/01_login-speaker.png` |
| 02 | G2 | Mở CfP và bắt đầu đề xuất | `/stconf/cfp` → Submit proposal | Wizard mở ở bước thông tin; không yêu cầu đăng nhập/đăng ký lại | Pass (tự động, thủ công) | `minh_chung/US01-TC02/02_start-submission.png` |
| 03 | G2 | Điền thông tin đề xuất và tiếp tục | Title `US01 Existing Speaker Proposal`; Abstract `Submitted by an existing account.`; Track `Web` | Chuyển tới câu hỏi `Experience level` | Pass (tự động, thủ công) | `minh_chung/US01-TC02/03_fill-proposal-info.png` |
| 04 | G2 | Trả lời câu hỏi, hoàn tất hồ sơ và gửi | Experience level `Advanced`; Biography và Name `ST Speaker` | Bỏ qua bước account; gửi thành công, đề xuất có trạng thái `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC02/04_submit-proposal.png` |
| 05 | G2 | Mở `Your proposals` và thư của mình | `/stconf/me/submissions/`, `/stconf/me/mails/` | Đề xuất hiển thị `submitted`; thư xác nhận xuất hiện trong `Your Emails` | Pass (tự động, thủ công) | `minh_chung/US01-TC02/05_check-submission-and-mail.png` |

### US01-TC03 — [S3 / R3] Lưu nháp rồi tiếp tục gửi

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập và mở wizard CfP | `/stconf/cfp` → Submit proposal | Bước thông tin đề xuất được hiển thị | Pass (tự động, thủ công) | `minh_chung/US01-TC03/01_start-submission.png` |
| 02 | G2 | Nhập một phần thông tin rồi chọn lưu nháp | Title `US01 Draft Proposal`; Abstract `Draft to be completed later.`; action `Save as draft` | Nháp được lưu; không xuất hiện xác nhận gửi đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC03/02_save-draft.png` |
| 03 | G2 | Mở danh sách đề xuất | `/stconf/me/submissions/` | `US01 Draft Proposal` xuất hiện trong phần drafts với trạng thái `draft` | Pass (tự động, thủ công) | `minh_chung/US01-TC03/03_draft-listed.png` |
| 04 | G2 | Mở nháp, chọn gửi, hoàn tất wizard và hồ sơ | Experience level `Beginner`; Biography và Name `ST Speaker` | Dữ liệu nháp được nạp lại; gửi thành công, trạng thái chuyển `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC03/04_submit-draft.png` |
| 05 | G2 | Kiểm tra danh sách và email xác nhận | `/stconf/me/submissions/` | Đề xuất xuất hiện với trạng thái `submitted`; thư xác nhận chỉ kỳ vọng sau khi gửi hoàn tất | Pass (tự động, thủ công) | `minh_chung/US01-TC03/05_check-submitted.png` |

### US01-TC04 — [S4 / R4] Bỏ trống title bắt buộc

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập, mở wizard và để trống Title | Title `(empty)` | Form thông tin đề xuất hiển thị | Pass (tự động, thủ công) | `minh_chung/US01-TC04/01_open-info-form.png` |
| 02 | G2 | Tiếp tục mà không nhập Title | Title `(empty)` | Ở lại bước hiện tại; trường title có `valueMissing=true`, không tạo đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC04/02_title-required-error.png` |

### US01-TC05 — [S4 / R5] Bỏ trống câu hỏi tùy chỉnh bắt buộc

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập, mở wizard và gửi thông tin hợp lệ | Title `US01 Missing Answer`; Abstract `Required answer check.` | Chuyển tới câu hỏi `Experience level` | Pass (tự động, thủ công) | `minh_chung/US01-TC05/01_open-required-question.png` |
| 02 | G2 | Để trống Experience level và tiếp tục | Experience level `(empty)` | Ở lại bước câu hỏi; radio có `valueMissing=true`, không tạo đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC05/02_required-answer-error.png` |

### US01-TC06 — [S4 / R6] Title đúng giới hạn tối đa đã cấu hình

**Precondition:** `title_max_80()` — cấu hình riêng `title.max_length=80`; đây là mức dùng riêng cho test.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Áp dụng `title_max_80()` | CfP title max = 80 ký tự | Cấu hình kiểm thử sẵn sàng | Pass (tự động, thủ công) | `minh_chung/US01-TC06/00_precondition.png` |
| 01 | G2 (`speaker@st.test`) | Đăng nhập, mở wizard và nhập title đúng giới hạn | Title đúng 80 ký tự; UI hiển thị `80/80` | Title không bị báo lỗi độ dài | Pass (tự động, thủ công) | `minh_chung/US01-TC06/01_fill-max-title.png` |
| 02 | G2 | Hoàn tất các bước còn lại và gửi | Experience level `Beginner` | Đề xuất được gửi ở trạng thái `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC06/02_submit-max-title.png` |

### US01-TC07 — [S4 / R7] Title vượt giới hạn tối đa một ký tự

**Precondition:** `title_max_80()` — cùng cấu hình kiểm thử như TC06.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 00 | Hệ thống | Dùng cấu hình `title_max_80()` từ TC06 | CfP title max = 80 ký tự | Cấu hình kiểm thử sẵn sàng | Pass (tự động, thủ công) | `minh_chung/US01-TC07/00_precondition.png` |
| 01 | G2 (`speaker@st.test`) | Đăng nhập, mở wizard và nhập title vượt giới hạn | Title dài 81 ký tự; UI hiển thị `81/80` | Form báo “Please write at most 80 characters. You wrote 81 characters.”; không thể gửi đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC07/01_title-too-long-error.png` |

### US01-TC08 — [S5 / R8] CfP đã đóng, không có access code

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; `stclosed` đã hết hạn.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G1 Khách | Mở trang gửi của `stclosed` không có code | `/stclosed/submit/` | Chuyển khỏi wizard, hiển thị `Proposals are closed`; không tạo đề xuất | Pass (tự động, thủ công) | `minh_chung/US01-TC08/01-closed-cfp-blocked.png` |

### US01-TC09 — [S5 / R9] CfP đã đóng, gửi bằng access code hợp lệ

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; `STACCESS` còn hiệu lực và còn lượt.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G1 Khách | Mở wizard bằng access code | `/stclosed/submit/?access_code=STACCESS` | Wizard bắt đầu dù CfP đã đóng | Pass (tự động, thủ công) | `minh_chung/US01-TC09/01_open-with-access-code.png` |
| 02 | G1 Khách | Điền thông tin đề xuất | Title `US01 Access Code Guest TC09`; Abstract về gửi khi CfP đã đóng | Thông tin hợp lệ được chấp nhận | Pass (tự động, thủ công) | `minh_chung/US01-TC09/02_fill-proposal-info.png` |
| 03 | G1 Khách | Hoàn tất đăng ký và hồ sơ diễn giả | Email `manual.tc09@st.test`; Biography và Name `US01 Access Code Manual Speaker` | Tài khoản/hồ sơ hoàn tất; wizard cho phép gửi | Pass (tự động, thủ công) | `minh_chung/US01-TC09/03_register-and-profile.png` |
| 04 | G2 Diễn giả mới | Gửi đề xuất, xác minh email và kiểm tra danh sách | Access code `STACCESS` | Email được xác minh; đề xuất xuất hiện, UI `stclosed` hiển thị `in review` | Pass (tự động, thủ công) | `minh_chung/US01-TC09/04_submit-with-code.png` |

### US01-TC10 — [S6 / R10] Sửa đề xuất submitted trước deadline

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; P1 thuộc `speaker@st.test`, CfP đang mở.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập và mở `Your proposals` | `/stconf/me/submissions/` | P1 hiển thị ở trạng thái `submitted` | Pass (tự động, thủ công) | `minh_chung/US01-TC10/01_open-proposals.png` |
| 02 | G2 | Mở P1, sửa title và lưu | Title `P1 Edited by Speaker` | Thông báo thay đổi đã lưu; trang hiển thị title mới | Pass (tự động, thủ công) | `minh_chung/US01-TC10/02_edit-title.png` |
| 03 | G2 | Mở lại danh sách đề xuất | `/stconf/me/submissions/` | P1 có title mới và vẫn ở trạng thái `submitted`; đã khôi phục title gốc trước TC11 | Pass (tự động, thủ công) | `minh_chung/US01-TC10/03_verify-edited-proposal.png` |

### US01-TC11 — [S7 / R11] Rút đề xuất submitted còn chỉnh sửa được

**Precondition:** `(dữ liệu gốc)` — khôi phục `seed.sqlite3`; P1 thuộc `speaker@st.test`, trạng thái `submitted`, CfP đang mở.

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---:|---|---|---|---|---|---|
| 01 | G2 (`speaker@st.test`) | Đăng nhập và mở P1 | `/stconf/me/submissions/` → P1 | P1 có thao tác `Withdraw` | Pass (tự động, thủ công) | `minh_chung/US01-TC11/01_open-submission.png` |
| 02 | G2 | Chọn Withdraw và xác nhận | P1 | Trang xác nhận hỏi “Do you really want to withdraw your proposal?”; xác nhận hoàn tất | Pass (tự động, thủ công) | `minh_chung/US01-TC11/02_confirm-withdraw.png` |
| 03 | G2 | Kiểm tra danh sách sau khi rút | `/stconf/me/submissions/` | P1 hiển thị trạng thái `withdrawn` | Pass (tự động, thủ công) | `minh_chung/US01-TC11/03_verify-withdrawn.png` |

## 3. Kết quả thực thi

- Tự động: **11/11 ca đạt** bằng Chromium/Playwright; JUnit: `junit_US01.xml`.
- Thủ công: **11/11 ca đạt** qua giao diện local. TC09 đã đăng ký và xác minh email `manual.tc09@st.test`; TC10 đã khôi phục title P1 trước TC11. Không lưu ảnh riêng cho lần chạy thủ công; ảnh trong thư mục minh chứng là ảnh do suite tự động ghi lại.
- Với TC09, UI của sự kiện đã đóng hiển thị `in review`; đây là nhãn trạng thái thực tế quan sát được trên danh sách.
