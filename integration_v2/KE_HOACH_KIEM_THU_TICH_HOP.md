# Kế hoạch kiểm thử tích hợp (từ trên xuống, mức module)

Tài liệu này là kế hoạch, viết trước khi làm. Các số liệu ở mục 3 là số đo trên mã nguồn hiện tại. Script ở bước I1 đo lại, ghi vào `summary.json` và tự đối chiếu với các con số này.

**Lịch sử phiên bản**

| Phiên bản | Ngày | Nội dung |
|---|---|---|
| 1 | 2026-12-08 | Viết trước khi làm I1. Cụm được dựng trên mọi cạnh import và xếp hạng theo số module có unit v2. |
| 2 | 2026-12-09 | Sửa sau khi chạy I1. Kết quả I1 cho thấy 3/4 cụm có nhiều cạnh trong cây **không có lời gọi hàm nào**: C1 7/11 cạnh, C2 6/10, C4 5/12. Đó là các import để re-export, kế thừa lớp hoặc khai báo kiểu, nên không có giao diện để kiểm thử. Quy tắc chọn được sửa ở mục 4.1: chỉ dựng cây trên cạnh có lời gọi từ bên trong hàm, và chỉ chọn cụm có độ phức tạp trung bình. I1 và I2 đã được chạy lại theo quy tắc mới. |

| 3 | 2026-12-09 | Lọc chặt hơn: lời gọi trong thân lớp (khai báo trường Django như `DateTimeField(...)`) cũng không tính là giao diện, chỉ tính lời gọi bên trong hàm. Bộ 4 cụm đổi theo (mục 4.2). Mục 5: chỉ dùng bộ test do nhóm tự sinh, không dùng test có sẵn của pretalx. |

Phiên bản 1 không được commit trước I1 và I2: các commit `d70a993fc` (I1) và `bed77c32c` (I2) có trước kế hoạch. Từ phiên bản 2 trở đi, kế hoạch được commit trước mọi bước tiếp theo.

## 1. Căn cứ và quyết định đã chốt

| Nội dung | Vị trí trong giáo trình |
|---|---|
| Kiểm thử tích hợp ghép các mô-đun **đã được kiểm thử đơn vị** và kiểm tra sự tương thích giữa chúng. Mô-đun có thể là một hàm, một lớp hoặc một tập các phần tử | Mục 10.2, tr. 271–273 |
| Các loại giao diện và 7 loại lỗi giao diện | Mục 10.2.1, tr. 273–277 |
| Các mô-đun tạo thành cây phân cấp. Ghép dần và kiểm thử luôn thì dễ khoanh vùng lỗi hơn big-bang | Mục 10.2.2, tr. 277–278 |
| Tích hợp từ trên xuống: bắt đầu từ gốc, mô-đun bên dưới lúc đầu là mô-đun giả, thay dần bằng mô-đun thật; sau mỗi lần thêm mô-đun phải kiểm thử lại các tương tác trước đó | Mục 10.2.3, tr. 279–280 |

**Quyết định:**
1. **Mức kiểm thử:** trên mức unit. Một mô-đun là **một tệp Python (module) của pretalx**. Chỗ nối giữa hai mô-đun là các lời gọi từ hàm của module A sang hàm/lớp của module B.
2. **Chiến lược:** tích hợp từ trên xuống.
3. **Có hình ảnh đồ thị phụ thuộc của toàn project.** Mỗi chỗ tích hợp phải kèm ảnh chụp đoạn đồ thị tương ứng để chứng minh.
4. **Chọn bao nhiêu cụm phụ thuộc vào độ phức tạp của đồ thị:** đồ thị phức tạp thì chọn vài cụm đại diện, đồ thị đơn giản thì làm nhiều. Số đo ở mục 3 cho thấy đồ thị phức tạp, nên chọn 4 cụm. Mỗi cụm có **độ phức tạp trung bình**, không chọn cụm quá lớn hoặc có quá nhiều lời gọi (mục 4).
5. **Mô-đun trong cụm phải được chứng minh là không có lỗi ở mức đơn vị** trước khi tích hợp, bằng một trong hai cách (mục 5):
   - dùng bộ test có sẵn của pretalx;
   - sinh bộ test đơn vị mới theo đúng quy trình v2.
