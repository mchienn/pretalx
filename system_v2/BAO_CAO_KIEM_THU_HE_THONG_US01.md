# Báo cáo kiểm thử hệ thống — Pretalx (US-01)

- **Thời điểm cập nhật báo cáo:** 2026-12-12 11:38 (+07:00)
- **Phạm vi:** US-01 — Diễn giả gửi và quản lý đề xuất qua CfP.
- **Baseline:** S1b vẫn **Chờ duyệt**. Việc chạy kiểm thử trước khi duyệt được thực hiện theo yêu cầu của người dùng; kết quả này không thay thế chữ ký duyệt.
- **Căn cứ chi tiết:** [Bộ ca kiểm thử chung](./bo_test_he_thong.md), [CSV kết quả chung](./bo_test_he_thong.csv), [ma trận truy vết chung](./ma_tran_truy_vet.csv), [bảng quyết định chung](./bang_quyet_dinh.csv).

## 1. Tóm tắt kết quả

| Phương pháp | Tổng ca | Đạt | Không đạt | Chưa chạy |
|---|---:|---:|---:|---:|
| Tự động — Playwright/Chromium | 11 | **11** | 0 | 0 |
| Thủ công — giao diện trình duyệt | 11 | **11** | 0 | **0** |

Suite tự động hoàn thành trong **21.168 giây**. Có **37 bước** được ghi nhận bằng `buoc.jsonl` và **37 ảnh chụp** trong thư mục minh chứng. Báo cáo JUnit: [junit_US01.xml](./junit_US01.xml).

## 2. Môi trường và cách thực hiện

- Pretalx chạy với Django settings `System_v2.st_settings`; suite tự động khôi phục SQLite từ `seed.sqlite3` trước mỗi ca. Sau khi hoàn tất kiểm thử thủ công, DB cũng được khôi phục về seed để dọn dữ liệu thử.
- Python 3.13.18, pytest 9.2.0, Playwright 1.66.0, Chromium.
- Các test tự động thực hiện trên giao diện web local; không thay đổi mã nguồn sản phẩm.
- Đây là kiểm thử chức năng hệ thống cho US-01, không phải kiểm thử hiệu năng, tải, bảo mật hoặc kiểm thử toàn bộ pretalx.

## 3. Kết quả từng ca tự động

| Mã ca | Kịch bản | Kết quả quan sát | Kết quả | Thời gian (s) | Bước | Minh chứng |
|---|---|---|---|---:|---:|---|
| `US01-TC01` | Khách đăng ký, xác minh email, gửi đề xuất | Email xác minh được xác nhận; đề xuất xuất hiện với trạng thái `submitted` | **Pass** | 4.935 | 7/7 | `minh_chung/US01-TC01/` |
| `US01-TC02` | Diễn giả đã đăng nhập gửi đề xuất | Bỏ qua bước account; proposal `submitted`; thư xác nhận xuất hiện trong Your Emails | **Pass** | 1.703 | 5/5 | `minh_chung/US01-TC02/` |
| `US01-TC03` | Lưu nháp rồi tiếp tục gửi | Draft được mở lại và gửi; trạng thái thành `submitted` | **Pass** | 2.090 | 5/5 | `minh_chung/US01-TC03/` |
| `US01-TC04` | Bỏ trống title bắt buộc | Ở lại bước thông tin; trường title bị đánh dấu thiếu | **Pass** | 0.894 | 2/2 | `minh_chung/US01-TC04/` |
| `US01-TC05` | Bỏ trống câu hỏi bắt buộc | Ở lại bước câu hỏi; câu trả lời Experience level bị đánh dấu thiếu | **Pass** | 0.929 | 2/2 | `minh_chung/US01-TC05/` |
| `US01-TC06` | Title đúng giới hạn 80 ký tự | Đề xuất được gửi thành công | **Pass** | 2.873 | 3/3 | `minh_chung/US01-TC06/` |
| `US01-TC07` | Title dài 81 ký tự | Form báo vượt giới hạn 80; không thể tiếp tục gửi | **Pass** | 2.310 | 2/2 | `minh_chung/US01-TC07/` |
| `US01-TC08` | CfP đã đóng, không có access code | Hệ thống chặn wizard và hiển thị “Proposals are closed” | **Pass** | 0.319 | 1/1 | `minh_chung/US01-TC08/` |
| `US01-TC09` | CfP đã đóng, dùng access code hợp lệ | Đề xuất xuất hiện sau xác minh; danh sách của sự kiện hiển thị `in review` | **Pass** | 1.417 | 4/4 | `minh_chung/US01-TC09/` |
| `US01-TC10` | Sửa đề xuất đang submitted | Title mới được lưu; trạng thái hiển thị vẫn `submitted` | **Pass** | 1.233 | 3/3 | `minh_chung/US01-TC10/` |
| `US01-TC11` | Rút đề xuất đang submitted | Trạng thái chuyển thành `withdrawn` | **Pass** | 2.415 | 3/3 | `minh_chung/US01-TC11/` |

