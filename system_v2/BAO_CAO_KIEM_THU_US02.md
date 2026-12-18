# Báo cáo kiểm thử hệ thống — Pretalx (US-02)

- **Thời điểm chạy tự động:** 2026-12-12T01:32:43+07:00 (từ `junit_US02.xml`, tổng `31.351s`)
- **Phạm vi:** US-02 — Người phản biện chấm điểm đề xuất (`S1`–`S9`, 9 ca `US02-TC01`..`US02-TC09`). Kết quả này chỉ áp dụng cho kiểm thử chức năng hệ thống trong phạm vi US-02; các user story khác (`US-01`, `US-03`, `US-04`) có báo cáo riêng trong `system_v2/`, còn nhóm tích hợp xuyên luồng `HT-01` chưa được thực thi trong phạm vi này.
- **Môi trường thử:** Django `System_v2.st_settings`, SQLite khôi phục sạch từ `seed.sqlite3` trước mỗi ca (`tools/system_v2/khoi_phuc.py`), Python 3.14.5, pytest 9.2.0, Playwright/Chromium (`headless`).
- **Baseline (S1b):** Trong [US-02.md](./user_stories/US-02.md), mục *Duyệt baseline (S1b)* hiện ở trạng thái **Chờ duyệt S1b** (chưa có thành viên thứ hai trong nhóm ký duyệt).
- **Căn cứ & đối chiếu:** [Bộ ca kiểm thử chung](./bo_test_he_thong.md), [CSV bộ ca chung](./bo_test_he_thong.csv), [CSV chạy thủ công](./chay_thu_cong.csv), [Ma trận truy vết](./ma_tran_truy_vet.csv), [Bảng quyết định](./bang_quyet_dinh.csv), [JUnit XML US-02](./junit_US02.xml), [Log chạy tự động](./chay_tu_dong.log).

## 1. Tóm tắt kết quả

| Phương pháp | Tổng ca | Đạt | Không đạt | Bỏ qua / Chưa chạy | Tổng bước |
|---|---:|---:|---:|---:|---:|
| Tự động — Playwright/Chromium (S6) | 9 | **9** | 0 | 0 | **27/27** |
| Thủ công — giao diện trình duyệt (S5) | 9 | **9** | 0 | 0 | **27/27** |

Suite tự động hoàn thành trong **31.351 giây** ([junit_US02.xml](./junit_US02.xml)), ghi nhận **27 ảnh PNG** và **9 tệp `buoc.jsonl`** trong `minh_chung/US02-TC01..09/`. Lượt kiểm thử thủ công S5 có **27 dòng theo bước** (**27/27 Pass**) trong [chay_thu_cong.csv](./chay_thu_cong.csv) kèm **27 ảnh chụp** (`.png`/`.jpg`) trong `minh_chung_thu_cong/US02-TC01..09/`.

## 2. Kết quả từng ca kiểm thử (Tự động S6 & Thủ công S5)