6. **Pass/Fail mang tính tương đối:** giảng viên xác nhận nhóm không viết mã nguồn và đặc tả chỉ là mô phỏng. Vì vậy unit có ca Fail ở kiểm thử đơn vị vẫn được tích hợp; ca Fail chỉ được ghi nhận và dẫn chiếu (mục 7). Không sửa mã nguồn pretalx.

## 2. Kiểm thử tích hợp kiểm tra cái gì

Kiểm thử đơn vị đã kiểm logic bên trong từng hàm, trong khi các hàm nó gọi sang module khác được thay bằng stub. Kiểm thử tích hợp gỡ stub, cho các module thật gọi nhau, và kiểm tra **chỗ nối**:

1. Module trên truyền tham số sang module dưới có đúng số lượng, thứ tự và kiểu không, và giá trị có nằm trong miền mà hàm bên dưới chấp nhận không.
2. Module dưới có trả về đúng dạng mà module trên giả định khi dùng stub không.
3. Module trên có xử lý được mọi loại kết quả của module dưới không, gồm giá trị thường, rỗng/`None` và ngoại lệ.
4. Hiệu ứng phụ của module dưới (CSDL, settings, gửi mail…) có làm hỏng hành vi của module trên không.

Kiểm thử tích hợp không kiểm lại các nhánh bên trong từng hàm, vì việc đó đã làm ở C2.

## 3. Đồ thị phụ thuộc của toàn project

### 3.1. Cách dựng
- **Đỉnh:** mỗi tệp `.py` trong `src/pretalx/`, trừ `migrations/` và `tests/`.
- **Cạnh A → B:** module A import module B (`import`/`from … import`, có xử lý import tương đối), đọc bằng AST.
- **Lời gọi qua chỗ nối:** với mỗi cạnh, liệt kê thêm các lời gọi thật từ hàm của A tới tên được import từ B, kèm số dòng. Đây là các giao diện sẽ được kiểm thử.

### 3.2. Số đo

| | Số lượng |
|---|---:|
| Module | 466 |
| Cạnh import giữa các module | 1.753 |
| Package cấp 2 (`pretalx.submission`, `pretalx.orga`…) | 17 |
| Cạnh giữa các package | 86, trong đó 32 cặp phụ thuộc hai chiều |
| Module chứa ít nhất 1 trong 400 unit v2 | 175 |
| Module "nền", có từ 25 module khác import trở lên | 12 |
| Cạnh import có ít nhất 1 lời gọi từ bên trong hàm | 894 / 1.753 |

12 module nền gồm: `submission.models`, `person.models`, `event.models`, `schedule.models`, `common.text.phrases`, `common.models.mixins`, `submission.domain.queries.submission`, `submission.enums`, `common.signals`, `common.urls`, `mail.enums`, `common.forms.widgets`.

**Kết luận:** đồ thị phức tạp (nhiều cạnh, nhiều phụ thuộc hai chiều), không thể tích hợp toàn bộ theo một cây. Vì vậy chỉ chọn vài cụm đại diện (mục 4).

**Module nền được xử lý như tầng dưới cùng, có sẵn thật:**
- Không đưa module nền vào cây tích hợp.
- Khi chạy test, module nền dùng bản thật cùng CSDL test, giống mọi test của Django.
- Lý do và danh sách module nền được ghi trong `summary.json`.

### 3.3. Hình ảnh đồ thị
Script `tools/integration_v2/draw_graph.py` vẽ đồ thị. Script chỉ dùng thư viện chuẩn của Python, không cài thêm package. Đầu ra là 3 mức phóng to:

| Mức | Nội dung | Tệp |
|---|---|---|
| Toàn project, theo package | 17 package, 86 cạnh, độ dày cạnh tỉ lệ với số import | `do_thi/01_package.svg` |
| Toàn project, theo module | 466 module, tô màu theo package, đánh dấu module nền và module có unit v2 | `do_thi/02_module.svg` + `do_thi/02_module.html` (mở bằng trình duyệt: phóng to, kéo, lọc theo package, bấm vào module để xem các module nó phụ thuộc và các module phụ thuộc vào nó; không dùng CDN) |
| Từng cụm tích hợp | Cây của cụm, tầng 0/1/2, đánh dấu từng bước lắp | `do_thi/cum_Cx.svg` |

