# Kế hoạch chỉnh sửa báo cáo tuần 15 (mục 4 Integration, mục 5 System)

Báo cáo: Google Doc "Kiểm thử tuần 11 + 13 + 15". Dữ liệu dùng lại từ repo, không chạy lại, **trừ điểm 3** (xem mục 0).

## 0. Quyết định cho yêu cầu 3: chạy lại tích hợp theo bottom-up (hướng A, chốt 2026-12-17)

Dữ liệu tích hợp hiện có là **top-down có stub**: `integration_v2/C*/thu_tu_lap.md` lắp từ gốc xuống lá; `stubs_C*.py` và `kiemthu_tests/Integration_v2/test_C*.py` dùng `monkeypatch`/`MagicMock` thay hàm tầng dưới; báo cáo mục 4.1 cũng ghi "Top-down". Không thể chỉ sửa chữ thành bottom-up, nên phần Integration phải **chạy lại** theo bottom-up, hàm thật, không stub (mục 3). Phần System (mục 2) dùng lại dữ liệu có sẵn.

## 1. Khung trình bày chung cho mỗi đối tượng kiểm thử (đáp ứng yêu cầu 1, 2, 4)

Mỗi cụm tích hợp và mỗi user story trình bày theo đúng một khung, để người chấm đọc được: **test cái gì → có những trường hợp nào → cần bao nhiêu ca, vì sao → đã phủ hết chưa → kết quả → minh chứng ở đâu**.

1. Đối tượng: tên, chức năng nghiệp vụ một câu.
2. Phân tích trường hợp: liệt kê tất cả trường hợp cần kiểm, mỗi trường hợp có nguồn (đặc tả giao diện / AC / BR / quy tắc bảng quyết định).
3. Bảng "trường hợp → ca kiểm thử": mỗi dòng một trường hợp, cột mã ca. Dòng nào không có ca thì ghi lý do.
4. Lập luận số ca: số ca = số trường hợp sau khi gộp/bỏ, giải thích từng chỗ gộp/bỏ.
5. Kết luận phủ: x/x trường hợp có ca; chỉ ra trường hợp chưa phủ (nếu có).
6. Kết quả: Pass/Fail từng ca; ca Fail có phân tích.
7. Minh chứng: ảnh chụp ngay trong báo cáo (1–2 ảnh tiêu biểu) + link GitHub đến đúng file/thư mục.

## 2. Mục 5 — System Testing (dùng lại dữ liệu, không chạy lại)

Nguồn: `system_v2/user_stories/US-0x.md`, `bo_test_he_thong.csv`, `bang_quyet_dinh.csv`, `ma_tran_truy_vet.csv`, `chay_thu_cong.csv`, `minh_chung/`, `minh_chung_thu_cong/`.

### 2.1. Cấu trúc mới của mục 5

- 5.1 Phương pháp (giữ nội dung hiện tại, rút gọn): nguồn yêu cầu, môi trường, độc lập dữ liệu, Playwright + chụp ảnh từng bước, chạy tay.
- 5.2 Người dùng và nhóm người dùng: bảng G1–G4, tài khoản thử, story mỗi nhóm tham gia (lấy từ mục 3 kế hoạch).
- 5.3 → 5.6: **mỗi user story một tiểu mục**, theo khung mục 1:
  - User story (câu Connextra), AC, BR (tóm tắt, link file đầy đủ).
  - Bảng luồng: luồng chính / luồng thay thế / ngoại lệ / giá trị biên, mỗi luồng ghi AC/BR nó kiểm.
  - Bảng quyết định (US-02, US-03, US-04) và cột "ca kiểm thử" từng quy tắc.
  - Lập luận số ca cho từng luồng (xem 2.2).
  - Bảng ca (mã ca, luồng, số bước, EO, kết quả tự động / tay).
  - Minh chứng: chuỗi ảnh các bước của **ca luồng chính** (ví dụ US01-TC01: 7 ảnh) + 1 ảnh ca ngoại lệ tiêu biểu; link thư mục `minh_chung/US0x-TCyy/`.
- 5.7 Tổng hợp và phạm vi kết luận (giữ câu phạm vi trong mục 7.1 kế hoạch).

### 2.2. Số liệu luồng hiện có (đã đếm từ `bo_test_he_thong.csv`)

| Story | Luồng chính | Thay thế | Ngoại lệ | Giá trị biên | Tổng ca |
|---|---|---|---|---|---|
| US-01 | 1 | 5 | 3 | 2 | 11 |
| US-02 | 1 | 3 | 5 | 0 | 9 |
| US-03 | 2 | 1 | 2 | 0 | 5 |
| US-04 | 2 | 1 | 4 | 0 | 7 |

