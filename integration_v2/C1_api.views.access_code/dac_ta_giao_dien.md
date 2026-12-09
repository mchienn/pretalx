# Đặc tả giao diện — C1

Phạm vi: sáu lời gọi giữa module trong cây C1, theo `cay.txt` và `thu_tu_lap.md`.
Đây là hợp đồng quan sát được từ mã nguồn hiện tại; chưa ghi Pass/Fail và chưa thay
thế kết quả chạy kiểm thử ở I7. Module ngoài cụm vẫn được xử lý theo cấu hình stub
ở `stubs_C1.py`.

## Quy ước

- `event`, `access_code`, `user`, `speaker`, `mail` là các đối tượng Django/model
  tương ứng; ở kiểm thử tích hợp dùng database test.
- Kiểm tra cả giá trị thông thường, giá trị rỗng/`None` và ngoại lệ nếu caller có
  thể nhận hoặc xử lý các kết quả đó.
- Mốc dòng là vị trí lời gọi trong mã nguồn tại thời điểm lập đặc tả.

## C1-IF-01 — `perform_destroy → can_delete_access_code` (L52)

**Bên gọi:** `SubmitterAccessCodeViewSet.perform_destroy(instance)` trong
`api.views.access_code`.

**Bên được gọi:** `can_delete_access_code(access_code) -> bool` trong
`submission.domain.access_code`.

**Dữ liệu truyền:** đúng một đối số vị trí `instance`, là access code có quan hệ
`submissions` hỗ trợ `.exists()`.

**Kết quả và xử lý:**

- `True` khi access code chưa được dùng: caller gọi `super().perform_destroy(instance)`
  để xóa đối tượng.
- `False` khi đã có submission: caller ném DRF `ValidationError` với thông báo
  `You cannot delete an access code that has been used already.` và không gọi xóa.
- Ngoại lệ từ truy vấn `.exists()` không được caller chuyển đổi tại chỗ; nó lan lên.

**Hiệu ứng cần quan sát:** trạng thái tồn tại của access code sau lời gọi; nhánh bị
từ chối không xóa bản ghi.

## C1-IF-02 — `redeem_access_code → SubmissionError` (L32)

**Bên gọi:** `redeem_access_code(access_code)` trong `submission.domain.access_code`.

**Bên được gọi:** constructor `SubmissionError(message)` trong
`common.exceptions`.

**Dữ liệu truyền:** một chuỗi dịch được từ `This access code can no longer be used.`

**Điều kiện phát sinh:** truy vấn access code bị khóa bằng `select_for_update()` trả
`None`, hoặc `locked.redemptions_valid` là false.

**Kết quả và xử lý:** tạo và ném `SubmissionError`; hàm caller không bắt ngoại lệ này.
Nếu access code còn hợp lệ, constructor không được gọi; caller tăng `redeemed` bằng
`F("redeemed") + 1`, refresh trường `redeemed` trên đối tượng và trả `None`.

**Hiệu ứng cần quan sát:** trường `redeemed` chỉ tăng một lần khi hợp lệ; trường hợp
không hợp lệ không tăng số lượt đổi. Hàm được bọc trong `transaction.atomic`.

## C1-IF-03 — `send_access_code → speaker_by_email` (L63)

**Bên gọi:** `send_access_code(access_code, *, user, recipient, subject, text)` trong
`submission.domain.access_code`.

**Bên được gọi:** `speaker_by_email(event, email)` trong
`person.domain.queries.profile`.

**Dữ liệu truyền:** `event = access_code.event`; `email = recipient` (chuỗi email).

**Kiểu/kết quả:** trả một `SpeakerProfile` phù hợp hoặc `None`. Truy vấn so email
không phân biệt hoa/thường; nếu có nhiều profile, ưu tiên profile có submission,
sau đó theo khóa chính. Khi có profile, kết quả được gắn `event`.

**Caller sử dụng kết quả:** profile có thật thì chuyển người nhận sang quan hệ
speaker; `None` thì gửi trực tiếp tới địa chỉ `recipient`.

