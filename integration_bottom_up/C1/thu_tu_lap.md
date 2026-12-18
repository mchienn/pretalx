# C1 — Thứ tự tích hợp bottom-up

Phạm vi cụm: `api.views.access_code` → `submission.domain.access_code` và các
module lá `common.exceptions`, `mail.domain.queue`, `mail.domain.render`,
`mail.domain.send`, `person.domain.queries.profile`.

Các test gọi trực tiếp hàm production bằng pytest, với CSDL test thật. Không có
`monkeypatch`, `MagicMock`, stub hay module driver riêng. Ở mỗi bước, pytest gọi
các hàm đã lắp; bước sau chạy lại các ca hồi quy của bước trước rồi thêm ca mới.
Tác vụ Celery chạy đồng bộ theo cấu hình test. Email thành công đi qua backend
Django `locmem`; lỗi gửi được tạo bằng kết nối SMTP thật tới cổng loopback không
có listener.

| Bước | Module đã lắp và chạy bằng mã thật | Chỗ nối được kiểm ở bước này | Ca / số ca |
|---|---|---|---|
| B1 — lá | `common.exceptions`; `person.domain.queries.profile`; `mail.domain.render`; `mail.domain.queue`; `mail.domain.send`; cùng các phụ thuộc production mà chúng gọi | Hợp đồng leaf: tra hồ sơ speaker, tạo `QueuedMail`, lưu mail/người nhận, gửi mail đã lưu qua Celery eager và `locmem` | `C1-B1-*`, 6 ca |
| B2 — nghiệp vụ | B1 + `submission.domain.access_code` | IF-02 `redeem_access_code → SubmissionError`; IF-03 tra speaker; IF-04 dựng mail; IF-05 lưu draft; IF-06 gửi draft | `C1-B2-*`, 7 ca; gồm hồi quy leaf khi được gọi qua hàm nghiệp vụ |
| B3 — API | B2 + `api.views.access_code` | IF-01 `perform_destroy → can_delete_access_code`; xác nhận xóa và từ chối xóa access code đã dùng | `C1-B3-*`, 2 ca; chạy lại toàn bộ B1–B2 |

## Bộ test dùng ở từng bước

Các test nằm chung trong `test_C1_access_code.py`, được chọn theo tiền tố tên
test và chạy tích lũy. Ở mỗi lượt, các test bước trước được chạy lại cùng test
bước mới:

| Lượt tích hợp | Module thật được lắp thêm | Bộ test được chạy | Test ID / test case |
|---|---|---|---|
| B1 | Các module lá: `person.domain.queries.profile`, `mail.domain.render`, `mail.domain.queue`, `mail.domain.send`, `common.exceptions` | `-k C1_B1` | 6 ca: tra profile (2 dữ liệu), dựng mail, lưu mail theo recipient, lưu mail theo speaker, gửi mail đã lưu |
| B1+B2 | Thêm `submission.domain.access_code` lên B1 | `-k "C1_B1 or C1_B2"` | Toàn bộ 6 ca B1 + 7 ca B2: redeem hợp lệ/không còn/hết lượt; gửi recipient trực tiếp/có speaker; SMTP lỗi; recipient rỗng |
| B1+B2+B3 | Thêm `api.views.access_code` lên B2 | chạy toàn bộ file test | Toàn bộ 13 ca trước + 2 ca API xóa access code chưa dùng/đã dùng |

Tên test cụ thể và liên kết với từng interface được liệt kê trong
`ca_kiem_thu.csv`; từng kết quả thực tế ở `bo_test_tich_hop.csv`. Các lượt chạy
tích lũy có JUnit riêng để chứng minh hồi quy từ bước trước được chạy lại.

## Hợp đồng và trường hợp kiểm

| Chỗ nối | Nhóm | Trường hợp → mã ca | Kết quả quan sát |
|---|---|---|---|
| IF-01 `perform_destroy → can_delete_access_code` | L, G-TS | Access code chưa dùng → `C1-B3-L-01` | Bản ghi bị xóa qua `super().perform_destroy(instance)`. |
| IF-01 `perform_destroy → can_delete_access_code` | G-KQ, G-HU | Access code đã gắn submission → `C1-B3-G-KQ-01` | Ném DRF `ValidationError`; access code vẫn còn. Không có đầu ra bool riêng cần kiểm vì caller xử lý trực tiếp kết quả. |
| IF-02 `redeem_access_code → SubmissionError` | L, G-TS | Code còn lượt → `C1-B2-L-01` | `redeemed` tăng đúng một; hàm trả `None`. |
| IF-02 `redeem_access_code → SubmissionError` | G-KQ, G-HU | Bản ghi không còn → `C1-B2-G-KQ-01`; hết lượt → `C1-B2-G-KQ-02` | Ném `SubmissionError`; lượt redeem không tăng. |
| IF-03 `send_access_code → speaker_by_email` | L, G-TS | Không có speaker khớp, địa chỉ người nhận được truyền vào → `C1-B2-G-TS-01`; có speaker khớp → `C1-B2-G-TS-02` | Mail gửi trực tiếp tới địa chỉ hoặc gắn đúng speaker. |
| IF-04 `send_access_code → build_trusted_mail` | L, G-TS | Dựng mail từ event, recipient, subject, text, locale → `C1-B2-G-TS-01` / `02` | Mail thật có đúng event, người nhận, nội dung và locale; trạng thái ban đầu chưa lưu. |
| IF-05 `send_access_code → save_draft` | L, G-TS | Người nhận hợp lệ → `C1-B2-G-TS-01` / `02` | Có bản ghi Outbox, trạng thái ban đầu `DRAFT`, quan hệ speaker đúng nếu có. |
| IF-05 `send_access_code → save_draft` | G-KQ | Không speaker, recipient rỗng → `C1-B2-G-KQ-04` | Đặc tả kỳ vọng caller trả `False` khi `save_draft` trả `None`; lần chạy sẽ xác nhận mã hiện tại có theo hợp đồng không. |
| IF-06 `send_access_code → send_draft` | L, G-TS | Mail đã lưu, gửi thành công bằng Celery eager + `locmem` → `C1-B2-G-TS-01` / `02` | Mail chuyển `SENT`, thư xuất hiện trong outbox email, action được ghi. |
| IF-06 `send_access_code → send_draft` | G-KQ, G-HU | Loopback SMTP từ chối kết nối → `C1-B2-G-KQ-03`; mail chưa lưu → `C1-B2-G-KQ-04` | Ca SMTP phải trả `False` và mail ở `DRAFT`; ca mail chưa lưu theo đặc tả phải trả `False` không crash. |