Với mỗi luồng, viết 1–2 câu "vì sao cần ngần này ca", theo mẫu:
- Luồng chính: 1 ca vì chỉ có một đường đi thành công theo AC-xx.
- Giá trị biên US-01: 2 ca (80 và 81 ký tự) vì BR giới hạn độ dài title = 80; biên trong và ngoài.
- Ngoại lệ US-02: 5 ca = 5 quy tắc "không chấm được" của bảng quyết định (R2, R3, R4, R5, R6).
- US-04 TC05a/b/c: 3 ca vì có 3 trang công khai cùng bị chặn khi chưa release.

Kết luận phủ lấy từ `ma_tran_truy_vet.csv` (mỗi AC/BR → ca) và `bang_quyet_dinh.csv` (mỗi quy tắc → ca hoặc lý do).

### 2.3. Các chỗ dữ liệu và báo cáo đang không khớp — phải sửa khi viết

| Chỗ | Hiện trạng | Sửa |
|---|---|---|
| Bảng 5.3, cột thủ công US-02 | Ghi "5 Pass" trên 9 ca | Đếm lại từ `chay_thu_cong.csv` (US-02 có 27 dòng bước); ghi đúng số ca chạy tay |
| Câu "khớp 100% giữa tự động và thủ công" | Tổng thủ công ghi 27 Pass + 1 Fail = 28, khác 32 ca | Sửa câu theo số thật, hoặc ghi ca nào chưa chạy tay |
| `chay_thu_cong.csv` | US-01: 11 dòng (theo ca), US-02/03/04: theo bước | Ghi rõ đơn vị dòng trong báo cáo |
| JUnit | Phụ lục chỉ có US01, US03, US04 | Bổ sung link junit US-02 nếu có; nếu không có thì ghi rõ |
| HT-01 | Mục 6.2 ghi là việc tiếp theo | Giữ nguyên, nêu trong phạm vi kết luận |
| "100% AC/BR" (bảng 6.1) | Chưa có dẫn chứng trong mục 5 | Trích số AC/BR và số đã phủ từ ma trận truy vết |

## 3. Mục 4 — Integration Testing (chạy lại theo bottom-up)

### 3.1. Cấu trúc mới của mục 4

- 4.1 Phương pháp bottom-up (theo giáo trình): lắp từ lá lên gốc, mỗi bước chỉ dùng hàm thật đã kiểm ở bước trước, driver gọi module mới thêm, **không stub**. Ghi rõ phần duy nhất không phải module trong cụm: tài nguyên ngoài (gửi SMTP thật, mạng). Cách xử lý: backend thư `locmem` của Django, không phải stub hàm.
- 4.2 Danh sách 42 interface unit và minh chứng unit test (giữ phần hiện có, đưa ảnh bảng `chung_minh_don_vi.csv`).
- 4.3 → 4.6: **mỗi cụm một tiểu mục**, theo khung mục 1:
  - Cây cụm (giữ hình hiện có) + **bảng thứ tự lắp bottom-up**: bước 1 = các lá (ví dụ C1: `person.domain.queries.profile`, `mail.domain.send`, `mail.domain.render`, `mail.domain.queue`, `common.exceptions`), bước tiếp = module tầng 1 + lá, bước cuối = gốc + toàn bộ cây. Mỗi bước ghi: module thật đang có, chỗ nối mới được kiểm.
  - Ảnh trạng thái lắp từng bước (vẽ lại SVG theo thứ tự mới).
  - **Bảng chỗ nối → trường hợp → ca**: với mỗi chỗ nối, liệt kê trường hợp theo 4 nhóm (L luồng chính, G-TS truyền tham số, G-KQ xử lý kết quả trả về, G-HU ngoại lệ/hiệu ứng phụ), mỗi trường hợp lấy từ `dac_ta_giao_dien.md`, ghi mã ca. Nhóm nào không có trường hợp thì ghi lý do (ví dụ hàm không trả giá trị).
  - Lập luận số ca: số ca = tổng trường hợp của các chỗ nối; ca hồi quy ở bước sau tính riêng.
  - Phủ: số chỗ nối có ca / tổng; số trường hợp có ca / tổng; call-site coverage (đo lại).
  - Kết quả + phân tích ca Fail (2 lỗi hiện có cần kiểm lại sau khi chạy không stub).
  - Minh chứng: ảnh trích junit/pytest log của cụm, link `integration_v2/C*/`.
- 4.7 Tổng hợp.

### 3.2. Thứ tự lắp bottom-up dự kiến (lấy từ `cay.txt` của mỗi cụm)

Quy tắc: một module được lắp khi mọi module nó gọi trong cụm đã lắp. Mỗi bước thêm một module; driver gọi module vừa thêm, mọi module bên dưới là mã thật.

