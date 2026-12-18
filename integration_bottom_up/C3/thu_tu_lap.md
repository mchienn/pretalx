# C3 — Tích hợp bottom-up (`mail.domain.smtp`)

Phạm vi: cụm C3 theo `integration_v2/C3_mail.domain.smtp/cay.txt` (**9 module**, **14 chỗ nối `IF-01` – `IF-14`** và 2 cạnh ngược `mail.domain.context → common.exceptions`, `mail.domain.render → common.exceptions` đã thoả mãn ngay từ bước lá B1). Hợp đồng từng chỗ nối lấy từ `integration_v2/C3_mail.domain.smtp/dac_ta_giao_dien.md`.

Lần chạy này thay thế kết quả top-down có stub cũ tại `integration_v2/C3_mail.domain.smtp/` (dữ liệu cũ vẫn giữ nguyên trong repo để đối chiếu). Bộ test gọi trực tiếp hàm production bằng pytest với CSDL test thật, Celery cấu hình đồng bộ (`CELERY_TASK_ALWAYS_EAGER=True`) và backend email `locmem` của Django (`django.core.mail.outbox`). **Không dùng `monkeypatch`, `MagicMock`, stub hay module driver riêng.** Với ca cần lỗi kết nối mạng/SMTP thật (`C3-B4-G-HU-01`), dùng cấu hình SMTP riêng của sự kiện trỏ vào `127.0.0.1` cổng `25` để kích hoạt bộ chặn SSRF thật (`IF-14`) ngay trong luồng `deliver_persisted`.

## Thứ tự lắp

Quy tắc: một module được lắp khi mọi module nó gọi trong cụm đã lắp. Ở mỗi bước, chạy lại toàn bộ ca của các bước trước rồi thêm ca của bước mới.

| Bước | Module thật đã lắp | Chỗ nối mới được kiểm | Ca của bước |
|---|---|---|---|
| B1 — lá | `common.exceptions`; `common.ssrf`; `common.templatetags.rich_text`; `common.text.formatting`; `mail.models`; `mail.domain.context` | Hợp đồng từng lá khi chạy thật: khởi tạo `SendMailException`, kiểm tra IP SSRF (`should_block_access`), render/sanitize HTML (`render_mail_body`, `render_markdown_abslinks`), định dạng `MODE_PLAIN`/`MODE_HTML`, dựng `MailContext`, khởi tạo `QueuedMail` chưa lưu | `C3-B1-*` — 8 ca |
| B2 | B1 + `mail.smtp` | IF-14 `create_connection → should_block_access` (chặn IP loopback/private/CGNAT/multicast trước khi mở socket) | `C3-B2-*` — 3 ca |
| B3 | B2 + `mail.domain.render` | IF-01 – IF-09 (`render_to_mail`, `build_trusted_mail`, `delivery_html_body` phối hợp với toàn bộ module lá thật) | `C3-B3-*` — 8 ca |
| B4 — gốc | B3 + `mail.domain.smtp` | IF-10 – IF-13 (`mail_backend_for_event`, `deliver_persisted` qua `locmem` và chặn SSRF qua `CustomSMTPBackend`) | `C3-B4-*` — 8 ca |

Sơ đồ trạng thái lắp: `cum_C3_buoc_B1.svg` … `cum_C3_buoc_B4.svg` (sinh bằng `tools/integration_bottom_up/draw_c3_steps.py`).

## Chỗ nối → trường hợp → ca

Nhóm: `L` = luồng chính, `G-TS` = truyền tham số, `G-KQ` = xử lý kết quả trả về, `G-HU` = ngoại lệ / hiệu ứng phụ.

