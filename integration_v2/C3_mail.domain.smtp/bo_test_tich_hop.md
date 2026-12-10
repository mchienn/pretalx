# Bộ ca kiểm thử tích hợp — C3 (I6)

**Trạng thái:** I6 thiết kế xong; I7 chạy **97 ca**, trong đó **97 pass** và **0 fail**; phủ đủ **14/14** chỗ nối (`100.0%`).
RO/Result từng ca thực tế nằm trong `bo_test_tich_hop.csv`.
**Driver:** `kiemthu_tests/Integration_v2/test_C3_mail_domain_smtp.py`.

## Quy tắc thực thi

- Tham số `step` lặp ca ở từng trạng thái lắp từ bước 0 đến bước 8. Ca đã có ở bước `k` được chạy lại ở mọi bước sau đó để kiểm tra hồi quy.
- Các alias nội bộ chưa lắp được stub tại module gọi theo `stubs_C3.py`, lần lượt mở thật `common.exceptions` (B1), `mail.domain.render` (B2), `mail.smtp` (B3), `common.ssrf` (B4), `common.templatetags.rich_text` (B5), `common.text.formatting` (B6), `mail.domain.context` (B7), và `mail.models` (B8).
- Ca `deliver_persisted` dùng database test cùng `locmem` outbox (`mailoutbox`); ca `create_connection` stub `mail.smtp.socket` để không kết nối mạng thật.
- Mọi ca gắn với bước có ảnh `cum_C3_buoc_<k>.svg` theo thứ tự lắp. Ảnh áp dụng cho toàn bộ ca của bước đó, không lặp lại trong từng dòng bảng.

## Ma trận ca

