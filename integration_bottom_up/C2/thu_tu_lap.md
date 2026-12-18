# C2 — Tích hợp bottom-up (`cfp.views.auth`)

Phạm vi: cụm C2 theo `integration_v2/C2_cfp.views.auth/cay.txt` (8 module, 11
chỗ nối IF-01 – IF-11). Hợp đồng từng chỗ nối lấy từ
`integration_v2/C2_cfp.views.auth/dac_ta_giao_dien.md`.

Bộ test gọi trực tiếp hàm production bằng pytest, với CSDL test thật. Không có
`monkeypatch`, `MagicMock`, stub hay module driver riêng. Tài nguyên ngoài cụm
dùng bản thật của môi trường test: Celery chạy đồng bộ
(`CELERY_TASK_ALWAYS_EAGER`), backend thư `locmem` của Django (thư thật nằm
trong `django.core.mail.outbox`). Receiver của signal `person.signals.delete_user`
được kết nối thật trong test để quan sát tham số nhận được.

## Thứ tự lắp

Quy tắc: một module được lắp khi mọi module nó gọi trong cụm đã lắp. Mỗi lượt
chạy lại toàn bộ ca của các bước trước rồi thêm ca của bước mới.

| Bước | Module thật đã lắp | Chỗ nối mới được kiểm | Ca của bước |
|---|---|---|---|
| B1 — lá | `common.views.helpers`; `common.domain.queries.log`; `common.exceptions`; `mail.domain.send`; `person.signals` | Hợp đồng của từng lá khi chạy thật: đọc header HTMX, chặn URL khác host, tạo response 286, lọc log theo người, gửi thư hệ thống qua Celery eager + `locmem`, phát signal | `C2-B1-*` — 8 ca |
| B2 | B1 + `common.views.redirect` | IF-03 `is_htmx`, IF-04 `get_htmx_current_url`, IF-05 `htmx_redirect` | `C2-B2-*` — 4 ca |
| B3 | B2 + `person.domain.user` | IF-06 – IF-11 | `C2-B3-*` — 11 ca |
| B4 — gốc | B3 + `cfp.views.auth` | IF-01 `build_login_redirect_url`, IF-02 `change_password_after_reset` | `C2-B4-*` — 6 ca |

Sơ đồ trạng thái lắp: `cum_C2_buoc_B1.svg` … `cum_C2_buoc_B4.svg` (sinh bằng
`tools/integration_bottom_up/draw_c2_steps.py`).

## Chỗ nối → trường hợp → ca

Nhóm: L = luồng chính, G-TS = truyền tham số, G-KQ = xử lý kết quả trả về,
G-HU = ngoại lệ / hiệu ứng phụ.

