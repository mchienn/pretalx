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
- Mã unit: `IU-026`
- Tên unit: `reset_password`
- Loại: `hàm`
- Vị trí: `src/pretalx/person/domain/user.py`, dòng `151`–`174` · Độ phức tạp (CC): `1`

## 3.2. Mã nguồn unit (giữ nguyên số dòng)
```python
 150 | @transaction.atomic
 151 | def reset_password(user, *, event=None, orga=False, log_actor=None, mail_text=None):
 152 |     """Mint a fresh ``pw_reset_token`` and queue the recovery mail.
 153 | 
 154 |     ``log_actor`` (orga who triggered the reset on behalf of the user)
 155 |     is logged on the activity entry; ``orga=True`` flips the recovery
 156 |     URL onto the orga namespace."""
 157 |     user.pw_reset_token = get_random_string(32)
 158 |     user.pw_reset_time = now()
 159 |     user.save(update_fields=["pw_reset_token", "pw_reset_time"])
 160 | 
 161 |     send_system_mail(
 162 |         subject=PASSWORD_RESET_SUBJECT,
 163 |         text=mail_text or PASSWORD_RESET_TEXT,
 164 |         to=user.email,
 165 |         event=event,
 166 |         locale=user.locale,
 167 |         safe_extra_context={
 168 |             "url": get_password_reset_url(user, event=event, orga=orga)
 169 |         },
 170 |         context_kwargs={"user": user},
 171 |     )
 172 |     user.log_action(
 173 |         action="pretalx.user.password.reset", person=log_actor, orga=bool(log_actor)
 174 |     )
```

## 3.3. Ngữ cảnh liên quan đã trích lọc tự động
- Chữ ký: `def reset_password(user, *, event=None, orga=False, log_actor=None, mail_text=None)`
- Đường dẫn import: `pretalx.person.domain.user`
- Decorator: `transaction.atomic`
- Hàm/phương thức được gọi: `bool`, `get_password_reset_url`, `get_random_string`, `now`, `send_system_mail`, `user.log_action`, `user.save`
- Import liên quan trực tiếp trong tệp nguồn:
  - `from django.db import transaction`
  - `from django.utils.crypto import get_random_string`
  - `from django.utils.timezone import now`
  - `from pretalx.mail.domain.send import send_system_mail`
  - `from pretalx.mail.template_phrases import PASSWORD_RESET_SUBJECT`
  - `from pretalx.mail.template_phrases import PASSWORD_RESET_TEXT`
- Phụ thuộc môi trường: Thời gian hiện tại (cố định bằng @freeze_time); Cơ sở dữ liệu Django ORM (@pytest.mark.django_db)
- Đơn vị này nằm trên chỗ nối của cụm tích hợp C2 (vai trò: goi).
- Các lời gọi qua chỗ nối:
  - C2: person.domain.user.reset_password -> mail.domain.send.send_system_mail (L161)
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

### IU-026 `reset_password`
`person/domain/user.py:151-174` · hàm · CC 1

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