| ID mẫu | Bước chạy | Chỗ nối | Nhóm | Precondition / Input | EO | RO / Result |
|---|---|---|---|---|---|---|
| `C3-Bk-L-01` | 0–8 | `deliver_persisted → delivery_text / delivery_html`; `delivery_html_body → render_markdown_abslinks` | L, G-HU | Event có signature; mail đã lưu có `to` + speaker email, `text_html=None` | Trả `None`; gửi 1 mail tới 2 người nhận kèm HTML, chữ ký (B2+) và link tuyệt đối (B5+) | Pass; xem CSV |
| `C3-Bk-G-KQ-01` | 0–8 | `deliver_persisted → SendMailException` | L, G-KQ | `to=""` và speaker không có email | Ném `SendMailException`; không gọi render và không gửi mail | Pass; xem CSV |
| `C3-Bk-G-TS-01` | 2–8 | `deliver_persisted → delivery_text / delivery_html` | G-TS, G-KQ | `event=None`, `text_html="<p>Ready</p>"` | Plain giữ nguyên không chữ ký; HTML giữ `Ready</p>`; không gọi `render_markdown_abslinks` | Pass; xem CSV |
| `C3-Bk-L-02` | 0–8 | `mail_backend_for_event → CustomSMTPBackend` | L, G-TS | `smtp_use_custom=True`, `use_tls=True`, `force_custom=False` | Trả `CustomSMTPBackend` với `timeout=600` và `connection_class=SMTP` (B3+) | Pass; xem CSV |
| `C3-Bk-G-TS-02` | 3–8 | `mail_backend_for_event → CustomSMTPBackend` | G-TS | `smtp_use_custom=False`, `use_ssl=True`, `force_custom=True` | Trả `CustomSMTPBackend` với `timeout=10`, `connection_class=SMTP_SSL` | Pass; xem CSV |
| `C3-Bk-G-KQ-02` | 3–8 | `mail_backend_for_event → CustomSMTPBackend` | G-KQ | Bật cả `smtp_use_tls=True` và `smtp_use_ssl=True` | `CustomSMTPBackend` ném `InvalidMailer` ("incompatible") | Pass; xem CSV |
| `C3-Bk-L-03` | 3–8 | `create_connection → should_block_access` | L, G-TS | `getaddrinfo` trả IP công cộng `93.184.216.34`, `timeout=10` | `should_block_access` cho phép; mở socket giả gọi `settimeout(10)` và `connect` | Pass; xem CSV |
| `C3-Bk-G-KQ-03` | 3–8 | `create_connection → should_block_access` | G-KQ, G-HU | `getaddrinfo` trả loopback `127.0.0.1` | Ném `OSError` chặn địa chỉ local; không tạo socket | Pass; xem CSV |
| `C3-Bk-G-TS-03` | 4–8 | `create_connection → should_block_access` | G-TS, G-KQ | `getaddrinfo` trả `::ffff:100.64.0.1` (CGNAT RFC 6598) | `should_block_access` chặn; ném `OSError`; không tạo socket | Pass; xem CSV |
| `C3-Bk-G-TS-04` | 2–8 | `delivery_html_body → render_markdown_abslinks` | L, G-TS | `text_html=None`, text chứa URL và `<script>` | Trả `SafeString`; B5+ có link tuyệt đối và loại `<script>` | Pass; xem CSV |
| `C3-Bk-G-KQ-04` | 5–8 | `delivery_html_body → render_markdown_abslinks` | G-KQ | `text_html=None`, `text=""` | `render_markdown_abslinks("")` trả `""` | Pass; xem CSV |
| `C3-Bk-L-04` | 2–8 | `render_to_mail → get_mail_context / format_map / render_mail_body / FormattedString / QueuedMail` | L, G-TS, G-HU | `Event` thật; `safe_extra_context={"name": mark_safe("Ada")}` | Trả mail đúng giá trị; B5+ `SafeString` HTML; B6+ `FormattedString`; B8 `QueuedMail` chưa lưu | Pass; xem CSV |
| `C3-Bk-G-TS-05` | 6–8 | `render_to_mail → format_map / render_mail_body / FormattedString` | G-TS | `subject_template="A"*205`; `EmailAlternativeString` trong context | `subject` cắt còn 199 ký tự kết thúc `…` (`FormattedString`); tách `.plain`/`.html` không autolink trong `<span>` | Pass; xem CSV |
| `C3-Bk-G-KQ-05` | 6–8 | `render_to_mail → format_map` | G-KQ | `text_template` chứa `{unknown_key}` | `format_map` ném `KeyError`; caller bọc thành `SendMailException` | Pass; xem CSV |
| `C3-Bk-G-KQ-06` | 7–8 | `render_to_mail → get_mail_context` | G-KQ | `safe_extra_context={"name": "raw-unmarked-string"}` | `get_mail_context` ném `TypeError` và lan qua `render_to_mail` | Pass; xem CSV |
| `C3-Bk-G-HU-01` | 8 | `render_to_mail → QueuedMail` | G-HU | `event=None` (mail hệ thống) | Trả `QueuedMail` chưa lưu (`pk=None`, `_state.adding=True`, `state=DRAFT`); DB không đổi | Pass; xem CSV |
| `C3-Bk-G-HU-02` | 2–8 | `build_trusted_mail → QueuedMail` | L, G-TS, G-HU | `Event` thật, `subject="X"*205`, `text="Trusted **body**"` | `SafeString` cho `subject` (199 ký tự `…`) và `text`; B8 trả `QueuedMail` chưa lưu, `text_html=None` | Pass; xem CSV |

## Test đơn vị làm nền cho nhóm L

- `V2-076`: `test_V2_076_should_block_access.py` — IP công cộng, loopback và IPv4-mapped CGNAT.
- `V2-171`: `test_V2_171_delivery_text.py` — plain-text có chữ ký sự kiện và không chữ ký (`event=None`).
- `IU-003`..`IU-005`, `IU-011`, `IU-013`..`IU-016`, `IU-018`..`IU-021`: hồ sơ đơn vị nền của 12 đơn vị sinh mới trong C3 (`integration_v2/don_vi/`).

Trong bảng trên `k` nhận mọi bước ở cột “Bước chạy”. Mã test thực tế tạo từng ID theo bước bằng pytest parameter ID; kết quả chi tiết đã được đối chiếu từ JUnit XML.
