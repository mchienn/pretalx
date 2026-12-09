# Kết quả chạy tích hợp — C2 (I7)

## Kết quả chạy

- Bộ test C2: **86 passed**, **1 failed**, 0 skipped.
- JUnit: `minh_chung/junit.xml` (87 testcase; 1 failure tại `C2-B7-G-TS-03`).
- Log lệnh và coverage: `minh_chung/pytest.log`.
- Coverage data có context theo testcase: `.wb_cache/.coverage_C2`.
- Kiểm tra call-site bằng `tools/integration_v2/check_interfaces.py`:
  **11/11 chỗ nối được thực thi ở trạng thái module đích đã lắp thật (100%)**.
- Chi tiết testcase → call-site ở `phu_cho_noi.json`; RO/Result từng dòng ở
  `bo_test_tich_hop.csv`.

## Bằng chứng từng chỗ nối

| ID | Call-site | Bước dùng module thật | Context kiểm chứng |
|---|---|---:|---|
| C2-IF-01 | `VerifyView.get_success_url → build_login_redirect_url` (L51) | 1 | `L-01` ở B1–B7 |
| C2-IF-02 | `RecoverView.form_valid → change_password_after_reset` (L127) | 2 | `L-02`, `G-KQ-02` ở B2–B7 |
| C2-IF-03 | `get_login_redirect → is_htmx` (L99) | 5 | `G-TS-01`, `G-TS-02`, `G-KQ-03` ở B5–B7 |
| C2-IF-04 | `get_login_redirect → get_htmx_current_url` (L100) | 5 | `G-TS-02`, `G-KQ-03` ở B5–B7 |
| C2-IF-05 | `get_login_redirect → htmx_redirect` (L112) | 5 | `G-TS-02`, `G-KQ-03` ở B5–B7 |
| C2-IF-06 | `deactivate_user → delete_user.send` (L101) | 7 | `G-HU-04`, `G-TS-03` ở B7 |
| C2-IF-07 | `shred_user → UserDeletionError` (L119) | 4 | `G-KQ-04` ở B4–B7 |
| C2-IF-08 | `shred_user → actions_by` (L123) | 3 | `G-HU-01` ở B3–B7 |
| C2-IF-09 | `shred_user → delete_user.send` (L130) | 7 | `G-HU-01`, `G-KQ-05` ở B7 |
| C2-IF-10 | `reset_password → send_system_mail` (L161) | 6 | `G-HU-02`, `G-KQ-06`, `G-KQ-07` ở B6–B7 |
| C2-IF-11 | `change_password → send_system_mail` (L186) | 6 | `G-HU-03`, `G-KQ-08` ở B6–B7 |

## Coverage theo module

Coverage tổng của tám tệp module trong lệnh là **58% statement/branch tổng hợp**.
Đây không phải tiêu chí đạt I7 vì các tệp chứa nhiều hàm ngoài phạm vi 11 chỗ nối
của C2. Tiêu chí phủ chỗ nối đo riêng bằng coverage context tại đúng dòng gọi đạt
**11/11 (100%)**.

## Phân tích ca Fail

Ca `C2-B7-G-TS-03` kiểm tra hợp đồng tham số `db_delete` của tín hiệu
`person.signals.delete_user` khi gọi `deactivate_user(user)`. Theo đặc tả tại
`src/pretalx/person/signals.py`, `db_delete` chỉ là `True` khi bản ghi `User` sắp
bị xóa khỏi CSDL (`shred_user`); khi `deactivate_user` chỉ ẩn danh hóa tại chỗ và
giữ bản ghi `User` (`is_active=False`), EO là `db_delete is False`. RO thực tế tại
`src/pretalx/person/domain/user.py:101` truyền `db_delete=True`, làm assertion thất
bại. Ca được ghi **Fail** và phân loại là **lỗi sử dụng giao diện không đúng**
(truyền sai tham số). Không sửa mã nguồn pretalx.