- **Ảnh chụp chứng minh:** với mỗi cụm, xuất thêm ảnh PNG chụp từ `02_module.html` ở trạng thái đang tô sáng cụm đó (`do_thi/cum_Cx_trong_toan_do_thi.png`). Ảnh này cho thấy vị trí của cụm trong đồ thị toàn project.
- **Ảnh cho từng bước lắp:** mỗi bước có ảnh `cum_Cx_buoc_k.svg`, tô màu module thật và module còn là stub.

## 4. Chọn cụm tích hợp

### 4.1. Quy tắc chọn (cố định, chạy lại ra cùng kết quả)
Quy tắc được cài trong `tools/integration_v2/select_clusters.py` và ghi lại trong `summary.json` (khóa `cluster_selection.rules`).

1. **Chỉ dùng cạnh có giao diện để kiểm thử.** Cây chỉ đi theo các cạnh import có ít nhất 1 lời gọi từ **bên trong một hàm** của module trên sang module dưới (`loi_goi_cho_noi.csv`). Hai loại cạnh bị bỏ:
   - cạnh chỉ có import, không có lời gọi (re-export, kế thừa lớp, khai báo kiểu);
   - cạnh chỉ có lời gọi ở mức module (ví dụ decorator `@app.task`) hoặc trong thân lớp (ví dụ khai báo trường `DateTimeField(...)` của model). Đó là khai báo, không phải giao diện giữa hai hàm.
2. **Cây của một module gốc:** gốc cùng các module nó gọi, đi xuống tối đa 3 tầng, bỏ module nền.
3. **Kích thước:** cây có đủ 3 tầng và không quá 12 module.
4. **Độ phức tạp trung bình:** số module và số lời gọi qua chỗ nối trong cây đều phải nằm trong khoảng tứ phân vị giữa [Q1, Q3] của toàn bộ ứng viên. Không chọn cụm quá nhỏ (khó thấy thứ tự lắp), cũng không chọn cụm quá lớn hay quá nhiều lời gọi (khó làm hết).
5. **Xếp hạng:** ưu tiên cây có nhiều module chứa unit v2 nhất, để tận dụng kết quả kiểm thử đơn vị đã có. Nếu bằng nhau thì ưu tiên cây ít module hơn, rồi xếp theo tên module.
6. **Chọn 4 cụm từ trên xuống theo bảng xếp hạng,** với hai điều kiện:
   - gốc thuộc 4 package khác nhau;
   - hai cụm dùng chung không quá 2 module.

### 4.2. Kết quả (bước I1, phiên bản 3)

| | Giá trị |
|---|---:|
| Cạnh import có lời gọi từ bên trong hàm | 894 / 1.753 |
| Cây ứng viên (đủ 3 tầng, không quá 12 module) | 106 |
| Tứ phân vị số module (Q1 / trung vị / Q3) | 4 / 6 / 9 |
| Tứ phân vị số lời gọi qua chỗ nối (Q1 / trung vị / Q3) | 4 / 7 / 14,25 |
| Ứng viên ở mức trung bình | 43 |

**4 cụm được chọn** (đầy đủ trong `cum_tich_hop.csv`; xếp hạng và lý do bỏ qua trong `do_thi/cum_ung_vien.csv`):

| Cụm | Gốc | Package | Số module (tầng 0/1/2) | Module có unit v2 | Cạnh trong cây | Lời gọi qua chỗ nối |
|---|---|---|---|---:|---:|---:|
| C1 | `api.views.access_code` | api | 7 (1/1/5) | 6 | 6 | 6 |
| C2 | `cfp.views.auth` | cfp | 8 (1/2/5) | 6 | 7 | 11 |
| C3 | `mail.domain.smtp` | mail | 9 (1/3/5) | 6 | 8 | 14 |
| C4 | `submission.domain.queries.question` | submission | 6 (1/3/2) | 5 | 6 | 8 |

