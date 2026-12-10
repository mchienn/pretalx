# Kết quả chạy tích hợp — C3 (I7)

## Kết quả chạy

- Bộ test C3: **97 passed**, **0 failed**, **0 skipped**.
- JUnit: `minh_chung/junit.xml` (97 testcase).
- Log lệnh và coverage: `minh_chung/pytest.log`.
- Coverage data có context theo testcase: `.wb_cache/.coverage_C3` (chạy với `COVERAGE_CORE=ctrace` và `--cov-config=Integration_v2/coverage_khong_loai_noqa.toml`).
- Kiểm tra call-site bằng `tools/integration_v2/check_interfaces.py`:
  **14/14 chỗ nối được thực thi ở trạng thái module đích đã lắp thật (100.0%)**.
- Chi tiết testcase → call-site ở `phu_cho_noi.json`; RO/Result từng dòng ở `bo_test_tich_hop.csv`.

## Bằng chứng từng chỗ nối

| ID | Call-site | Bước dùng module thật | Context kiểm chứng |
|---|---|---:|---|
| C3-IF-01 | `render_to_mail → get_mail_context` (L84) | 7 | `L-04`, `G-TS-05`, `G-KQ-05`, `G-KQ-06`, `G-HU-01` ở B7–B8 |
| C3-IF-02 | `render_to_mail → format_map` (L88) | 6 | `L-04`, `G-TS-05`, `G-KQ-05`, `G-HU-01` ở B6–B8 |
| C3-IF-03 | `render_to_mail → format_map` (L89) | 6 | `L-04`, `G-TS-05`, `G-KQ-05`, `G-HU-01` ở B6–B8 |
| C3-IF-04 | `render_to_mail → render_mail_body` (L90) | 5 | `L-04`, `G-TS-05`, `G-HU-01` ở B5–B8 |
| C3-IF-05 | `render_to_mail → format_map` (L91) | 6 | `L-04`, `G-TS-05`, `G-HU-01` ở B6–B8 |
| C3-IF-06 | `render_to_mail → FormattedString` (L98) | 6 | `L-04`, `G-TS-05`, `G-HU-01` ở B6–B8 |
| C3-IF-07 | `render_to_mail → QueuedMail` (L100) | 8 | `L-04`, `G-TS-05`, `G-HU-01` ở B8 |
| C3-IF-08 | `build_trusted_mail → QueuedMail` (L110) | 8 | `G-HU-02` ở B8 |
| C3-IF-09 | `delivery_html_body → render_markdown_abslinks` (L172) | 5 | `L-01`, `G-TS-04`, `G-KQ-04` ở B5–B8 |
| C3-IF-10 | `mail_backend_for_event → CustomSMTPBackend` (L47) | 3 | `L-02`, `G-TS-02`, `G-KQ-02` ở B3–B8 |
| C3-IF-11 | `deliver_persisted → SendMailException` (L260) | 1 | `G-KQ-01` ở B1–B8 |
| C3-IF-12 | `deliver_persisted → delivery_text` (L268) | 2 | `L-01`, `G-TS-01` ở B2–B8 |
| C3-IF-13 | `deliver_persisted → delivery_html` (L269) | 2 | `L-01`, `G-TS-01` ở B2–B8 |
| C3-IF-14 | `create_connection → should_block_access` (L36) | 4 | `L-03`, `G-TS-03`, `G-KQ-03` ở B4–B8 |

## Coverage theo module

Coverage tổng của các tệp module thuộc cụm C3 trong lệnh là **60% statement/branch tổng hợp**.
Đây không phải tiêu chí đạt I7 vì các tệp chứa nhiều hàm ngoài phạm vi 14 call-site của C3. Tiêu chí phủ chỗ nối được đo riêng bằng context ở đúng dòng gọi và đạt **14/14 (100.0%)**.

## Ghi nhận thực thi

- `deliver_persisted` dùng database test và `locmem` outbox (`mailoutbox`); `create_connection` stub `mail.smtp.socket` để kiểm tra SSRF mà không kết nối mạng thật.
- Dùng `Integration_v2/coverage_khong_loai_noqa.toml` để không loại hàm `create_connection` (có `# noqa: SLF001` tại `src/pretalx/mail/smtp.py:21`) khi đo phủ chỗ nối `C3-IF-14`.
- Không sửa mã nguồn pretalx.
