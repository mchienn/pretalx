# Kế hoạch kiểm thử hệ thống (kiểm thử chức năng)

Tài liệu này là kế hoạch, viết trước khi làm. Phần phân tích nghiệp vụ ở mục 4 dựa trên tài liệu người dùng của pretalx (`doc/user/*.rst`) và mã nguồn hiện tại. Mỗi quy tắc nghiệp vụ đều ghi nơi đọc được, để nhóm kiểm tra lại.

**Lịch sử phiên bản**

| Phiên bản | Ngày | Nội dung |
|---|---|---|
| 1 | 2026-12-10 | Viết trước khi làm S1. Đã thử dựng server pretalx trên máy và chạy được (mục 6). |
| 4 | 2026-12-10 | US-03 S5 chạy với pha Review của dữ liệu gốc, không dùng pha Selection; định nghĩa cụ thể câu hỏi tuỳ chỉnh bắt buộc của `stconf` và ghi đủ dữ liệu vào của HT-01 chặng 1. |
| 3 | 2026-12-10 | Sửa theo 3 góp ý tiếp: bảng quyết định US-02 tách điều kiện truy cập (C3–C5) khỏi quy tắc không tự chấm (C6), thêm R7; thêm mục tổ chức thư mục; thêm ca hành trình HT-01 cho cùng một đề xuất đi hết vòng đời (mục 4.5) và tiêu chí T10. |
| 2 | 2026-12-10 | Sửa theo 5 góp ý của nhóm: (1) ghi rõ cấu hình quyền phản biện trong seed và dữ liệu cho "Save and next" (mục 4 US-02, 6.2); (2) quy tắc độc lập dữ liệu theo từng ca (mục 6.2); (3) chụp ảnh trong `finally`, kể cả khi bước Fail (mục 6.3); (4) `verify.py` kiểm đủ mọi tiêu chí ở mục 7 (mục 8); (5) nguồn yêu cầu, bước duyệt baseline S1b và phạm vi kết luận (mục 2.1, 7.1, 8). |

## 1. Căn cứ trong giáo trình

| Nội dung | Vị trí |
|---|---|
| Kiểm thử hệ thống kiểm tra toàn bộ hệ thống so với **đặc tả yêu cầu**, do đội phát triển thực hiện (khác kiểm thử chấp nhận) | Bảng 10.1, tr. 271 |
| Kiểm thử hệ thống gồm kiểm thử chức năng và kiểm thử chất lượng. Dựa trên **hành vi quan sát được**, không phụ thuộc thiết kế và cài đặt | Mục 10.3, tr. 283 |
| Mỗi ca kiểm thử chức năng mô tả **từng bước** sử dụng phần mềm. Mỗi bước có dữ liệu vào, thao tác và kết quả mong đợi quan sát được | Mục 10.3.1, tr. 284 |
| Tự động hoá bằng công cụ như Selenium: ghi lại thao tác thành mã, chạy lại tự động, sửa mã cho đúng ý đồ ca kiểm thử | Mục 10.3.1, tr. 284 |
| Ca kiểm thử dựa trên đặc tả chức năng, có thể dùng một phần thông tin thiết kế. Có thể dùng lại ca kiểm thử mức thấp hơn | Mục 10.3.1, tr. 284–285 |
| Mức độ kỹ: **ít nhất một ca kiểm thử cho mỗi tính năng hay hành vi**. Ca kiểm thử viết theo kiểu BDD bằng ngôn ngữ tự nhiên | Mục 10.3.1, tr. 285–286 |
| Phương pháp hệ thống: tách chức năng kiểm thử độc lập được (use case / user story) → xác định đầu vào, đầu ra và lớp giá trị đại diện → đặc tả ca kiểm thử → ca kiểm thử cụ thể. Mỗi ca chỉ kiểm một kịch bản | Mục 5.1, Hình 5.1, tr. 110–118 |
| Bảng quyết định cho các tổ hợp điều kiện | Mục 5.4, tr. 141–147 |

**Quyết định:**
1. **Phạm vi:** chỉ kiểm thử chức năng (mục 10.3.1). Không làm kiểm thử chất lượng (mục 10.3.2: hiệu năng, tải, bảo mật, tính dễ dùng…).
2. **Đơn vị kiểm thử:** **4 user story**. Mỗi story là một nghiệp vụ trọn vẹn của pretalx. Bốn story nối nhau thành vòng đời của một đề xuất: nộp → phản biện → quyết định → xếp lịch và công bố.
3. **Ca kiểm thử chạy được hai cách:** bằng tay theo bảng bước, và tự động bằng script. Hai cách dùng chung mã ca, mã bước và dữ liệu.
4. **Mỗi bước có ảnh chụp màn hình** làm minh chứng. Không quay video (video chỉ bật khi cần gỡ lỗi một ca Fail).
5. **Không sửa mã nguồn pretalx.** Môi trường chạy dùng file settings riêng của nhóm (mục 6).

## 2. Mẫu user story dùng chung

Mọi story viết theo một mẫu: câu story theo dạng Connextra, cộng tiêu chí chấp nhận viết theo Gherkin (Given/When/Then), đúng kiểu BDD ở tr. 286.

```
### US-0x — <tên ngắn>

Là <vai trò>, tôi muốn <mục tiêu>, để <lợi ích>.

Bối cảnh nghiệp vụ: <mô tả nghiệp vụ theo tài liệu người dùng>
Nguồn: [tài liệu: doc/user/...rst, mục ...]; chi tiết bổ sung [từ mã: src/pretalx/...py:dòng]

Tiền điều kiện: ...
Luồng chính: 1. ... 2. ...
Luồng thay thế / ngoại lệ: A1 ..., E1 ...
Quy tắc nghiệp vụ: BR-0x-01 ..., BR-0x-02 ...
Đầu vào: <trường, ràng buộc>     Đầu ra quan sát được: <thông báo, trang, trạng thái, thư>

Tiêu chí chấp nhận:
  AC-0x-01  Given ... When ... Then ...   [tài liệu: ...] hoặc [từ mã: ...]
  AC-0x-02  ...

Câu hỏi yêu cầu: <chỗ tài liệu và mã mâu thuẫn hoặc chưa rõ>

Duyệt baseline (S1b): người duyệt | ngày | AC/BR | Đồng ý / Sửa / Loại | ghi chú
```