```
C1 api.views.access_code                      C2 cfp.views.auth
└── submission.domain.access_code             ├── common.views.redirect
      ├── common.exceptions                   │     └── common.views.helpers
      ├── mail.domain.queue                   └── person.domain.user
      ├── mail.domain.render                        ├── common.domain.queries.log
      ├── mail.domain.send                          ├── common.exceptions
      └── person.domain.queries.profile             ├── mail.domain.send
                                                    └── person.signals
C3 mail.domain.smtp                           C4 submission.domain.queries.question
├── common.exceptions                         ├── orga.rules
├── mail.domain.render                        │     └── event.domain.queries.team
│     ├── common.templatetags.rich_text       ├── person.domain.queries.profile
│     ├── common.text.formatting              │     └── submission.models.submission
│     ├── mail.domain.context                 └── person.rules
│     └── mail.models                               └── event.domain.queries.team (đã có)
└── mail.smtp
      └── common.ssrf
```

Ảnh từng cụm: `do_thi/cum_Cx.svg` (cây riêng) và `do_thi/cum_Cx_trong_toan_do_thi.png` (vị trí trong đồ thị toàn project).

## 5. Chứng minh các đơn vị trên chỗ nối đã được kiểm thử đơn vị

Đơn vị cần chứng minh là **mọi hàm nằm hai đầu một chỗ nối**: hàm gọi ở module trên và hàm được gọi ở module dưới (`tools/integration_v2/list_interface_units.py` → `don_vi/danh_sach_don_vi.csv`). Kết quả: 42 đơn vị. Có 9 lời gọi mà đầu được gọi không phải hàm của pretalx (lớp không tự định nghĩa `__init__`, tín hiệu Django, ORM); các lời gọi này ghi trong `don_vi/khong_phai_don_vi.csv` và chỉ được kiểm ở bước tích hợp.

**Mọi đơn vị bắt buộc có đủ bộ test đơn vị riêng của nhóm** (đặc tả → hộp đen → C2). Không dùng bộ test có sẵn của pretalx.

| Trường hợp | Số đơn vị | Cách làm | Thư mục |
|---|---:|---|---|
| Đã thuộc 400 unit v2 | 9 | Chép nguyên hồ sơ và 2 tệp test từ v2; `sao_chep.json` ghi nguồn, commit, SHA-256 | `don_vi/sao_chep_tu_v2/V2-xxx/` |
| Chưa thuộc v2 | 33 | Sinh hồ sơ mới theo đúng quy trình v2, mã `IU-001`…`IU-033` | `don_vi/sinh_moi/IU-xxx/` |

Mã test đặt ở `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/` và `bo_test_c2/`; tên tệp `test_V2_xxx_*` là bản chép, `test_IU_xxx_*` là bản sinh mới.

Ngoại lệ đo C2: cấu hình coverage của pretalx loại mọi dòng có `noqa`. Với `IU-021 create_connection`, dòng `def` có `noqa` nên cả hàm bị loại. Riêng đơn vị này dùng `kiemthu_tests/Integration_v2/coverage_khong_loai_noqa.toml` (giống cấu hình gốc, chỉ bỏ quy tắc `noqa`) để dựng CFG và đo C2.

## 6. Tích hợp từ trên xuống trong từng cụm

### 6.1. Thứ tự lắp
- **Tầng 0** (gốc) được kiểm thử trước, với toàn bộ module tầng 1 là stub. Bước này tận dụng bộ test của mục 5.
- **Sau đó lắp từng module một,** theo chiều rộng: hết tầng 1 rồi đến tầng 2. Các module cùng tầng xếp theo tên.
- **Sau mỗi bước,** chạy lại toàn bộ ca của các bước trước (kiểm thử hồi quy, tr. 280).

Ví dụ với cụm C3 `mail.domain.smtp`:

