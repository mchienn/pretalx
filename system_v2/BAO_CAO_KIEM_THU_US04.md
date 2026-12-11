# Báo cáo kiểm thử hệ thống — US-04

**Thời điểm chạy:** 2026-12-10T23:26:46+07:00  
**Môi trường:** pretalx local, SQLite riêng (`.wb_cache/system_data`), Playwright + Chromium  
**Phạm vi:** US-04, 7 ca tự động, không kiểm thử kéo-thả.

## Kết quả

| Ca kiểm thử | Kết quả |
|---|---|
| `US04-TC01` | Pass |
| `US04-TC02` | Pass |
| `US04-TC03` | Pass |
| `US04-TC04` | Pass |
| `US04-TC05a` | Pass |
| `US04-TC05b` | Pass |
| `US04-TC05c` | Fail |

**Tổng:** 7/7 ca hoàn tất; 6 Pass, 1 Fail.  
**Minh chứng:** ảnh theo từng bước trong `minh_chung/US04-TC*/`, JUnit tại `minh_chung/junit_US04.xml`.

## Sai khác cần xử lý

`US04-TC05c` kiểm tra AC-04-05. Baseline yêu cầu khi khách mở trang chi tiết P7 trước lần release đầu tiên thì được chuyển tới Featured. Thực tế trang giữ nguyên URL `/stconf/talk/<code>/` và trả **HTTP 404**. Hai ca trang lịch có JavaScript và no-JS (`TC05a`, `TC05b`) chuyển tới Featured như mong đợi.

Đây là kết quả Fail theo baseline đã duyệt; chưa sửa mã pretalx. Ảnh: [TC05c bước 01](minh_chung/US04-TC05c/01_trang_p7_chuy_n_h_ng.png).

## Kết quả chạy thủ công S5

Các ca baseline US-04 đã được chạy thủ công và ghi ở
[`chay_thu_cong.csv`](./chay_thu_cong.csv), kèm ảnh ở
`minh_chung/thu_cong/US04-TC*/`.

| Ca kiểm thử | Kết quả thủ công |
|---|---|
| `US04-TC01` | Pass |
| `US04-TC02` | Pass |
| `US04-TC03` | Pass |
| `US04-TC04` | Pass |
| `US04-TC05a` | Pass |
| `US04-TC05b` | Pass |
| `US04-TC05c` | Fail |

**Tổng chạy tay:** 20 Pass, 1 Fail. TC05c tái hiện HTTP 404 thay vì redirect tới
Featured; mã nguồn ứng dụng chưa được sửa.

## Giới hạn

Lượt chạy đã thực thi toàn bộ ca trong baseline US-04. Các nhánh ngoài baseline
không được kiểm thử trong lượt này. TC05c là Fail theo baseline đã duyệt; nếu
không thể sửa mã trong phạm vi nhóm, cần chuyển lỗi cho người có quyền xử lý hoặc
xin người duyệt baseline chấp nhận/điều chỉnh yêu cầu. Không đổi kết quả thành Pass.