| Chỗ nối | L | G-TS | G-KQ | G-HU |
|---|---|---|---|---|
| IF-01 `render_to_mail → get_mail_context` | Event thật + `safe_extra_context` `SafeString` → `C3-B3-L-01` | Truyền `event` và `safe_extra_context` → `C3-B3-L-01`, `C3-B3-G-TS-01` | Dữ liệu `raw str` ném `TypeError` lan qua `render_to_mail` → `C3-B3-G-KQ-03` | `event=None`, `safe_extra_context=None` vẫn tạo mail hệ thống hợp lệ → `C3-B3-G-HU-01` |
| IF-02 `render_to_mail → format_map` (`subject`) | Format tiêu đề hợp lệ → `C3-B3-L-01` | Truyền `mode=MODE_PLAIN` và placeholder dài >200 ký tự → `C3-B3-G-TS-01` | Thiếu key trong `subject_template` (`KeyError` → `SendMailException`) → `C3-B3-G-KQ-01` | Không ghi CSDL (kiểm ở cuối luồng `render_to_mail`) |
| IF-03 `render_to_mail → format_map` (`text`) | Format plain body → `C3-B3-L-01` | Tách phần `.plain` của `EmailAlternativeString` ở `MODE_PLAIN` → `C3-B3-G-TS-01` | Thiếu key trong `text_template` (`KeyError` → `SendMailException`) → `C3-B3-G-KQ-02` | Không ghi CSDL |
| IF-04 `render_to_mail → render_mail_body` | Render Markdown thành `SafeString` → `C3-B3-L-01` | URL trần ngoài `<span>` thành `<a>`, trong `<span>` giữ nguyên → `C3-B3-G-TS-01` | Đầu vào rỗng trả `""` (kiểm ở lá B1 `C3-B1-L-03`) | Không phát sinh ghi DB hay tác vụ ngoài |
| IF-05 `render_to_mail → format_map` (`html`) | Format HTML trước khi qua `render_mail_body` → `C3-B3-L-01` | Giữ nguyên phần `.html` của `EmailAlternativeString` ở `MODE_HTML` → `C3-B3-G-TS-01` | Thiếu key trong `text_template` ném `SendMailException` → `C3-B3-G-KQ-02` | Không ghi CSDL |
| IF-06 `render_to_mail → FormattedString` | Trả `mail.subject` kiểu `FormattedString` → `C3-B3-L-01` | Tiêu đề 205 ký tự bị cắt thành 199 ký tự kết thúc bằng `…` → `C3-B3-G-TS-01` | Giá trị `str` trả về gán thẳng vào `QueuedMail.subject` → `C3-B3-L-01` | Không ném ngoại lệ với chuỗi thường |
| IF-07 `render_to_mail → QueuedMail` | Khởi tạo `QueuedMail` hợp lệ → `C3-B3-L-01` | Truyền `event`, `subject`, `text`, `text_html`, `locale` → `C3-B3-L-01` | Caller trả nguyên thể `QueuedMail` | Chưa lưu CSDL (`pk=None`, `_state.adding=True`, `state=DRAFT`), kể cả khi `event=None` → `C3-B3-L-01`, `C3-B3-G-HU-01` |
| IF-08 `build_trusted_mail → QueuedMail` | Dựng mail tin cậy không qua placeholder → `C3-B3-L-02` | `subject` >200 ký tự bị cắt, `subject`/`text` là `SafeString`, `text_html=None` → `C3-B3-L-02` | Caller trả nguyên thể `QueuedMail` | Chưa lưu CSDL (`pk=None`, `_state.adding=True`) → `C3-B3-L-02` |
| IF-09 `delivery_html_body → render_markdown_abslinks` | Fallback markdown khi `text_html=None` → `C3-B3-L-03` | Loại `<script>` và gắn link tuyệt đối; nhánh `text_html` dựng sẵn bỏ qua lời gọi → `C3-B3-L-03` | `text=""` trả `""` → `C3-B3-L-03` | Không có hiệu ứng phụ DB |
| IF-10 `mail_backend_for_event → CustomSMTPBackend` | `smtp_use_custom=True`, TLS → `C3-B4-L-02` | `timeout=600` (`force_custom=False`) vs `timeout=10` + `SMTP_SSL` (`force_custom=True`) → `C3-B4-L-02`, `C3-B4-G-TS-02` | TLS+SSL cùng bật ném `InvalidMailer`; tắt custom SMTP trả backend mặc định của Django → `C3-B4-G-KQ-02`, `C3-B4-G-KQ-03` | Chưa mở kết nối mạng khi chỉ khởi tạo backend; khi `deliver_persisted` gửi qua SMTP `127.0.0.1` sẽ nối tới IF-14 → `C3-B4-G-HU-01` |
| IF-11 `deliver_persisted → SendMailException` | Rẽ nhánh dừng gửi khi rỗng người nhận → `C3-B4-G-KQ-01` | Thông điệp chứa `"No reachable recipients"` → `C3-B4-G-KQ-01` | Ném `SendMailException` trước khi render/gửi → `C3-B4-G-KQ-01` | Outbox rỗng (`0` thư gửi đi) → `C3-B4-G-KQ-01` |
| IF-12 `deliver_persisted → delivery_text` | Truyền `QueuedMail` đã lưu để tạo plain body + chữ ký sự kiện → `C3-B4-L-01` | `event=None` giữ nguyên plain body không nối chữ ký → `C3-B4-G-TS-01` | Kết quả plain đi thẳng vào `msg.body` trong outbox → `C3-B4-L-01`, `C3-B4-G-TS-01` | Gửi 1 thư thật vào `locmem` outbox |
| IF-13 `deliver_persisted → delivery_html` | Tạo bản HTML kèm chữ ký + link tuyệt đối → `C3-B4-L-01` | `event=None` + `text_html="<p>Ready</p>"` giữ nội dung dựng sẵn → `C3-B4-G-TS-01` | Gắn `text/html` vào `alternatives` của `DeliveryMessage` → `C3-B4-L-01`, `C3-B4-G-TS-01` | Gửi 1 thư thật vào `locmem` outbox |
| IF-14 `create_connection → should_block_access` | — (xem bảng không tạo ca bên dưới cho nhánh IP công cộng) | Địa chỉ IPv4-mapped CGNAT `::ffff:100.64.0.1` → `C3-B2-G-TS-01` | Loopback `127.0.0.1`, private `10.0.0.1`, multicast `224.0.0.1` bị chặn và ném `OSError` → `C3-B2-G-KQ-01`, `C3-B2-G-KQ-02` | Không mở socket; tích hợp qua `deliver_persisted` cấu hình SMTP `127.0.0.1` ném `OSError` và outbox rỗng → `C3-B4-G-HU-01` |