**Kịch bản (scenario)** là một đường đi cụ thể qua story: luồng chính, hoặc luồng chính cộng một nhánh thay thế/ngoại lệ. Mỗi kịch bản sinh ra một hoặc vài **ca kiểm thử**, mỗi ca có bảng bước:

| Bước | Người dùng | Thao tác | Dữ liệu | Kết quả mong đợi (EO) | RO | Ảnh |
|---|---|---|---|---|---|---|

Mã ca: `US01-TC03`. Ảnh của bước k: `minh_chung/US01-TC03/03_<mo-ta>.png`. Khi chạy bằng tay, người kiểm thử ghi RO vào đúng bảng này và chụp màn hình theo đúng tên file đó.

### 2.1. Nguồn yêu cầu và duyệt baseline

Kiểm thử hệ thống đối chiếu với **đặc tả yêu cầu** (Bảng 10.1). Nếu viết AC theo mã nguồn thì test chỉ kiểm "code làm đúng như code", không phát hiện được chỗ code sai so với nhu cầu. Vì vậy:

1. **Nguồn yêu cầu chính là tài liệu người dùng chính thức** `doc/user/*.rst`. Đây là đặc tả hành vi mà pretalx cam kết với người dùng. Mỗi AC/BR ghi nguồn dạng `[tài liệu: cfp.rst, mục Deadlines]`.
2. **Mã nguồn chỉ dùng để làm rõ chi tiết mà tài liệu không nói** (ví dụ chuỗi thông báo cụ thể, thứ tự "Save and next"). AC/BR lấy từ mã được đánh dấu `[từ mã: file:dòng]`, để người duyệt biết đó là hành vi hiện tại chứ chưa phải yêu cầu đã được xác nhận.
3. **Khi tài liệu và mã mâu thuẫn**, AC viết theo tài liệu. Chỗ mâu thuẫn ghi vào mục "Câu hỏi yêu cầu" của story. Nếu ca kiểm thử Fail vì mâu thuẫn này thì đó là lỗi cần báo cáo, không sửa AC cho khớp mã.
4. **Bước duyệt S1b (bắt buộc trước khi viết test):** một thành viên không viết story đó duyệt từng AC/BR. Người duyệt đối chiếu với tài liệu, thao tác thử trên server và đánh dấu mỗi dòng: *Đồng ý* / *Sửa* / *Loại*, đặc biệt soát các dòng `[từ mã]`. Kết quả ghi vào bảng **Duyệt baseline** cuối mỗi file story (người duyệt, ngày, quyết định từng AC/BR, câu hỏi còn mở). Story chỉ chuyển sang S2 khi không còn câu hỏi mở. Sau khi duyệt, mọi sửa đổi AC/BR phải tăng phiên bản story và ghi lý do.

## 3. Người dùng và nhóm người dùng

pretalx phân quyền theo đội (team) của tổ chức. Quyền của một người là hợp các quyền từ mọi đội người đó thuộc về (`doc/user/organisers.rst`, mục Teams). Từ đó có 4 nhóm người dùng cần kiểm thử, cộng quản trị viên chỉ dùng để dựng dữ liệu:

| Nhóm | Mô tả | Tài khoản thử | Story tham gia |
|---|---|---|---|
| G1 Khách | Chưa đăng nhập. Xem trang CfP, lịch công khai, trang phiên | (không có) | US-01 (bắt đầu), US-04 |
| G2 Diễn giả | Có tài khoản, nộp và quản lý đề xuất của mình, nhận thư, xác nhận tham gia | `speaker.new@st.test` (tự đăng ký trong US-01), `speaker@st.test` (có sẵn) | US-01, US-03 |
| G3 Người phản biện | Thành viên đội chỉ có quyền "Is a reviewer". Chấm điểm đề xuất trong pha phản biện | `reviewer@st.test` (mọi track); `reviewer.speaker@st.test` (vừa phản biện vừa có đề xuất riêng); `reviewer.track@st.test` (chỉ track Security) | US-02, US-03 (kiểm quyền) |
| G4 Ban tổ chức | Đội có quyền "Can change event settings" và "Can work with and change proposals" | `orga@st.test` | US-03, US-04 |
| (Quản trị) | Tài khoản quản trị của instance, chỉ dùng trong script dựng dữ liệu, không kiểm thử | `admin@st.test` | — |

Mật khẩu của các tài khoản thử nằm trong script dựng dữ liệu (mục 6), không ghi vào tài liệu.

**Ma trận người dùng × story × kịch bản** (chi tiết kịch bản ở mục 4):

| Nhóm | US-01 | US-02 | US-03 | US-04 |
|---|---|---|---|---|
| G1 Khách | S1 (bắt đầu từ trang CfP), S5 | — | — | S2, S3, S5 |
| G2 Diễn giả | S1–S7 | — | S3, S4 | — |
| G3 Phản biện | — | S1–S9 | S5 | — |
| G4 Ban tổ chức | — | — | S1, S2, S3 | S1–S4 |

## 4. Phân tích 4 user story

### US-01 — Diễn giả nộp đề xuất qua CfP

Là diễn giả, tôi muốn nộp đề xuất bài nói qua trang Call for Proposals, để ban tổ chức xem xét đưa vào chương trình.

**Bối cảnh nghiệp vụ** (`doc/user/cfp.rst`; `src/pretalx/cfp/flow/steps.py`):
- CfP là một **wizard nhiều bước**: `info` (thông tin đề xuất) → `questions` (chỉ hiện khi có câu hỏi tuỳ chỉnh áp dụng) → `user` (chỉ hiện khi chưa đăng nhập: đăng nhập hoặc tạo tài khoản) → `profile` (tên, tiểu sử…).
- Chỉ trường **Title** là luôn bắt buộc. Các trường khác do ban tổ chức đặt bắt buộc, tuỳ chọn hoặc ẩn. Trường session type tự ẩn khi chỉ có 1 loại, trường track tự ẩn khi tắt track.
- Hoàn tất wizard sẽ tạo đề xuất ở trạng thái **submitted** và gửi thư xác nhận cho diễn giả (`create_submission(..., send_initial_mails=True)`, `submission/domain/submission.py:36`).
- Có nút **lưu nháp**: đề xuất ở trạng thái **draft**, không gửi thư, sửa tiếp được khi CfP còn mở (`steps.py:229–247`).
- **Tài khoản mới chưa xác minh email.** Sau khi nộp, thông báo là "Congratulations, you've submitted your proposal! Confirm your email address to continue." (`steps.py:272`). Middleware `EmailVerificationMiddleware` chuyển mọi trang khác về trang xác minh cho tới khi người dùng bấm link trong thư (`common/middleware/verification.py`).
- Sau hạn chót (deadline), diễn giả không bắt đầu được đề xuất mới. Nháp cũng thành chỉ đọc. Ngoại lệ: **mã truy cập (access code)** còn hạn cho phép nộp sau hạn (`doc/user/cfp.rst`, mục Deadlines và Access Codes).
- Diễn giả sửa được đề xuất khi CfP còn mở. Rút (withdraw) được khi đề xuất đang **submitted** hoặc **accepted** (`submission/rules.py:75`, `can_be_withdrawn`).

