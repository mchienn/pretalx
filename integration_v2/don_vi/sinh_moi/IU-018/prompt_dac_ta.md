# 1. NHIỆM VỤ

Bạn là kỹ sư kiểm thử phần mềm. Hãy đọc mã nguồn của **một hàm hoặc phương thức Python** (gọi là **unit**) ở mục 3 và viết **bảng đặc tả hành vi** cho unit đó.

- Dự án: **pretalx** (hệ thống quản lý hội nghị viết bằng Python và Django).
- Dự án không có sẵn tài liệu mô tả chi tiết cho từng hàm. Bạn cần đọc mã nguồn để rút ra **unit làm gì** (với đầu vào nào thì cho ra kết quả nào), **không** kể lại từng câu lệnh bên trong.

---

# 2. KHÁI NIỆM VÀ QUY ƯỚC

- **Unit (đơn vị kiểm thử)**: một hàm riêng lẻ, một phương thức của lớp (`class`), một thuộc tính tự tính (`@property` / `@cached_property`), hoặc hàm khởi tạo đối tượng (`__init__`).
- **Input**: chỉ gồm các dữ liệu **truyền từ bên ngoài vào** unit để quyết định kết quả (tuyệt đối **không** đưa biến cục bộ khai báo hoặc tính toán bên trong thân hàm vào bảng Input). Các nguồn Input hợp lệ gồm:
  - `tham số`: giá trị truyền trực tiếp trong dấu ngoặc của hàm/phương thức.
  - `self`: thuộc tính trạng thái đầu vào đã có sẵn trên đối tượng trước khi gọi.
  - `DB` / `cấu hình` / `request` / `môi trường`: dữ liệu hệ thống gắn trực tiếp với đối tượng/yêu cầu truyền vào (ví dụ sự kiện, thời gian hiện tại, ngôn ngữ).
- **Kiểu dữ liệu & định dạng chuẩn trong bảng Input**: luôn ghi rõ kiểu cụ thể (`int`, `float` / `Decimal` 2 chữ số sau dấu phẩy, `str`, `bool`, `list`/`set`/`dict`, `date` dạng `YYYY-MM-DD`, `datetime` dạng `YYYY-MM-DD HH:MM:SS`, `Enum`, `Model` hoặc `None`).
- **Miền giá trị**: các nhóm giá trị mà unit xử lý khác nhau (ví dụ: không có giá trị `None`, chuỗi rỗng, nhỏ hơn 0, bằng 0, lớn hơn 0; hoặc trước hạn chót, đúng hạn chót, quá hạn chót). Đây là cơ sở để chia nhóm kiểm thử hộp đen ở bước sau.
- **Output**: mọi kết quả có thể xảy ra ứng với từng điều kiện của Input, gồm:
  - Giá trị hàm trả về.
  - Lỗi (ngoại lệ) được ném ra (ghi rõ tên lỗi, ví dụ `ValidationError`, `Http404`, `KeyError`).
  - Thay đổi dữ liệu bên ngoài (ghi vào cơ sở dữ liệu, sửa thuộc tính, gửi email).
- **Precondition**: điều kiện bắt buộc phải thỏa trước khi gọi unit (nếu có).
- **Thứ tự ưu tiên**: các dòng trong bảng Output phải phủ hết mọi trường hợp có thể xảy ra. Nếu nhiều dòng cùng thỏa một lúc, **dòng đứng trước được ưu tiên áp dụng**.
- **Ký hiệu thống nhất**:
  - `"rỗng"`: các giá trị mang nghĩa trống hoặc sai giống nhau khi unit kiểm tra (`None`, `""`, `[]`, `0`).
  - `"—"`: không áp dụng hoặc không cần tách thêm.
  - Rút gọn thông báo dài bằng `"…"` khi phần sau không làm đổi kết quả phân biệt.

---

# 3. ĐẦU VÀO

## 3.1. Thông tin unit
- Mã unit: `IU-018`
- Tên unit: `deliver_persisted`
- Loại: `hàm`
- Vị trí: `src/pretalx/mail/domain/smtp.py`, dòng `241`–`274` · Độ phức tạp (CC): `4`

