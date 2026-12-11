# Báo cáo Kiểm thử Hệ thống — Pretalx (US-02)

- **Thời điểm tạo báo cáo:** 2026-12-11T18:33:30.999434+00:00
- **Môi trường thử:** Django `System_v2.st_settings`, SQLite khôi phục sạch từ `seed.sqlite3` trước mỗi ca (`khoi_phuc.py`), trình duyệt Playwright (`headless`).
- **Tuyên bố phạm vi (Mục 7.1 kế hoạch v4):** Phạm vi hiện tại **chỉ kiểm thử US-02 — Người phản biện chấm điểm đề xuất** (`S1`–`S9`, 9 ca `US02-TC01`..`US02-TC09`). Các User Story `US-01`, `US-03`, `US-04` và nhóm kiểm thử xuyên luồng `HT-01` **chưa được thực thi** trong phạm vi này và **không** được kết luận đạt toàn hệ thống.

## 1. Tóm tắt kết quả chạy tự động (S6 — Playwright)

- Tổng số ca trong bộ test (`bo_test_he_thong.csv`): **9**
- Đạt (`Pass`): **9** | Lỗi (`Fail`): **0** | Bỏ qua (`Skip`): **0** | Chưa chạy: **0**
- Tổng số bước có log `buoc.jsonl` & ảnh chụp: **27**

| Mã ca | Kịch bản | Quy tắc | Tài khoản | Kết quả | Thời gian (s) | Số bước | Minh chứng |
|---|---|---|---|---|---:|---:|---|
| `US02-TC01` | S1 (Luồng chính) | R1 | `reviewer@st.test` | **Pass** | 12.293 | 6/6 | `system_v2/minh_chung/US02-TC01/` |
| `US02-TC02` | S2 (Thay thế) | R1 | `reviewer@st.test` | **Pass** | 1.685 | 4/4 | `system_v2/minh_chung/US02-TC02/` |
| `US02-TC03` | S3 (Thay thế) | R1 | `reviewer@st.test` | **Pass** | 3.546 | 3/3 | `system_v2/minh_chung/US02-TC03/` |
| `US02-TC04` | S4 (Ngoại lệ) | R1 | `reviewer@st.test` | **Pass** | 1.416 | 3/3 | `system_v2/minh_chung/US02-TC04/` |
| `US02-TC05` | S5 (Ngoại lệ) | R5 | `reviewer.speaker@st.test` | **Pass** | 1.309 | 2/2 | `system_v2/minh_chung/US02-TC05/` |
| `US02-TC06` | S6 (Ngoại lệ) | R2 | `reviewer@st.test` | **Pass** | 3.101 | 2/2 | `system_v2/minh_chung/US02-TC06/` |
| `US02-TC07` | S7 (Ngoại lệ) | R4 | `reviewer.track@st.test` | **Pass** | 0.968 | 2/2 | `system_v2/minh_chung/US02-TC07/` |
| `US02-TC08` | S8 (Ngoại lệ) | R3 | `reviewer@st.test` | **Pass** | 0.964 | 1/1 | `system_v2/minh_chung/US02-TC08/` |
| `US02-TC09` | S9 (Thay thế) | R6;R7 | `reviewer@st.test` | **Pass** | 5.932 | 4/4 | `system_v2/minh_chung/US02-TC09/` |

## 2. Trạng thái các bước cần con người thực hiện (S1b & S5)

- **Duyệt baseline (`S1b`):** Trong `system_v2/user_stories/US-02.md`, mục `Duyệt baseline (S1b)` hiện vẫn ở trạng thái `Chờ duyệt S1b` (chưa có thành viên thứ hai trong nhóm ký duyệt).
- **Kiểm thử thủ công (`S5`):** Tệp `system_v2/chay_thu_cong.csv` hiện có **27** bản ghi (đã ghi nhận). Báo cáo này chỉ phản ánh kết quả chạy tự động S6 và không suy diễn kết quả thủ công S5.

## 3. Phủ truy vết & Bảng quyết định (US-02)

- Số dòng trong `ma_tran_truy_vet.csv`: **15** (`AC-02-01`..`AC-02-09`, `BR-02-01`..`BR-02-06`).
- Số quy tắc trong `bang_quyet_dinh.csv`: **7** (`R1`..`R7`).
- Chi tiết đối chiếu T1–T10 xem tại `system_v2/verify.json` do `tools/system_v2/verify.py` xuất ra.