**Kịch bản:**

| Mã | Kịch bản | Loại |
|---|---|---|
| S1 | Khách chưa có tài khoản: nộp đề xuất, tạo tài khoản trong wizard, xác minh email qua link trong thư, thấy đề xuất ở "Your proposals" với trạng thái submitted | Luồng chính |
| S2 | Diễn giả đã đăng nhập: wizard bỏ qua bước `user`; nộp xong thấy thư xác nhận trong "Your mails" | Thay thế |
| S3 | Lưu nháp rồi quay lại hoàn tất: trạng thái draft → submitted | Thay thế |
| S4 | Bỏ trống trường bắt buộc / vượt độ dài tối đa: báo lỗi tại trường, không tạo đề xuất | Ngoại lệ (phân hoạch + biên của trường) |
| S5 | CfP đã đóng: khách không bắt đầu được đề xuất; có access code còn hạn thì nộp được | Ngoại lệ + thay thế |
| S6 | Sửa đề xuất trước hạn: nội dung mới hiển thị ở trang đề xuất | Thay thế |
| S7 | Rút đề xuất đang submitted: trạng thái withdrawn, không còn nút sửa | Thay thế |

### US-02 — Người phản biện chấm điểm đề xuất

Là người phản biện, tôi muốn chấm điểm và nhận xét các đề xuất trong pha phản biện, để ban tổ chức có căn cứ chọn bài.

**Bối cảnh nghiệp vụ** [tài liệu: `doc/user/review.rst`, các mục Review Phases, Reviewers Teams and Tracks, Visibility and Anonymisation]; chi tiết [từ mã: `src/pretalx/submission/rules.py`, `src/pretalx/submission/domain/queries/submission.py`, `src/pretalx/orga/views/review.py`]:
- Người phản biện là thành viên đội có quyền **"Is a reviewer"**. Tại mỗi thời điểm có đúng **một pha phản biện** đang hoạt động. Pha quyết định người phản biện có được chấm, có được đổi trạng thái đề xuất, có thấy tên diễn giả hay không. Mặc định pretalx tạo pha "review" (được chấm) và pha "selection" (không chấm, chỉ quyết định).
- **Người phản biện được xem đề xuất nào** do ba lớp cấu hình quyết định [từ mã: `has_reviewer_access`, `rules.py:156`; `submissions_for_reviewer`, `queries/submission.py:331`]:
  1. Pha có trường **Proposal visibility**. Nếu là *Assigned only* thì người phản biện chỉ thấy các đề xuất **được phân công cá nhân** (Review → Assign reviewers).
  2. Nếu là *All proposals* thì xét tiếp đội: đội phản biện **giới hạn track** chỉ thấy đề xuất thuộc các track đó; đội không giới hạn thấy tất cả. Đề xuất được phân công được xếp lên đầu.
  3. Đề xuất mà chính người phản biện là diễn giả **bị loại khỏi danh sách**. Nếu mở thẳng bằng URL thì trang hiện ở chế độ **chỉ đọc** [từ mã: `review.py:523`]. Tài liệu chỉ ghi chung là bài chấm không hiện cho diễn giả; quy tắc "không tự chấm" là `[từ mã]` và phải được duyệt ở S1b.
- Chỉ chấm được đề xuất ở trạng thái **submitted** khi pha hiện tại bật "Can review" [từ mã: `can_be_reviewed`, `rules.py:146`].
- Mỗi bài chấm có điểm theo từng **hạng mục điểm** (có thể bắt buộc) và phần nhận xét. Khi không bắt buộc điểm lẫn nhận xét thì có thêm nút **Abstain** [tài liệu: Review Settings].
- Nút gửi có các lựa chọn: lưu; **lưu và sang đề xuất kế tiếp chưa chấm** ("Save and next"); **bỏ qua lúc này**. Đề xuất kế tiếp được chọn theo thứ tự: được phân công trước, rồi ít bài chấm trước, **cùng nhóm thì chọn ngẫu nhiên** [từ mã: `reviewable_submissions_for_user`, `queries/submission.py:413`; `get_success_url`, `review.py:709`].
- Bài chấm **không bao giờ hiện cho diễn giả** [tài liệu: đoạn đầu review.rst].

**Cấu hình phản biện trong seed** (để mọi kịch bản có kết quả xác định):

| Đối tượng | Cấu hình |
|---|---|
| Pha "Review" (đang hoạt động) | Can review = bật; Proposal visibility = *All proposals*; Can change proposal state = tắt; Can see speaker names = bật; Can see other reviews = *After submitting their own review* |
| Pha "Selection" (chưa hoạt động) | Can review = tắt; Can change proposal state = bật. Chỉ dùng ở US-02 S6, bằng cách đặt làm pha hoạt động trong precondition của ca. US-03 S5 **không** dùng pha này: ca đó chạy với pha Review của dữ liệu gốc (Can change proposal state = tắt) |
| Hạng mục điểm | "Content", giá trị 0–3, **bắt buộc**; không bắt buộc nhận xét |
| Đội "ST Reviewers" | Quyền Is a reviewer; sự kiện `stconf`; **không giới hạn track**. Thành viên: `reviewer@st.test`, `reviewer.speaker@st.test` |
| Đội "ST Track Reviewers" | Quyền Is a reviewer; **giới hạn track "Security"**. Thành viên: `reviewer.track@st.test` |
| Đề xuất submitted của `stconf` | P1 (track Web), P2 và P3 (track Web, **phân công cho `reviewer@st.test`**), P4 (track Security), P5 (track Web, diễn giả là `reviewer.speaker@st.test`). Thêm P6 ở trạng thái accepted cho US-02 S8 |