| Bước | Thêm module thật | Còn là stub | Chỗ nối kiểm mới | Chạy lại |
|---|---|---|---|---|
| 0 | `mail.domain.smtp` | `common.exceptions`, `mail.domain.render`, `mail.smtp` | (mục 5) | |
| 1 | `common.exceptions` | `mail.domain.render`, `mail.smtp` | `smtp → exceptions` | |
| 2 | `mail.domain.render` | `mail.smtp`, các module tầng 2 dưới `render` | `smtp → render` | bước 1 |
| 3 | `mail.smtp` | các module tầng 2 | `smtp → mail.smtp` | bước 1–2 |
| 4 | `common.ssrf` | `rich_text`, `formatting`, `context`, `mail.models` | `mail.smtp → ssrf` | bước 1–3 |
| 5–8 | lần lượt `rich_text`, `formatting`, `mail.domain.context`, `mail.models` | các module chưa lắp | `render → …` | mọi bước trước |

Thứ tự các module ở tầng 2 xếp theo tên module. Bảng thứ tự lắp chính thức do script ở bước I4 sinh ra.

### 6.2. Stub và driver
- **Driver:** hàm test gọi các hàm public của module gốc.
- **Stub:** dùng `monkeypatch` thay tên mà module trên đã import từ module dưới. Mỗi bước gỡ đúng các stub của module vừa được lắp. Mọi stub được khai báo tập trung trong một file cấu hình cho từng cụm (`stubs_Cx.py`), để thấy rõ ở bước nào module nào còn là stub.
- **Module ngoài cụm** (trừ module nền) vẫn là stub suốt quá trình, để nếu có lỗi thì lỗi chỉ nằm trong cụm.
- **CSDL:** dùng CSDL test (`@pytest.mark.django_db`), vì đây là mức tích hợp.

### 6.3. Thiết kế ca kiểm thử cho mỗi bước

| Nhóm | Nguồn | Cách làm |
|---|---|---|
| L (lấy lại) | Test đơn vị của hàm bên module trên (v2 hoặc test có sẵn) có đi qua lời gọi sang module vừa lắp | Giữ Input/EO, chỉ gỡ stub |
| G-TS | Lỗi "sử dụng giao diện không đúng" / "hiểu giao diện không đầy đủ" (tr. 276–277) | Giá trị module trên có thể truyền xuống, xét theo phân hoạch và biên của đầu vào hàm dưới |
| G-KQ | Lỗi "không đủ chức năng" / "không xử lý lỗi trả về" | Mỗi loại kết quả của hàm dưới (giá trị thường, rỗng/`None`, ngoại lệ) mà module trên có thể nhận được xuất hiện ít nhất 1 lần |
| G-HU | Lỗi "hiệu ứng phụ với tham số hoặc tài nguyên" | Khi hàm dưới ghi CSDL, gửi mail hoặc sửa tham số: kiểm tra trạng thái sau khi gọi |

Bảng ca kiểm thử có các cột: Test Case ID (`C1-B3-G-02`) / Cụm / Bước / Chỗ nối (A.hàm → B.hàm, dòng) / Nhóm / Precondition / Input / EO / RO / Result.

### 6.4. Tiêu chí đủ
- **Phủ chỗ nối:** mọi lời gọi qua chỗ nối trong cụm (mục 3.1) được thực thi thật ít nhất 1 lần, đo bằng coverage context.
- **Phủ kết quả giao diện:** mỗi loại kết quả của hàm dưới mà hàm trên có thể nhận được kiểm ít nhất 1 lần. Loại nào không thể xảy ra thì ghi lý do.
- **Hồi quy:** từ bước thứ hai trở đi, mỗi bước có chạy lại toàn bộ ca của các bước trước.

## 7. Ghi nhận kết quả

- Pass/Fail ghi đúng như khi chạy. Không sửa EO để khớp với kết quả.
- Mỗi ca Fail có thêm cột **Phân tích**, chọn một trong các trường hợp:
  - lỗi giao diện mới (ghi loại lỗi theo tr. 275–277);
  - hệ quả của ca Fail đã biết ở mức đơn vị (dẫn mã ca);
  - đặc tả mô phỏng chưa khớp với hành vi thật.
- Mỗi chỗ nối được kiểm thử phải có, trong hồ sơ của cụm:
  - ảnh đoạn đồ thị (`cum_Cx_buoc_k.svg`);
  - danh sách lời gọi kèm số dòng;
  - kết quả các ca kiểm thử.