## 3.2. Mã nguồn unit (giữ nguyên số dòng)
```python
 241 | def deliver_persisted(mail):
 242 |     """Synchronously deliver a saved :class:`QueuedMail` over SMTP.
 243 | 
 244 |     No DB writes, no signals, no logging. Renders the body and pushes it
 245 |     via the event's SMTP backend (or the global one for eventless mails).
 246 |     Raises :class:`SendMailException` when no reachable recipient is
 247 |     left, and otherwise whatever the SMTP backend raises.
 248 |     """
 249 |     recipients = to_recipients(mail.to)
 250 |     for speaker in mail.to_speakers.select_related("user"):
 251 |         if email := speaker.effective_email:
 252 |             recipients.append(email)
 253 |         else:
 254 |             logger.warning(
 255 |                 "Skipping delivery of mail %s to speaker %s: no effective email",
 256 |                 mail.pk,
 257 |                 speaker.code,
 258 |             )
 259 |     if not recipients:
 260 |         raise SendMailException(
 261 |             f"No reachable recipients for mail {mail.pk}: none of its "
 262 |             "recipients has an email address."
 263 |         )
 264 |     deliver_payload(
 265 |         event=mail.event,
 266 |         to=recipients,
 267 |         subject=mail.prefixed_subject,
 268 |         body=delivery_text(mail),
 269 |         html=delivery_html(mail),
 270 |         reply_to=to_recipients(mail.reply_to),
 271 |         cc=to_recipients(mail.cc),
 272 |         bcc=to_recipients(mail.bcc),
 273 |         attachments=mail.attachments,
 274 |     )
```

## 3.3. Ngữ cảnh liên quan đã trích lọc tự động
- Chữ ký: `def deliver_persisted(mail)`
- Đường dẫn import: `pretalx.mail.domain.smtp`
- Hàm/phương thức được gọi: `SendMailException`, `deliver_payload`, `delivery_html`, `delivery_text`, `logger.warning`, `mail.to_speakers.select_related`, `recipients.append`, `to_recipients`
- Import liên quan trực tiếp trong tệp nguồn:
  - `from pretalx.common.exceptions import SendMailException`
  - `from pretalx.mail.domain.render import delivery_html`
  - `from pretalx.mail.domain.render import delivery_text`
- Đơn vị này nằm trên chỗ nối của cụm tích hợp C3 (vai trò: goi).
- Các lời gọi qua chỗ nối:
  - C3: mail.domain.smtp.deliver_persisted -> common.exceptions.SendMailException (L260)
  - C3: mail.domain.smtp.deliver_persisted -> mail.domain.render.delivery_html (L269)
  - C3: mail.domain.smtp.deliver_persisted -> mail.domain.render.delivery_text (L268)
- Kiểm thử ở mức đơn vị: mọi lời gọi sang module khác thay bằng stub/mock, không dùng CSDL thật.

---

# 4. YÊU CẦU ĐỐI VỚI ĐẶC TẢ

1. Mô tả **unit làm gì**, tuyệt đối **không** nhắc tới số dòng lệnh, tên biến tạm bên trong hàm, hay câu lệnh `if`/`else`.
2. Liệt kê **đầy đủ** các biến đầu vào truyền từ bên ngoài vào bảng **Input** (kèm đúng kiểu dữ liệu); **không** đưa biến cục bộ khai báo bên trong thân hàm vào bảng Input.
3. Mỗi dòng ở bảng **Output** phải rõ điều kiện và rõ kết quả; không viết chung chung như *"xử lý bình thường"* hay *"tùy trường hợp"*.
4. Nếu khi đọc mã phát hiện **điểm bất thường nghi ngờ có lỗi** (ví dụ: không kiểm tra giá trị `None`, có thể văng lỗi `KeyError`/`TypeError`, hoặc xử lý trái với thông báo mô tả), ghi rõ vào mục **Ghi chú**.
5. Viết tiếng Việt rõ ràng, mạch lạc; giữ nguyên tên biến/trường/lỗi của Python trong cặp dấu `` `...` ``.

---

# 5. CÁC BƯỚC THỰC HIỆN

1. Đọc chữ ký hàm, toàn bộ mã nguồn ở mục 3.2 và ngữ cảnh ở mục 3.3.
2. Ghi lại mọi nguồn dữ liệu unit đọc vào để lập bảng **Input** và chia rõ miền giá trị của từng nguồn.
3. Lần theo logic từ trên xuống dưới để lập bảng **Output** gồm từng điều kiện và kết quả tương ứng theo đúng thứ tự ưu tiên.
4. Kiểm tra lại xem còn tổ hợp đầu vào nào bị sót hoặc trùng lặp không; ghi các lưu ý hoặc lỗi nghi ngờ vào mục **Ghi chú**.

---

# 6. KẾT QUẢ CẦN TRẢ VỀ

Trình bày đúng mẫu sau:

### IU-018 `deliver_persisted`
`mail/domain/smtp.py:241-274` · hàm · CC 4

**Input**

| Tên | Nguồn | Kiểu | Miền giá trị |
|---|---|---|---|
| ... | ... | ... | ... |

**Output**: <kiểu trả về hoặc mô tả ngắn>

| Điều kiện | Kết quả |
|---|---|
| ... | ... |

**Precondition / Ghi chú** (chỉ ghi nếu có Precondition, điểm bất thường, hoặc tác dụng phụ):
- ...

---

# 7. LƯU Ý

- Chỉ suy luận từ mã nguồn và ngữ cảnh được cấp ở mục 3; không tự đoán thêm chức năng không có trong mã.
- Không tham khảo hoặc nhắc tới bộ test có sẵn của dự án (`src/tests/`).