Với dữ liệu này, khi `reviewer@st.test` chấm P2 rồi chọn "Save and next", nhóm ưu tiên cao nhất (được phân công, chưa chấm) chỉ còn P3. Vì vậy trang kế tiếp **chắc chắn là P3**, không phụ thuộc phần chọn ngẫu nhiên.

**Kịch bản:**

| Mã | Kịch bản | Loại |
|---|---|---|
| S1 | `reviewer@st.test` chấm điểm và nhận xét P1: lưu thành công, bảng tổng hợp hiện điểm của mình | Luồng chính |
| S2 | Chấm P2 bằng "Save and next": lưu P2 và mở form chấm P3 | Thay thế |
| S3 | Sửa bài chấm đã lưu (precondition: đã có bài chấm P1): điểm mới thay điểm cũ | Thay thế |
| S4 | Bỏ trống hạng mục điểm bắt buộc: báo lỗi tại trường, không lưu | Ngoại lệ |
| S5 | `reviewer.speaker@st.test`: P5 không có trong danh sách; mở thẳng URL của P5 thì form chỉ đọc, không có nút lưu | Ngoại lệ (quy tắc nghiệp vụ) |
| S6 | Pha Selection đang hoạt động: form chấm không cho lưu | Ngoại lệ |
| S7 | `reviewer.track@st.test` chỉ thấy P4 (track Security); mở URL của P1 bị từ chối truy cập | Ngoại lệ (quyền theo track) |
| S8 | Đề xuất đã accepted (P6 trong seed): form chấm không cho lưu | Ngoại lệ (trạng thái đề xuất) |
| S9 | Precondition đặt Proposal visibility = *Assigned only*: `reviewer@st.test` chỉ thấy P2, P3 trong danh sách; chấm được P2; mở URL của P1 (không được phân công) bị từ chối | Thay thế (phân công cá nhân) |

**Bảng quyết định "người phản biện chấm được đề xuất P không"** (lập đầy đủ ở S2).

Các điều kiện được xét theo đúng thứ tự trong code:
- C1–C2: pha và trạng thái đề xuất quyết định **có được lưu bài chấm** hay không [`can_be_reviewed`].
- C3–C5: **quyền truy cập** theo pha và đội [`has_reviewer_access`]. Nếu C3 = T thì chỉ xét C4, không xét track. Nếu C3 = F thì chỉ xét C5.
- C6: quy tắc **không tự chấm**, chỉ xét khi đã có quyền truy cập (C3–C5 cho phép). Đề xuất của chính mình luôn bị loại khỏi danh sách [`submissions_for_reviewer`]. Nếu mở bằng URL thì form chỉ đọc [`review.py:523`].

| Điều kiện / Quy tắc | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
|---|---|---|---|---|---|---|---|
| C1 Pha hoạt động bật Can review | T | F | T | T | T | T | T |
| C2 P ở trạng thái submitted | T | – | F | T | T | T | T |
| C3 Proposal visibility của pha = Assigned only | F | – | – | F | F | T | T |
| C4 P được phân công cho người phản biện | – | – | – | – | – | F | T |
| C5 Đội có quyền với track của P (không giới hạn track, hoặc P thuộc track được giới hạn) | T | – | – | F | T | – | – |
| C6 Người phản biện là diễn giả của P | F | – | – | – | T | – | F |
| **Kết quả** | Có trong danh sách, chấm được | Xem được, không lưu được | Xem được, không lưu được | Không có trong danh sách, mở URL bị từ chối | Không có trong danh sách, mở URL thì chỉ đọc | Không có trong danh sách, mở URL bị từ chối | Có trong danh sách, chấm được |
| Ca | S1 | S6 | S8 | S7 | S5 | S9 (bước mở P1) | S9 (bước chấm P2) |

### US-03 — Ban tổ chức quyết định và thông báo kết quả

Là ban tổ chức, tôi muốn chấp nhận hoặc từ chối đề xuất và gửi thư báo kết quả, để diễn giả biết và xác nhận tham gia.

**Bối cảnh nghiệp vụ** (`doc/user/sessions.rst`, `doc/user/emails.rst`; `src/pretalx/submission/domain/submission.py:190–405`; `src/pretalx/cfp/views/user.py`):
- Đổi trạng thái qua `set_submission_state`. Chấp nhận hoặc từ chối sinh **thư quyết định ở dạng nháp trong Outbox**, chưa gửi ngay (`send_state_mail` gọi `save_draft`, dòng 383–405). Ban tổ chức phải gửi thư từ Outbox.
- Diễn giả chỉ thấy thư ở "Your mails" khi thư đã **được gửi** (`MailListView` lọc `state=SENT`, `cfp/views/user.py:745`).
- Đề xuất **accepted** được diễn giả **xác nhận** (confirm) thành **confirmed** (`can_be_confirmed`, `rules.py:80`). Bỏ xác nhận (confirmed → accepted) không gửi lại thư.
- Người phản biện chỉ đổi được trạng thái khi pha hiện tại bật "Can change proposal state" (`reviewer_can_change_submission_state`, `rules.py:179`).

**Kịch bản:**

| Mã | Kịch bản | Loại |
|---|---|---|
| S1 | Ban tổ chức chấp nhận đề xuất: trạng thái accepted; Outbox có thư chấp nhận dạng nháp; gửi thư; diễn giả thấy thư trong "Your mails" | Luồng chính |
| S2 | Ban tổ chức từ chối đề xuất: trạng thái rejected; Outbox có thư từ chối | Thay thế |
| S3 | Diễn giả xác nhận tham gia đề xuất accepted: trạng thái confirmed | Luồng chính (phần diễn giả) |
| S4 | Thư quyết định còn nằm nháp: diễn giả **chưa** thấy thư | Ngoại lệ |
| S5 | `reviewer@st.test` khi pha **Review** của dữ liệu gốc đang hoạt động (Can change proposal state = tắt): không có thao tác chấp nhận, không đổi được trạng thái. Không gọi precondition `pha_selection_hoat_dong()` | Ngoại lệ (bảng quyết định: vai trò × pha) |

### US-04 — Ban tổ chức xếp và công bố lịch, khách xem lịch