**Giới hạn/ngoại lệ:** lỗi truy vấn CSDL không được caller bắt tại lời gọi này.

## C1-IF-04 — `send_access_code → build_trusted_mail` (L64)

**Bên được gọi:** `build_trusted_mail(*, event, to, subject, text, locale=None)` trong
`mail.domain.render`.

**Dữ liệu truyền:** `event=access_code.event`; `to=None` nếu tìm được speaker, nếu
không là `recipient`; `subject` và `text` giữ nguyên nội dung do organizer cung cấp;
`locale=get_language()`.

**Kết quả:** một `QueuedMail` chưa lưu, với event, người nhận, subject được cắt độ
dài và đánh dấu safe, text được đánh dấu safe, cùng locale.

**Hiệu ứng:** hàm chỉ dựng đối tượng; chưa lưu mail và chưa gửi. Caller chuyển đối
tượng trả về cho `save_draft` rồi `send_draft`.

## C1-IF-05 — `send_access_code → save_draft` (L71)

**Bên được gọi:** `save_draft(mail, *, to=None, to_speakers=None, submissions=None,
attachments=None)` trong `mail.domain.queue`.

**Dữ liệu truyền:** `mail` là `QueuedMail` từ IF-04; `to_speakers=[speaker]` nếu tìm
được profile, nếu không truyền `None`. Tham số `to` không được truyền ở lời gọi này.

**Kết quả:** nếu `mail.to` hoặc speaker hợp lệ có người nhận, lưu mail bằng
`mail.save(force_insert=True)` và trả lại chính đối tượng mail; nếu không có người
nhận, trả `None` và không lưu. Hợp đồng tích hợp yêu cầu caller dừng gửi và trả
`False` khi nhận `None`; tiếp tục gọi `send_draft` với mail chưa lưu là vi phạm.

**Hiệu ứng:** tạo bản ghi outbox ở trạng thái DRAFT và gắn quan hệ speaker khi có.
Speaker không có email hiệu lực bị loại và ghi log skip theo hành vi của `save_draft`.

**Điểm cần kiểm tra ở I6:** trường hợp `recipient` rỗng và không tìm thấy speaker làm
`save_draft` trả `None`; xác nhận caller trả `False` mà không crash. Nếu caller tiếp tục
gọi `send_draft(mail)`, ghi Fail và phân loại lỗi giao diện.

## C1-IF-06 — `send_access_code → send_draft` (L72)

**Bên được gọi:** `send_draft(mail, *, requestor=None, orga=True)` trong
`mail.domain.send`.

**Dữ liệu truyền:** `mail` từ IF-04 sau lời gọi IF-05; `requestor=user`.

**Tiền điều kiện:** mail phải được lưu (`mail._state.adding` là false). Nếu chưa lưu,
hàm ném `RuntimeError("send_draft requires a persisted mail")`. Mail đã SENT/SENDING
có thể bị từ chối bằng `ValidationError`.

**Kết quả/hiệu ứng:** cập nhật mail sang SENDING, xóa thông tin lỗi cũ, sau đó gửi
tác vụ nền. Nếu dispatch gặp `OSError`/`OperationalError`, đánh dấu mail FAILED.
Caller refresh trường `state`; nếu trạng thái sau refresh là DRAFT thì trả `False`,
còn lại ghi action `pretalx.access_code.send` và trả `True`.

**Lưu ý diễn giải:** giá trị bool của `send_access_code` phản ánh trạng thái DRAFT so
với không-DRAFT sau khi gửi, không trực tiếp xác nhận email đã tới người nhận.

## Đầu vào cho thiết kế ca I6

Sáu giao diện trên là phạm vi cần phủ. Mỗi giao diện cần ít nhất một ca G; bổ sung
ca L khi có test đơn vị nền đi qua lời gọi đó. Ghi rõ các đầu ra khả dĩ, hiệu ứng
CSDL và ngoại lệ; để RO/Result là `Chưa chạy` cho tới khi I7 chạy thật.
