# IU-021 · `create_connection` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/mail/smtp.py` (dòng 19–68)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_021_create_connection.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 21`, `E = 27`, `V(G) = 10`, `C2 = 16/16 (100.0%)`)
- Phủ câu lệnh của hàm: 30/30
- Cấu hình coverage: `coverage_khong_loai_noqa.toml` (cấu hình pretalx loại cả hàm này)
- Số ca kiểm thử thực tế: **6 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-021-WB-01 | `START → 1 → 2 → 15 → 19 → EXIT` | L33→L59 (thoát vòng lặp); L59→L68 (Sai) |
| P2 | IU-021-WB-02 | `START → 1 → 2 → 3 → 4 → EXIT` | L33→L34 (lặp); L37→L38 (Đúng) |
| P3 | IU-021-WB-03 | `START → 1 → 2 → 3 → 5 → 6 → 7 → 8 → 9 → 10 → EXIT` | L33→L34 (lặp); L37→L40 (Sai); L43→L44 (Đúng); L45→L46 (Đúng) |
| P4 | IU-021-WB-04 | `START → 1 → 2 → 3 → 5 → 6 → 8 → 10 → EXIT` | L33→L34 (lặp); L37→L40 (Sai); L43→L45 (Sai); L45→L47 (Sai) |
| P5 | IU-021-WB-05 | `START → 1 → 2 → 3 → 5 → 6 → 8 → 10 → EXIT ; START → 1 → 2 → 15 → 16 → 17 ; START → 1 → 2 → 3 → 5 → 11 → 12 → 13 → 14 → 2 → 15 → 16 → 17` | L33→L34 (lặp); L33→L59 (thoát vòng lặp); L37→L40 (Sai); L43→L45 (Sai); L45→L47 (Sai); L53→L54 (Đúng); L56→L57 (Đúng); L59→L60 (Đúng); L61→L62 (Đúng) |
| P6 | IU-021-WB-06 | `START → 1 → 2 → 3 → 5 → 11 → 13 → 2 → 15 → 16 → 18` | L33→L34 (lặp); L33→L59 (thoát vòng lặp); L37→L40 (Sai); L53→L55 (Sai); L56→L33 (Sai); L59→L60 (Đúng); L61→L63 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-021-WB-01 | P1 | `test_c2_p1_empty` | L33→L59 (thoát vòng lặp); L59→L68 (Sai) | create_connection(("h", 25)), getaddrinfo → [] | Ném OSError("getaddrinfo returns an empty list") | L33→L59 (thoát vòng lặp); L59→L68 (Sai) | Pass |
| IU-021-WB-02 | P2 | `test_c2_p2_blocked` | L33→L34 (lặp); L37→L38 (Đúng) | create_connection(("h", 25)), địa chỉ 10.0.0.1 bị chặn | Ném OSError("blocked") | L33→L34 (lặp); L37→L38 (Đúng) | Pass |
| IU-021-WB-03 | P3 | `test_c2_p3_connect_with_timeout_and_source` | L37→L40 (Sai); L43→L44 (Đúng); L45→L46 (Đúng) | create_connection(("h", 25), 5, ("1.2.3.4", 0)), connect thành công | socket gọi settimeout, bind, connect | L33→L34 (lặp); L37→L40 (Sai); L43→L44 (Đúng); L45→L46 (Đúng) | Pass |
| IU-021-WB-04 | P4 | `test_c2_p4_connect_defaults` | L43→L45 (Sai); L45→L47 (Sai) | create_connection(("h", 25)), connect thành công | socket chỉ gọi connect | L33→L34 (lặp); L37→L40 (Sai); L43→L45 (Sai); L45→L47 (Sai) | Pass |
| IU-021-WB-05 | P5 | `test_c2_p5_fail_then_last_error` | L52→L53; L53→L54 (Đúng); L56→L57 (Đúng); L57→L33; L59→L60 (Đúng); L61→L62 (Đúng) | create_connection(("h", 25)), 1 địa chỉ connect lỗi | Ném OSError("refused 1.1.1.1"); socket được đóng | L33→L34 (lặp); L33→L59 (thoát vòng lặp); L37→L40 (Sai); L43→L45 (Sai); L45→L47 (Sai); L53→L54 (Đúng); L56→L57 (Đúng); L59→L60 (Đúng); L61→L62 (Đúng) | Pass |
| IU-021-WB-06 | P6 | `test_c2_p6_socket_error_all_errors` | L53→L55 (Sai); L56→L33 (Sai); L61→L63 (Sai) | create_connection(("h", 25), all_errors=True), socket.socket ném OSError | Ném ExceptionGroup("create_connection failed") | L33→L34 (lặp); L33→L59 (thoát vòng lặp); L37→L40 (Sai); L53→L55 (Sai); L56→L33 (Sai); L59→L60 (Đúng); L61→L63 (Sai) | Pass |