| Chỗ nối | L | G-TS | G-KQ | G-HU |
|---|---|---|---|---|
| IF-01 `VerifyView.get_success_url → build_login_redirect_url` | Người đăng nhập khác người xác minh → `C2-B4-L-01` | Event và target được truyền, `next` mã hoá đúng → `C2-B4-L-01` | Cùng user, có / không có `verification_next` (nhánh không gọi IF-01) → `C2-B4-G-KQ-01`, `C2-B4-G-KQ-02` | Không xoá `verification_next` khi gọi IF-01 → `C2-B4-L-01` |
| IF-02 `RecoverView.form_valid → change_password_after_reset` | Token còn hạn → `C2-B4-L-02` | Token và mật khẩu từ form → `C2-B4-L-02` | `False` (token hết hạn) → `C2-B4-G-KQ-03` | Ngoại lệ từ bên dưới (email rỗng) lan ra, không đổi mật khẩu → `C2-B4-G-HU-01` |
| IF-03 `get_login_redirect → is_htmx` | Request thường → 302 → `C2-B2-G-TS-01` | — (chỉ truyền `request`) | `True` → nhánh HTMX → `C2-B2-G-TS-02` | Không có hiệu ứng phụ |
| IF-04 `get_login_redirect → get_htmx_current_url` | URL cùng host → `C2-B2-G-TS-02` | `next` thay bằng URL hiện tại, bỏ query của fragment → `C2-B2-G-TS-02` | `None` do khác host → `C2-B2-G-KQ-01`; `None` do thiếu header → `C2-B2-G-KQ-02` | Không có hiệu ứng phụ |
| IF-05 `get_login_redirect → htmx_redirect` | Response 286 có `HX-Redirect` → `C2-B2-G-TS-02` | URL login tuyệt đối được truyền → `C2-B2-G-TS-02`, `C2-B2-G-KQ-01`, `C2-B2-G-KQ-02` | Caller trả thẳng response | Không có hiệu ứng phụ |
| IF-06 `deactivate_user → delete_user.send` | User bị ẩn danh, rời team, signal phát 1 lần → `C2-B3-L-01` | `db_delete` phải là `False` vì User không bị xoá → `C2-B3-G-TS-01` | Signal không trả giá trị cho caller | Ẩn danh, rời team → `C2-B3-L-01` |
| IF-07 `shred_user → UserDeletionError` | — | Thông báo chứa email → `C2-B3-G-KQ-01` | Còn submission → `C2-B3-G-KQ-01`; còn team → `C2-B3-G-KQ-02` | Không xoá, không đổi log, không phát signal → `C2-B3-G-KQ-01/02` |
| IF-08 `shred_user → actions_by` | Log của user trên đối tượng khác được giữ, `person=None` → `C2-B3-L-02` | `user` được truyền → `C2-B3-L-02` | QuerySet được `.update(person=None)` → `C2-B3-L-02` | Khi bị chặn (IF-07) log giữ nguyên → `C2-B3-G-KQ-01/02` |
| IF-09 `shred_user → delete_user.send` | `db_delete=True`, User còn trong CSDL lúc nhận → `C2-B3-L-02` | sender `None`, user đúng → `C2-B3-L-02` | — | Receiver ném lỗi → rollback, User còn → `C2-B3-G-HU-01` |
| IF-10 `reset_password → send_system_mail` | Thư thật có URL reset chứa token → `C2-B3-L-03` | `orga=True` → URL orga → `C2-B3-G-TS-02` | — (trả `None`) | Email rỗng → `ValueError`, token rollback → `C2-B3-G-KQ-03` |
| IF-11 `change_password → send_system_mail` | Mật khẩu mới, token xoá, thư thật → `C2-B3-L-04` | — | — (trả `None`) | Email rỗng → `ValueError`, mật khẩu rollback → `C2-B3-G-KQ-04` |

Ô "—": chỗ nối không có trường hợp thuộc nhóm đó (ví dụ hàm được gọi trả `None`
và caller không dùng kết quả).

### Trường hợp không tạo ca

| Trường hợp (theo đặc tả) | Ca top-down cũ | Lý do không tạo ca |
|---|---|---|
| IF-10, IF-11: broker Celery ném `OSError` / `OperationalError`, `send_transient` nuốt lỗi | `C2-G-KQ-06`, `C2-G-KQ-08` | Môi trường test chạy Celery đồng bộ, `apply_async` không đi qua broker nên không thể làm nó ném lỗi bằng điều kiện thật. `send_system_mail` luôn dùng backend toàn cục nên cũng không tạo lỗi được bằng SMTP riêng của sự kiện. Muốn tạo lỗi phải dùng stub, trái nguyên tắc bottom-up không stub. Trường hợp này **không tính là đã phủ**. |

## Lập luận số ca

Tổng 29 ca:

- **B1 — 8 ca:** mỗi hàm lá được chỗ nối gọi có ít nhất 1 ca. `get_htmx_current_url`
  có 1 ca gộp 3 dữ liệu (cùng host / khác host / thiếu header) vì cùng một hàm
  đọc header; `send_system_mail` tách 2 ca vì kết quả khác loại (gửi được / ném
  `ValueError`).
- **B2 — 4 ca:** IF-03/04/05 cùng nằm trong `get_login_redirect`, nên kiểm theo
  các nhánh của hàm này: không HTMX, HTMX + URL hợp lệ, HTMX + URL khác host,
  HTMX + thiếu header. Mỗi nhánh cho một đầu ra khác nhau.
- **B3 — 11 ca:** IF-06 tách ca hành vi và ca hợp đồng `db_delete`. IF-07 tách
  theo 2 điều kiện chặn có dữ liệu khác nhau (submission, team). IF-08/IF-09 dùng
  chung ca xoá thành công vì chạy nối tiếp trong một lần `shred_user`, thêm 1 ca
  receiver lỗi. IF-10 có 3 ca (cfp, orga, email rỗng); IF-11 có 2 ca (thành công,
  email rỗng).
- **B4 — 6 ca:** IF-01 có 1 ca gọi thật và 2 ca nhánh không gọi; IF-02 có 3 ca
  (`True`, `False`, ngoại lệ lan ra).