Là ban tổ chức, tôi muốn xếp phòng và giờ cho các phiên đã xác nhận rồi công bố một phiên bản lịch, để khách tham dự xem được chương trình.

**Bối cảnh nghiệp vụ** (`doc/user/schedule.rst`; `src/pretalx/submission/interfaces/forms/submission.py:370–392`; `src/pretalx/orga/views/schedule.py`; `src/pretalx/agenda/urls.py`):
- Luôn có một **lịch nháp (WIP)** chỉ ban tổ chức thấy. Lịch công khai chỉ đổi khi ban tổ chức **release** một phiên bản có tên (ví dụ "v1"). Sau mỗi lần release, hệ thống tạo lịch nháp mới.
- **Chỉ phiên confirmed hiện công khai.**
- Xếp lịch có hai cách: kéo-thả trong trình soạn lịch, hoặc nhập phòng/giờ bắt đầu/giờ kết thúc trong form sửa phiên. Form chỉ có các trường này khi đề xuất ở trạng thái accepted hoặc confirmed.
- Khách xem lịch ở `/<event>/schedule/` (cần JS). Bản không JS ở `/<event>/schedule/nojs`, trang từng phiên ở `/<event>/talk/<code>/`. Lịch có changelog giữa các phiên bản.

**Kịch bản:**

| Mã | Kịch bản | Loại |
|---|---|---|
| S1 | Gán phòng và giờ cho phiên confirmed qua form sửa phiên: lưu thành công; chưa release thì khách chưa thấy | Luồng chính (phần 1) |
| S2 | Release phiên bản "v1": khách thấy phiên ở lịch và trang phiên, đúng phòng và giờ | Luồng chính (phần 2) |
| S3 | Phiên chỉ accepted (chưa confirmed) đã có giờ: không hiện trong lịch công khai | Ngoại lệ (quy tắc nghiệp vụ) |
| S4 | Đổi giờ sau khi đã công bố, release "v2": lịch công khai đổi theo, changelog ghi thay đổi | Thay thế |
| S5 | Sự kiện chưa công bố lịch lần nào: khách mở `/schedule/`, `/schedule/nojs` hoặc `/talk/` đều bị chuyển sang trang `/featured/` (đã thử trên server ngày 2026-12-10, HTTP 302) | Ngoại lệ |

### 4.5. HT-01 — Hành trình trọn vòng đời của một đề xuất

Các ca của US-01 → US-04 đều tự dựng trạng thái xuất phát (mục 6.2). Cách này cô lập được lỗi, nhưng chưa chứng minh **cùng một đề xuất** đi được hết vòng đời qua giao diện, với dữ liệu do chính các bước trước tạo ra. HT-01 bổ sung đúng phần đó.

- **Xuất phát:** dữ liệu gốc (khôi phục như mọi ca). Không gọi hàm precondition nào. Mọi trạng thái sau đều do thao tác giao diện ở bước trước tạo ra.
- **Người dùng:** 4 phiên trình duyệt riêng (4 browser context của Playwright), mỗi phiên đăng nhập một vai trò, nên không lẫn cookie giữa các vai trò.

| Chặng | Vai trò | Thao tác | EO chính (quan sát được) | AC liên quan |
|---|---|---|---|---|
| 1 | Khách → diễn giả mới | Nộp đề xuất với dữ liệu mẫu: bước *info*: Title "HT-01 Journey talk", Track Web, Abstract "Journey case for system testing"; bước *questions*: Experience level = Intermediate; bước *user*: tạo tài khoản `speaker.journey@st.test` (mật khẩu thử trong `conftest.py`); bước *profile*: Name "Journey Speaker". Sau đó xác minh email qua link trong log thư | Đề xuất ở "Your proposals", trạng thái submitted | US-01 luồng chính |
| 2 | `reviewer@st.test` | Tìm "HT-01 Journey talk" trong danh sách phản biện, chấm 3 điểm, nhận xét | Bảng tổng hợp hiện điểm 3 cho đề xuất này | US-02 luồng chính |
| 3 | `orga@st.test` | Mở đề xuất, thấy điểm phản biện, chấp nhận; vào Outbox gửi thư chấp nhận | Trạng thái accepted; Outbox không còn thư nháp của đề xuất | US-03 S1 |
| 4 | Diễn giả mới | Mở "Your mails" thấy thư chấp nhận; xác nhận tham gia | Thư hiện trong "Your mails"; trạng thái confirmed | US-03 S1, S3 |
| 5 | `orga@st.test` | Gán phòng "Hall A" và giờ cho phiên; release lịch "v1" | Lưu thành công; lịch có phiên bản v1 | US-04 S1, S2 |
| 6 | Khách | Mở `/stconf/schedule/nojs` và trang phiên | Thấy "HT-01 Journey talk" đúng phòng và giờ đã gán, đúng tên diễn giả | US-04 S2 |

- **Ý nghĩa của kết quả:** HT-01 Pass chứng minh luồng tích hợp nghiệp vụ nộp → phản biện → quyết định → xác nhận → công bố chạy được với một đề xuất. HT-01 Fail mà các ca US-01 → US-04 tương ứng Pass thì lỗi nằm ở chỗ chuyển giao giữa các chặng (ví dụ dữ liệu bước trước tạo ra khác dữ liệu seed). Phân tích ghi rõ chặng nào Fail.
- **Mã bước:** `HT01-<chặng>.<bước>` (ví dụ `03.2`), ảnh lưu ở `minh_chung/HT-01/`. Đây là ca duy nhất có các bước phụ thuộc nhau, và vẫn là một ca độc lập với mọi ca khác.

**Ước lượng:** 26 kịch bản ở 4 story, khoảng 28–32 ca, cộng 1 ca hành trình HT-01. Tiêu chí ở mục 7 bảo đảm mỗi tiêu chí chấp nhận có ít nhất một ca.

## 5. Kỹ thuật thiết kế ca kiểm thử

| Kỹ thuật | Dùng cho | Căn cứ |
|---|---|---|
| Kiểm thử theo kịch bản (luồng chính, thay thế, ngoại lệ) | Mọi story | Mục 10.3.1; Hình 5.1 |
| Phân hoạch tương đương + giá trị biên ở mức trường nhập | US-01 S4 (title rỗng, title đúng độ dài tối đa, vượt 1 ký tự); US-01 S5 (trước hạn / sau hạn) | Chương 5 |
| Bảng quyết định | Quyền chấm điểm (pha × trạng thái × có phải đề xuất của mình); quyền đổi trạng thái (vai trò × pha); hiển thị công khai (trạng thái phiên × đã release) | Mục 5.4 |

