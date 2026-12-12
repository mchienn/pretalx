# Báo cáo kiểm thử hệ thống — US-03 (Ban tổ chức quyết định và thông báo kết quả)

> Kết quả là **kiểm thử chức năng hệ thống trong phạm vi US-03** (thuộc 4 user story US-01 → US-04 theo `KE_HOACH_KIEM_THU_HE_THONG.md`), chạy trên server pretalx với giao diện không JS và các ràng buộc ở mục 6. Các ca của US-03 chạy độc lập từ dữ liệu gốc `seed.sqlite3` (kèm precondition riêng cho `US03-TC04`). Kết quả không đại diện cho toàn bộ kiểm thử hệ thống của pretalx.

## 1. Tổng hợp kết quả

| Hạng mục | Kết quả |
|---|---|
| Số ca kiểm thử thiết kế (`US03-TC01`..`US03-TC05`) | 5 |
| Số bước kiểm thử | 16 |
| Lượt chạy tự động (Playwright + Chromium) | **5 / 5 PASS** (16/16 bước, 0 Fail) |
| Lượt chạy thủ công đối chiếu (S5) | **5 / 5 PASS** (16/16 bước, 0 sai khác so với tự động) |
| JUnit XML đối chiếu | `system_v2/junit_US03.xml` |
| Minh chứng tự động | `system_v2/minh_chung/US03-TC01..05/` (16 ảnh PNG + 5 `buoc.jsonl`) |
| Minh chứng thủ công (S5) | `system_v2/minh_chung_thu_cong/US03-TC01..05/` (16 ảnh PNG) + `system_v2/chay_thu_cong.csv` |

## 2. Chi tiết từng ca kiểm thử

| Mã ca | Kịch bản | Loại | Precondition | Tự động (S6) | Thủ công (S5) | Đối chiếu S5 vs S6 |
|---|---|---|---|---|---|---|
| `US03-TC01` | S1 — Chấp nhận `P1`, gửi thư Outbox, diễn giả thấy thư | Luồng chính | `(dữ liệu gốc)` | Pass (5/5 bước) | Pass (5/5 bước) | Khớp 100% |
| `US03-TC02` | S2 — Từ chối `P2`, tạo thư từ chối dạng nháp trong Outbox | Thay thế | `(dữ liệu gốc)` | Pass (3/3 bước) | Pass (3/3 bước) | Khớp 100% |
| `US03-TC03` | S3 — Diễn giả xác nhận tham gia `P8` (`accepted` → `confirmed`) | Luồng chính | `(dữ liệu gốc)` | Pass (3/3 bước) | Pass (3/3 bước) | Khớp 100% |
| `US03-TC04` | S4 — Thư nháp trong Outbox chưa hiển thị với diễn giả | Ngoại lệ | `p1_da_chap_nhan_chua_gui_thu()` | Pass (2/2 bước) | Pass (2/2 bước) | Khớp 100% |
| `US03-TC05` | S5 — Phản biện trong pha `Review` không đổi được trạng thái `P1` | Ngoại lệ | `(dữ liệu gốc)` | Pass (3/3 bước) | Pass (3/3 bước) | Khớp 100% |

## 3. Truy vết yêu cầu

- **AC phủ 100% (6/6):** `AC-03-01` → `US03-TC01`, `AC-03-02` → `US03-TC01`, `AC-03-03` → `US03-TC02`, `AC-03-04` → `US03-TC03`, `AC-03-05` → `US03-TC04`, `AC-03-06` → `US03-TC05`.
- **BR phủ 100% (4/4 BR hiệu lực sau S1b):** `BR-03-01`..`BR-03-04` (`BR-03-05` đã chốt loại ở S1b, ngoài phạm vi 5 kịch bản S1–S5).
- **Bảng quyết định US-03 (5/5 quy tắc):** R1 (`US03-TC01`, `US03-TC02`), R2 (`US03-TC05`), R3–R4 (ghi rõ lý do trong `bang_quyet_dinh.csv`), R5 (`US03-TC03`).