## Lập luận số ca và độ phủ

Tổng thiết kế là 15 ca: 6 ca kiểm riêng các module lá; 7 ca kiểm các interface
nghiệp vụ (gồm ba trạng thái redeem, hai kiểu người nhận, gửi thất bại qua SMTP
loopback và không có người nhận); 2 ca kiểm API xóa. Bốn ca send-access-code
thành công/lỗi được dùng để phủ đồng thời các chỗ nối IF-03 đến IF-06 vì chúng
chạy nối tiếp trong cùng một luồng nghiệp vụ thật. Ca redeem hợp lệ chỉ gộp với
kiểm hiệu ứng tăng bộ đếm; hai điều kiện từ chối giữ riêng vì một điều kiện mất
bản ghi, điều kiện kia hết lượt.

Độ phủ chỗ nối được tính từ coverage contexts theo từng hàm test, không suy ra
từ số test Pass. Ca không chạy được với điều kiện môi trường thật sẽ được giữ là
chưa phủ, không thay bằng mock.

## Kết quả

Kết quả chạy tích lũy: B1 **6/6 Pass**; B1+B2 **12 Pass, 1 Fail**; toàn bộ
B1+B2+B3 **14 Pass, 1 Fail**. Trong kết quả toàn cụm, B1 đạt **6/6**; các ca
B2 có **6 Pass, 1 Fail**; B3 đạt **2/2 Pass**. Sáu chỗ nối IF-01 đến IF-06 đều có
coverage context từ test bottom-up (**6/6**). Đây là độ phủ lời gọi giữa module,
không phải tuyên bố 100% line/branch coverage cho toàn cụm.

Ca `C1-B2-G-KQ-04` tái hiện lỗi: `send_access_code` đi tiếp gọi `send_draft` dù
`save_draft` trả `None`; `send_draft` ném `RuntimeError: send_draft requires a
persisted mail`. Expected Output của ca là trả `False` mà không crash, nên ca
được ghi Fail và cần sửa mã production nếu muốn tuân thủ hợp đồng. Ca lỗi SMTP
loopback thật đã Pass: gửi thất bại, mail giữ trạng thái `DRAFT`.

Không có test double: ca thành công dùng CSDL kiểm thử Django, Celery eager và
backend email `locmem`; ca SMTP lỗi kết nối tới cổng loopback thật không có
listener. Test gọi trực tiếp hàm production, không có module driver riêng.

## Lệnh chạy và bằng chứng

Chạy từ thư mục `kiemthu_tests` theo thứ tự sau. Hai lượt sau có exit code 1 vì
ca lỗi recipient rỗng được giữ nguyên để tái hiện lỗi production:

```powershell
..\.venv\Scripts\python.exe -m pytest -m integration -k "C1_B1" -c pytest.ini Integration_bottom_up\test_C1_access_code.py --junitxml=..\integration_bottom_up\C1\junit_B1.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -k "C1_B1 or C1_B2" -c pytest.ini Integration_bottom_up\test_C1_access_code.py --junitxml=..\integration_bottom_up\C1\junit_B1_B2.xml -q
..\.venv\Scripts\python.exe -m pytest -m integration -c pytest.ini Integration_bottom_up\test_C1_access_code.py --junitxml=..\integration_bottom_up\C1\junit_B1_B2_B3.xml -q
```

Lệnh đo coverage context cho toàn bộ cụm (cũng chạy từ `kiemthu_tests`):

```powershell
..\.venv\Scripts\python.exe -m pytest -c pytest.ini Integration_bottom_up\test_C1_access_code.py --junitxml=..\integration_bottom_up\C1\junit.xml --cov=pretalx.common.exceptions --cov=pretalx.person.domain.queries.profile --cov=pretalx.mail.domain.render --cov=pretalx.mail.domain.send --cov=pretalx.mail.domain.queue --cov=pretalx.submission.domain.access_code --cov=pretalx.api.views.access_code --cov-branch --cov-context=test --cov-report= --cov-fail-under=0 -q
```

- `ca_kiem_thu.csv`: danh sách ca thiết kế.
- `bo_test_tich_hop.csv`: trạng thái và output từng ca từ JUnit.
- `callsite_coverage.csv`: test context đã đi qua từng chỗ nối IF-01–IF-06.
- `junit.xml`: kết quả pytest gốc.
- `junit_B1.xml`, `junit_B1_B2.xml`, `junit_B1_B2_B3.xml`: kết quả từng lượt tích lũy.
- `coverage_contexts.json`: dữ liệu coverage theo context của từng test.
- `ket_qua.json`: tổng hợp kết quả máy đọc được.
- `cum_C1_buoc_B1.svg`, `cum_C1_buoc_B2.svg`, `cum_C1_buoc_B3.svg`: sơ đồ tích hợp theo bước.