Các bảng quyết định được lập ở bước S2 và đưa vào `bo_test_he_thong.md`. Mỗi quy tắc (cột) của bảng quyết định là một ca kiểm thử, hoặc ghi lý do không tạo ca.

## 6. Môi trường và công cụ

### 6.1. Chạy pretalx trên máy (đã thử ngày 2026-12-10)

- **Settings riêng:** `kiemthu_tests/System_v2/st_settings.py` kế thừa `pretalx.settings`. Lý do: cấu hình mặc định bắt buộc có Redis cho cache và session, mà máy không có Redis. File này chỉ đổi 3 điểm: cache lưu trong CSDL (`DatabaseCache`, bảng tạo bằng `createcachetable`), session lưu ở CSDL, Celery chạy đồng bộ (`CELERY_TASK_ALWAYS_EAGER`). Mã pretalx giữ nguyên. Lần chạy thử ngày 2026-12-10 dùng cache bộ nhớ trong (`LocMemCache`) và chạy được. Kế hoạch đổi sang cache trong CSDL để khi khôi phục CSDL (mục 6.2) thì cache cũng về trạng thái sạch, không còn dữ liệu cũ trong bộ nhớ của server.
- **Dữ liệu tách riêng:** `PRETALX_DATA_DIR=.wb_cache/system_data` (SQLite, media, log). Thư mục này không commit.
- **Thư:** backend console của Django in thư ra log server. Script đọc link xác minh email từ log này (US-01 S1). Thư đã gửi cũng hiện ở "Your mails" của diễn giả.
- **Giao diện JS (Vite) chưa build.** Đã thử: các trang form (CfP, đăng nhập, bảng điều khiển ban tổ chức) hiển thị bình thường, nhưng trình soạn lịch kéo-thả hiện trang trắng. Kế hoạch tránh phần này: xếp lịch qua form sửa phiên, khách xem lịch qua bản `/schedule/nojs` và trang phiên. Kéo-thả trong trình soạn lịch **ngoài phạm vi**, ghi ở mục 9.

### 6.2. Dữ liệu thử và độc lập giữa các ca

**Dữ liệu gốc.** Script `tools/system_v2/seed.py` dựng dữ liệu xác định (không ngẫu nhiên) qua ORM, rồi lưu thành bản chụp `seed.sqlite3`. Mọi ngày tháng tính tương đối theo ngày chạy.

- Sự kiện `stconf`: đã công khai (`is_public=True`) và bật `Show schedule publicly` (`show_schedule=True`); CfP đang mở, hạn chót sau 30 ngày, sự kiện diễn ra sau 60 ngày; track "Web" và "Security"; 1 loại phiên; 1 câu hỏi tuỳ chỉnh theo đề xuất, bắt buộc: "Experience level", kiểu chọn một trong Beginner / Intermediate / Advanced; 2 phòng "Hall A" và "Hall B"; cấu hình phản biện như bảng ở US-02. Chưa từng release lịch.
- Sự kiện `stclosed`: CfP đã đóng, có 1 access code còn hạn (US-01 S5).
- Đội "ST Organisers" (`orga@st.test`), "ST Reviewers", "ST Track Reviewers" (xem US-02).
- Đề xuất P1–P5 (submitted, như US-02), P6 (accepted), P7 (confirmed, chưa có giờ), P8 (accepted, chưa xác nhận; diễn giả `speaker@st.test`).

**Quy tắc độc lập: mỗi ca kiểm thử là một đơn vị độc lập, không phải mỗi story.**

1. **Trước mỗi ca**, CSDL được khôi phục từ `seed.sqlite3` bằng SQLite backup API (`tools/system_v2/khoi_phuc.py`). Vì cache nằm trong CSDL (mục 6.1), cache cũng được khôi phục theo. Server không cần khởi động lại. Nếu chạy thử thấy server vẫn giữ trạng thái cũ thì đổi sang khởi động lại server trước mỗi ca (chậm hơn khoảng 5 giây/ca).
2. **Ca nào cần trạng thái khác dữ liệu gốc thì tự dựng trạng thái đó** bằng một hàm precondition có tên, trong `tools/system_v2/tien_dieu_kien.py`, gọi qua ORM ngay sau khi khôi phục. Mỗi hàm ứng với đúng phần **Given** của ca, được liệt kê trong cột Precondition của bảng ca kiểm thử, và được chụp ảnh ở bước 00 để chứng minh trạng thái xuất phát. Ví dụ:

| Ca | Precondition (hàm) | Trạng thái dựng |
|---|---|---|
| US-04 S1 | (dữ liệu gốc) | P7 confirmed chưa có giờ; chưa release |
| US-04 S2 | `p7_da_xep_gio()` | P7 confirmed đã có phòng/giờ trong lịch WIP; chưa release |
| US-04 S3 | `p8_accepted_da_xep_gio()` | P8 accepted (chưa confirmed) có phòng/giờ; release v1 |
| US-04 S4 | `da_release_v1()` | P7 đã có giờ và đã release "v1" |
| US-04 S5 | (dữ liệu gốc) | `stconf` chưa từng release; không cần sự kiện riêng vì mỗi ca đều bắt đầu từ dữ liệu gốc |
| US-02 S3 | `p1_da_cham(reviewer, 2)` | Đã có bài chấm P1 điểm 2 |
| US-02 S6 | `pha_selection_hoat_dong()` | Pha Selection là pha hoạt động |
| US-02 S9 | `pha_chi_phan_cong()` | Pha Review đặt Proposal visibility = Assigned only |

3. **Không có ca nào phụ thuộc kết quả của ca khác.** Hành trình trọn vòng đời được kiểm riêng bằng ca HT-01 (mục 4.5); HT-01 cũng khôi phục dữ liệu gốc khi bắt đầu. Nhờ vậy chạy riêng một ca, chạy theo thứ tự bất kỳ, hay chạy tay một ca đều cho cùng kết quả. Hành trình nhiều bước trong một nghiệp vụ (ví dụ US-04 S1 → S2 → S4) được tách thành các ca, mỗi ca có precondition dựng sẵn bước trước. Phần chuyển tiếp giữa các ca đã được ca trước kiểm.
4. **Chạy tay** dùng cùng hai lệnh: `khoi_phuc.py` rồi `tien_dieu_kien.py <tên hàm>`. Người chạy tay không phải tự dựng dữ liệu.