## 8. Các bước thực hiện và sản phẩm

Commit theo đúng thứ tự bước. Mỗi bước có script hoặc prompt lưu trong repo.

| Bước | Việc | Công cụ | Sản phẩm |
|---|---|---|---|
| I0 | Kế hoạch | (tài liệu này) | `integration_v2/KE_HOACH_KIEM_THU_TICH_HOP.md` |
| I1 | Dựng đồ thị toàn project, đo độ phức tạp, chọn cụm | `tools/integration_v2/build_graph.py`, `select_clusters.py` | `do_thi/modules.csv`, `do_thi/canh_import.csv`, `do_thi/loi_goi_cho_noi.csv`, `summary.json`, `cum_tich_hop.csv` |
| I2 | Vẽ đồ thị (3 mức) và ảnh chụp từng cụm | `tools/integration_v2/draw_graph.py` + chụp từ trình duyệt | `do_thi/*.svg`, `02_module.html`, `cum_Cx_trong_toan_do_thi.png` |
| I3 | Chứng minh mức đơn vị cho các hàm trên chỗ nối | `list_interface_units.py`, `build_don_vi_dossiers.py`; AI viết đặc tả và test theo prompt v2 | `don_vi/danh_sach_don_vi.csv`, `don_vi/sao_chep_tu_v2/`, `don_vi/sinh_moi/IU-xxx/` |
| I4 | Hồ sơ cụm: thứ tự lắp, stub theo từng bước, ảnh từng bước | `build_cluster_dossiers.py` | `integration_v2/Cx_<gốc>/`: `cay.txt`, `thu_tu_lap.md`, `cum_Cx_buoc_k.svg`, `stubs_Cx.py`, prompt |
| I5 | Đặc tả giao diện cho từng chỗ nối | AI + `prompt_giao_dien.md` | `dac_ta_giao_dien.md`, `response_giao_dien.md` |
| I6 | Thiết kế ca và viết test | AI + `prompt_tich_hop.md`; `find_reaching_cases.py` cho nhóm L | `bo_test_tich_hop.md/.csv`, `response_tich_hop.md`, `kiemthu_tests/Integration_v2/test_Cx_*.py` |
| I7 | Chạy test, đo phủ chỗ nối | pytest + coverage (`--cov-context=test`) + `check_interfaces.py` | `minh_chung/` (junit, log), `phu_cho_noi.json` |
| I8 | Tổng hợp và kiểm tra | `build_reports.py`, `verify.py` | `result.json` của từng cụm, bảng tổng hợp, `QUY_TRINH_TICH_HOP.md` |

`verify.py` kiểm tra các điều kiện sau:
- mỗi hàm trên chỗ nối có bằng chứng (a), (b) hoặc (c);
- mỗi chỗ nối có ít nhất 1 ca nhóm G và có ảnh đồ thị;
- phủ chỗ nối đạt 100%;
- từ bước thứ hai trở đi, mỗi bước có chạy hồi quy;
- không có stub nào trỏ vào module đã được lắp thật;
- số dòng trong bảng ca kiểm thử bằng số ca chạy thật.

## 9. Rủi ro và cách xử lý

| Rủi ro | Cách xử lý |
|---|---|
| AST bỏ sót phụ thuộc gián tiếp (tín hiệu Django, `import_string`, plugin) | Ghi rõ giới hạn trong `summary.json`. Chỉ tích hợp các phụ thuộc import trực tiếp. |
| Phụ thuộc hai chiều làm cây có vòng | Khi xây cây, module đã có ở tầng trên thì không thêm lại ở tầng dưới. Cạnh ngược được ghi riêng, không tạo bước lắp. |
| `02_module.html` với 466 đỉnh khó đọc | Có bộ lọc theo package, chức năng tô sáng cụm, và ảnh từng cụm ở mức phóng to riêng (mục 3.3) |
| Cụm có quá nhiều hàm thuộc trường hợp (c) | Quy tắc 4.1 ưu tiên cụm có nhiều module chứa unit v2. Nếu vẫn quá nhiều, ghi lại rồi chuyển sang ứng viên kế tiếp trong bảng xếp hạng, có ghi lý do. |