| Mã ca | Kịch bản | Quy tắc | Tài khoản | Tự động (S6) | Thời gian (s) | Thủ công (S5) | Đối chiếu | Minh chứng |
|---|---|---|---|---|---:|---|---|---|
| `US02-TC01` | S1 (Luồng chính) | R1 | `reviewer@st.test` | **Pass** (6/6 bước) | 12.293 | **Pass** (6/6 bước) | Khớp | `minh_chung/US02-TC01/`, `minh_chung_thu_cong/US02-TC01/` |
| `US02-TC02` | S2 (Thay thế) | R1 | `reviewer@st.test` | **Pass** (4/4 bước) | 1.685 | **Pass** (4/4 bước) | Khớp | `minh_chung/US02-TC02/`, `minh_chung_thu_cong/US02-TC02/` |
| `US02-TC03` | S3 (Thay thế) | R1 | `reviewer@st.test` | **Pass** (3/3 bước) | 3.546 | **Pass** (3/3 bước) | Khớp | `minh_chung/US02-TC03/`, `minh_chung_thu_cong/US02-TC03/` |
| `US02-TC04` | S4 (Ngoại lệ) | R1 | `reviewer@st.test` | **Pass** (3/3 bước) | 1.416 | **Pass** (3/3 bước) | Khớp | `minh_chung/US02-TC04/`, `minh_chung_thu_cong/US02-TC04/` |
| `US02-TC05` | S5 (Ngoại lệ) | R5 | `reviewer.speaker@st.test` | **Pass** (2/2 bước) | 1.309 | **Pass** (2/2 bước) | Khớp | `minh_chung/US02-TC05/`, `minh_chung_thu_cong/US02-TC05/` |
| `US02-TC06` | S6 (Ngoại lệ) | R2 | `reviewer@st.test` | **Pass** (2/2 bước) | 3.101 | **Pass** (2/2 bước) | Khớp | `minh_chung/US02-TC06/`, `minh_chung_thu_cong/US02-TC06/` |
| `US02-TC07` | S7 (Ngoại lệ) | R4 | `reviewer.track@st.test` | **Pass** (2/2 bước) | 0.968 | **Pass** (2/2 bước) | Khớp | `minh_chung/US02-TC07/`, `minh_chung_thu_cong/US02-TC07/` |
| `US02-TC08` | S8 (Ngoại lệ) | R3 | `reviewer@st.test` | **Pass** (1/1 bước) | 0.964 | **Pass** (1/1 bước) | Khớp | `minh_chung/US02-TC08/`, `minh_chung_thu_cong/US02-TC08/` |
| `US02-TC09` | S9 (Thay thế) | R6;R7 | `reviewer@st.test` | **Pass** (4/4 bước) | 5.932 | **Pass** (4/4 bước) | Khớp | `minh_chung/US02-TC09/`, `minh_chung_thu_cong/US02-TC09/` |

## 3. Truy vết yêu cầu và bảng quyết định (US-02)

- **AC phủ 100% (9/9):** `AC-02-01` → `US02-TC01`, `AC-02-02` → `US02-TC02`, `AC-02-03` → `US02-TC03`, `AC-02-04` → `US02-TC04`, `AC-02-05` → `US02-TC05`, `AC-02-06` → `US02-TC06`, `AC-02-07` → `US02-TC07`, `AC-02-08` → `US02-TC08`, `AC-02-09` → `US02-TC09`.
- **BR phủ 100% (6/6):** `BR-02-01` (`US02-TC01; US02-TC07; US02-TC09`), `BR-02-02` (`US02-TC01; US02-TC06; US02-TC08`), `BR-02-03` (`US02-TC05`), `BR-02-04` (`US02-TC04`), `BR-02-05` (`US02-TC02`), `BR-02-06` (`US02-TC03`).
- **Bảng quyết định US-02 (7/7 quy tắc):** `R1` (`US02-TC01`..`US02-TC04`), `R2` (`US02-TC06`), `R3` (`US02-TC08`), `R4` (`US02-TC07`), `R5` (`US02-TC05`), `R6` (`US02-TC09`, bước mở `P1`), `R7` (`US02-TC09`, bước chấm `P2`).
- Chi tiết kết quả JSON và kiểm tra cổng T1–T10 xem tại [ket_qua.json](./ket_qua.json) và [verify.json](./verify.json).

## 4. Giới hạn và ghi chú

- Chỉ kết luận về kiểm thử chức năng hệ thống của US-02 (`S1`–`S9`); không suy rộng sang hiệu năng, tải, bảo mật hoặc toàn bộ pretalx.
- Baseline S1b trong [US-02.md](./user_stories/US-02.md) vẫn ở trạng thái chờ duyệt (cổng T5 trong [verify.json](./verify.json)).
- Trong [chay_thu_cong.csv](./chay_thu_cong.csv), US-02 được ghi **theo từng bước** (27 dòng cho 9 ca, tương tự US-03 và US-04; khác với US-01 ghi 11 dòng theo ca).