### 6.3. Công cụ tự động: Playwright cho Python

| Tiêu chí | Playwright (chọn) | Selenium |
|---|---|---|
| Chụp ảnh từng bước | `page.screenshot()` sau mỗi bước | Có |
| Ghi thao tác thành mã (như tr. 284 mô tả) | `playwright codegen` | Selenium IDE (tiện ích trình duyệt) |
| Chờ phần tử | Tự động | Phải viết chờ tường minh |
| Tích hợp pytest | `pytest-playwright` | Viết thêm |
| Trình duyệt | Tự tải Chromium | Cần driver khớp phiên bản Chrome |

**Chưa cài trong `.venv`.** Cần cài `pytest-playwright` và Chromium cho Playwright (khoảng 150 MB). Việc cài cần nhóm đồng ý trước.

**Cách chụp ảnh.** Mỗi ca kiểm thử là một hàm test. Mỗi bước là một khối `with buoc(page, "03", "mo-ta"):` bao cả thao tác lẫn kiểm EO của bước:

```python
@contextmanager
def buoc(page, ma_buoc, mo_ta):
    ket_qua = "PASS"
    try:
        yield                                   # thao tác + assert EO của bước
    except BaseException:
        ket_qua = "FAIL"
        raise                                   # ca vẫn Fail như bình thường
    finally:                                    # luôn chạy, kể cả khi assert dừng hàm
        hau_to = "" if ket_qua == "PASS" else "_FAIL"
        page.screenshot(path=f"{thu_muc_ca}/{ma_buoc}_{mo_ta}{hau_to}.png", full_page=True)
        ghi_nhat_ky(ma_buoc, ket_qua)          # ghi vào buoc.jsonl của ca
```

Ảnh được chụp trong `finally`, sau thao tác và sau khi đã biết kết luận Pass/Fail của bước. Vì vậy bước Fail vẫn có ảnh (hậu tố `_FAIL`), và ảnh cho thấy đúng màn hình lúc kết luận. Các bước sau bước Fail không chạy và không có ảnh. `buoc.jsonl` ghi rõ bước nào đã chạy, để `verify.py` không đòi ảnh của bước chưa chạy. Ngoài ra, hook `pytest_runtest_makereport` chụp thêm một ảnh `zz_loi.png` nếu ca lỗi ngoài mọi khối `buoc` (ví dụ lỗi ở precondition). Không quay video. Chỉ khi cần gỡ lỗi mới bật `--tracing retain-on-failure`.

**Chọn phần tử:** dùng nhãn và vai trò hiển thị (`get_by_label`, `get_by_role`), không dùng CSS id nội bộ. Như vậy script đọc gần giống bảng bước của ca kiểm thử thủ công. Giao diện chạy tiếng Anh (mặc định), nên EO ghi đúng chuỗi tiếng Anh hiển thị trên màn hình.

### 6.4. Kiểm thử thủ công và tự động dùng chung một nguồn

```
user story (AC) ──► kịch bản ──► ca kiểm thử (bảng bước: thao tác, dữ liệu, EO)
                                     │                       │
                         chạy bằng tay theo bảng      script Playwright, mỗi bước
                         ghi RO + chụp ảnh tay        = 1 lệnh buoc(...) cùng mã
                                     │                       │
                                     └──► so sánh RO, ảnh ◄──┘
```

Bảng bước là nguồn duy nhất. Script dùng đúng mã bước của bảng, nên kết quả tay và kết quả tự động đối chiếu được từng bước. Lượt chạy tay làm một lần trên toàn bộ ca, kết quả lưu ở `chay_thu_cong.csv`.

## 7. Tiêu chí đủ và ghi nhận kết quả

| Mã | Tiêu chí | `verify.py` kiểm bằng |
|---|---|---|
| T1 | Mọi AC của 4 story có ít nhất một ca kiểm thử (tr. 285) | `ma_tran_truy_vet.csv`: mỗi AC có ≥ 1 ca |
| T2 | Mọi BR có ít nhất một ca đi qua | `ma_tran_truy_vet.csv`: mỗi BR có ≥ 1 ca |
| T3 | Mỗi nhóm người dùng G1–G4 có ít nhất một ca luồng chính | Cột Nhóm người dùng + Loại kịch bản của `bo_test_he_thong.csv` |
| T4 | Mỗi quy tắc của mọi bảng quyết định có một ca, hoặc có lý do không tạo ca | `bang_quyet_dinh.csv`: mỗi quy tắc có mã ca hoặc lý do |
| T5 | Mỗi AC/BR đã được duyệt baseline (S1b), không còn câu hỏi mở | Bảng Duyệt baseline trong `user_stories/US-0x.md` |
| T6 | Mã bước trong bảng ca = mã bước trong script | So danh sách bước của mỗi ca trong CSV với các lệnh `buoc(...)` đọc từ mã test (AST) |
| T7 | Mỗi bước đã chạy có ảnh, ở cả lượt tự động và lượt tay | `buoc.jsonl` + thư mục ảnh của lượt tự động; `chay_thu_cong.csv` + ảnh tay |
| T8 | Số ca trong bảng = số ca chạy thật | `bo_test_he_thong.csv` so với junit |
| T9 | Mỗi ca Fail có cột Phân tích; kết quả tay và tự động khác nhau ở ca nào thì ghi giải thích | CSV kết quả |
| T10 | HT-01 đi qua luồng chính của cả 4 story với cùng một đề xuất, và không gọi hàm precondition nào | `ma_tran_truy_vet.csv` (HT-01 nối tới luồng chính US-01 → US-04); mã test HT-01 không import `tien_dieu_kien` |

- Pass/Fail ghi đúng như khi chạy, không sửa EO cho khớp kết quả. Ca Fail có cột **Phân tích**, chọn một trong ba trường hợp: lỗi phần mềm; yêu cầu (AC) chưa khớp hành vi thật (theo mục 2.1, nếu AC lấy từ tài liệu thì vẫn giữ Fail và báo lỗi; chỉ sửa AC khi người duyệt baseline xác nhận AC sai, ghi phiên bản và lý do); lỗi kịch bản hoặc môi trường.