| Cụm | B1 (lá, kiểm cùng nhau) | Các bước tiếp | Bước cuối (gốc) |
|---|---|---|---|
| C1 | `common.exceptions`, `person.domain.queries.profile`, `mail.domain.render`, `mail.domain.send`, `mail.domain.queue` | B2 + `submission.domain.access_code` (chỗ nối 2–6) | B3 + `api.views.access_code` (chỗ nối 1) |
| C2 | `common.domain.queries.log`, `common.exceptions`, `common.views.helpers`, `mail.domain.send`, `person.signals` | B2 + `common.views.redirect` (3–5); B3 + `person.domain.user` (6–11) | B4 + `cfp.views.auth` (1–2) |
| C3 | `common.exceptions`, `common.ssrf`, `common.templatetags.rich_text`, `common.text.formatting`, `mail.models`, `mail.domain.context` | B2 + `mail.smtp` (14); B3 + `mail.domain.render` (1–9) | B4 + `mail.domain.smtp` (10–13) |
| C4 | `event.domain.queries.team`, `submission.models.submission` | B2 + `orga.rules` (1); B3 + `person.rules` (3); B4 + `person.domain.queries.profile` (2) | B5 + `submission.domain.queries.question` (4–8) |

Hồi quy: ở bottom-up không có stub bị thay thế, nên ca của bước trước không đổi hành vi khi thêm module trên. Mỗi lần chạy vẫn chạy toàn bộ file test và báo cáo kết quả theo bước.

### 3.3. Tài nguyên ngoài cụm và các ca cần tạo lỗi

- Tài nguyên ngoài cụm dùng bản thật của môi trường test, không stub hàm: CSDL test, Celery chạy đồng bộ (`CELERY_TASK_ALWAYS_EAGER`), backend thư `locmem` của Django, signal receiver thật kết nối trong test để quan sát.
- Một số ca top-down cũ tạo lỗi bằng stub, ví dụ hàng đợi thư ném `OSError` (C1-G-KQ-05, C2-G-KQ-06, C2-G-KQ-08) hoặc `getaddrinfo`/socket bị stub (C3-L-03, C3-G-TS-03). Bottom-up phải tạo lỗi bằng điều kiện thật, ví dụ: SMTP riêng của sự kiện trỏ vào 127.0.0.1 để bị chặn SSRF và gửi thất bại thật; địa chỉ IP dạng chữ để `getaddrinfo` không cần DNS.
- Ca nào không tạo được bằng điều kiện thật thì **không tạo ca**, ghi lý do trong bảng trường hợp → ca (mục 1, bước 3), và không tính là đã phủ.
- Thử nghiệm nhanh ngày 2026-12-17 với C1 (đã xoá, chưa đưa vào repo): 15 ca hàm thật, 14 Pass, 1 Fail. Lỗi C1-G-KQ-06 (`send_draft` ném `RuntimeError` vì thư chưa lưu) vẫn tái hiện khi không có stub. Cách lỗi gửi thật qua SMTP loopback chạy được. Đây chỉ là bằng chứng khả thi, phải làm lại đúng quy trình ở 3.4.

### 3.4. Việc phải làm lại

1. Viết `thu_tu_lap.md` bottom-up cho 4 cụm theo bảng 3.2, vẽ lại ảnh trạng thái lắp từng bước.
2. Lập bảng trường hợp → ca cho mỗi chỗ nối từ `dac_ta_giao_dien.md` (4 nhóm L, G-TS, G-KQ, G-HU), ghi lý do cho trường hợp không tạo ca (mục 3.3).
3. Viết 4 file test mới trong thư mục riêng (không ghi đè `Integration_v2`), mỗi hàm test là driver của một bước, không `monkeypatch`/`MagicMock`.
4. Chạy, xuất `bo_test_tich_hop.csv`, `junit.xml`, đo phủ chỗ nối bằng coverage context; cập nhật bảng tổng hợp.
5. Kiểm lại 2 lỗi đã báo (C1-G-KQ-06, C2 `deactivate_user` → `delete_user`), ghi rõ còn tái hiện hay không.
6. Giữ dữ liệu top-down cũ trong repo; báo cáo chỉ dùng kết quả bottom-up, có một câu nói lần chạy cũ đã được thay.

## 4. Thứ tự làm

| # | Việc | Phụ thuộc |
|---|---|---|
| 1 | Chốt hướng A/B cho điểm 3 — **đã chốt A** | — |
| 2 | Viết lại mục 5 (System) theo 2.1–2.3 | Không |
| 3 | Chạy lại tích hợp bottom-up theo 3.2–3.4 | Bước 1 |
| 4 | Viết lại mục 4 (Integration) theo 3.1 | Bước 3 |
| 5 | Sửa bảng tổng hợp 6.1, kết luận 6.3, phụ lục A.5 (prompt) và B.2/B.3 (link) cho khớp | Bước 2, 4 |
| 6 | Rà chéo: mọi con số trong báo cáo truy được về một file trong repo | Bước 5 |