### Trường hợp không tạo ca

| Trường hợp (theo đặc tả) | Ca top-down cũ | Lý do không tạo ca |
|---|---|---|
| IF-14 `create_connection`: kết nối thành công tới IP công cộng (`93.184.216.34`, kiểm `settimeout` và `sock.connect`) | `C3-L-03` | Khi chạy bottom-up không stub (`socket.getaddrinfo` / `socket.socket`), việc gọi `create_connection(("93.184.216.34", 25))` đòi hỏi mở kết nối TCP thật ra Internet tới máy chủ bên ngoài môi trường kiểm thử (không ổn định và vi phạm cô lập test). Phần kiểm logic cho phép IP công cộng của `should_block_access` đã được kiểm ở lá `C3-B1-L-02`, còn nhánh kết nối socket thật ra ngoài Internet không tạo ca trong bộ bottom-up và **không tính là đã phủ trường hợp này**. |

## Lập luận số ca

Tổng cộng **27 ca** (so với đặc tả 14 chỗ nối trong `dac_ta_giao_dien.md`, bỏ 1 trường hợp `C3-L-03` cần kết nối TCP công cộng thật):

- **B1 — 8 ca:** mỗi module lá có ca kiểm hợp đồng cơ bản trước khi ghép lên tầng trên: `SendMailException` (1), `should_block_access` tách cho phép IP công cộng vs chặn 4 dải không công cộng (2), `rich_text` gộp `render_mail_body` và `render_markdown_abslinks` kèm đầu vào rỗng (1), `formatting` gộp `MODE_PLAIN`/`MODE_HTML`/`KeyError` (1), `get_mail_context` tách hợp lệ vs `TypeError` (2), `QueuedMail` kiểm trạng thái chưa lưu (1).
- **B2 — 3 ca:** kiểm IF-14 với 3 nhóm địa chỉ bị chặn thật mà `socket.getaddrinfo` phân giải cục bộ không cần DNS: loopback `127.0.0.1`, IPv4-mapped CGNAT `::ffff:100.64.0.1`, và private/multicast.
- **B3 — 8 ca:** 6 ca cho `render_to_mail` đi qua IF-01–IF-07 (luồng chính, cắt subject + `EmailAlternativeString`, thiếu key ở subject, thiếu key ở text, `str` thô gây `TypeError`, mail hệ thống `event=None`), 1 ca cho `build_trusted_mail` (IF-08), 1 ca cho `delivery_html_body` (IF-09 gộp nhánh markdown/script, rỗng và `text_html` dựng sẵn). Các chỗ nối IF-01–IF-07 chạy nối tiếp trong cùng hàm `render_to_mail` nên ca luồng chính và ca truyền tham số phủ đồng thời chuỗi gọi này.
- **B4 — 8 ca:** 3 ca cho `deliver_persisted` qua `locmem` (`event` có chữ ký + speaker, `event=None` + `text_html` dựng sẵn, rỗng người nhận ném `SendMailException`), 4 ca cho `mail_backend_for_event` (custom TLS timeout 600, `force_custom` SSL timeout 10, TLS+SSL ném `InvalidMailer`, tắt custom SMTP dùng `mailers.default`), và 1 ca xuyên tầng `deliver_persisted → CustomSMTPBackend → create_connection → should_block_access` với host `127.0.0.1` cổng `25`.

