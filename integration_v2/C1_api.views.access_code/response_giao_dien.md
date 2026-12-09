# Kết quả lập đặc tả giao diện — C1 (I5)

## Phạm vi đã rà soát

Đã đối chiếu sáu chỗ nối trong `cay.txt` với chữ ký và phần thân hàm hiện tại:

| ID | Chỗ nối | Hợp đồng chính đã ghi |
|---|---|---|
| C1-IF-01 | `perform_destroy → can_delete_access_code` | `bool`; cho xóa hoặc ném DRF `ValidationError` |
| C1-IF-02 | `redeem_access_code → SubmissionError` | Ngoại lệ khi access code không còn hợp lệ; nhánh hợp lệ tăng `redeemed` |
| C1-IF-03 | `send_access_code → speaker_by_email` | `SpeakerProfile` hoặc `None`; ảnh hưởng cách xác định người nhận |
| C1-IF-04 | `send_access_code → build_trusted_mail` | Tạo `QueuedMail` chưa lưu; quy tắc `to`, nội dung và locale |
| C1-IF-05 | `send_access_code → save_draft` | Lưu DRAFT hoặc trả `None` nếu không có người nhận; hiệu ứng CSDL |
| C1-IF-06 | `send_access_code → send_draft` | Yêu cầu mail đã lưu; cập nhật trạng thái và dispatch tác vụ |

## Quyết định và điểm cần chú ý

- Với `speaker_by_email`, hai kết quả có ý nghĩa khác nhau: có profile thì truyền
  speaker vào `save_draft`; không có profile thì dùng địa chỉ email trực tiếp.
- `send_access_code` bỏ qua giá trị trả về của `save_draft`. Nếu không có địa chỉ
  gửi hợp lệ, `save_draft` có thể trả `None`, nhưng caller vẫn gọi `send_draft` trên
  mail chưa lưu và nhận `RuntimeError`. Đã ghi thành điểm cần quyết định/kiểm tra ở
  I6, không tự sửa mã nguồn hay thay đổi expected outcome.
- `send_access_code` trả `True` khi trạng thái sau `send_draft` không còn là DRAFT;
  điều đó không tự chứng minh email đã được giao tới hộp thư.
- `SubmissionError` là lớp ngoại lệ được truyền ra; `redeem_access_code` không bắt
  nó. Kiểm tra cả ngoại lệ lẫn cập nhật số lượt đổi ở nhánh thành công.

## Trạng thái

- Hoàn tất tài liệu đặc tả I5: `dac_ta_giao_dien.md`.
- Chưa thiết kế/triển khai ca I6 trong tài liệu này.
- Chưa chạy test tích hợp và chưa ghi Pass/Fail; cần thu kết quả thật ở I7.
- Dòng lời gọi được lấy theo hồ sơ C1 và source hiện tại; rà soát lại nếu source
  thay đổi trước khi chạy I6.