### 7.1. Phạm vi kết luận

Báo cáo cuối (`BAO_CAO_KIEM_THU_HE_THONG.md`) phải mở đầu bằng câu phạm vi sau, và mọi kết luận chỉ nói trong phạm vi này:

> Kết quả là **kiểm thử chức năng hệ thống trong phạm vi 4 user story** đã chọn (US-01 → US-04) và **một hành trình trọn vòng đời** (HT-01), với giao diện không JS và các ràng buộc ở mục 6. Các ca của từng story kiểm độc lập; chỉ HT-01 kiểm việc chuyển giao giữa các story, và chỉ với luồng chính. Các nhánh thay thế/ngoại lệ không được kiểm theo hành trình. Kết quả **không đại diện cho toàn bộ kiểm thử hệ thống** của pretalx. Ngoài phạm vi: kiểm thử chất lượng (mục 10.3.2: hiệu năng, tải, bảo mật, tính dễ dùng, tương thích trình duyệt), trình soạn lịch kéo-thả, API, các nghiệp vụ khác (phản hồi phiên, xuất bản, plugin…).

## 8. Các bước thực hiện và sản phẩm

Commit theo thứ tự bước. Mỗi bước có script hoặc prompt lưu trong repo.

**Tổ chức thư mục** (giống cách tổ chức của phần tích hợp `integration_v2/`):

| Thư mục | Chứa |
|---|---|
| `system_v2/` | Tài liệu và minh chứng: kế hoạch này, `user_stories/`, bảng ca, ma trận truy vết, `minh_chung/`, báo cáo |
| `tools/system_v2/` | Script dựng dữ liệu, khôi phục, precondition, tổng hợp báo cáo, `verify.py` |
| `kiemthu_tests/System_v2/` | Settings chạy server (`st_settings.py`), `conftest.py`, các file `test_US0x_*.py` và `test_HT01_*.py` |

| Bước | Việc | Công cụ | Sản phẩm |
|---|---|---|---|
| S0 | Kế hoạch | (tài liệu này) | `system_v2/KE_HOACH_KIEM_THU_HE_THONG.md` |
| S1 | Viết đầy đủ 4 user story theo mẫu mục 2, mỗi AC/BR có nguồn `[tài liệu]` hoặc `[từ mã]` | Đọc `doc/user/` và mã; thao tác thử trên server | `system_v2/user_stories/US-0x.md` |
| S1b | Duyệt baseline yêu cầu: một thành viên không viết story duyệt từng AC/BR (mục 2.1) | Đối chiếu tài liệu + thao tác thử | Bảng Duyệt baseline cuối mỗi `US-0x.md`; commit riêng trước S2 |
| S2 | Thiết kế kịch bản, bảng quyết định, ca kiểm thử với bảng bước; ma trận truy vết | AI theo prompt lưu trong repo, nhóm duyệt | `system_v2/bo_test_he_thong.md/.csv`, `bang_quyet_dinh.csv`, `ma_tran_truy_vet.csv` (AC/BR → kịch bản → ca → hàm test), `prompt_thiet_ke.md` |
| S3 | Môi trường và dữ liệu thử | `st_settings.py`, `tools/system_v2/seed.py`, `khoi_phuc.py`, `tien_dieu_kien.py`, `chay_server.ps1` | Server chạy được bằng một lệnh; `seed.sqlite3`; mọi precondition có hàm |
| S4 | Script tự động, mỗi ca một hàm test | `playwright codegen` để ghi thao tác ban đầu, rồi sửa tay theo bảng bước | `kiemthu_tests/System_v2/test_US0x_*.py`, `test_HT01_hanh_trinh.py`, `conftest.py` (hàm `buoc`, đăng nhập theo vai trò) |
| S5 | Chạy thủ công một lượt | Theo bảng bước | `system_v2/chay_thu_cong.csv` (RO, Result, ảnh tay) |
| S6 | Chạy tự động, tổng hợp và kiểm tra | pytest + Playwright; `tools/system_v2/build_report.py`, `verify.py` | `system_v2/minh_chung/` (ảnh, junit, log), `ket_qua.json`, `BAO_CAO_KIEM_THU_HE_THONG.md` |

`verify.py` kiểm đủ 10 tiêu chí T1–T10 ở mục 7, ghi kết quả từng tiêu chí vào `verify.json`. Báo cáo chỉ ghi "đạt" khi cả 10 tiêu chí đều đạt.

## 9. Rủi ro và cách xử lý

| Rủi ro | Cách xử lý |
|---|---|
| Không có Redis | Settings riêng dùng cache trong CSDL, session trong CSDL (mục 6.1). Đã chạy thử được với cache bộ nhớ trong |
| Giao diện JS chưa build, trình soạn lịch kéo-thả không chạy | Xếp lịch qua form sửa phiên; xem lịch qua `/schedule/nojs`. Nếu nhóm muốn kiểm cả kéo-thả: build frontend (`npm ci`, `npm run build` trong `src/pretalx/frontend`, cần tải gói), rồi thêm kịch bản US-04 S6 |
| Ngày tháng làm kết quả thay đổi (hạn CfP, pha phản biện) | Seed tính ngày tương đối theo ngày chạy; ca cần "sau hạn" dùng sự kiện `stclosed` riêng |
| Link xác minh email chỉ có trong thư | Đọc từ log server (backend console); khi chạy tay thì mở log hoặc dùng "Your mails" |
| Script giòn khi giao diện đổi chữ | Chọn phần tử theo nhãn/vai trò; mỗi lần đổi chữ chỉ sửa một chỗ trong `conftest.py` |
| Ca phụ thuộc nhau | Khôi phục CSDL trước **mỗi ca**; trạng thái riêng của ca dựng bằng hàm precondition có tên (mục 6.2) |
| "Save and next" chọn ngẫu nhiên trong cùng nhóm | Seed chỉ để đúng một đề xuất được phân công chưa chấm sau P2 (mục 4, US-02) |
| AC kiểm đúng hiện trạng code nhưng sai nhu cầu | Nguồn yêu cầu là tài liệu người dùng; dòng `[từ mã]` phải qua duyệt baseline S1b (mục 2.1) |