## Kết quả

Chạy ngày 2026-12-18 (với `COVERAGE_CORE=ctrace` để ghi đủ context từng test trên mọi dòng). Toàn bộ: **27 Pass, 0 Fail, 0 Skip** trên 27 ca; độ phủ chỗ nối đạt **14/14** chỗ nối `IF-01`–`IF-14` đều có context kiểm thử từ bộ `test_C3_smtp.py`. Tuy nhiên, xét về mặt **trường hợp theo đặc tả**, trường hợp `C3-L-03` (mở socket TCP ra IP công cộng thật) chưa được phủ do ràng buộc không stub mạng ngoài.

| Lượt | Số ca chạy tích luỹ | Kết quả |
|---|---:|---|
| B1 | 8 | 8 Pass |
| B1+B2 | 11 | 11 Pass |
| B1+B2+B3 | 19 | 19 Pass |
| B1+B2+B3+B4 | 27 | 27 Pass |

## Lệnh chạy và minh chứng

Chạy từ thư mục `kiemthu_tests`:

```powershell
..\.venv\Scripts\python.exe -m pytest -m integration -k "C3_B1" -c pytest.ini Integration_bottom_up\test_C3_smtp.py --junitxml=..\integration_bottom_up\C3\junit_B1.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -k "C3_B1 or C3_B2" -c pytest.ini Integration_bottom_up\test_C3_smtp.py --junitxml=..\integration_bottom_up\C3\junit_B1_B2.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -k "C3_B1 or C3_B2 or C3_B3" -c pytest.ini Integration_bottom_up\test_C3_smtp.py --junitxml=..\integration_bottom_up\C3\junit_B1_B2_B3.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -c pytest.ini Integration_bottom_up\test_C3_smtp.py --junitxml=..\integration_bottom_up\C3\junit_B1_B2_B3_B4.xml -q
```

Đo coverage context và tổng hợp (từ `kiemthu_tests`, rồi về thư mục gốc repo):

```powershell
$env:COVERAGE_CORE = "ctrace"
..\.venv\Scripts\python.exe -m pytest -m integration -c pytest.ini Integration_bottom_up\test_C3_smtp.py --junitxml=..\integration_bottom_up\C3\junit.xml --cov=pretalx.common.exceptions --cov=pretalx.common.ssrf --cov=pretalx.common.templatetags.rich_text --cov=pretalx.common.text.formatting --cov=pretalx.mail.models --cov=pretalx.mail.domain.context --cov=pretalx.mail.smtp --cov=pretalx.mail.domain.render --cov=pretalx.mail.domain.smtp --cov-branch --cov-context=test --cov-report= --cov-fail-under=0 -q
..\.venv\Scripts\python.exe -m coverage json --show-contexts -o ..\integration_bottom_up\C3\coverage_contexts.json
cd ..
.venv\Scripts\python.exe tools\integration_bottom_up\summarize_c3.py
.venv\Scripts\python.exe tools\integration_bottom_up\draw_c3_steps.py
```

### Tệp minh chứng
- Test pytest: `kiemthu_tests/Integration_bottom_up/test_C3_smtp.py`
- Danh sách ca thiết kế: `ca_kiem_thu.csv`
- Kết quả từng ca (từ JUnit): `bo_test_tich_hop.csv`
- Test phủ từng chỗ nối: `callsite_coverage.csv` (`14/14` chỗ nối)
- Tổng hợp máy đọc được: `ket_qua.json`
- JUnit từng lượt: `junit_B1.xml`, `junit_B1_B2.xml`, `junit_B1_B2_B3.xml`, `junit_B1_B2_B3_B4.xml`; toàn bộ: `junit.xml`
- Log pytest: `pytest_B1.log`, `pytest_B1_B2.log`, `pytest_B1_B2_B3.log`, `pytest_B1_B2_B3_B4.log`, `pytest_coverage.log`
- Coverage theo context: `coverage_contexts.json`
- Sơ đồ từng bước: `cum_C3_buoc_B1.svg` … `cum_C3_buoc_B4.svg`