## 4. Kết quả kiểm thử thủ công

Đã thực hiện đủ 11 ca trên giao diện local. Kết quả được xác nhận bằng thông báo, trạng thái và nội dung form thực tế:

| Mã ca | Kết quả quan sát thủ công | Kết quả | Minh chứng thủ công |
|---|---|---|---|
| `US01-TC01` | Đăng ký `speaker.new.manual@st.test`, xác minh email; `US01 Guest Proposal Manual 2026` hiển thị `submitted`. | **Pass** | `minh_chung_thu_cong/US01-TC01/07_proposal-submitted.png` |
| `US01-TC02` | `speaker@st.test` gửi `US01 Existing Speaker Manual`; đề xuất hiển thị `submitted`, thư xác nhận có trong Your Emails. | **Pass** | `minh_chung_thu_cong/US01-TC02/05_check-submission-and-mail.png` |
| `US01-TC03` | Lưu `US01 Draft Proposal Manual` thành draft, mở lại và gửi; trạng thái chuyển thành `submitted`. | **Pass** | `minh_chung_thu_cong/US01-TC03/05_check-submitted.png` |
| `US01-TC04` | Bỏ trống title và tiếp tục; vẫn ở bước thông tin, không gửi đề xuất. | **Pass** | `minh_chung_thu_cong/US01-TC04/02_title-required-error.png` |
| `US01-TC05` | Bỏ trống Experience level và tiếp tục; vẫn ở bước câu hỏi, không gửi đề xuất. | **Pass** | `minh_chung_thu_cong/US01-TC05/02_required-answer-error.png` |
| `US01-TC06` | Title 80 ký tự được chấp nhận; đề xuất xuất hiện với trạng thái `submitted`. | **Pass** | `minh_chung_thu_cong/US01-TC06/02_submit-max-title.png` |
| `US01-TC07` | Title 81 ký tự bị chặn; UI báo “Please write at most 80 characters. You wrote 81 characters.” | **Pass** | `minh_chung_thu_cong/US01-TC07/01_title-too-long-error.png` |
| `US01-TC08` | Mở CfP đã đóng không có access code; UI chặn và hiển thị “Proposals are closed”. | **Pass** | `minh_chung_thu_cong/US01-TC08/01_closed-cfp-blocked.png` |
| `US01-TC09` | Dùng `STACCESS`, xác minh `manual.tc09.run@st.test`; đề xuất hiển thị `in review`. | **Pass** | `minh_chung_thu_cong/US01-TC09/04_submit-with-code.png` |
| `US01-TC10` | Sửa P1 thành `P1 Manual US01 Edit`; UI báo lưu thành công và trạng thái vẫn `submitted`. | **Pass** | `minh_chung_thu_cong/US01-TC10/03_verify-edited-proposal.png` |
| `US01-TC11` | Xác nhận rút P1; UI báo đã rút và trạng thái hiển thị `withdrawn`. | **Pass** | `minh_chung_thu_cong/US01-TC11/03_verify-withdrawn.png` |

**Tổng kết thủ công: 11/11 đạt, 0 không đạt, 0 chưa chạy.** [CSV chạy thủ công chung](./chay_thu_cong.csv) có một bản ghi cho bước cuối của mỗi ca. Ảnh trong `minh_chung_thu_cong/US01-TC01` đến `US01-TC11` là ảnh chụp thủ công ở trạng thái kết quả cuối ca; không phải ảnh do suite tự động tạo và không bao phủ riêng từng bước. Chi tiết bước kiểm thử nằm trong [bộ ca kiểm thử chung](./bo_test_he_thong.md).

## 5. Đánh giá và giới hạn

- **Tự động:** 11/11 ca đạt, bao phủ 11 quy tắc R1–R11 và các AC/BR được ánh xạ trong ma trận truy vết.
- **Thủ công:** lượt chạy lại ngày 2026-12-12 đạt 11/11 ca; mỗi ca có một ảnh kết quả cuối ca trong thư mục minh chứng thủ công.
- **Quan sát cần lưu ý:** Với `stclosed`, giao diện hiển thị `in review` sau khi gửi bằng access code. Kết quả TC09 ghi đúng nhãn quan sát được trên UI; cần giữ điểm này khi thành viên duyệt baseline.
- **Phạm vi kết luận:** Chỉ kết luận về các ca chức năng US-01 đã nêu. Không suy rộng sang US-02, US-03, US-04 hoặc chất lượng phi chức năng.
- **Duyệt:** Báo cáo không xác nhận baseline đã được reviewer duyệt; trạng thái S1b trong [US-01](./user_stories/US-01.md) vẫn chờ duyệt.