Điều kiện chặn "còn answer" của IF-07 không tách ca riêng: cùng nhánh `raise`
với hai điều kiện đã kiểm, chỉ khác truy vấn điều kiện.

## Kết quả

Chạy ngày 2026-12-18. Toàn bộ: **28 Pass, 1 Fail, 0 Skip** trên 29 ca. Phủ chỗ
nối: **11/11** chỗ nối có coverage context từ test C2.

| Lượt | Số ca chạy tích luỹ | Kết quả |
|---|---:|---|
| B1 | 8 | 8 Pass |
| B1+B2 | 12 | 12 Pass |
| B1+B2+B3 | 23 | 22 Pass, 1 Fail |
| B1+B2+B3+B4 | 29 | 28 Pass, 1 Fail |

**Ca Fail `C2-B3-G-TS-01`:** `deactivate_user` phát `delete_user` với
`db_delete=True`, trong khi bản ghi User vẫn còn trong CSDL. Theo hợp đồng ở
`person/signals.py`, `db_delete` chỉ được đặt khi User sắp bị xoá khỏi CSDL;
receiver tin vào cờ này có thể xoá dữ liệu khoá ngoại của một user vẫn còn. Đây
là lỗi truyền sai tham số ở chỗ nối IF-06 (`person/domain/user.py`, dòng 101).
Lỗi đã được phát hiện ở lần chạy top-down cũ và vẫn tái hiện khi không có stub.

Coverage ở đây đo việc test đi qua từng lời gọi giữa module C2, không phải tuyên
bố 100% line/branch coverage. Dòng IF-04 là biểu thức short-circuit
`htmx and get_htmx_current_url(...)`, nên script tổng hợp loại ca request thường
khỏi danh sách test phủ IF-04.

## Lệnh chạy

Từ thư mục `kiemthu_tests`. Hai lượt cuối có exit code 1 vì ca Fail được giữ
nguyên:

```powershell
..\.venv\Scripts\python.exe -m pytest -m integration -k "C2_B1" -c pytest.ini Integration_bottom_up\test_C2_auth.py --junitxml=..\integration_bottom_up\C2\junit_B1.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -k "C2_B1 or C2_B2" -c pytest.ini Integration_bottom_up\test_C2_auth.py --junitxml=..\integration_bottom_up\C2\junit_B1_B2.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -k "C2_B1 or C2_B2 or C2_B3" -c pytest.ini Integration_bottom_up\test_C2_auth.py --junitxml=..\integration_bottom_up\C2\junit_B1_B2_B3.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -c pytest.ini Integration_bottom_up\test_C2_auth.py --junitxml=..\integration_bottom_up\C2\junit_B1_B2_B3_B4.xml -q
```

Đo coverage context và tổng hợp:

```powershell
..\.venv\Scripts\python.exe -m pytest -m integration -c pytest.ini Integration_bottom_up\test_C2_auth.py --junitxml=..\integration_bottom_up\C2\junit.xml --cov=pretalx.common.views.helpers --cov=pretalx.common.domain.queries.log --cov=pretalx.common.exceptions --cov=pretalx.mail.domain.send --cov=pretalx.person.signals --cov=pretalx.common.views.redirect --cov=pretalx.person.domain.user --cov=pretalx.cfp.views.auth --cov-branch --cov-context=test --cov-report= --cov-fail-under=0 -q
..\.venv\Scripts\python.exe -m coverage json --show-contexts -o ..\integration_bottom_up\C2\coverage_contexts.json
cd ..
.venv\Scripts\python.exe tools\integration_bottom_up\summarize_c2.py
.venv\Scripts\python.exe tools\integration_bottom_up\draw_c2_steps.py
```

## Minh chứng

- Test: `kiemthu_tests/Integration_bottom_up/test_C2_auth.py`
- Danh sách ca thiết kế: `ca_kiem_thu.csv`
- Kết quả từng ca (từ JUnit): `bo_test_tich_hop.csv`
- Test phủ từng chỗ nối: `callsite_coverage.csv`
- Tổng hợp máy đọc được: `ket_qua.json`
- JUnit từng lượt: `junit_B1.xml`, `junit_B1_B2.xml`, `junit_B1_B2_B3.xml`, `junit_B1_B2_B3_B4.xml`; toàn bộ: `junit.xml`
- Log pytest từng lượt: `pytest_*.log`
- Coverage theo context: `coverage_contexts.json`
- Sơ đồ từng bước: `cum_C2_buoc_B1.svg` … `cum_C2_buoc_B4.svg`
